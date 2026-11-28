"""Evaluate retrieval of pinned TIPO document versions on an isolated local corpus."""

import argparse
import csv
import hashlib
import json
import math
import re
from collections import defaultdict
from pathlib import Path
from statistics import median
from time import perf_counter
from unittest.mock import patch

from scripts.benchmark_model_usage import token_count
from services.api.db import engine
from services.api.patents import (
    HybridSearchRequest,
    RankedSearchRequest,
    lexical_search,
    run_hybrid,
    semantic_search,
)
from services.retrieval.embeddings import PIPELINE, LocalEmbeddingModel
from services.retrieval.lexical import TOKENIZER_VERSION
from services.retrieval.ollama import LocalModelError, LocalOllamaModel
from services.retrieval.query_features import QUERY_EXPANSION_VERSION
from services.retrieval.rerank import RERANK_VERSION

MODES = ("keyword", "vector", "hybrid", "hybrid_rerank")
VARIANTS = {"zh", "en", "colloquial", "synonym"}
CORPUS_SQL = """
    SELECT d.id, a.application_no, d.publication_no, d.document_stage,
           d.source_hash AS document_sha256, d.parser_version,
           d.metadata_jsonb->>'content_scope' AS content_scope, d.title_zh, d.title_en,
           (SELECT count(*) FROM patent_lexical_chunks l
            WHERE l.document_id = d.id AND l.tokenizer_version = %s) AS lexical_chunks,
           (SELECT count(*) FROM patent_dense_chunks v JOIN patent_embedding_models m
            ON v.model_id = m.id WHERE v.document_id = d.id AND m.model_name = %s
            AND m.digest = %s AND m.pipeline = %s) AS vector_chunks
      FROM patent_documents d JOIN patent_applications a ON a.id = d.application_id
     WHERE d.jurisdiction = 'TW'
     ORDER BY d.document_stage, d.publication_no, d.source_hash, d.parser_version
"""
VERSION_FIELDS = (
    "document_stage",
    "publication_no",
    "document_sha256",
    "parser_version",
    "content_scope",
)


def digest(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, ensure_ascii=False).encode()
    ).hexdigest()


def corpus_rows(embedding):
    with engine.connect() as conn:
        rows = conn.exec_driver_sql(
            CORPUS_SQL, (TOKENIZER_VERSION, embedding.name, embedding.digest, PIPELINE)
        ).mappings()
        return [dict(row) for row in rows]


def corpus_sha(rows):
    return digest(
        [{key: value for key, value in row.items() if key != "id"} for row in rows]
    )


def normalized(text):
    return re.sub(r"[\W_]+", "", text.casefold())


def prepare_cases(dataset, rows, split):
    cases = []
    applications = {}
    seen_queries = set()
    seen_targets = set()
    versions = {tuple(row[field] for field in VERSION_FIELDS): row for row in rows}
    for target in dataset["targets"]:
        key = tuple(target[field] for field in VERSION_FIELDS)
        if key in seen_targets:
            raise ValueError(f"Duplicate benchmark target: {key[1]}")
        seen_targets.add(key)
        row = versions.get(key)
        if not row or not row["lexical_chunks"] or not row["vector_chunks"]:
            raise ValueError(f"Target is absent or unindexed: {key[1]}")
        application = row["application_no"]
        if target["split"] not in {"development", "holdout"}:
            raise ValueError("Invalid benchmark split")
        if applications.setdefault(application, target["split"]) != target["split"]:
            raise ValueError("The same application occurs in both splits")
        queries = target["queries"]
        if queries.keys() != VARIANTS:
            raise ValueError(f"Four query styles required for {key[1]}")
        identifiers = (application, key[1], row["title_zh"], row["title_en"])
        for style, query in queries.items():
            clean = normalized(query)
            if not 1 <= len(query) <= 160 or not clean or clean in seen_queries:
                raise ValueError(f"Invalid or duplicate {style} query for {key[1]}")
            if any(
                token in clean
                for raw in identifiers
                if raw and (token := normalized(raw))
            ):
                raise ValueError(f"Identifying {style} query for {key[1]}")
            seen_queries.add(clean)
            if target["split"] == split:
                cases.append((target, row["id"], style, query))
    if not cases:
        raise ValueError(f"Empty {split} split")
    return cases


def rank_of(items, target_id):
    return next(
        (rank for rank, item in enumerate(items, 1) if item.document_id == target_id),
        None,
    )


def search(mode, query):
    if mode == "keyword":
        return lexical_search(RankedSearchRequest(query=query, limit=100))
    if mode == "vector":
        return semantic_search(RankedSearchRequest(query=query, limit=100))
    return run_hybrid(
        HybridSearchRequest(query=query, limit=100, rerank=mode == "hybrid_rerank")
    )


def run_case(mode, query, target_id):
    transport = LocalOllamaModel.request_json
    calls = []

    def observe(model, path, payload=None, *, timeout=90):
        started = perf_counter()
        body = transport(model, path, payload, timeout=timeout)
        stats = body if isinstance(body, dict) else {}
        calls.append(
            {
                "endpoint": path,
                "name": model.name,
                "digest": model.digest,
                "elapsed_ms": round((perf_counter() - started) * 1000, 2),
                "prompt_tokens": token_count(stats, "prompt_eval_count"),
                "generated_tokens": token_count(stats, "eval_count"),
            }
        )
        return body

    started = perf_counter()
    with patch.object(LocalOllamaModel, "request_json", observe):
        result = search(mode, query)
    elapsed = round((perf_counter() - started) * 1000, 2)
    if not hasattr(result, "items"):
        error = json.loads(result.body)["error"]["code"]
        return {
            "rank": None,
            "candidates": 0,
            "elapsed_ms": elapsed,
            "calls": calls,
            "status": error,
        }
    return {
        "rank": rank_of(result.items, target_id),
        "candidates": len(result.items),
        "elapsed_ms": elapsed,
        "calls": calls,
        "status": "rerank_skipped"
        if mode == "hybrid_rerank" and result.reranker is None
        else "ok",
    }


def summarize(runs):
    groups = defaultdict(list)
    for run in runs:
        groups[run["mode"]].append(run)
    summary = {}
    for mode, group in groups.items():
        ranks = [run["rank"] for run in group]
        times = sorted(run["elapsed_ms"] for run in group)
        summary[mode] = {
            "cases": len(group),
            "failed": sum(
                run["status"] not in {"ok", "rerank_skipped"} for run in group
            ),
            "rerank_skipped": sum(run["status"] == "rerank_skipped" for run in group),
            **{
                f"hit_at_{k}": sum(rank is not None and rank <= k for rank in ranks)
                / len(group)
                for k in (1, 5, 10)
            },
            "mrr_at_100": sum(1 / rank for rank in ranks if rank is not None)
            / len(group),
            "p50_ms": median(times),
            "p95_ms": times[math.ceil(0.95 * len(times)) - 1],
            "model_calls": sum(
                call["endpoint"] != "/api/tags"
                for run in group
                for call in run["calls"]
            ),
        }
    return summary


def evaluate(dataset, split):
    embedding = LocalEmbeddingModel.from_env()
    reranker = LocalOllamaModel.from_env("ANALYSIS")
    embedding.verify_digest()
    reranker.verify_digest()
    rows = corpus_rows(embedding)
    fingerprint = corpus_sha(rows)
    config = {
        "corpus_sha256": fingerprint,
        "embedding": embedding.digest,
        "reranker": reranker.digest,
        "tokenizer": TOKENIZER_VERSION,
        "vector_pipeline": PIPELINE,
        "query_expansion": QUERY_EXPANSION_VERSION,
        "reranker_version": RERANK_VERSION,
    }
    if dataset["snapshot"] != config:
        raise ValueError(
            f"Benchmark snapshot differs from runtime: {json.dumps(config)}"
        )
    cases = prepare_cases(dataset, rows, split)
    runs = []
    for index, (target, target_id, style, query) in enumerate(cases, 1):
        print(f"Evaluating {split} query {index}/{len(cases)}", flush=True)
        for mode in MODES:
            runs.append(
                {
                    "mode": mode,
                    "style": style,
                    "query": query,
                    **{field: target[field] for field in VERSION_FIELDS},
                    **run_case(mode, query, target_id),
                }
            )
    if fingerprint != corpus_sha(corpus_rows(embedding)):
        raise ValueError("Corpus or index coverage changed during evaluation")
    return {
        "protocol": "known-item-v1",
        "split": split,
        "dataset_sha256": digest(dataset),
        "snapshot": config,
        "documents": len(rows),
        "models": {"embedding": embedding.name, "reranker": reranker.name},
        "summary": summarize(runs),
        "runs": runs,
    }


def write_report(report, output):
    output.mkdir(parents=True, exist_ok=False)
    (output / "known-items.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    fields = (
        "mode",
        "style",
        "query",
        *VERSION_FIELDS,
        "status",
        "rank",
        "candidates",
        "elapsed_ms",
    )
    with (output / "known-items.csv").open(
        "w", newline="", encoding="utf-8-sig"
    ) as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(report["runs"])
    lines = [
        "# 已知專利回找評估",
        "",
        f"集合 {report['split']} · 官方語料 {report['documents']} 個版本。",
        "此處量測指定文件版本的回找能力。延遲為本機 Python、資料庫與模型往返，未經 HTTP。",
        "失敗計為未命中。無法重排時仍保留融合順位，表列略過數。模型 token 與個別請求耗時見 JSON。",
        "",
        "| 模式 | 查詢數 | 失敗 | 略過重排 | Hit@1 | Hit@5 | Hit@10 | MRR@100 | P50 ms | P95 ms | 模型呼叫 |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for mode, score in report["summary"].items():
        lines.append(
            f"| {mode} | {score['cases']} | {score['failed']} | {score['rerank_skipped']} "
            f"| {score['hit_at_1']:.3f} | {score['hit_at_5']:.3f} "
            f"| {score['hit_at_10']:.3f} | {score['mrr_at_100']:.3f} | {score['p50_ms']:.2f} "
            f"| {score['p95_ms']:.2f} | {score['model_calls']} |"
        )
    (output / "known-items.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("--split", choices=("development", "holdout"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Output directory already exists")
    try:
        report = evaluate(
            json.loads(args.dataset.read_text(encoding="utf-8")), args.split
        )
        write_report(report, args.output)
    except (OSError, KeyError, ValueError, LocalModelError) as error:
        parser.exit(1, f"{error}\n")
    print(f"Recorded {len(report['runs'])} runs in {args.output}")


if __name__ == "__main__":
    main()

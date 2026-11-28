"""Explore lexical query constructions and confirm a fixed fallback on the holdout set."""

import argparse
import json
from collections import defaultdict
from math import ceil
from pathlib import Path
from statistics import mean, median
from time import perf_counter

from scripts.evaluate_known_items import corpus_rows, corpus_sha, digest, prepare_cases
from services.api.db import engine
from services.api.patents import (
    RankedSearchRequest,
    lexical_rows,
    lexical_statement,
    search_filter_params,
)
from services.retrieval.embeddings import LocalEmbeddingModel
from services.retrieval.lexical import tokenize


def query_variants(query):
    tokens = tokenize(query)
    if not tokens:
        raise ValueError("The development query contains no lexical tokens")
    alternatives = list(dict.fromkeys(tokens))
    queries = {"strict": " & ".join(tokens), "or": " | ".join(alternatives)}
    for label, width in (("pair", 2), ("triplet", 3)):
        windows = list(
            dict.fromkeys(
                "(" + " & ".join(tokens[i : i + width]) + ")"
                for i in range(len(tokens) - width + 1)
            )
        )
        alternatives = windows or alternatives
        queries[label] = " | ".join(alternatives)
    return queries


def explore(dataset, *, confirm_fallback=False):
    split = "holdout" if confirm_fallback else "development"
    model = LocalEmbeddingModel.from_env()
    rows = corpus_rows(model)
    snapshot = corpus_sha(rows)
    if snapshot != dataset["snapshot"]["corpus_sha256"]:
        raise ValueError("Lexical experiment requires the pinned corpus")
    runs = defaultdict(list)
    plans = {}
    with engine.connect().execution_options(isolation_level="REPEATABLE READ") as conn:
        conn.exec_driver_sql("SET TRANSACTION READ ONLY")
        for index, (target, document_id, style, query) in enumerate(
            prepare_cases(dataset, rows, split)
        ):
            source = RankedSearchRequest(query=query, limit=100)
            filters = search_filter_params(source)
            constructions = query_variants(query)
            variants = (
                [
                    ("strict", constructions["strict"]),
                    ("fallback", constructions["strict"]),
                ]
                if confirm_fallback
                else list(constructions.items())
            )
            shift = index % len(variants)
            for name, terms in variants[shift:] + variants[:shift]:
                started = perf_counter()
                hits = lexical_rows(conn, terms, filters, source.limit, 0)
                used_fallback = name == "fallback" and not hits
                if used_fallback:
                    terms = constructions["or"]
                    hits = lexical_rows(conn, terms, filters, source.limit, 0)
                elapsed = round((perf_counter() - started) * 1000, 3)
                rank = next(
                    (
                        rank
                        for rank, hit in enumerate(hits, 1)
                        if hit["document_id"] == document_id
                    ),
                    None,
                )
                runs[name].append(
                    {
                        "publication_no": target["publication_no"],
                        "style": style,
                        "rank": rank,
                        "candidates": len(hits),
                        "elapsed_ms": elapsed,
                        "used_fallback": used_fallback,
                    }
                )
                if index == 0:
                    sql, params = lexical_statement(terms, filters, source.limit, 0)
                    plan = conn.exec_driver_sql(
                        "EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) " + sql, params
                    ).scalar_one()[0]
                    plans[name] = plan
    if snapshot != corpus_sha(corpus_rows(model)):
        raise ValueError("Corpus changed during lexical experiment")
    summary = {}
    for name, group in runs.items():
        times = sorted(run["elapsed_ms"] for run in group)
        summary[name] = {
            "cases": len(group),
            "fallback_requests": sum(run["used_fallback"] for run in group),
            **{
                f"hits_at_{k}": sum(
                    run["rank"] is not None and run["rank"] <= k for run in group
                )
                for k in (1, 5, 10)
            },
            "mrr_at_100": mean(1 / run["rank"] if run["rank"] else 0 for run in group),
            "p50_ms": median(times),
            "p95_ms": times[ceil(0.95 * len(times)) - 1],
            "p50_candidates": median(run["candidates"] for run in group),
        }
    return {
        "split": split,
        "dataset_sha256": digest(dataset),
        "corpus_sha256": snapshot,
        "summary": summary,
        "first_case_explain": plans,
        "runs": runs,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--confirm-fallback",
        action="store_true",
        help="Compare strict and fixed strict-first OR fallback on holdout",
    )
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Use a new output path")
    report = explore(
        json.loads(args.dataset.read_text(encoding="utf-8")),
        confirm_fallback=args.confirm_fallback,
    )
    with args.output.open("x", encoding="utf-8") as output:
        json.dump(report, output, ensure_ascii=False, indent=2)
        output.write("\n")
    print(json.dumps(report["summary"], indent=2))


if __name__ == "__main__":
    main()

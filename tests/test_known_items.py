from copy import deepcopy
from types import SimpleNamespace
from uuid import uuid4

import pytest

from scripts.benchmark_lexical_exploration import query_variants
from scripts.evaluate_known_items import (
    MODES,
    VARIANTS,
    VERSION_FIELDS,
    digest,
    merge_reports,
    prepare_cases,
    rank_of,
    summarize,
)


def target_pair(number, application, split):
    row = {
        "id": uuid4(),
        "document_stage": "publication",
        "publication_no": number,
        "application_no": application,
        "document_sha256": str(number[0]) * 64,
        "parser_version": "parser-alfa",
        "content_scope": "fulltext",
        "title_zh": "原始文件標題",
        "title_en": "Original Full Patent Title",
        "lexical_chunks": 12,
        "vector_chunks": 14,
    }
    target = {field: row[field] for field in VERSION_FIELDS}
    target.update(
        split=split,
        queries={
            language: f"{language} 非標題改寫 {split}"
            for language in ("zh", "en", "colloquial", "synonym")
        },
    )
    return target, row


def test_rejects_number_title_split_leakage_and_unindexed_version():
    a, first = target_pair("123456789", "113109735", "development")
    b, second = target_pair("923456789", "113109736", "holdout")
    dataset = {"targets": [a, b]}
    rows = [first, second]
    cases = prepare_cases(dataset, rows, "holdout")
    assert len(cases) == 4 and {case[1] for case in cases} == {second["id"]}

    for identifying in (
        "公開 923456789",
        "原始 文件標題",
        "Original Full Patent Title",
        "申請案 113109736",
    ):
        draft = deepcopy(dataset)
        draft["targets"][1]["queries"]["zh"] = identifying
        with pytest.raises(ValueError, match="Identifying"):
            prepare_cases(draft, rows, "holdout")

    with pytest.raises(ValueError, match="both splits"):
        prepare_cases(
            dataset,
            [first, dict(second, application_no=first["application_no"])],
            "holdout",
        )
    with pytest.raises(ValueError, match="absent or unindexed"):
        prepare_cases(dataset, [first, dict(second, vector_chunks=0)], "holdout")


def test_known_item_uses_exact_version_and_keeps_failed_cases_in_denominator():
    other_version, wanted_version = uuid4(), uuid4()
    results = [
        SimpleNamespace(document_id=version)
        for version in (other_version, wanted_version)
    ]
    assert rank_of(results, wanted_version) == 2
    score = summarize(
        [
            {
                "mode": "hybrid",
                "rank": 2,
                "elapsed_ms": 30,
                "calls": [],
                "status": "ok",
            },
            {
                "mode": "hybrid",
                "rank": None,
                "elapsed_ms": 90,
                "calls": [],
                "status": "MODEL_UNAVAILABLE",
            },
        ]
    )["hybrid"]
    assert score["hit_at_1"] == 0
    assert score["hit_at_5"] == score["hit_at_10"] == 0.5
    assert score["mrr_at_100"] == 0.25
    assert score["failed"] == 1 and score["p50_ms"] == 60 and score["p95_ms"] == 90


def test_shards_reject_gaps_overlaps_and_config_or_query_mismatches():
    target, _ = target_pair("123456789", "113109735", "development")
    target["queries"] = dict(reversed(list(target["queries"].items())))
    dataset = {"targets": [target], "snapshot": {"corpus_sha256": "pinned"}}
    identity = {
        "protocol": "known-item-v2",
        "split": "development",
        "dataset_sha256": digest(dataset),
        "snapshot": dataset["snapshot"],
        "documents": 1,
        "models": {},
        "queries_in_split": 4,
        "rerank_limit": 8,
    }

    def shard(start, end):
        return {
            **identity,
            "query_range": [start, end],
            "runs": [
                {
                    "query_index": i,
                    "mode": mode,
                    "style": VARIANTS[i],
                    "query": target["queries"][VARIANTS[i]],
                    **{field: target[field] for field in VERSION_FIELDS},
                    "rank": 1,
                    "elapsed_ms": 10,
                    "calls": [],
                    "status": "ok",
                }
                for i in range(start, end)
                for mode in MODES
            ],
        }

    first, second = shard(0, 2), shard(2, 4)
    merged = merge_reports(dataset, "development", [second, first])
    assert merged["query_range"] == [0, 4]
    assert [run["query_index"] for run in merged["runs"]] == [0] * 4 + [1] * 4 + [
        2
    ] * 4 + [3] * 4
    assert all(result["cases"] == 4 for result in merged["summary"].values())
    with pytest.raises(ValueError, match="entire split"):
        merge_reports(dataset, "development", [first])
    with pytest.raises(ValueError, match="Overlapping"):
        merge_reports(dataset, "development", [first, first, second])
    with pytest.raises(ValueError, match="different evaluation configurations"):
        merge_reports(dataset, "development", [first, dict(second, rerank_limit=4)])
    invalid = deepcopy(second)
    invalid["runs"][0]["query"] = "altered"
    with pytest.raises(ValueError, match="identity"):
        merge_reports(dataset, "development", [first, invalid])


def test_lexical_experiment_uses_adjacent_tokens_and_handles_a_single_token():
    assert query_variants("alpha beta gamma") == {
        "strict": "walpha & wbeta & wgamma",
        "or": "walpha | wbeta | wgamma",
        "pair": "(walpha & wbeta) | (wbeta & wgamma)",
        "triplet": "(walpha & wbeta & wgamma)",
    }
    assert set(query_variants("quantum").values()) == {"wquantum"}
    with pytest.raises(ValueError, match="no lexical tokens"):
        query_variants("?!")

from copy import deepcopy
from types import SimpleNamespace
from uuid import uuid4

import pytest

from scripts.evaluate_known_items import (
    VERSION_FIELDS,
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

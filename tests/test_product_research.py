"""Use labeled transport fixtures to enforce product provenance and privacy."""

import json

from fastapi.testclient import TestClient

from services.api.main import app
from services.product_intelligence import sources
from services.product_intelligence.pipeline import draft_needs


PRIVATE = "公司未公開的構想，協助學生記錄專注時段。"
RUN = {
    "idea": PRIVATE,
    "needs": [
        {"dimension": "feature", "description": "專注時段", "terms": ["focus timer"]},
        {"dimension": "business_model", "description": "訂閱", "terms": ["timer"]},
    ],
    "queries": [{"term": "focus timer", "lane": "competitor"}],
    "sources": ["github", "app_store"],
    "consent": True,
}
API = "/api/v1/product-research"


def fixture_repository():
    return {
        "full_name": "fixture-labs/focus",
        "private": False,
        "description": "A focus timer for students",
        "homepage": "javascript:alert(1)",
        "license": {"spdx_id": "MIT"},
        "archived": False,
        "pushed_at": "2090-01-01T00:00:00Z",
        "has_issues": True,
    }


def test_discovery_only_transmits_explicit_terms_and_records_evidence(monkeypatch):
    requests = []

    def transport(origin, path, params):
        requests.append((origin, path, params))
        if origin == sources.APPLE:
            raise sources.SourceUnavailable(rate_limited=True)
        if path == "/search/repositories":
            return {"items": [fixture_repository()]}
        return [
            {"number": 9, "title": "Add offline scheduling"},
            {"number": 10, "title": "Change code", "pull_request": {}},
        ]

    monkeypatch.setattr(sources, "fetch_json", transport)
    with TestClient(app) as client:
        response = client.post(API + "/runs", json=RUN)
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    assert len(requests) == 3 and PRIVATE not in str(requests)
    assert requests[0] == (
        sources.APPLE,
        "/search",
        {"term": "focus timer", "country": "tw", "entity": "software", "limit": 4},
    )
    result = response.json()
    assert result["id"] is None
    assert {check["status"] for check in result["source_checks"]} == {
        "ok",
        "rate_limited",
    }
    (candidate,) = result["candidates"]
    assert candidate["name"] == "fixture-labs/focus"
    assert candidate["official_site"] is None
    assert candidate["relationship"] == "partial_overlap"
    assert result["positioning"]["decision"] == "trial_existing_first"
    assert result["matrix"][0]["evidence"] == candidate["listing"]
    assert result["matrix"][1]["status"] == "unknown"
    (evidence,) = result["issue_checks"][0]["items"]
    assert evidence["quote"] == "Add offline scheduling"
    assert evidence["url"] == "https://github.com/fixture-labs/focus/issues/9"
    (signal,) = result["discussion_signals"]
    assert signal["evidence"] == evidence and signal["kind"] == "request"


def test_no_consent_or_full_idea_is_rejected_before_source_request(monkeypatch):
    def unexpected(*_args):
        raise AssertionError("An invalid request reached a public source")

    monkeypatch.setattr(sources, "fetch_json", unexpected)
    with TestClient(app) as client:
        for changes in (
            {"consent": False},
            {"idea": "focus timer"},
            {"queries": RUN["queries"] * 2},
            {"queries": [{"term": "focus user:private", "lane": "competitor"}]},
        ):
            response = client.post(API + "/runs", json={**RUN, **changes})
            assert response.status_code == 422
            assert response.headers["cache-control"] == "no-store"
            assert PRIVATE not in response.text
        assert client.post(API + "/runs", json={**RUN, "save": True}).status_code == 401


def test_stream_tracks_checked_sources_and_links_an_exact_synonym_excerpt(monkeypatch):
    listing = "這是測試說明。 " * 80 + "可用 Weekly Focus Statistics 管理學習時間。"

    def transport(origin, _path, _params):
        assert origin == sources.APPLE
        return {
            "results": [
                {
                    "trackId": 21,
                    "trackName": "Fixture",
                    "trackViewUrl": "https://apps.apple.com/tw/app/id21",
                    "description": listing,
                }
            ]
        }

    monkeypatch.setattr(sources, "fetch_json", transport)
    with TestClient(app) as client:
        response = client.post(
            API + "/runs",
            headers={"Accept": "application/x-ndjson"},
            json={
                **RUN,
                "sources": ["app_store"],
                "needs": [
                    {
                        "dimension": "feature",
                        "description": "設定每日目標、記錄專注時間",
                    },
                    {
                        "dimension": "feature",
                        "description": "根據回顧提醒使用者調整作息",
                    },
                ],
            },
        )
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/x-ndjson"
    assert response.headers["cache-control"] == "no-store"
    checked, compared, saving, completed = map(json.loads, response.text.splitlines())
    assert checked == {"stage": "sources", "completed": 1, "total": 1}
    assert compared["stage"] == "comparison"
    assert saving["stage"] == "saving"
    found, unverified = completed["result"]["matrix"]
    assert found["status"] == "text_match"
    assert found["term"] == "Focus Statistics"
    assert found["term"] in found["evidence"]["quote"]
    assert found["evidence"]["quote"] in " ".join(listing.split())
    assert found["evidence"]["url"] == "https://apps.apple.com/tw/app/id21"
    assert unverified["status"] == "unknown" and unverified["evidence"] is None


def test_empty_and_failed_sources_do_not_return_invented_products(monkeypatch):
    def transport(origin, _path, _params):
        if origin == sources.GITHUB:
            return {"items": []}
        raise sources.SourceUnavailable()

    monkeypatch.setattr(sources, "fetch_json", transport)
    with TestClient(app) as client:
        result = client.post(API + "/runs", json=RUN).json()
    assert result["candidates"] == result["matrix"] == result["issue_checks"] == []
    assert {row["status"] for row in result["source_checks"]} == {
        "empty",
        "unavailable",
    }
    assert result["recommendations"][0]["action"] == "prototype"
    assert result["recommendations"][0]["evidence_ids"] == []


def test_model_drafts_are_locally_extracted_and_must_quote_the_brief():
    class Model:
        name = "test:fixture"
        digest = "fixture"

        def verify_digest(self):
            pass

        def request_json(self, path, body, **_options):
            assert path == "/api/chat"
            assert body["messages"][1]["content"] == PRIVATE
            return {
                "model": self.name,
                "done_reason": "stop",
                "message": {
                    "content": """{"needs":[
                    {"dimension":"audience","description":"學生","basis":"協助學生記錄專注時段"},
                    {"dimension":"business_model","description":"每月付費","basis":"協助學生記錄專注時段"}
                ]}"""
                },
            }

    result = draft_needs(Model(), PRIVATE)
    assert [(need.dimension, need.description) for need in result.needs] == [
        ("audience", "學生"),
    ]


def test_unavailable_model_falls_back_to_verbatim_product_rules(monkeypatch):
    from services.retrieval.ollama import LocalModelError, LocalOllamaModel

    def no_model(_prefix):
        raise LocalModelError("fixture without a model")

    idea = "想讓容易分心的大學生記錄專注時間，改善作息。資料必須留在本機。"
    monkeypatch.setattr(LocalOllamaModel, "from_env", no_model)
    with TestClient(app) as client:
        result = client.post(API + "/analyze", json={"idea": idea}).json()
    assert result["status"] == "rules"
    dimensions = {row["dimension"] for row in result["needs"]}
    assert {"audience", "pain", "feature", "value", "constraint"} <= dimensions
    assert "business_model" not in dimensions
    assert all(
        row["basis"] in idea and row["description"] in row["basis"]
        for row in result["needs"]
    )

import pytest

from services.retrieval.evidence import Excerpt, Passage, qualify_support
from services.retrieval.query_features import TechnicalFeature


@pytest.mark.parametrize(
    ("description", "quote", "proposed", "expected"),
    [
        (
            "使用光學儀器偵測廢水",
            "使用光學儀器偵測廢水液體指標",
            "supported",
            "supported",
        ),
        ("禁止使用光學儀器", "使用光學儀器偵測廢水液體指標", "supported", "uncertain"),
        ("使用光學儀器偵測廢水", "禁止使用光學儀器偵測廢水", "supported", "uncertain"),
        ("禁止使用光學儀器", "禁止使用光學儀器", "supported", "supported"),
        (
            "使用光學儀器量測後，以計量泵分次自動投加",
            "使用光學儀器量測水質",
            "supported",
            "partially_supported",
        ),
        (
            "使用光學儀器量測後，以計量泵分次自動投加",
            "使用光學儀器量測後，以計量泵分次投加",
            "supported",
            "supported",
        ),
        ("以相機辨識水果成熟度", "使用光學儀器做廢水偵測", "supported", "uncertain"),
        ("使用光學儀器偵測廢水", "使用光學儀器偵測廢水", "uncertain", "uncertain"),
    ],
)
def test_literal_guard_cannot_increase_evidence_certainty(
    description, quote, proposed, expected
):
    feature = TechnicalFeature(
        feature_id="f1",
        description_zh=description,
        keywords_zh=["光學儀器"],
        keywords_en=[],
        confidence="low",
        must_have=True,
        ipc_candidates=[],
    )
    source = Passage("claim", 1, quote, "/fixture", "0" * 64)
    selected = Excerpt(source, 0, len(quote))
    verdict, caveat = qualify_support(feature, selected, proposed, literal=True)
    assert verdict == expected
    assert bool(caveat) == (expected != proposed)
    assert selected.quote == quote

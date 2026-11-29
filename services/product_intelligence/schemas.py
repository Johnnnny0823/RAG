"""Typed input and provenance for product research."""

from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Source = Literal["github", "app_store"]
Lane = Literal["competitor", "alternative", "integration"]
Dimension = Literal[
    "audience", "pain", "use_case", "value", "feature", "business_model", "constraint"
]
DIMENSIONS = {
    "audience": "目標客群",
    "pain": "需求或痛點",
    "use_case": "使用情境",
    "value": "核心價值",
    "feature": "產品功能",
    "business_model": "商業模式",
    "constraint": "技術或交付限制",
}
Idea = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1200)
]
ShortText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=180)
]
Keyword = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=2, max_length=40)
]
PublicTerm = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=3,
        max_length=64,
        pattern=r"^[\p{L}\p{N}][\p{L}\p{N} &+.-]*$",
    ),
]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class IdeaInput(Input):
    idea: Idea


class Need(Input):
    dimension: Dimension
    description: ShortText
    terms: list[Keyword] = Field(default_factory=list, max_length=4)
    essential: bool = True


class DraftNeed(Need):
    basis: ShortText


class Draft(BaseModel):
    needs: list[DraftNeed] = Field(max_length=10)
    model_name: str | None = None
    model_digest: str | None = None
    status: Literal["ok", "rules", "manual"]


class PublicQuery(Input):
    term: PublicTerm
    lane: Lane


class ResearchInput(IdeaInput):
    needs: list[Need] = Field(min_length=1, max_length=10)
    queries: list[PublicQuery] = Field(min_length=1, max_length=3)
    sources: set[Source] = Field(min_length=1, max_length=2)
    consent: Literal[True]
    save: bool = False

    @model_validator(mode="after")
    def validate_public_terms(self):
        def normalize(text):
            return "".join(char for char in text.casefold() if char.isalnum())

        private = normalize(self.idea)
        seen = set()
        for query in self.queries:
            term = normalize(query.term)
            if term == private or (len(private) >= 8 and private in term):
                raise ValueError("Choose public keywords instead of the complete idea")
            if term in seen:
                raise ValueError("Use different keywords for each search")
            seen.add(term)
        return self


class Evidence(BaseModel):
    url: str
    quote: str
    retrieved_at: datetime
    kind: Literal["listing", "issue"]


class Candidate(BaseModel):
    id: str
    name: str
    source: Source
    lanes: list[Lane]
    relationship: Literal["possible_direct", "partial_overlap", "unknown"] = "unknown"
    listing: Evidence
    official_site: str | None = None
    license: str | None = None
    pushed_at: datetime | None = None
    archived: bool | None = None
    listed_price: str | None = None
    has_issues: bool = False


class SourceCheck(BaseModel):
    source: Source
    term: str
    status: Literal["ok", "empty", "partial", "unavailable", "rate_limited"]
    checked_at: datetime
    count: int


class IssueCheck(BaseModel):
    candidate_id: str
    status: Literal["ok", "empty", "unavailable", "rate_limited"]
    items: list[Evidence]
    checked_at: datetime


class Match(BaseModel):
    candidate_id: str
    need_index: int
    status: Literal["text_match", "unknown"]
    term: str | None = None
    evidence: Evidence | None = None


class Recommendation(BaseModel):
    need_index: int
    action: Literal["verify_adoption", "prototype", "defer"]
    evidence_ids: list[str]
    rationale: str
    experiment: str
    metric: str = "任務完成時間、成功率與人工補做步驟"


class DiscussionSignal(BaseModel):
    candidate_id: str
    evidence: Evidence
    need_indexes: list[int]
    kind: Literal["request", "reported_problem", "other"]


class Positioning(BaseModel):
    audience: list[int]
    target_needs: list[int]
    constraints: list[int]
    unknown_dimensions: list[Dimension]
    decision: Literal["gather_evidence", "trial_existing_first", "prototype_gap"]


class ResearchResult(BaseModel):
    id: UUID | None = None
    created_at: datetime
    idea: str
    needs: list[Need]
    queries: list[PublicQuery]
    source_checks: list[SourceCheck]
    candidates: list[Candidate]
    matrix: list[Match]
    issue_checks: list[IssueCheck]
    recommendations: list[Recommendation]
    discussion_signals: list[DiscussionSignal] = Field(default_factory=list)
    positioning: Positioning | None = None
    method: Literal["product-evidence-v1"] = "product-evidence-v1"

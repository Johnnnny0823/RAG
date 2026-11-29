"""Product intelligence routes and owner-scoped research history."""

import json
from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.routing import APIRoute
from fastapi.responses import StreamingResponse
from psycopg.types.json import Jsonb
from pydantic import BaseModel
from sqlalchemy.exc import SQLAlchemyError

from services.api.db import engine
from services.api.identity import (
    Credentials,
    IdentityError,
    IdentityUnavailable,
    require_account,
)
from services.api.model_limits import ModelBusy, model_slot
from services.product_intelligence.pipeline import (
    draft_needs,
    research,
    research_steps,
    rule_draft,
)
from services.product_intelligence.report import render_report
from services.product_intelligence.schemas import (
    Draft,
    IdeaInput,
    ResearchInput,
    ResearchResult,
)
from services.retrieval.ollama import LocalModelError, LocalOllamaModel

PRIVATE = {"Cache-Control": "no-store"}
PROGRESS_MEDIA = "application/x-ndjson"


def error(status, code, message):
    return HTTPException(
        status, detail={"code": code, "message": message}, headers=PRIVATE
    )


class ProductRoute(APIRoute):
    def get_route_handler(self):
        handler = super().get_route_handler()

        async def handle(request):
            try:
                return await handler(request)
            except RequestValidationError as exc:
                # The default validation response can echo the private brief.
                raise error(
                    422,
                    "INVALID_PRODUCT_REQUEST",
                    "請檢查需求與公開關鍵詞。關鍵詞不得重複或包含整段構想。",
                ) from exc

        return handle


router = APIRouter(
    prefix="/api/v1/product-research",
    tags=["product-research"],
    route_class=ProductRoute,
)


def unavailable():
    return error(503, "PRODUCT_HISTORY_UNAVAILABLE", "目前無法存取產品研究紀錄。")


def owner(credentials):
    try:
        return require_account(credentials)
    except IdentityError as exc:
        raise error(401, "AUTH_REQUIRED", "請登入後存取產品研究。") from exc
    except IdentityUnavailable as exc:
        raise unavailable() from exc


class RunSummary(BaseModel):
    id: UUID
    created_at: datetime
    idea_preview: str


@router.post("/analyze", response_model=Draft)
def analyze(request: IdeaInput, response: Response):
    response.headers.update(PRIVATE)
    try:
        with model_slot():
            result = draft_needs(LocalOllamaModel.from_env("ANALYSIS"), request.idea)
            return result if result.needs else rule_draft(request.idea)
    except ModelBusy as exc:
        raise error(
            429, "MODEL_BUSY", "本機模型忙碌，請稍候重試或手動填寫需求。"
        ) from exc
    except LocalModelError:
        return rule_draft(request.idea)


@router.post(
    "/runs",
    response_model=ResearchResult,
    responses={200: {"content": {PROGRESS_MEDIA: {"schema": {"type": "string"}}}}},
)
def run(
    request: ResearchInput,
    credentials: Credentials,
    response: Response,
    http_request: Request,
):
    response.headers.update(PRIVATE)
    account = owner(credentials) if request.save else None
    if http_request.headers.get("accept") == PROGRESS_MEDIA:
        return StreamingResponse(
            stream_run(request, account),
            media_type=PROGRESS_MEDIA,
            headers={**PRIVATE, "X-Accel-Buffering": "no"},
        )
    return save_result(research(request), account)


def stream_run(request, account):
    try:
        for item in research_steps(request):
            if isinstance(item, ResearchResult):
                total = len(item.source_checks)
                yield (
                    json.dumps({"stage": "saving", "completed": total, "total": total})
                    + "\n"
                )
                result = save_result(item, account)
                yield json.dumps({"result": result.model_dump(mode="json")}) + "\n"
            else:
                yield json.dumps(item) + "\n"
    except HTTPException as exc:
        yield json.dumps({"error": exc.detail["message"]}) + "\n"


def save_result(result, account):
    if account is None:
        return result
    try:
        with engine.begin() as conn:
            row = conn.exec_driver_sql(
                """INSERT INTO product_research_runs (user_id, created_at, snapshot)
                   VALUES (%s, %s, %s) RETURNING id""",
                (account.id, result.created_at, Jsonb(result.model_dump(mode="json"))),
            ).scalar_one()
    except SQLAlchemyError as exc:
        raise unavailable() from exc
    return result.model_copy(update={"id": row})


@router.get("/runs", response_model=list[RunSummary])
def history(credentials: Credentials, response: Response):
    account = owner(credentials)
    response.headers.update(PRIVATE)
    try:
        with engine.connect() as conn:
            records = (
                conn.exec_driver_sql(
                    """SELECT id, created_at, left(snapshot->>'idea', 96) AS idea_preview
                   FROM product_research_runs WHERE user_id=%s
                   ORDER BY created_at DESC, id DESC LIMIT 30""",
                    (account.id,),
                )
                .mappings()
                .all()
            )
    except SQLAlchemyError as exc:
        raise unavailable() from exc
    return [RunSummary.model_validate(record) for record in records]


def load_run(credentials, run_id):
    account = owner(credentials)
    try:
        with engine.connect() as conn:
            result = conn.exec_driver_sql(
                "SELECT snapshot FROM product_research_runs WHERE id=%s AND user_id=%s",
                (run_id, account.id),
            ).scalar_one_or_none()
    except SQLAlchemyError as exc:
        raise unavailable() from exc
    if result is None:
        raise error(404, "PRODUCT_RUN_NOT_FOUND", "找不到這份產品研究。")
    return ResearchResult.model_validate(result).model_copy(update={"id": run_id})


@router.get("/runs/{run_id}", response_model=ResearchResult)
def read_run(run_id: UUID, credentials: Credentials, response: Response):
    response.headers.update(PRIVATE)
    return load_run(credentials, run_id)


@router.get("/runs/{run_id}/report.md", response_class=Response)
def report(run_id: UUID, credentials: Credentials):
    result = load_run(credentials, run_id)
    return Response(
        render_report(result),
        media_type="text/markdown",
        headers={
            **PRIVATE,
            "Content-Disposition": f'attachment; filename="product-research-{run_id}.md"',
        },
    )

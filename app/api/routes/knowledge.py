from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.agents.rag_agent import RagAgent
from app.api.schemas.task import TaskStatusResponse
from app.application.build_knowledge_base import build_knowledge_base

router = APIRouter(prefix="/api/knowledge", tags=["knowledge"])


class KnowledgeQueryRequest(BaseModel):
    question: str = Field(min_length=1)
    contexts: list[str] = Field(default_factory=list)


class KnowledgeQueryResponse(BaseModel):
    answer: str
    sources: list[dict[str, str]]


@router.post("/build", response_model=TaskStatusResponse)
def build() -> TaskStatusResponse:
    return build_knowledge_base()


@router.post("/query", response_model=KnowledgeQueryResponse)
def query(request: KnowledgeQueryRequest) -> KnowledgeQueryResponse:
    answer = RagAgent.default().answer(request.question, request.contexts)
    return KnowledgeQueryResponse(answer=answer.answer, sources=answer.sources)


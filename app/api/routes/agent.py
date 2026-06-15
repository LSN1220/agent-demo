from __future__ import annotations

from fastapi import APIRouter

from app.api.schemas.agent import AgentRunRequest, AgentRunResponse
from app.application.run_agent import run_agent

router = APIRouter(prefix="/api/agent", tags=["agent"])


@router.post("/run", response_model=AgentRunResponse)
def run(request: AgentRunRequest) -> AgentRunResponse:
    return run_agent(request)


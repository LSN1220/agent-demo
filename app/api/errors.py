from __future__ import annotations

from fastapi import Request
from fastapi.responses import JSONResponse

from app.api.schemas.common import ErrorResponse


async def value_error_handler(request: Request, exc: ValueError) -> JSONResponse:
    body = ErrorResponse(error_code="VALIDATION_ERROR", message=str(exc))
    return JSONResponse(status_code=400, content=body.model_dump())


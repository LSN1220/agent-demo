from __future__ import annotations

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.errors import value_error_handler
from app.api.routes import agent, health, knowledge, stream, tasks
from app.frontend.app import router as frontend_router
from app.infra.logging.logger import configure_logging
from app.infra.observability.metrics import metrics_response


def create_app() -> FastAPI:
    configure_logging()
    application = FastAPI(title="Agent Scaffold", version="0.1.0")
    application.add_exception_handler(ValueError, value_error_handler)
    application.include_router(health.router)
    application.include_router(agent.router)
    application.include_router(stream.router)
    application.include_router(tasks.router)
    application.include_router(knowledge.router)
    application.include_router(frontend_router)
    application.mount("/static", StaticFiles(directory="app/frontend/static"), name="static")
    application.add_api_route("/metrics", metrics_response, methods=["GET"])
    return application


app = create_app()


from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.infra.config.resolver import get_settings


def create_session_factory() -> sessionmaker[Session]:
    engine = create_engine(get_settings().database.url, pool_pre_ping=True)
    return sessionmaker(bind=engine, expire_on_commit=False)


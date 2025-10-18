from __future__ import annotations

import os
from contextlib import contextmanager
from typing import Generator

from sqlmodel import Session, SQLModel, create_engine

_DB_DEFAULT_URL = "sqlite:///./finance.db"


def get_database_url() -> str:
    # allow overriding DB URL via env for tests
    return os.getenv("DATABASE_URL", _DB_DEFAULT_URL)


engine = create_engine(get_database_url(), connect_args={"check_same_thread": False})


def init_db() -> None:
    # Import models so SQLModel knows them
    from .auth import models as _  # noqa: F401

    SQLModel.metadata.create_all(engine)


@contextmanager
def session_scope() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session


def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session

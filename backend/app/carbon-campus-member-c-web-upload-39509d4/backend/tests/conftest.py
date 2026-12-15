import os

import pytest

os.environ["DATABASE_URL"] = "sqlite+pysqlite:///:memory:"
os.environ["SECRET_KEY"] = "test-only-secret-key-never-use-in-production"

from sqlalchemy import BigInteger, create_engine  # noqa: E402
from sqlalchemy.ext.compiler import compiles  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402


@compiles(BigInteger, "sqlite")
def compile_bigint_as_integer(_type, _compiler, **_kw):
    # SQLite only auto-generates primary keys declared exactly as INTEGER.
    return "INTEGER"


from fastapi.testclient import TestClient  # noqa: E402

from app.api.v1 import (  # noqa: E402,F401
    activities,
    auth,
    dashboard,
    factors,
    leaderboards,
    points,
    review,
    tasks,
)
from app.core.deps import get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models import activity as activity_model  # noqa: E402,F401
from app.models import carbon_factor as factor_model  # noqa: E402,F401
from app.models import points_ledger as ledger_model  # noqa: E402,F401
from app.models import task as task_model  # noqa: E402,F401
from app.models import user as user_model  # noqa: E402,F401
from app.models.base import Base  # noqa: E402

TEST_ENGINE = create_engine(
    "sqlite+pysqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestSession = sessionmaker(bind=TEST_ENGINE, autoflush=False, autocommit=False)


def override_get_db():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def db_session():
    Base.metadata.drop_all(bind=TEST_ENGINE)
    Base.metadata.create_all(bind=TEST_ENGINE)
    db = TestSession()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=TEST_ENGINE)


@pytest.fixture
def client(db_session):
    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app, raise_server_exceptions=False) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)

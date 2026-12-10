"""Pytest fixtures for isolated database and FastAPI TestClient."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))


@pytest.fixture(scope="session", autouse=True)
def configure_test_env(tmp_path_factory):
    db_file = tmp_path_factory.mktemp("db") / "test_veritasnse.db"
    os.environ["EVAL_MODE"] = "true"
    os.environ["DATABASE_PATH"] = str(db_file)
    os.environ["API_AUTH_KEY"] = "test-secret-key"
    from app.config import get_settings

    get_settings.cache_clear()
    yield


@pytest.fixture()
def client():
    from app.main import app

    with TestClient(app) as c:
        yield c

import os

import pytest
from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import app
from app.services.dependencies import get_repository


@pytest.fixture(autouse=True)
def env_setup() -> None:
    os.environ["ASTRA_DB_API_ENDPOINT"] = "https://example.apps.astra.datastax.com"
    os.environ["ASTRA_DB_APPLICATION_TOKEN"] = "AstraCS:test-token-value-1234567890"
    os.environ["ASTRA_DB_KEYSPACE"] = "astronaut_app"
    get_settings.cache_clear()
    get_repository.cache_clear()


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)

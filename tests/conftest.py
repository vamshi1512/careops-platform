from collections.abc import Generator

import fakeredis
import pytest
from app.core.config import Settings
from app.main import create_app
from fastapi.testclient import TestClient


@pytest.fixture
def test_settings(tmp_path) -> Settings:
    return Settings(
        app_name="careops-platform-test",
        app_env="test",
        app_version="test",
        database_url=f"sqlite:///{tmp_path / 'careops-test.db'}",
        redis_url="redis://localhost:6379/15",
        startup_retries=1,
        startup_retry_delay=0,
        auto_create_tables=True,
    )


@pytest.fixture
def redis_client() -> fakeredis.FakeStrictRedis:
    return fakeredis.FakeStrictRedis(decode_responses=True)


@pytest.fixture
def client(test_settings: Settings, redis_client) -> Generator[TestClient, None, None]:
    application = create_app(settings=test_settings, redis_client=redis_client)
    with TestClient(application) as test_client:
        yield test_client

import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from store_api.database import get_db
from store_api.main import app


@pytest.fixture
def client():
    yield TestClient(app)
    app.dependency_overrides.clear()


def use_database(url: str, **options) -> None:
    factory = sessionmaker(bind=create_engine(url, **options), class_=Session)

    def override():
        with factory() as db:
            yield db

    app.dependency_overrides[get_db] = override


def test_health_works_without_a_database(client):
    use_database("postgresql+psycopg://nobody@127.0.0.1:1/none")
    assert client.get("/health").json() == {"status": "ok"}


def test_ready_reports_503_when_database_is_down(client):
    use_database("postgresql+psycopg://nobody@127.0.0.1:1/none")
    assert client.get("/ready").status_code == 503


@pytest.mark.skipif("TEST_DATABASE_URL" not in os.environ, reason="needs TEST_DATABASE_URL")
def test_ready_with_a_real_database(client):
    use_database(os.environ["TEST_DATABASE_URL"])
    assert client.get("/ready").json() == {"status": "ready"}


def test_metrics_use_route_names_not_raw_paths(client):
    client.get("/health")
    client.get("/no-such-page-12345")
    body = client.get("/metrics").text
    assert 'http_requests_total{method="GET",route="/health",status="200"}' in body
    assert 'http_requests_total{method="GET",route="unmatched",status="404"}' in body
    assert "no-such-page" not in body

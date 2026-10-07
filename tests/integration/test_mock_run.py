from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app.db.base import Base
from backend.app.db.session import get_db
from backend.app.main import app
from backend.app.workers.run_worker import process_one


def test_mock_task_survives_api_request_and_worker_step():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False)

    def test_db():
        with factory() as db:
            yield db

    app.dependency_overrides[get_db] = test_db
    try:
        with TestClient(app) as client:
            assert client.get("/api/v1/health").json() == {"status": "ok"}
            created = client.post("/api/v1/runs", json={"task": "Add a health check"})
            assert created.status_code == 202
            ids = created.json()
            assert client.get(f"/api/v1/jobs/{ids['job_id']}").json()["status"] == "queued"
            assert process_one(factory)
            job = client.get(f"/api/v1/jobs/{ids['job_id']}").json()
            run = client.get(f"/api/v1/runs/{ids['run_id']}").json()
            assert job["status"] == "succeeded"
            assert run["patch"]["files"][0]["path"] == "MOCK_RESULT.txt"
            assert run["config_hash"]
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_completed_run_is_retrievable_after_database_reconnect(tmp_path):
    url = f"sqlite:///{(tmp_path / 'phase0.db').as_posix()}"
    engine = create_engine(url)
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False)

    def test_db():
        with factory() as db:
            yield db

    app.dependency_overrides[get_db] = test_db
    try:
        with TestClient(app) as client:
            created = client.post("/api/v1/runs", json={"task": "Record a persistent mock result"})
            assert created.status_code == 202
            run_id = created.json()["run_id"]
            assert process_one(factory)
    finally:
        app.dependency_overrides.clear()
        engine.dispose()

    reconnected = create_engine(url)
    reconnect_factory = sessionmaker(bind=reconnected, expire_on_commit=False)

    def reconnected_db():
        with reconnect_factory() as db:
            yield db

    app.dependency_overrides[get_db] = reconnected_db
    try:
        with TestClient(app) as client:
            response = client.get(f"/api/v1/runs/{run_id}")
            assert response.status_code == 200
            assert response.json()["status"] == "succeeded"
            assert response.json()["patch"]["files"][0]["path"] == "MOCK_RESULT.txt"
    finally:
        app.dependency_overrides.clear()
        reconnected.dispose()

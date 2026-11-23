
import pytest

from fastapi import FastAPI, Depends
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from dependencies import get_db, get_orm_manager
from manager import StudentManager
from orm_models import ORMBase
from orm_repository import ORMStudentRepository


@pytest.fixture
def client(tmp_path):
    db_path = tmp_path / "orm_dependency_test.db"

    test_engine = create_engine(
        f"sqlite:///{db_path}",
        connect_args={"check_same_thread": False}
    )

    ORMBase.metadata.create_all(test_engine)

    app = FastAPI()

    @app.get("/test/orm-manager")
    def test_route(
        manager: StudentManager = Depends(get_orm_manager)
    ):
        return {
            "manager_type": type(manager).__name__,
            "repo_type": type(manager.repo).__name__,
            "students": manager.get_all_students()
        }

    def override_get_db():
        with Session(test_engine) as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        test_engine.dispose()


def test_orm_manager_dependency(client):
    response = client.get("/test/orm-manager")

    assert response.status_code == 200

    data = response.json()

    assert data["manager_type"] == "StudentManager"
    assert data["repo_type"] == "ORMStudentRepository"
    assert data["students"] == []

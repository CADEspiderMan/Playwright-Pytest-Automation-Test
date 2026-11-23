
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine

from main import create_app


@pytest.fixture
def client(tmp_path):
    db_path = tmp_path / "day37_test.db"

    test_engine = create_engine(
        f"sqlite:///{db_path}"
    )

    test_app = create_app(test_engine)

    try:
        with TestClient(test_app) as test_client:
            yield test_client
    finally:
        test_engine.dispose()

#创建学生
def test_create_student(client):
    response = client.post(
        "/students",
        json={
            "name": "Tom",
            "age": 20
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "Tom"
    assert data["age"] == 20
    assert isinstance(data["id"], int)

#查询学生
def test_create_and_get_student(client):
    create_response = client.post(
        "/students",
        json={
            "name": "Alice",
            "age": 21
        }
    )

    assert create_response.status_code == 201

    student_id = create_response.json()["id"]

    get_response = client.get(
        f"/students/{student_id}"
    )

    assert get_response.status_code == 200

    data = get_response.json()

    assert data["id"] == student_id
    assert data["name"] == "Alice"
    assert data["age"] == 21

#学生不存在
def test_student_not_found(client):
    response = client.get(
        "/students/999999"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "学生不存在"
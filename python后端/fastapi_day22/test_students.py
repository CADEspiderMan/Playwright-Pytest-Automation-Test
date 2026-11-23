import pytest
from pygments.lexers import q
from requests_mock.response import create_response

import database

from fastapi.testclient import TestClient
from main import app
from dependencies import get_manager
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from main import create_app
from dependencies import get_db
from orm_models import ORMBase

@pytest.fixture         #fixture 是 pytest 提供的测试准备机制
def client(tmp_path):
    # 1. 创建临时测试数据库路径
    test_db = tmp_path / "test_student.db"

    test_engine = create_engine(
        f"sqlite:///{test_db.as_posix()}",
        connect_args={"check_same_thread": False},
    )
    ORMBase.metadata.create_all(test_engine)
    test_app = create_app(db_engine = test_engine)

    def override_get_db():
        with Session(test_engine) as db:
            yield db
    test_app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(test_app) as test_client:
            yield test_client
    finally:
        test_app.dependency_overrides.clear()
        test_engine.dispose()

def test_create_student(client):        #主要验证 POST
    response = client.post(
        "/students",
        json={
            "name": "TestJack",
            "age": 20
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "TestJack"
    assert data["age"] == 20
    assert isinstance(data["id"], int)


def test_get_students(client):          #主要验证 GET
    # 先创建一名学生
    create_response = client.post(
        "/students",
        json={
            "name": "TestTom",
            "age": 21
        }
    )
    assert create_response.status_code == 201
    response = client.get("/students")

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert data["limit"] == 10
    assert data["offset"] == 0

    assert len(data["items"]) == 1
    assert data["items"][0]["name"] == "TestTom"
    assert data["items"][0]["age"] == 21

def test_update_student(client):
    # 1. 先创建学生
    create_response = client.post(
        "/students",
        json={
            "name": "TestAlice",
            "age": 20
        }
    )

    assert create_response.status_code == 201

    student_id = create_response.json()["id"]
    # 我们没有把学生ID写死为1，而是使用POST真正返回的ID。
    # 这样，即使数据库生成的ID不是1，测试也能正常工作。

    # 2. 修改学生
    response = client.put(
        f"/students/{student_id}",
        json={
            "name": "TestAlice",
            "age": 22
        }
    )

    # 3. 检查修改结果
    assert response.status_code == 200
    assert response.json()["age"] == 22

    # 4. 再查询一次，确认数据库已更新
    get_response = client.get(f"/students/{student_id}")

    assert get_response.status_code == 200
    assert get_response.json()["age"] == 22

def test_delete_student(client):
    # 1. 创建测试学生
    create_response = client.post(
        "/students",
        json={
            "name": "TestDavid",
            "age": 24
        }
    )

    assert create_response.status_code == 201
    student_id = create_response.json()["id"]

    # 2. 删除学生
    response = client.delete(
        f"/students/{student_id}"
    )

    assert response.status_code == 204
    assert response.content == b""
    #b"" 表示空字节串。        因为 HTTP 204 不应该包含响应体，所以我们除了检查状态码，还要检查响应内容为空。

    # 3. 删除后再次查询
    get_response = client.get(
        f"/students/{student_id}"
    )

    assert get_response.status_code == 404


def test_student_not_found(client):
    response = client.get("/students/999")

    print("404 RESPONSE:", response.json())

    assert response.status_code == 404

def test_duplicate_student(client):
    student_data = {
        "name": "TestKevin",
        "age": 21
    }

    first_response = client.post(
        "/students",
        json=student_data
    )

    assert first_response.status_code == 201

    second_response = client.post(
        "/students",
        json=student_data
    )

    assert second_response.status_code == 409


def test_invalid_student_data(client):
    response = client.post(
        "/students",
        json={
            "name": "A",
            "age": -5
        }
    )

    assert response.status_code == 422

class FakeManager:              #专门用于测试的假 Manager
    def get_students_page(
            self,
            limit,
            offset,
            name =None,
            min_age = None
    ):
        return {
            "total" : 0,
            "limit" : limit,
            "offset" : offset,
            "items" : []
        }


def get_test_manager():
    return FakeManager()


def test_dependency_override(client):
    app = client.app

    app.dependency_overrides[get_manager] = get_test_manager

    try:
        response = client.get("/students")

        assert response.status_code == 200

        data = response.json()
        assert data["total"] == 0
        assert data["items"] == []

    finally:
        app.dependency_overrides.pop(get_manager, None)
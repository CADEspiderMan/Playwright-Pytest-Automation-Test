import sqlite3
from contextlib import contextmanager
from fastapi import FastAPI, Depends
from manager import StudentManager
from types import SimpleNamespace
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from main import create_app
from orm_models import ORMBase, StudentORM
from orm_repository import ORMStudentRepository
from dependencies import (
    get_db,
    get_manager,
    get_orm_manager,
    get_student_writer,
    get_orm_student_writer,
    get_student_updater,
    get_orm_student_updater,
    get_student_deleter,
    get_orm_student_deleter
)

@pytest.fixture
def orm_test_engine(tmp_path):
    db_path = tmp_path / "orm_api_test.db"

    test_engine = create_engine(
        f"sqlite:///{db_path.as_posix()}",
        connect_args={"check_same_thread": False}
    )

    print("PYTEST TMP PATH:", tmp_path)
    print("SQLITE FILE PATH:", db_path.resolve())
    print("ENGINE DATABASE:", test_engine.url.database)
    ORMBase.metadata.create_all(test_engine)

    # 准备测试数据
    with Session(test_engine) as session:
        session.add_all([
            StudentORM(name="Tom", age=20),
            StudentORM(name="Lucy", age=21)
        ])
        session.commit()
    # 检查临时数据库的初始数据
    with Session(test_engine) as db:
        count = ORMStudentRepository(db).count_students()

        print("FIXTURE INITIAL COUNT =", count)
        print("FIXTURE DATABASE =", test_engine.url.database)

        assert count == 2, f"临时数据库预期2人，实际{count}人"

    try:
        yield test_engine
    finally:
        test_engine.dispose()

@pytest.fixture
def client(orm_test_engine):
        test_engine = orm_test_engine

        @contextmanager
        def sqlite_test_session():
            conn = sqlite3.connect(
                test_engine.url.database
            )
            try:
                yield conn
                conn.commit()
            except Exception:
                conn.rollback()
                raise
            finally:
                conn.close()

        test_app = create_app(
            db_engine = test_engine
        )
        # 正式运行：初始化student_orm.db。
        # pytest运行：初始化tmp_path下的测试数据库。
        # 测试不会因为应用启动而操作正式ORM数据库。

        def override_get_db():
            with Session(test_engine) as db:
                yield db

        def override_get_orm_manager():
            with Session(test_engine) as db:
                repo = ORMStudentRepository(db)
                yield StudentManager(repo=repo)

        test_app.dependency_overrides[get_db] = override_get_db

        test_app.dependency_overrides[get_manager] = (
            override_get_orm_manager
        )

        test_app.dependency_overrides[get_student_writer] = (
            get_orm_student_writer
        )

        test_app.dependency_overrides[get_student_updater] = (
            get_orm_student_updater
        )

        test_app.dependency_overrides[get_student_deleter] = (
            get_orm_student_deleter
        )

        try:
            with TestClient(test_app) as test_client:
                yield test_client
        finally:
            test_app.dependency_overrides.clear()
        # 后面继续保留你的 override_get_db
        # override_get_orm_manager
        # dependency_overrides
        # TestClient

def test_real_students_api_with_orm(client, orm_test_engine):

    with Session(orm_test_engine) as session:
        repo = ORMStudentRepository(session)

        direct_count = repo.count_students()

        print("DIRECT COUNT =", direct_count)
        print("TEST DB PATH =", orm_test_engine.url.database)

    response = client.get("/students")

    print("HTTP STATUS =", response.status_code)
    print("HTTP RESPONSE =", response.json())

    assert response.status_code == 200

    data = response.json()

    assert direct_count == 2
    assert data["total"] == 2
def test_get_student_by_id_with_orm(client):
    response = client.get(
        "/students",
        params={"limit": 10, "offset": 0}
    )

    assert response.status_code == 200

    student_id = response.json()["items"][0]["id"]

    response = client.get(
        f"/students/{student_id}"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == student_id
    assert data["name"] == "Tom"
    assert data["age"] == 20

def test_get_student_not_found_with_orm(client):
    response = client.get("/students/999999")

    assert response.status_code == 404

    data = response.json()

    assert data["error"]["code"] == "STUDENT_NOT_FOUND"
    assert data["error"]["message"] == "学生不存在"

def test_students_filter_and_page_with_orm(client):
    response = client.get(
        "/students",
        params={
            "name": "Tom",
            "min_age": 20,
            "limit": 1,
            "offset": 0
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert data["limit"] == 1
    assert data["offset"] == 0
    assert len(data["items"]) == 1
    assert data["items"][0]["name"] == "Tom"

@pytest.fixture
def orm_environment(tmp_path):
    db_path = tmp_path / "orm_write_test.db"

    test_engine = create_engine(
        f"sqlite:///{db_path}",
        connect_args={"check_same_thread": False}
    )

    ORMBase.metadata.create_all(test_engine)

    try:
        yield test_engine
    finally:
        test_engine.dispose()

def test_orm_post_commit(orm_environment):
    test_engine = orm_environment

    test_app = FastAPI()

    def override_get_db():
        with Session(test_engine) as session:
            yield session

    def override_get_orm_manager():
        with Session(test_engine) as db:
            repo = ORMStudentRepository(db)
            yield StudentManager(repo=repo)

    @test_app.post("/test/students")
    def create_student(
        db: Session = Depends(override_get_db)
    ):
        repo = ORMStudentRepository(db)
        manager = StudentManager(repo=repo)

        student = SimpleNamespace(
            name="CommitTom",
            age=20
        )

        try:
            result = manager.add_student(student)

            db.commit()

            return {
                "name": result.name,
                "age": result.age
            }

        except Exception:
            db.rollback()
            raise

    with TestClient(test_app) as client:
        response = client.post("/test/students")

    assert response.status_code == 200

    with Session(test_engine) as verify_session:
        verify_repo = ORMStudentRepository(
            verify_session
        )

        saved = verify_repo.find_by_name("CommitTom")

        assert saved is not None
        assert saved["name"] == "CommitTom"
        assert saved["age"] == 20

def test_orm_post_rollback(orm_environment):
    test_engine = orm_environment

    test_app = FastAPI()

    def override_get_db():
        with Session(test_engine) as session:
            yield session

    @test_app.post("/test/students")
    def create_student(
        db: Session = Depends(override_get_db)
    ):
        repo = ORMStudentRepository(db)

        student = SimpleNamespace(
            name="RollbackTom",
            age=21
        )

        try:
            repo.add_student(student)

            raise RuntimeError("模拟业务失败")

        except Exception:
            db.rollback()
            raise

    with TestClient(
        test_app,
        raise_server_exceptions=False
    ) as client:
        response = client.post("/test/students")

    assert response.status_code == 500

    with Session(test_engine) as verify_session:
        repo = ORMStudentRepository(verify_session)

        result = repo.find_by_name("RollbackTom")

        assert result is None

def test_real_post_student_with_orm(client, orm_test_engine):
    response = client.post(
        "/students",
        json={
            "name": "PostTom",
            "age": 20
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "PostTom"
    assert data["age"] == 20
    assert isinstance(data["id"], int)

    # 用新的 Session 验证已经提交
    with Session(orm_test_engine) as session:
        repo = ORMStudentRepository(session)

        saved = repo.get_student(data["id"])

        assert saved is not None
        assert saved["name"] == "PostTom"

def test_real_post_duplicate_with_orm(client, orm_test_engine):
    payload = {
        "name": "DuplicateTom",
        "age": 20
    }

    first = client.post("/students", json=payload)
    second = client.post("/students", json=payload)

    assert first.status_code == 201
    assert second.status_code == 409

    with Session(orm_test_engine) as session:
        repo = ORMStudentRepository(session)
        assert repo.count_students(name="DuplicateTom") == 1

def test_real_post_persistence(client, orm_test_engine):
    response = client.post(
        "/students",
        json={
            "name": "Day40Tom",
            "age": 20
        }
    )

    assert response.status_code == 201

    student_id = response.json()["id"]
    assert isinstance(student_id, int)

    with Session(orm_test_engine) as session:
        repo = ORMStudentRepository(session)

        saved = repo.get_student(student_id)

        assert saved is not None
        assert saved["name"] == "Day40Tom"
        assert saved["age"] == 20

def test_real_post_duplicate(client, orm_test_engine):
    payload = {
        "name": "Day40Duplicate",
        "age": 20
    }

    first = client.post("/students", json=payload)
    second = client.post("/students", json=payload)

    assert first.status_code == 201
    assert second.status_code == 409

    with Session(orm_test_engine) as session:
        repo = ORMStudentRepository(session)

        assert repo.count_students(
            name="Day40Duplicate"
        ) == 1

def test_real_post_invalid_age(client, orm_test_engine):
    response = client.post(
        "/students",
        json={
            "name": "InvalidStudent",
            "age": -1
        }
    )

    assert response.status_code == 422

    with Session(orm_test_engine) as session:
        repo = ORMStudentRepository(session)

        assert repo.find_by_name("InvalidStudent") is None

#更新已有学生
def test_real_put_with_orm(client, orm_test_engine):
    response = client.put(
        "/students/1",
        json={
            "name": "UpdatedTom",
            "age": 25
        }
    )

    assert response.status_code == 200

    with Session(orm_test_engine) as session:
        repo = ORMStudentRepository(session)
        saved = repo.get_student(1)

        assert saved is not None
        assert saved["name"] == "UpdatedTom"
        assert saved["age"] == 25

#学生不存在
def test_real_put_not_found(client):
    response = client.put(
        "/students/999999",
        json={
            "name": "Nobody",
            "age": 20
        }
    )

    assert response.status_code == 404

#删除已有学生
def test_real_delete_with_orm(client, orm_test_engine):
    response = client.delete("/students/1")

    assert response.status_code in (200, 204)

    with Session(orm_test_engine) as session:
        repo = ORMStudentRepository(session)
        saved = repo.get_student(1)

        assert saved is None

def test_real_delete_not_found(client):
    response = client.delete("/students/999999")

    assert response.status_code == 404
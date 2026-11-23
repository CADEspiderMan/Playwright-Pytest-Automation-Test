
import sqlite3
from contextlib import contextmanager

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine

from main import create_app
from database import init_db, StudentRepository
from manager import StudentManager
from dependencies import get_manager, get_student_writer

@pytest.fixture
def client(tmp_path):
    # 1. 创建独立测试数据库路径
    test_db = tmp_path / "test_student.db"

    # 2. 为本次测试提供专用数据库连接
    @contextmanager
    def test_session():
        conn = sqlite3.connect(test_db)

        try:
            yield conn      #把 SQLite 连接交给 Repository 使用
            conn.commit()

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    # 3. 在临时数据库中创建 students 表
    init_db(test_session)

    # 4. 创建使用测试数据库的 Repository
    test_repo = StudentRepository(
        session_factory=test_session
    )

    # 5. 创建使用 test_repo 的 Manager
    test_manager = StudentManager(repo=test_repo)

    # create_app 的 lifespan 也使用独立的临时数据库。
    orm_db_path = tmp_path / "app_lifespan.db"
    orm_test_engine = create_engine(
        f"sqlite:///{orm_db_path.as_posix()}",
        connect_args={"check_same_thread": False},
    )

    # 4. 创建独立的 FastAPI 测试应用
    test_app = create_app(
        session_factory=test_session,
        db_engine=orm_test_engine,
    )
    # GET 使用临时 SQLite Repository，POST 也走同一测试 Manager。
    test_app.dependency_overrides[get_manager] = (
        lambda: test_manager
    )

    def override_student_writer():
        return test_manager.add_student

    test_app.dependency_overrides[get_student_writer] = (
        override_student_writer
    )

    # 6. 将客户端交给测试函数
    try:
        with TestClient(test_app) as client:
            yield client
    finally:
        test_app.dependency_overrides.clear()
        orm_test_engine.dispose()


def test_post_with_temp_database(client):
    response = client.post(
        "/students",
        json={
            "name": "TempJack",
            "age": 20
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "TempJack"
    assert data["age"] == 20
    assert isinstance(data["id"], int)


def test_get_with_temp_database(client):
    create_response = client.post(
        "/students",
        json={
            "name": "TempTom",
            "age": 21
        }
    )
    assert create_response.status_code == 201

    response = client.get("/students")
    data = response.json()

    assert response.status_code == 200

    # 验证分页元数据
    assert data["total"] == 1
    assert data["limit"] == 10
    assert data["offset"] == 0

    # 验证当前页的学生列表
    assert len(data["items"]) == 1
    assert data["items"][0]["name"] == "TempTom"

    # assert response.status_code == 200
    # assert len(response.json()) == 1
    # assert response.json()["items"][0]["name"] == "TempTom"


def test_middleware_logging(client, monkeypatch):       # monkeypatch: 无需读取真正的 app.log 文件，就能够检查中间件有没有记录请求信息
    from middleware import logger

    records = []        #保存测试时产生的日志消息

    def fake_info(message, *args):  #模拟logger.info()
        #   message 保存格式字符串，args 保存后面的参数
        records.append(message % args)

    monkeypatch.setattr(
        logger,
        "info",
        fake_info
    )
    #logger.info 替换为我们定义的 fake_info()

    response = client.get("/students")

    assert response.status_code == 200

    #验证记录内容
    assert any(         #any : 存在一条包含指定文本的日志，就通过断言
        "GET /students | 200" in record
        for record in records
    )

def create_test_students(client):
    students = [
        {"name": "Tom", "age": 20},
        {"name": "Jack", "age": 19},
        {"name": "Tommy", "age": 22},
        {"name": "Lucy", "age": 21},
    ]

    for student in students:
        response = client.post(
            "/students",
            json=student
        )
        assert response.status_code == 201

def test_students_pagination(client):
    create_test_students(client)

    response = client.get(
        "/students",
        params={            #查询参数更加清楚
            "limit": 2,
            "offset": 0
        }
    )

    assert response.status_code == 200

    data = response.json()      #JSON 内容转换为 Python 数据

    assert data["total"] == 4
    assert data["limit"] == 2
    assert data["offset"] == 0

    assert len(data["items"]) == 2
    assert data["items"][0]["name"] == "Tom"
    assert data["items"][1]["name"] == "Jack"

def test_students_second_page(client):
    create_test_students(client)

    response = client.get(
        "/students",
        params={
            "limit": 2,
            "offset": 2
        }
    )

    assert response.status_code == 200

    data = response.json()

    # assert len(data) == 2       #API 返回的数据列表长度是否为 2
    assert data["total"] == 4
    assert data["limit"] == 2
    assert data["offset"] == 2

    names = [
        student["name"]
        for student in data["items"]
    ]

    assert names == ["Tommy", "Lucy"]

#验证     WHERE name LIKE '%Tom%'
def test_students_filter_by_name(client):
    create_test_students(client)

    response = client.get(
        "/students",
        params={
            "name": "Tom"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 2       #符合姓名条件的全部学生数，不是数据库的全部学生数 4

    names = [
        student["name"]
        for student in data["items"]
    ]

    assert names == ["Tom", "Tommy"]
    # names = [student["name"] for student in data]
    #
    # assert names == ["Tom", "Tommy"]

def test_students_filter_by_age(client):
    create_test_students(client)

    response = client.get(
        "/students",
        params={"min_age": 21}
    )

    assert response.status_code == 200

    data = response.json()

    names = [student["name"] for student in data["items"]]

    assert names == ["Tommy", "Lucy"]

    assert all(
        student["age"] >= 21
        for student in data["items"]
    )
    #all(student["age"] >= 21 for student in data)：
    #   all() 表示：所有元素都满足条件时，才返回 True

def test_students_combined_filter(client):
    create_test_students(client)

    response = client.get(
        "/students",
        params={
            "name": "Tom",
            "min_age": 21
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert len(data["items"]) == 1

    assert data["items"][0]["name"] == "Tommy"
    # assert len(data) == 1
    # assert data[0]["name"] == "Tommy"
    # assert data[0]["age"] == 22


#一次检查多个非法参数
@pytest.mark.parametrize(           #同一个测试函数使用不同的数据运行多次
    "params",
    [
        {"limit": 0},
        {"limit": 101},
        {"offset": -1},
        {"min_age": -1}
    ]
)
def test_students_invalid_query_params(client, params):
    response = client.get(
        "/students",
        params=params
    )

    assert response.status_code == 422

def test_students_no_matching_result(client):
    create_test_students(client)

    response = client.get(
        "/students",
        params={"name": "Nobody"}
    )

    assert response.status_code == 200
    # assert response.json() == []
    data = response.json()

    assert data["total"] == 0
    assert data["items"] == []

#即使当前页没有任何数据，也不代表数据库中没有符合条件的学生
def test_students_page_beyond_total(client):
    create_test_students(client)

    response = client.get(
        "/students",
        params={
            "limit": 10,
            "offset": 100
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 4
    assert data["limit"] == 10
    assert data["offset"] == 100
    assert data["items"] == []

#测试重构
@pytest.mark.parametrize(
    "name,min_age,expected_where,expected_params",
    [
        (None, None, "", []),

        ("Tom", None, " WHERE name LIKE ? ESCAPE '\\'", ["%Tom%"]),

        (None, 20, " WHERE age >= ?", [20]),

        (
            "Tom",
            20,
            " WHERE name LIKE ? ESCAPE '\\' AND age >= ?",
            ["%Tom%", 20]
        ),
            ]
)
def test_build_filter(
    name,
    min_age,
    expected_where,
    expected_params
):
    repo = StudentRepository()

    where_clause, params = repo._build_filter(
        name=name,
        min_age=min_age
    )

    print("实际：", repr(where_clause))
    print("预期：", repr(expected_where))
    assert where_clause == expected_where
    assert params == expected_params

#专门防止把 is not None 错误改成 if min_age
def test_build_filter_with_zero_age():
    repo = StudentRepository()

    where_clause, params = repo._build_filter(
        name=None,
        min_age=0
    )

    assert where_clause == " WHERE age >= ?"
    assert params == [0]

def test_filtered_total_independent_of_limit(client):
    create_test_students(client)

    response = client.get(
        "/students",
        params={
            "name": "Tom",
            "limit": 1,
            "offset": 0
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 2
    assert data["limit"] == 1
    assert len(data["items"]) == 1
    assert data["items"][0]["name"] == "Tom"

#百分号转义
def test_escape_like_percent():
    repo = StudentRepository()

    where_clause, params = repo._build_filter(
        name="Tom%"
    )

    assert where_clause == " WHERE name LIKE ? ESCAPE '\\'"
    assert params == ["%Tom\\%%"]

#下划线转义
def test_escape_like_underscore():
    repo = StudentRepository()

    where_clause, params = repo._build_filter(
        name="Tom_"
    )

    assert where_clause == " WHERE name LIKE ? ESCAPE '\\'"
    assert params == ["%Tom\\_%"]

def test_filter_name_with_percent(client):
    students = [
        {"name": "Tom%Test", "age": 20},
        {"name": "Tommy", "age": 21},
        {"name": "Jack", "age": 22}
    ]

    for student in students:
        response = client.post(
            "/students",
            json=student
        )
        assert response.status_code == 201

    response = client.get(
        "/students",
        params={"name": "%"}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert len(data["items"]) == 1
    assert data["items"][0]["name"] == "Tom%Test"

def test_student_not_found_error_response(client):
    response = client.get("/students/999999")

    assert response.status_code == 404

    data = response.json()

    assert data["error"]["code"] == "STUDENT_NOT_FOUND"
    assert data["error"]["message"] == "学生不存在"

def test_student_duplicate_error_response(client):
    student = {
        "id": 100,
        "name": "Tom",
        "age": 20
    }

    first_response = client.post(
        "/students",
        json=student
    )

    assert first_response.status_code == 201

    second_response = client.post(
        "/students",
        json=student
    )

    assert second_response.status_code == 409

    data = second_response.json()

    assert data["error"]["code"] == "STUDENT_ALREADY_EXISTS"
    assert data["error"]["message"] == "学生已存在"
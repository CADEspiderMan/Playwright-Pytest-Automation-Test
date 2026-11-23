
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from orm_models import ORMBase, StudentORM
from orm_repository import ORMStudentRepository

from manager import StudentManager
from types import SimpleNamespace


@pytest.fixture
def session(tmp_path):
    db_path = tmp_path / "orm_test.db"

    engine = create_engine(
        f"sqlite:///{db_path}"
    )

    ORMBase.metadata.create_all(engine)

    try:
        with Session(engine) as db_session:
            yield db_session
            db_session.rollback()
    finally:
        engine.dispose()

#按id查询
def test_get_student(session):
    student = StudentORM(
        name="Tom",
        age=20
    )

    session.add(student)
    session.flush()

    repo = ORMStudentRepository(session)

    result = repo.get_student(student.id)

    assert result is not None
    assert result["id"] == student.id
    assert result["name"] == "Tom"
    assert result["age"] == 20

def test_get_student_not_found(session):
    repo = ORMStudentRepository(session)

    result = repo.get_student(999999)

    assert result is None

#辅助创建测试表
def create_test_students(session):
    students = [
        StudentORM(name="Tom", age=20),
        StudentORM(name="Jack", age=19),
        StudentORM(name="Tommy", age=22),
        StudentORM(name="Lucy", age=21)
    ]

    session.add_all(students)
    session.flush()

#统计所有学生
def test_count_students(session):
    create_test_students(session)

    repo = ORMStudentRepository(session)

    total = repo.count_students()

    assert total == 4

#统计年龄至少为20的学生
def test_count_students_with_min_age(session):
    create_test_students(session)

    repo = ORMStudentRepository(session)

    total = repo.count_students(min_age=20)

    assert total == 3

#组合查询
def test_count_students_with_filters(session):
    create_test_students(session)

    repo = ORMStudentRepository(session)

    total = repo.count_students(
        name="Tom",
        min_age=20
    )

    assert total == 2

#分页查询
def test_get_students_page(session):
    create_test_students(session)

    repo = ORMStudentRepository(session)

    items = repo.get_students_page(
        limit=2,
        offset=1
    )

    assert len(items) == 2

    assert [item["name"] for item in items] == [
        "Jack",
        "Tommy"
    ]

#姓名包含特殊字符
def test_count_students_with_percent(session):
    session.add_all([
        StudentORM(name="Tom", age=20),
        StudentORM(name="Tom%Test", age=21),
        StudentORM(name="Tommy", age=22)
    ])

    session.flush()

    repo = ORMStudentRepository(session)

    total = repo.count_students(name="%")

    assert total == 1

def test_get_students_with_min_age(session):
    students = [
        StudentORM(name="Tom", age=20),
        StudentORM(name="Jack", age=19),
        StudentORM(name="Lucy", age=21)
    ]

    session.add_all(students)
    session.flush()

    repo = ORMStudentRepository(session)

    result = repo.get_students(min_age=20)

    assert len(result) == 2

    assert [student["name"] for student in result] == [
        "Tom",
        "Lucy"
    ]

#兼容性测试
def test_get_all_students_contract(session):
    session.add_all([
        StudentORM(name="Tom", age=20),
        StudentORM(name="Jack", age=19)
    ])

    session.flush()

    repo = ORMStudentRepository(session)

    result = repo.get_all_students()

    assert isinstance(result, list)
    assert len(result) == 2

    assert result[0]["name"] == "Tom"
    assert result[1]["name"] == "Jack"

    assert set(result[0].keys()) == {
        "id",
        "name",
        "age"
    }

#精确姓名查找
def test_find_by_name(session):
    session.add_all([
        StudentORM(name="Tom", age=20),
        StudentORM(name="Tommy", age=22)
    ])

    session.flush()

    repo = ORMStudentRepository(session)

    result = repo.find_by_name("Tom")

    assert result is not None
    assert result["name"] == "Tom"
    assert result["age"] == 20

#姓名不存在
def test_find_by_name_not_found(session):
    repo = ORMStudentRepository(session)

    result = repo.find_by_name("Nobody")

    assert result is None

#添加学生
from types import SimpleNamespace


def test_add_student(session):
    student = SimpleNamespace(
        name="Alice",
        age=21
    )

    repo = ORMStudentRepository(session)

    student_id = repo.add_student(student)

    result = repo.get_student(student_id)

    assert result is not None
    assert result["name"] == "Alice"
    assert result["age"] == 21

#验证Manager创建学生
def test_manager_with_orm_repository(session):
    repo = ORMStudentRepository(session)

    manager = StudentManager(repo=repo)

    student = SimpleNamespace(
        name="ManagerTom",
        age=20
    )

    result = manager.add_student(student)

    assert result.name == "ManagerTom"
    assert result.age == 20

    saved = repo.find_by_name("ManagerTom")

    assert saved is not None
    assert saved["name"] == "ManagerTom"

#验证重名业务
import pytest

from exceptions import StudentAlreadyExistsError


def test_manager_duplicate_name_with_orm(session):
    repo = ORMStudentRepository(session)
    manager = StudentManager(repo=repo)

    first = SimpleNamespace(
        name="DuplicateTom",
        age=20
    )

    manager.add_student(first)

    second = SimpleNamespace(
        name="DuplicateTom",
        age=21
    )

    with pytest.raises(StudentAlreadyExistsError):
        manager.add_student(second)

#测试 commit 后的持久化
def test_orm_commit_persistence(session):
    repo = ORMStudentRepository(session)
    manager = StudentManager(repo=repo)

    student = SimpleNamespace(
        name="CommitTom",
        age=20
    )

    manager.add_student(student)

    saved = repo.find_by_name("CommitTom")
    assert saved is not None

    # 由外层统一提交事务
    session.commit()

    # 使用新的 Session 验证
    with Session(session.get_bind()) as new_session:
        new_repo = ORMStudentRepository(new_session)

        result = new_repo.find_by_name("CommitTom")

        assert result is not None
        assert result["name"] == "CommitTom"
        assert result["age"] == 20

# 测试rollback是否有效
def test_orm_rollback_persistence(session):
    repo = ORMStudentRepository(session)
    manager = StudentManager(repo=repo)

    student = SimpleNamespace(
        name="RollbackTom",
        age=21
    )

    manager.add_student(student)

    # 当前事务可以读取
    assert repo.find_by_name("RollbackTom") is not None

    # 撤销当前事务
    session.rollback()

    # 新 Session 验证记录不存在
    with Session(session.get_bind()) as new_session:
        new_repo = ORMStudentRepository(new_session)

        result = new_repo.find_by_name("RollbackTom")

        assert result is None

#更新学生
def test_update_student_age(session):
    student = StudentORM(
        name = "Tom",
        age = 20
    )
    session.add(student)
    session.flush()
    repo = ORMStudentRepository(session)
    result = repo.update_student_age(
        student_id = student.id,
        new_age = 22
    )
    assert result is True
    updated = repo.get_student(student.id)

    assert updated["age"] == 22

#验证不存在学生
def test_update_student_not_found(session):
    repo = ORMStudentRepository(session)

    result = repo.update_student_age(
        student_id=999999,
        new_age=22
    )

    assert result is False

#删除已有学生
def test_delete_student_by_id(session):
    student = StudentORM(
        name="Jack",
        age=21
    )

    session.add(student)
    session.flush()

    student_id = student.id

    repo = ORMStudentRepository(session)

    result = repo.delete_student_by_id(
        student_id
    )

    assert result is True

    deleted = repo.get_student(student_id)

    assert deleted is None

#删除不存在的学生
def test_delete_student_not_found(session):
    repo = ORMStudentRepository(session)
    result = repo.delete_student_by_id(999999)
    assert result is False

#测试删除回滚
def test_delete_student_rollback(session):
    # 1. 创建一条学生记录
    student = StudentORM(
        name="RollbackDelete",
        age=21
    )

    session.add(student)
    session.commit()

    student_id = student.id

    # 2. 开始删除操作
    repo = ORMStudentRepository(session)

    result = repo.delete_student_by_id(student_id)

    assert result is True

    # 3. 当前事务中，删除已经执行
    assert repo.get_student(student_id) is None

    # 4. 回滚删除事务
    session.rollback()

    # 5. 使用新的 Session 验证记录仍然存在
    with Session(session.get_bind()) as new_session:
        new_repo = ORMStudentRepository(new_session)

        restored = new_repo.get_student(student_id)

        assert restored is not None
        assert restored["name"] == "RollbackDelete"
        assert restored["age"] == 21

#测试更新回滚
def test_update_student_rollback(session):
    student = StudentORM(
        name="RollbackUpdate",
        age=20
    )

    session.add(student)
    session.commit()

    student_id = student.id

    repo = ORMStudentRepository(session)

    result = repo.update_student_age(
        student_id=student_id,
        new_age=30
    )

    assert result is True

    updated = repo.get_student(student_id)
    assert updated["age"] == 30

    session.rollback()

    with Session(session.get_bind()) as new_session:
        new_repo = ORMStudentRepository(new_session)

        restored = new_repo.get_student(student_id)

        assert restored is not None
        assert restored["age"] == 20

from types import SimpleNamespace

from orm_service import create_student_with_orm


def test_create_student_with_orm_service(session):
    student = SimpleNamespace(
        name="ServiceTom",
        age=20
    )

    saved = create_student_with_orm(session, student)

    assert saved is not None
    assert saved["name"] == "ServiceTom"
    assert saved["age"] == 20

    # 用新的 Session 验证提交成功
    with Session(session.get_bind()) as verify_session:
        repo = ORMStudentRepository(verify_session)

        result = repo.find_by_name("ServiceTom")

        assert result is not None

from types import SimpleNamespace

from orm_service import create_student_with_orm


def test_create_student_returns_id(session):
    student = SimpleNamespace(
        id=None,
        name="IdTom",
        age=20
    )

    saved = create_student_with_orm(
        session,
        student
    )

    assert saved["id"] is not None
    assert saved["name"] == "IdTom"
    assert saved["age"] == 20

    assert student.id == saved["id"]

from types import SimpleNamespace

from orm_service import update_student_with_orm


def test_update_student_service_commit(session):
    student = StudentORM(
        name="UpdateTom",
        age=20
    )

    session.add(student)
    session.commit()

    student_id = student.id

    updated_student = SimpleNamespace(
        id=student_id,
        name="UpdatedTom",
        age=25
    )

    result = update_student_with_orm(
        session,
        updated_student
    )

    assert result["id"] == student_id
    assert result["name"] == "UpdatedTom"
    assert result["age"] == 25

    with Session(session.get_bind()) as verify_session:
        verify_repo = ORMStudentRepository(verify_session)

        saved = verify_repo.get_student(student_id)

        assert saved["name"] == "UpdatedTom"
        assert saved["age"] == 25

from orm_service import delete_student_with_orm


def test_delete_student_service_commit(session):
    student = StudentORM(
        name="DeleteTom",
        age=20
    )

    session.add(student)
    session.commit()

    student_id = student.id

    delete_student_with_orm(
        session,
        student_id
    )

    with Session(session.get_bind()) as verify_session:
        verify_repo = ORMStudentRepository(verify_session)

        saved = verify_repo.get_student(student_id)

        assert saved is None

from exceptions import StudentNotFoundError
def test_update_student_service_not_found(session):
    student = SimpleNamespace(
        id=999999,
        name="Nobody",
        age=20
    )

    with pytest.raises(StudentNotFoundError):
        update_student_with_orm(session, student)

def test_delete_student_service_not_found(session):
    with pytest.raises(StudentNotFoundError):
        delete_student_with_orm(
            session,
            999999
        )
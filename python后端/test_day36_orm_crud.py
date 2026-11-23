
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from day35_orm_demo import Base

from day36_orm_crud import (
    create_student,
    get_student,
    update_student,
    delete_student
)


@pytest.fixture
def session(tmp_path):
    db_path = tmp_path / "test_orm.db"

    engine = create_engine(
        f"sqlite:///{db_path}"
    )

    Base.metadata.create_all(engine)

    with Session(engine) as db_session:
        yield db_session
        db_session.rollback()

    engine.dispose()

def test_create_and_read(session):
    student_id = create_student(
        session, "Alice", 21
    )

    student = get_student(
        session, student_id
    )

    assert student is not None
    assert student["name"] == "Alice"
    assert student["age"] == 21

def test_create_and_read(session):
    student_id = create_student(
        session, "Alice", 21
    )

    student = get_student(
        session, student_id
    )

    assert student is not None
    assert student["name"] == "Alice"
    assert student["age"] == 21

def test_update_student(session):
    student_id = create_student(
        session, "Alice", 21
    )

    result = update_student(
        session, student_id, 22
    )

    assert result is True

    student = get_student(
        session, student_id
    )

    assert student["age"] == 22

def test_delete_student(session):
    student_id = create_student(
        session, "Alice", 21
    )

    result = delete_student(
        session, student_id
    )

    assert result is True

    session.flush()

    student = get_student(
        session, student_id
    )

    assert student is None

def test_student_not_found(session):
    student = get_student(
        session, 99999
    )

    assert student is None


def test_delete_missing_student(session):
    result = delete_student(
        session, 99999
    )

    assert result is False

def test_rollback(session):
    student_id = create_student(
        session, "RollbackAlice", 20
    )

    session.rollback()

    student = get_student(
        session, student_id
    )

    assert student is None

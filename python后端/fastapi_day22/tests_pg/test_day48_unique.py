
import pytest
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError

from day44_models import Day44Note
from day47_repository import create_note

def test_database_unique_constraint(db_session):
    create_note(db_session , "Unique Test")
    db_session.commit()

    with pytest.raises(IntegrityError):
        create_note(db_session , "Unique Test")

    db_session.rollback()

    count = db_session.scalar(
        select(func.count()).select_from(Day44Note).where(
            Day44Note.title == "Unique Test"
        )
    )
    assert count == 1
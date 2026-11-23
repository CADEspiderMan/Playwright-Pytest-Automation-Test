import pytest
from day47_service import create_note_service, DuplicateNoteTitleError  
from sqlalchemy import select, func
from day44_models import Day44Note

def test_duplicate_title_rejected(db_session):
    create_note_service(db_session , "Python")

    with pytest.raises(DuplicateNoteTitleError):
        create_note_service(db_session , "Python")

    count  = db_session.scalar(
        select(func.count()).select_from(Day44Note).where(
            Day44Note.title == "Python"
        )
    )
    assert count == 1

def test_trimmed_duplicate_rejected(db_session):
    note1 = create_note_service(db_session , "Python")\

    with pytest.raises(
        DuplicateNoteTitleError,
        match="笔记标题已存在"
    ):
        create_note_service(db_session , "  Python  ")

    assert note1.title == "Python"

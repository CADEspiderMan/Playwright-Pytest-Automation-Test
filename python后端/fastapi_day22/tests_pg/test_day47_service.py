import pytest
from sqlalchemy.orm import Session
from day47_service import create_note_service,InvalidNoteTitleError  

def test_create_note_service(db_session):
    note = create_note_service(
        db_session,
        "Day47 Service test"
    )

    assert note.id is not None
    assert note.title == "Day47 Service test"

def test_title_strip(db_session : Session):
    note = create_note_service(
        db_session,
        " FastAPI "
    )

    assert note.title == "FastAPI"

def test_blank_title(db_session : Session):
    with pytest.raises(InvalidNoteTitleError):
        create_note_service(
            db_session,
              "   "
        )

def test_service_returns_created_note(db_session):
    first = create_note_service(db_session, "First")
    second = create_note_service(db_session, "Second")

    assert first.id != second.id
    assert first.title == "First"
    assert second.title == "Second"
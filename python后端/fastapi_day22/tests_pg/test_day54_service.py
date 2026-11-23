from day44_models import Day44Note
from day47_service import update_note_service , NoteNotFoundError , InvalidNoteTitleError , DuplicateNoteTitleError
import pytest

from sqlalchemy.exc import IntegrityError
from types import SimpleNamespace
from day47_service import *

import day47_service
def test_update_note_service_success(db_session):
    note = Day44Note(title="Old Title")
    db_session.add(note)
    db_session.flush()

    result = update_note_service(
        db_session,
        note.id,
        "  New Title  ",
    )

    assert result.id == note.id
    assert result.title == "New Title"

def test_update_note_not_found(db_session):
    with pytest.raises(NoteNotFoundError):
        update_note_service(
            db_session,
            -1,
            "New Title",
        )

def test_update_note_blank_title(db_session):
    note = Day44Note(title = "Original")

    db_session.add(note)
    db_session.flush()

    with pytest.raises(InvalidNoteTitleError):
        update_note_service(
            db_session,
            note.id,
            "  ",
        )

def test_update_duplicate_title(db_session):
    note1 = Day44Note(title = "Python")
    note2 = Day44Note(title = "FastAPI")

    db_session.add_all([note1 , note2])
    db_session.flush()

    with pytest.raises(DuplicateNoteTitleError):
        update_note_service(
            db_session,
            note1.id,
            "FastAPI",
        )

    assert note1.title == "Python"
    assert note2.title == "FastAPI"

        

def test_update_same_title(db_session):
    note = Day44Note(title="Python")
    db_session.add(note)
    db_session.flush()

    result = update_note_service(
        db_session,
        note.id,
        "Python",
    )

    assert result.id == note.id
    assert result.title == "Python"

def test_update_database_unique_conflict(
        db_session,
        monkeypatch,
    ):
    note = Day44Note(title="Day54 Update")
    db_session.add(note)
    db_session.flush()

    fake_orginal_error = SimpleNamespace(
        sqlstate = "23505",
        diag = SimpleNamespace(
            constraint_name = "uq_day44_notes_title"
        ),
    )

    fake_error = IntegrityError(
        statement= "UPDATE day44_notes SET title = ...",
        params = {},
        orig = fake_orginal_error,
    )

    def fake_update(db , note , new_title):
        raise fake_error

    monkeypatch.setattr(
        day47_service,
        "update_note_title",
        fake_update,
    )
    with pytest.raises(DuplicateNoteTitleError):
        update_note_service(
            db_session,
            note.id,
            "Day56 UPDATE"
        )

def test_update_other_integrity_error(
        db_session,
        monkeypatch,
):
    note = Day44Note(title = "Test")
    db_session.add(note)
    db_session.flush()

    fake_original_error = SimpleNamespace(
        sqlstate = "23503",
        diag = SimpleNamespace(
            constraint_name = "some_foreign_key"
        ),
    )

    fake_error = IntegrityError(
        statement = "UPDATE day44_note SET title = 'Day56 UPDATE' WHERE id = 1",
        params = {},
        orig = fake_original_error,
    )

    def fake_update(db , note , new_title):
        raise fake_error
    
    monkeypatch.setattr(
        day47_service,
        "update_note_title",
        fake_update
    )

    with pytest.raises(IntegrityError) as exc_info:
        update_note_service(
            db_session,
            note.id,
            "Day54 Updated",
        )

    assert exc_info.value is fake_error
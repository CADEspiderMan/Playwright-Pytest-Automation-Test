from day44_models import Day44Note
from day47_repository import (
    delete_note,
    get_note_by_id,
    update_note_title,
)

def test_get_note_by_id(db_session):
    note = Day44Note(title="Day54 Find")
    db_session.add(note)
    db_session.flush()

    result = get_note_by_id(
        db_session,
        note.id,
    )

    assert result is not None
    assert result.id == note.id
    assert result.title == "Day54 Find"

def test_update_note_title(db_session):
    note = Day44Note(title="Day54 Update")
    db_session.add(note)
    db_session.flush()

    original_id = note.id
    new_note = update_note_title(
        db_session,
        note,
        "New Title",
    )

    assert new_note.id == original_id
    assert new_note.title == "New Title"

    result = get_note_by_id(
        db_session,
        original_id,
    )
    assert result.title == "New Title"

def test_delete_note(db_session):
    note = Day44Note(title = "To Delete")

    db_session.add(note)
    db_session.flush()

    note_id = note.id

    delete_note(db_session , note)

    result = get_note_by_id(
        db_session,
        note_id,
    )
    assert result is None

from day47_repository import create_note, list_notes

def test_create_note(db_session):
    note = create_note(
        db_session,
        "Day47 Repository test"
    )

    assert note.id is not None

    assert note.title == "Day47 Repository test"

def test_list_notes(db_session):
    create_note(db_session , "Note A")
    create_note(db_session , "Note B")

    notes = list_notes(db_session)

    assert len(notes) == 2

    titles = {note.title for note in notes}
    assert titles == {"Note A", "Note B"}

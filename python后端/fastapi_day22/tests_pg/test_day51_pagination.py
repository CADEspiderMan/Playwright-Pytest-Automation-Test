from day47_repository import list_notes , create_note

def test_list_notes_pagination(db_session):
    for i in range(1 , 6):
        create_note(db_session , f"Day51 Note {i}")

    notes = list_notes(
        db_session,
        skip=1,
        limit=2,
    )

    assert len(notes) == 2
    assert notes[0].title == "Day51 Note 2"
    assert notes[1].title == "Day51 Note 3"

def test_list_notes_title_filter(db_session):
    create_note(db_session , "Learn Python")
    create_note(db_session , "Python Backend")
    create_note(db_session , "FastAPI Guide")

    notes = list_notes(
        db_session,
        title = "Python",

    )

    assert len(notes) == 2
    titles = {note.title for note in notes}
    assert titles == {"Learn Python" , "Python Backend"}

def test_filter_with_pagination(db_session):
    for i in range(1 , 5):
        create_note(db_session , f"Python Note {i}")

    create_note(db_session , "Day51 Note 6")

    notes = list_notes(
        db_session,
        title = "Python",
        skip = 1,
        limit = 2,
    )

    assert len(notes) == 2
    titles = {note.title for note in notes}
    assert titles == {"Python Note 2" , "Python Note 3"}






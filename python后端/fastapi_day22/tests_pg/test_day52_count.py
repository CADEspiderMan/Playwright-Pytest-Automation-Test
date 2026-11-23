from day47_repository import count_notes , create_note , list_notes

def test_count_notes(db_session):
    create_note(db_session , "Python 1")
    create_note(db_session , "Python 2")
    create_note(db_session , "FastAPI")

    result = count_notes(db_session)
    assert result == 3

def test_count_with_pagination(db_session):
    for i in range(1 , 6):
        create_note(db_session , f"Python {i}")

    notes = list_notes(
        db_session,
        skip = 1,
        limit = 2,
        title = "Python",
    )

    total = count_notes(
        db_session,
        title = "Python"
    )

    assert len(notes) == 2
    assert total == 5


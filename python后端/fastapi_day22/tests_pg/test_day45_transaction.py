from day44_models import Day44Note
from sqlalchemy import select

def test_insert_note(db_session):
    new_note = Day44Note(title = "Day45 pytest note")
    db_session.add(new_note)
    db_session.commit()

    note = db_session.execute(
        select(Day44Note).where(Day44Note.title == "Day45 pytest note")
    ).scalar_one_or_none()

    assert note is not None
    assert note.title == "Day45 pytest note"

def test_previous_not_persisted(db_session):
    note = db_session.execute(
        select(Day44Note).where(
            Day44Note.title == "Day45 pytest note"
        )
    ).scalar_one_or_none()

    assert note is None

def test_multiple_commits_rollback(db_session):
    note1 = Day44Note(title = "Fist commot")
    db_session.add(note1)
    db_session.commit()

    note2 = Day44Note(title = "Second commit")
    db_session.add(note2)
    db_session.commit()

    stmt = select(Day44Note).where(
        Day44Note.title.in_(["Fist commot", "Second commit"])
    )

    notes = db_session.scalars(stmt).all()

    assert len(notes) == 2
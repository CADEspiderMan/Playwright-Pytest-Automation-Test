from sqlalchemy import select
from day44_models import Day44Note

def test_shared_fixture(db_session):
    note = Day44Note(title = "Day49 Shared Fixture")

    db_session.add(note)
    db_session.flush()

    result = db_session.scalar(
        select(Day44Note).where(
            Day44Note.title == "Day49 Shared Fixture"
        )
    )

    assert result is not None
    assert result.title == "Day49 Shared Fixture"
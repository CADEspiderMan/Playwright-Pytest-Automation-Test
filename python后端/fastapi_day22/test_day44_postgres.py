
from sqlalchemy import inspect

from day44_test_db import test_engine


def test_day44_notes_table_exists():
    inspector = inspect(test_engine)

    tables = inspector.get_table_names()

    assert "day44_notes" in tables


def test_day44_notes_columns():
    inspector = inspect(test_engine)

    columns = inspector.get_columns("day44_notes")
    column_names = {col["name"] for col in columns}

    assert column_names == {"id", "title"}


def test_day44_notes_primary_key():
    inspector = inspect(test_engine)

    pk = inspector.get_pk_constraint("day44_notes")

    assert pk["constrained_columns"] == ["id"]

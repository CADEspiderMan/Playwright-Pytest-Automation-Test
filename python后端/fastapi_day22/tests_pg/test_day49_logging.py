
import logging

logger = logging.getLogger(__name__)

import pytest
import day47_service

from sqlalchemy import select

from day44_models import Day44Note

from day47_service import (
    create_note_service,
    DuplicateNoteTitleError,
)

def test_duplicate_title_logs_warning(db_session, caplog):
    create_note_service(db_session, "Python")

    with caplog.at_level(logging.WARNING):
        with pytest.raises(DuplicateNoteTitleError):
            create_note_service(db_session, "Python")

    assert any(
        record.levelno == logging.WARNING
        and "Duplicate note title rejected" in record.message
        for record in caplog.records
    )

def test_unexepected_error_rolls_back(
        db_session,
        monkeypatch,
        caplog,
):
    temp_note = Day44Note(title = "Rollback Test")

    db_session.add(temp_note)
    db_session.flush()

    def broken_create_note(db , title):
        raise RuntimeError("Simulated failure")

    monkeypatch.setattr(
        day47_service,
        "create_note",
        broken_create_note,
    )

    with caplog.at_level(logging.ERROR):
        with pytest.raises(RuntimeError):
            create_note_service(
                db_session , 
                "Trigger Failure"
            )

    assert any(
        record.levelno == logging.ERROR
        and "创建笔记失败" in record.message
        for record in caplog.records
        )


    stmt = select(Day44Note).where(
        Day44Note.title == "Rollback Test"
    )

    assert db_session.scalar(stmt) is None


    
    

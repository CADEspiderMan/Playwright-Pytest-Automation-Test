from sqlalchemy.orm import Session

from day44_models import Day44Note
from day47_repository import (
    create_note,
      list_notes,
     get_note_by_title,
     count_notes,
     get_note_by_id,
     update_note_title,
     delete_note
     )

from day52_schemas import NotePage

from sqlalchemy.exc import IntegrityError

import logging

logger = logging.getLogger(__name__)
class InvalidNoteTitleError(ValueError):
    pass

class DuplicateNoteTitleError(ValueError):
    pass

class NoteNotFoundError(Exception):
    pass

def create_note_service(
        db: Session,
        title : str,
) -> Day44Note:
    title = title.strip()
    if not title:
        raise InvalidNoteTitleError

    try:
        existing_note = get_note_by_title(db , title)
        if existing_note is not None:
            logger.warning("Duplicate note title rejected")
            raise DuplicateNoteTitleError("笔记标题已存在")
        
        
        note = create_note(db , title)

        db.commit()

        return note

    except IntegrityError as exc:
        db.rollback()
        sqlstate = getattr(exc.orig , "sqlstate", None)
        diag = getattr(exc.orig , "diag", None)
        constraint_name = getattr(diag , "constraint_name" , None)

        if(
            sqlstate == "23505"
            and constraint_name == "uq_day44_notes_title"
        ):
            logger.warning("Duplicate note title rejected")
            raise DuplicateNoteTitleError(
                "笔记标题已存在"
            ) from exc
        
        logger.error("Unexpected database integrity error")
        raise
    
    except Exception:
        db.rollback()
        logger.exception("创建笔记失败")
        raise

def list_notes_service(
        db : Session,
        skip : int = 0,
        limit : int = 10,
        title : str | None = None, 
) -> NotePage:

    if title is not None:
        title = title.strip()

    if not title:
        title =None
    notes = list_notes(
        db,
        skip = skip,
        limit = limit,
        title = title,
    )

    total = count_notes(
        db,
        title = title, 
    )

    return NotePage(
        items = notes,
        total = total,
        skip = skip,
        limit = limit,

    )

def update_note_service(
        db : Session,
        note_id : int,
        new_title : str,
) -> Day44Note:
    note = get_note_by_id(db , note_id)

    if note is None:
        raise NoteNotFoundError("笔记不存在")

    title = new_title.strip()

    if not title:
        raise InvalidNoteTitleError("标题不能为空")

    existing_title = get_note_by_title(db , title)
    if existing_title is not None and existing_title.id != note_id:
        raise DuplicateNoteTitleError("标题已存在")

    try:
        notes = update_note_title(
            db,
            note,
            title,
        )

        db.commit()

        db.refresh(note)        #必须指明对象

        return notes
    
    except IntegrityError as exc:
        db.rollback()

        sqlstate = getattr(exc.orig , "sqlstate" , None)
        diag = getattr(exc.orig , "diag" , None)

        constraint_name = getattr(
            diag,
            "constraint_name",
            None,
        )

        if (
            sqlstate == "23505" 
            and constraint_name == "uq_day44_notes_title"
        ):
            raise DuplicateNoteTitleError("标题已存在") from exc

        raise

    except Exception:
        db.rollback()
        raise

def delete_note_service(
        db : Session,
        note_id : int
) -> None:
    note = get_note_by_id(
        db,
        note_id
    )

    if note is None:
        raise NoteNotFoundError("笔记未找到")

    try:
        delete_note(db , note)
        db.commit()

    except Exception:
        db.rollback()
        raise
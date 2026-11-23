from sqlalchemy import select , func
from sqlalchemy.orm import Session

from day44_models import Day44Note

def create_note(db : Session , title : str) -> Day44Note:
    note = Day44Note(title = title)

    db.add(note)

    db.flush()
    

    return note

def list_notes(
        db : Session,
        skip : int = 0,
        limit : int = 10,
        title : str | None = None,
) -> list[Day44Note]:
    stmt = select(Day44Note)

    if title is not None:
        stmt = stmt.where(
            Day44Note.title.contains(title)
        )

    stmt = stmt.order_by(Day44Note.id)

    stmt = stmt.offset(skip).limit(limit)
    
    return db.scalars(stmt).all()

def count_notes(
        db :Session,
        title : str | None = None,
) -> int:
    
    stmt = select(func.count()).select_from(Day44Note)
    if title is not None:
        stmt = stmt.where(
            Day44Note.title.contains(title)
        )
    
    return db.scalar(stmt)

def get_note_by_title(
        db : Session,
        title : str
) -> Day44Note | None:
    stmt = select(Day44Note).where(Day44Note.title == title)

    return db.scalars(stmt).one_or_none()

def get_note_by_id(
        db : Session,
        note_id : int,
) -> Day44Note | None:
    return db.get(Day44Note , note_id)

def update_note_title(
        db : Session,
        note : Day44Note,
        new_title : str
) -> Day44Note:
    note.title = new_title
    db.flush()
    return note

def delete_note(
        db : Session,
        note : Day44Note,
) -> None:
    db.delete(note)
    db.flush()

    return note
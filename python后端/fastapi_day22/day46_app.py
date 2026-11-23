from fastapi import Query
from typing import Annotated

from fastapi import FastAPI, Depends , HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from day44_models import Day44Note
from day44_test_db import SessionLocal
from day47_service import (
    create_note_service,
    list_notes_service,
    delete_note_service,
    InvalidNoteTitleError,
    DuplicateNoteTitleError
)

from day52_schemas import NoteUpdate, NoteOut

from day47_service import (
    update_note_service,
    NoteNotFoundError,
)
from day47_repository import count_notes

from day52_schemas import NotePage


from pydantic import BaseModel , Field

app = FastAPI()


def get_db():
    with SessionLocal() as session:
        yield session
        #请求执行期间提供 Session，请求结束后由依赖函数关闭它

DbSession = Annotated[Session, Depends(get_db)]
#向 FastAPI 声明：当前参数是 SQLAlchemy Session，由 get_db 提供。


@app.get("/notes" , response_model = NotePage)
def list_notes(
    db: DbSession,
    skip : int = Query(default = 0 ,ge = 0),
    limit : int = Query(default = 10 ,ge = 1 , le = 100),
    title : str | None = None,

):
    notes = list_notes_service(
        db ,
        skip = skip,
        limit = limit,
        title = title,

    )

    return notes



class NoteCreate(BaseModel):
    title: str = Field(min_length = 1, max_length=100)

@app.post("/notes", status_code=201)
def create_note(
    payload: NoteCreate,
    db : DbSession
):
    try:
        note = create_note_service(db , payload.title)

    except InvalidNoteTitleError as e:
        raise HTTPException(
            status_code=422,
            detail= str(e)
            ) 

    except DuplicateNoteTitleError as exc:
        raise HTTPException(
            status_code=409,
            detail = str(exc)
        ) from exc
    
    return {
        "id" : note.id,
        "title" : note.title,
    }

@app.patch("/notes/{note_id}" , response_model = NoteOut)
def patch_note(
    note_id : int,
    payload: NoteUpdate,
    db : DbSession
    ):
    try:
        note = update_note_service(db , note_id , payload.title)

    except NoteNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="笔记不存在",
        )
    except InvalidNoteTitleError:
        raise HTTPException(
            status_code = 422,
            detail="笔记标题无效",
        )

    except DuplicateNoteTitleError:
        raise HTTPException(
            status_code = 409,
            detail="笔记标题已存在",
        )

    return note

@app.delete("/notes/{note_id}" , status_code = 204)
def remove_note(
    note_id : int,
    db : DbSession,
):
    try:
        delete_note_service(db , note_id)

    except NoteNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="笔记不存在",
        )

from pydantic import BaseModel , ConfigDict

class NoteOut(BaseModel):
    model_config = ConfigDict(
        from_attributes=True
        #允许 Pydantic 从 ORM 等对象的属性中读取字段
    )

    id : int
    title : str

class NotePage(BaseModel):
    model_config = ConfigDict(
        from_attributes=True
    )

    items : list[NoteOut]
    total : int
    skip : int
    limit : int

class NoteUpdate(BaseModel):
    title : str

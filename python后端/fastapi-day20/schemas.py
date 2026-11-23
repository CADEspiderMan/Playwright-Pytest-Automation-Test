from pydantic import BaseModel, Field

class StudentCreate(BaseModel):
    name: str = Field(min_length=3, max_length=15)
    age: int = Field(ge=6, le=60)

class StudentUpdate(BaseModel):
    name: str = Field(min_length=3, max_length=15)
    age: int = Field(ge=6, le=60)
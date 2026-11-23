
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from database import engine as default_engine
from models import Base
from repository import StudentRepository


# 1. 请求模型
class StudentCreate(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    age: int = Field(ge=0, le=150)


# 2. 响应模型
class StudentResponse(BaseModel):
    id: int
    name: str
    age: int


# 3. 应用生命周期
# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     Base.metadata.create_all(engine)
#     yield
#
#
# app = FastAPI(
#     title="Day 37 ORM Student API",
#     lifespan=lifespan
# )


# 4. Service：创建学生并提交事务
def create_student_service(
    session: Session,
    data: StudentCreate
):
    repo = StudentRepository(session)

    try:
        student = repo.create_student(
            name=data.name,
            age=data.age
        )

        result = StudentResponse(
            id=student.id,
            name=student.name,
            age=student.age
        )

        session.commit()
        return result

    except Exception:
        session.rollback()
        raise


def create_app(db_engine: Engine | None = None):
    selected_engine = (
        db_engine if db_engine is not None
        else default_engine
    )

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        Base.metadata.create_all(selected_engine)
        yield

    app = FastAPI(
        title="Day 37 ORM Student API",
        lifespan=lifespan
    )

    def get_app_session():
        with Session(selected_engine) as session:
            yield session

    @app.post(
        "/students",
        response_model=StudentResponse,
        status_code=status.HTTP_201_CREATED
    )
    def create_student(
        data: StudentCreate,
        session: Session = Depends(get_app_session)
    ):
        return create_student_service(session, data)

    @app.get(
        "/students/{student_id}",
        response_model=StudentResponse
    )
    def get_student(
        student_id: int,
        session: Session = Depends(get_app_session)
    ):
        repo = StudentRepository(session)

        student = repo.get_student(student_id)

        if student is None:
            raise HTTPException(
                status_code=404,
                detail="学生不存在"
            )

        return StudentResponse(
            id=student.id,
            name=student.name,
            age=student.age
        )
    @app.get(
        "/students/{another_student_id}",
        response_model=StudentResponse
    )

    # POST 请求使用一个 Session 提交事务，GET 请求使用另一个 Session 仍能查询到数据，说明数据库变更已被持久化。
    def test_student_persisted(client):
        response = client.post(
            "/students",
            json={
                "name": "PersistTom",
                "age": 20
            }
        )

        assert response.status_code == 201

        student_id = response.json()["id"]

        response = client.get(
            f"/students/{student_id}"
        )

        assert response.status_code == 200
        assert response.json()["name"] == "PersistTom"
    return app


app = create_app()


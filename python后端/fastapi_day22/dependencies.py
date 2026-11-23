from manager import StudentManager
from databases import SessionLocal
from orm_repository import ORMStudentRepository

from fastapi import Depends
from sqlalchemy.orm import Session
from orm_service import (
    create_student_with_orm,
    update_student_with_orm,
    delete_student_with_orm
)

def get_db():
    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()

def get_manager(
        db : Session = Depends(get_db)
):
    repo = ORMStudentRepository(db)
    return StudentManager(repo = repo)


def get_orm_manager(db: Session = Depends(get_db)):
    repo = ORMStudentRepository(db)
    return StudentManager(repo=repo)

def get_student_writer(
    db : Session = Depends(get_db)
):
    # 默认仍然执行旧版 Manager 的添加方法
    def write(student):
        return create_student_with_orm(db , student)
    return write


def get_orm_student_writer(
    db: Session = Depends(get_db)
):
    # ORM 版本使用同一个 Session 执行事务
    def write(student):
        return create_student_with_orm(db, student)

    return write

def get_student_updater(
        db : Session = Depends(get_db)
):
    def update(student):
        return update_student_with_orm(db, student)
    return update

def get_orm_student_updater(
        db : Session = Depends(get_db)
):
    def update(student):
        return update_student_with_orm(db, student)
    return update

def get_student_deleter(
        db : Session = Depends(get_db)
):
    def delete(student_id : int):
        return delete_student_with_orm(db , student_id)
    return delete
def get_orm_student_deleter(
        db : Session = Depends(get_db)
):
    def delete(student_id : int):
        return delete_student_with_orm(db, student_id)
    return delete
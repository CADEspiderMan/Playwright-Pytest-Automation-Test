from sqlalchemy.orm import Session

from manager import StudentManager
from orm_repository import ORMStudentRepository


def create_student_with_orm(
    db: Session,
    student
):
    repo = ORMStudentRepository(db)
    manager = StudentManager(repo=repo)

    try:
        result = manager.add_student(student)

        response_data = {
            "id": result.id,
            "name": result.name,
            "age": result.age
        }

        db.commit()

        return response_data

    except Exception:
        db.rollback()
        raise

def update_student_with_orm(
        db: Session,
        student
):
    print("DEBUG: ORM UPDATE SERVICE CALLED")
    repo = ORMStudentRepository(db)
    manager = StudentManager(repo=repo)

    try:
        result = manager.update_student(student)
        response_data = {
            "id": result.id,
            "name": result.name,
            "age": result.age
        }

        db.commit()
        return response_data
    except Exception:
        db.rollback()
        raise

def delete_student_with_orm(
        db: Session,
        student_id : int
):
    print("DEBUG: ORM DELETE SERVICE CALLED")
    repo = ORMStudentRepository(db)
    manager = StudentManager(repo=repo)
    try:
        result = manager.delete_student(student_id)

        db.commit()
        return result

    except Exception:
        db.rollback()
        raise
from sqlalchemy import select
from sqlalchemy.orm import Session

from day43_orm_lab import Day43Student, engine

# 第一阶段：尝试修改学生年龄
with Session(engine) as session:
    student = session.scalar(
        select(Day43Student).where(
            Day43Student.id == 1
        )
    )

    assert student is not None

    original_age = student.age

    student.age = 99

    session.flush()

    print("事务内年龄：", student.age)

    session.rollback()


# 第二阶段：重新连接数据库验证
with Session(engine) as session:
    student = session.get(Day43Student, 1)

    assert student is not None

    print("回滚后的年龄：", student.age)

    assert student.age == original_age
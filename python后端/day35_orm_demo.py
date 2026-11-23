
from sqlalchemy import create_engine, String , select
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    Session
)

# 1. 定义 ORM 基类
class Base(DeclarativeBase):
    pass


# 2. 定义学生模型
class Student(Base):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    name: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    age: Mapped[int] = mapped_column(
        nullable=False
    )


# 3. 创建数据库引擎
engine = create_engine(
    "sqlite:///orm_demo.db",
    echo=True
)

#查看学生列表
def query_students():
    with Session(engine) as session:        #Session(engine)：告诉 Session 使用哪个数据库引擎
        stmt = select(Student).order_by(Student.id)

        students =session.scalars(stmt).all()       #获取 ORM 对象
        print("\n当前学生列表：")
        for student in students:
            print(
                student.id,
                student.name,
                student.age
            )

#查看frush
def test_flush_commit():
    with Session(engine) as session:
        student = Student(
            name="Jack",
            age=21
        )

        print("添加前 ID：", student.id)

        session.add(student)

        print("add 后 ID：", student.id)

        session.flush()

        print("flush 后 ID：", student.id)

        session.commit()

        print("commit 完成")

        session.refresh(student)

        print(
            "refresh 后：",
            student.id,
            student.name,
            student.age
        )

#查看回滚
def test_rollback():
    # 第一阶段：添加学生后回滚
    with Session(engine) as session:
        student = Student(
            name="RollbackTest",
            age=23
        )

        session.add(student)
        session.flush()

        student_id = student.id

        print("flush 后生成的 ID：", student_id)

        session.rollback()

        print("已执行 rollback")

    # 第二阶段：使用新的 Session 查询
    with Session(engine) as session:
        stmt = select(Student).where(
            Student.id == student_id
        )

        result = session.scalar(stmt)

        print("回滚后查询结果：", result)

        assert result is None

    print("回滚验证成功！")

def main():
    # 4. 创建数据库表
    Base.metadata.create_all(engine)

    # 5. 开启 Session
    with Session(engine) as session:

        # 6. 创建一个学生对象
        student = Student(
            name="Tom",
            age=20
        )

        # 7. 添加到 Session
        session.add(student)

        # 8. 提交事务
        # session.commit()
        #
        # query_students()
        #
        # test_flush_commit()

        test_rollback()
        # 9. 刷新对象
        session.refresh(student)

        print("学生ID：", student.id)
        print("学生姓名：", student.name)
        print("学生年龄：", student.age)


if __name__ == "__main__":
    main()

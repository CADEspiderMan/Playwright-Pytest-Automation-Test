from sqlalchemy import String
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column
)


class ORMBase(DeclarativeBase):
    pass


class StudentORM(ORMBase):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    name: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    age: Mapped[int | None] = mapped_column(
        nullable=True
    )
    email: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )
from sqlalchemy import String  , UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column



class Day44Base(DeclarativeBase):
    pass


class Day44Note(Day44Base):
    __tablename__ = "day44_notes"

    __table_args__ = (
            UniqueConstraint(
                "title", 
                name="uq_day44_notes_title"
                ),
        )

    id: Mapped[int] = mapped_column(primary_key=True)

    title: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

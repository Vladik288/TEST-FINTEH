from typing import Optional

from sqlalchemy import Integer, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Activity(Base):
    __tablename__ = "activities"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(300), nullable=False)
    parent_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("activities.id"), nullable=True
    )

    parent: Mapped[Optional["Activity"]] = relationship(
        back_populates="children", remote_side=[id]
    )
    children: Mapped[list["Activity"]] = relationship(back_populates="parent")

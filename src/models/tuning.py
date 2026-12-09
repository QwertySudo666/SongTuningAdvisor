from sqlalchemy import UniqueConstraint
from sqlmodel import SQLModel, Field, Column, JSON

from models.user import User


class Tuning(SQLModel, table=True):
    __tablename__ = "tunings"
    __table_args__ = (
        UniqueConstraint('name', name='unique_tuning_name'),
    )

    id: str | None = Field(default=None, primary_key=True)
    creator_id: str = Field(index=True, foreign_key="users.id")
    name: str = Field(index=True)
    notes: list[dict] = Field(sa_column=Column(JSON))

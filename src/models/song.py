from sqlmodel import SQLModel, Field

from models.user import User


class Song(SQLModel, table=True):
    __tablename__ = "songs"

    id: str | None = Field(default=None, primary_key=True)
    artist_id: str = Field(index=True)
    tuning_id: str = Field(index=True)
    creator_id: str = Field(index=True, foreign_key="users.id")
    title: str = Field(index=True)

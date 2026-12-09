from sqlalchemy import UniqueConstraint
from sqlmodel import SQLModel, Field


class UserSongs(SQLModel, table=True):
    __tablename__ = "user_songs"
    __table_args__ = (
        UniqueConstraint("user_id", "song_id", name="uq_user_song"),
    )

    user_id: str = Field(index=True, foreign_key="users.id", primary_key=True)
    song_id: str = Field(index=True, foreign_key="songs.id", primary_key=True)

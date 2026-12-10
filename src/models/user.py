from sqlmodel import Field, SQLModel


class User(SQLModel, table=True):
    __tablename__ = "users"

    id: str = Field(primary_key=True, index=True)
    email: str = Field(index=True, unique=True)
    hashed_password: str
    name: str | None = Field(default=None)
    is_active: bool = Field(default=True)
    # Chosen tuning for the recommendation engine (README draft). Kept as a
    # plain id: a FK users -> tunings would create a cycle with tunings.creator_id.
    current_tuning_id: str | None = Field(default=None)

from pydantic import BaseModel, Field, model_validator


class SongUpdate(BaseModel):
    artist: str | None = Field(default=None, min_length=1, max_length=200)
    title: str | None = Field(default=None, min_length=1, max_length=200)
    tuning_id: str | None = Field(default=None, min_length=36, max_length=36)

    @model_validator(mode="after")
    def require_at_least_one_field(self):
        if not self.model_dump(exclude_unset=True, exclude_none=True):
            raise ValueError("At least one field must be provided")
        return self

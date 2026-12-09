from pydantic import BaseModel, Field, model_validator

from schemas.note import Note


class TuningUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    notes: list[Note] | None = Field(default=None, min_length=4, max_length=9)

    @model_validator(mode="after")
    def require_at_least_one_field(self):
        if not self.model_dump(exclude_unset=True, exclude_none=True):
            raise ValueError("At least one field must be provided")
        return self

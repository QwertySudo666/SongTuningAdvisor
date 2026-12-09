from pydantic import BaseModel, Field

from schemas.note import Note
from seed.constants import TEST_USER_ID_1


class TuningBase(BaseModel):
    creator_id: str = Field(..., min_length=36, max_length=36, examples=[TEST_USER_ID_1])
    name: str = Field(..., min_length=1, max_length=200, examples=["E Standard"])
    notes: list[Note] = Field(
        ...,
        min_length=4,
        max_length=9,
        examples=[
            [
                {"name": "E", "octave": 2},
                {"name": "A", "octave": 2},
                {"name": "D", "octave": 3},
                {"name": "G", "octave": 3},
                {"name": "B", "octave": 3},
                {"name": "E", "octave": 4},
            ]
        ],
    )


class TuningCreate(TuningBase):
    pass


class TuningResponse(TuningBase):
    id: str = Field(..., min_length=36)

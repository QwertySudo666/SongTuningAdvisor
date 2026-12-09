from pydantic import BaseModel, ConfigDict, Field

from seed.constants import TEST_USER_ID_1, E_STANDARD_TUNING_ID


class SongBase(BaseModel):
    artist: str = Field(..., min_length=1, max_length=200, examples=["Metallica"])
    title: str = Field(..., min_length=1, max_length=200, examples=["Master of Puppets"])
    tuning_id: str = Field(..., min_length=36, max_length=36, examples=[E_STANDARD_TUNING_ID])
    creator_id: str = Field(..., min_length=36, max_length=36, examples=[TEST_USER_ID_1])


class SongCreate(SongBase):
    pass


class SongResponse(SongBase):
    id: str
    # user_id: int add later

    model_config = ConfigDict(from_attributes=True)

from pydantic import BaseModel, ConfigDict, Field


class SongBase(BaseModel):
    artist: str = Field(..., min_length=1, max_length=200, examples=["Metallica"])
    title: str = Field(..., min_length=1, max_length=200, examples=["Master of Puppets"])
    tuning_id: str = Field(..., min_length=36, max_length=36)


class SongCreate(SongBase):
    pass


class SongResponse(SongBase):
    id: str = Field(..., min_length=36, max_length=36)
    creator_id: str = Field(..., min_length=36, max_length=36)

    model_config = ConfigDict(from_attributes=True)

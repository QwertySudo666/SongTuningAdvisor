from pydantic import BaseModel, Field

from seed.constants import E_STANDARD_TUNING_ID, TEST_USER_ID_1


class SongFilters(BaseModel):
    artist: str | None = Field(default=None, min_length=0, max_length=200, examples=["Metallica"])
    title: str | None = Field(default=None, min_length=0, max_length=200, examples=["Master of Puppets"])
    tuning_id: str | None = Field(default=None, min_length=36, max_length=36,
                                  examples=[E_STANDARD_TUNING_ID])
    user_id: str | None = Field(default=None, min_length=36, max_length=36,
                                examples=[TEST_USER_ID_1])
    exclude_user_id: str | None = Field(default=None, min_length=36, max_length=36,
                                        examples=[TEST_USER_ID_1])
from pydantic import BaseModel


class UserTuningStatsResponse(BaseModel):
    tuning_id: str
    tuning_name: str
    songs: int
    percent: int
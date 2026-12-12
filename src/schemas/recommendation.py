from enum import StrEnum

from pydantic import BaseModel, Field, model_validator

from schemas.note import Note
from schemas.tuning import TuningResponse


class Instrument(StrEnum):
    guitar = "guitar"
    bass = "bass"


class Feel(StrEnum):
    light = "light"
    medium = "medium"
    firm = "firm"


class RecommendationRequest(BaseModel):
    tuning_id: str | None = Field(default=None, min_length=36, max_length=36)
    tuning_name: str | None = Field(default=None, min_length=1, max_length=200)
    notes: list[Note] | None = Field(default=None, min_length=4, max_length=9)
    instrument: Instrument = Instrument.guitar
    feel: Feel = Feel.medium
    scale_length: float | None = Field(default=None, gt=15, lt=40)
    include_alternatives: bool = True

    @model_validator(mode="after")
    def exactly_one_tuning_source(self):
        if (self.tuning_id is None) == (self.notes is None):
            raise ValueError("Provide exactly one of 'tuning_id' or 'notes'")
        return self


class StringSetup(BaseModel):
    number: int
    note: Note
    gauge: float
    tension_lb: float
    target_tension_lb: float
    wound: bool


class ReadyMadeSet(BaseModel):
    name: str
    gauges: str
    total_tension_lb: float
    delta_lb: float


class ScaleOption(BaseModel):
    scale_length: float
    recommended: bool = False
    strings: list[StringSetup]
    total_tension_lb: float
    score: float
    warnings: list[str] = Field(default_factory=list)
    closest_sets: list[ReadyMadeSet] = Field(default_factory=list)


class RecommendationResponse(BaseModel):
    tuning_name: str
    instrument: Instrument
    feel: Feel
    options: list[ScaleOption]


class TuningRecommendation(BaseModel):
    tuning: TuningResponse
    recommendation: RecommendationResponse

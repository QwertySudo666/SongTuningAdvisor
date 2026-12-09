from pydantic import Field, BaseModel


class PaginationParams(BaseModel):
    size: int = Field(default=20, ge=1, le=100)
    page: int = Field(default=0, ge=0)

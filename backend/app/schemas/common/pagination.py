from pydantic import BaseModel, Field


class PaginationMeta(BaseModel):
    page: int
    limit: int
    total_records: int
    total_pages: int


class PaginationParams(BaseModel):
    page: int = Field(default=1, ge=1)
    limit: int = Field(default=10, ge=1, le=100)
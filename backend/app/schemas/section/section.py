from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class SectionCreateRequest(BaseModel):
    title: str = Field(..., max_length=255)
    description: str | None = None


class SectionUpdateRequest(BaseModel):
    title: str = Field(..., max_length=255)
    description: str | None = None


class SectionReorderItem(BaseModel):
    section_id: UUID
    sort_order: int = Field(..., ge=1)


class SectionReorderRequest(BaseModel):
    sections: list[SectionReorderItem]


class SectionResponse(BaseModel):
    section_id: UUID
    course_id: UUID
    title: str
    description: str | None
    sort_order: int

    model_config = ConfigDict(from_attributes=True)


class MessageResponse(BaseModel):
    message: str
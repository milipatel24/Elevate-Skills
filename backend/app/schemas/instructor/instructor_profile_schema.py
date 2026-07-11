from uuid import UUID

from pydantic import BaseModel, ConfigDict

from pydantic import (
    BaseModel,
    ConfigDict,
    field_validator,
)


class InstructorProfileUpdate(BaseModel):
    qualification: str | None = None
    expertise: str | None = None
    experience_years: int | None = None
    bio: str | None = None
    linkedin_url: str | None = None

    @field_validator("qualification", "expertise", "bio",)
    @classmethod
    def validate_non_empty_strings(cls, value: str | None) -> str | None:
        if value is not None and not value.strip():
            raise ValueError(
                "Field cannot be empty or contain only whitespace."
            )

        return value
    
    @field_validator("experience_years")
    @classmethod
    def validate_experience_years(cls, value: int | None) -> int | None:
        if value is not None and (
            value < 0 or value > 60
        ):
            raise ValueError(
                "Experience years must be between 0 and 60."
            )

        return value
    
    @field_validator("linkedin_url")
    @classmethod
    def validate_linkedin_url(
        cls,
        value: str | None,
    ) -> str | None:
        if value is not None and "linkedin.com" not in value:
            raise ValueError(
                "Please provide a valid LinkedIn URL."
            )

        return value


class InstructorProfileResponse(BaseModel):
    instructor_profile_id: UUID
    user_id: UUID

    qualification: str | None
    expertise: str | None
    experience_years: int | None
    bio: str | None
    linkedin_url: str | None

    model_config = ConfigDict(from_attributes=True)


class PublicInstructorProfileResponse(BaseModel):
    instructor_profile_id: UUID
    full_name: str
    profile_image: str | None
    qualification: str | None
    expertise: str | None
    experience_years: int | None
    bio: str | None
    linkedin_url: str | None

    model_config = ConfigDict(from_attributes=True)


class InstructorStatsResponse(BaseModel):
    total_courses: int
    total_students: int
    total_quizzes: int
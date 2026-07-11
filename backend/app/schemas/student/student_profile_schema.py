from uuid import UUID

from pydantic import BaseModel, ConfigDict

from pydantic import field_validator


class StudentProfileUpdate(BaseModel):
    education_level: str | None = None
    learning_goal: str | None = None
    preferred_language: str | None = None
    bio: str | None = None

    @field_validator("education_level", "learning_goal", "preferred_language", "bio")
    @classmethod
    def validate_non_empty_strings(
        cls,
        value: str | None,
    ) -> str | None:
        if value is not None and not value.strip():
            raise ValueError(
                "Field cannot be empty or contain only whitespace."
            )

        return value


class StudentProfileResponse(BaseModel):
    student_profile_id: UUID
    user_id: UUID
    education_level: str | None
    learning_goal: str | None
    preferred_language: str | None
    bio: str | None

    model_config = ConfigDict(from_attributes=True)
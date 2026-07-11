from datetime import date, datetime

from pydantic import BaseModel, ConfigDict


class UserListItemSchema(BaseModel):
    """Represent a single user row in the admin list."""

    model_config = ConfigDict(from_attributes=True)

    user_id: str
    full_name: str
    email: str
    phone: str | None = None
    profile_image: str | None = None
    gender: str | None = None
    date_of_birth: date | None = None
    account_status: str
    role: str
    created_at: datetime
    updated_at: datetime | None = None


class PaginationSchema(BaseModel):
    """Represent the pagination metadata for the admin list."""

    page: int
    limit: int
    total_records: int
    total_pages: int


class UserListDataSchema(BaseModel):
    """Group the users and pagination metadata together."""

    users: list[UserListItemSchema]
    pagination: PaginationSchema


class UserListResponseSchema(BaseModel):
    """Represent the admin users response payload."""

    success: bool
    message: str
    data: UserListDataSchema


class StudentProfileSchema(BaseModel):
    """Represent the student profile section in admin detail."""

    model_config = ConfigDict(from_attributes=True)

    education_level: str | None = None
    learning_goal: str | None = None
    preferred_language: str | None = None
    bio: str | None = None


class InstructorProfileSchema(BaseModel):
    """Represent the instructor profile section in admin detail."""

    model_config = ConfigDict(from_attributes=True)

    qualification: str | None = None
    expertise: str | None = None
    experience_years: int | None = None
    bio: str | None = None
    linkedin_url: str | None = None


class UserDetailSchema(UserListItemSchema):
    """Extend the list item with role-based profile data."""

    profile: StudentProfileSchema | InstructorProfileSchema | None = None


class UserDetailResponseSchema(BaseModel):
    """Represent the wrapped admin user detail response."""

    success: bool
    message: str
    data: UserDetailSchema
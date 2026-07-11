from uuid import UUID
from pydantic import BaseModel, EmailStr
from app.models.enums import AccountStatusEnum


class SignupUserData(BaseModel):
    user_id: UUID
    full_name: str
    email: str
    account_status: AccountStatusEnum
    role: str


class TokenResponse(BaseModel):
    success: bool
    message: str
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    data: SignupUserData


class SignupResponse(BaseModel):
    success: bool
    message: str
    data: SignupUserData


class MessageResponse(BaseModel):
    message: str
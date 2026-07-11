import re
from datetime import date

from pydantic import (
    BaseModel,
    EmailStr,
    field_validator,
)

from app.models.enums import (
    GenderEnum,
    SignupRoleEnum,
)


class RegisterRequest(BaseModel):
    full_name: str
    email: EmailStr
    password: str
    phone: str
    gender: GenderEnum
    date_of_birth: date
    role: SignupRoleEnum

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, value: str) -> str:
        value = value.strip()

        if not re.fullmatch(
            r"[A-Za-z ]+",
            value,
        ):
            raise ValueError(
                "Name should contain only alphabets and spaces."
            )

        return value

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        cleaned_phone = re.sub(
            r"[\s\-+]",
            "",
            value,
        )

        if not re.fullmatch(
            r"\d{10,15}",
            cleaned_phone,
        ):
            raise ValueError(
                "Phone number must contain 10 to 15 digits."
            )

        return cleaned_phone

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        password_pattern = (
            r"^(?=.*[a-z])"
            r"(?=.*[A-Z])"
            r"(?=.*\d)"
            r"(?=.*[@$!%*?&])"
            r"[A-Za-z\d@$!%*?&]{8,}$"
        )

        if not re.match(
            password_pattern,
            value,
        ):
            raise ValueError(
                "Password must contain uppercase, lowercase, "
                "number, special character and be at least 8 characters long."
            )

        return value
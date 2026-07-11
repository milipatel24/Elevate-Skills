from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class CertificateResponse(BaseModel):
    certificate_id: UUID
    enrollment_id: UUID
    student_id: UUID
    course_id: UUID
    certificate_code: str
    issued_at: datetime | None = None
    student_name: str
    course_title: str
    completion_date: datetime | None = None
    instructor_name: str | None = None


class CertificateVerificationResponse(BaseModel):
    valid: bool
    certificate_id: UUID | None = None
    certificate_code: str
    student_name: str | None = None
    course_title: str | None = None
    completion_date: datetime | None = None
    issued_at: datetime | None = None
    instructor_name: str | None = None

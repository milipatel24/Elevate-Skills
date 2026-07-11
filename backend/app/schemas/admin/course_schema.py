from pydantic import BaseModel


class RejectCourseSchema(BaseModel):
    """Request body for rejecting a course."""
    reason: str


class RequestChangesSchema(BaseModel):
    """Request body for requesting course changes."""
    feedback: str
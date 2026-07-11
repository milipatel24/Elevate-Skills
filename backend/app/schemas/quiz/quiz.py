from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

class QuizQuestionResponse(BaseModel):
    question_id: UUID
    question_text: str
    marks: int
    sort_order: int
    correct_answer: bool | None = None

    model_config = ConfigDict(from_attributes=True)

class QuizResponse(BaseModel):
    quiz_id: UUID
    title: str
    description: str | None = None
    total_marks: int
    passing_marks: int
    time_limit_minutes: int | None = None
    questions: list[QuizQuestionResponse]

    model_config = ConfigDict(from_attributes=True)

class QuizAttemptStartResponse(BaseModel):
    attempt_id: UUID
    quiz_id: UUID
    started_at: datetime | None = None
    time_limit_minutes: int | None = None

    model_config = ConfigDict(from_attributes=True)

class QuizAnswerSubmitItem(BaseModel):
    question_id: UUID
    given_answer: bool

class QuizSubmitRequest(BaseModel):
    answers: list[QuizAnswerSubmitItem]

class QuizAnswerResultResponse(BaseModel):
    question_id: UUID
    question_text: str
    given_answer: bool
    correct_answer: bool
    is_correct: bool
    marks_obtained: float

    model_config = ConfigDict(from_attributes=True)

class QuizAttemptResultResponse(BaseModel):
    attempt_id: UUID
    score: float
    total_marks: int
    passing_marks: int
    result_status: str
    answers: list[QuizAnswerResultResponse]

    model_config = ConfigDict(from_attributes=True)

class QuizAttemptListItemResponse(BaseModel):
    attempt_id: UUID
    started_at: datetime | None = None
    submitted_at: datetime | None = None
    score: float | None = None
    result_status: str | None = None
    is_best_attempt: bool

    model_config = ConfigDict(from_attributes=True)

from app.models.enums import QuizStatusEnum

class QuizCreateRequest(BaseModel):
    title: str
    description: str | None = None
    total_marks: int = Field(gt=0)
    passing_marks: int = Field(ge=0)
    time_limit_minutes: int | None = None

    @model_validator(mode='after')
    def check_marks(self):
        if self.passing_marks > self.total_marks:
            raise ValueError("Passing marks cannot exceed total marks.")
        return self

class QuizUpdateRequest(BaseModel):
    title: str | None = None
    description: str | None = None
    total_marks: int | None = Field(None, gt=0)
    passing_marks: int | None = Field(None, ge=0)
    time_limit_minutes: int | None = None

class QuizStatusUpdateRequest(BaseModel):
    status: QuizStatusEnum

class QuizQuestionCreateRequest(BaseModel):
    question_text: str
    correct_answer: bool
    marks: int = Field(gt=0)
    sort_order: int = Field(ge=1)

class QuizQuestionUpdateRequest(BaseModel):
    question_text: str | None = None
    correct_answer: bool | None = None
    marks: int | None = Field(None, gt=0)
    sort_order: int | None = Field(None, ge=1)

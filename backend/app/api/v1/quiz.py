from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.dependencies import require_roles
from app.models.enums import RoleNameEnum
from app.models.user import User
from app.services.quiz_service import QuizService
from app.schemas.quiz.quiz import QuizSubmitRequest
from app.utils.response import success_response

router = APIRouter(tags=["Student Quiz"])

@router.get("/student/enrollments/{enrollment_id}/quiz")
async def get_quiz(enrollment_id: UUID, current_user: User = Depends(require_roles(RoleNameEnum.STUDENT.value)), db: AsyncSession = Depends(get_db)):
    """Fetch the quiz for an enrollment."""
    data = await QuizService.get_quiz(db, enrollment_id, current_user.user_id)
    return success_response(message="Quiz fetched successfully", data=data.model_dump())


@router.post("/student/enrollments/{enrollment_id}/quiz/attempts", status_code=status.HTTP_201_CREATED)
async def start_attempt(enrollment_id: UUID, current_user: User = Depends(require_roles(RoleNameEnum.STUDENT.value)), db: AsyncSession = Depends(get_db)):
    """Start a new quiz attempt."""
    data = await QuizService.start_attempt(db, enrollment_id, current_user.user_id)
    return success_response(message="Quiz attempt started successfully", data=data.model_dump())


@router.post("/student/enrollments/{enrollment_id}/quiz/attempts/{attempt_id}/submit")
async def submit_attempt(enrollment_id: UUID, attempt_id: UUID, request: QuizSubmitRequest, current_user: User = Depends(require_roles(RoleNameEnum.STUDENT.value)), db: AsyncSession = Depends(get_db)):
    """Submit all answers for a quiz attempt."""
    data = await QuizService.submit_attempt(db, enrollment_id, attempt_id, current_user.user_id, request)
    return success_response(message="Quiz attempt submitted successfully", data=data.model_dump())


@router.get("/student/enrollments/{enrollment_id}/quiz/attempts")
async def get_attempts(enrollment_id: UUID, current_user: User = Depends(require_roles(RoleNameEnum.STUDENT.value)), db: AsyncSession = Depends(get_db)):
    """List all quiz attempts for an enrollment."""
    data = await QuizService.get_attempts(db, enrollment_id, current_user.user_id)
    return success_response(message="Quiz attempts fetched successfully", data=[item.model_dump() for item in data])


@router.get("/student/enrollments/{enrollment_id}/quiz/attempts/{attempt_id}")
async def get_attempt_result(enrollment_id: UUID, attempt_id: UUID, current_user: User = Depends(require_roles(RoleNameEnum.STUDENT.value)), db: AsyncSession = Depends(get_db)):
    """View the result of a specific submitted quiz attempt."""
    data = await QuizService.get_attempt_result(db, enrollment_id, attempt_id, current_user.user_id)
    return success_response(message="Quiz attempt result fetched successfully", data=data.model_dump())

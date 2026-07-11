from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.dependencies import require_roles
from app.models.enums import RoleNameEnum
from app.models.user import User
from app.services.quiz_service import QuizService
from app.schemas.quiz.quiz import (
    QuizCreateRequest,
    QuizUpdateRequest,
    QuizStatusUpdateRequest,
    QuizQuestionCreateRequest,
    QuizQuestionUpdateRequest,
)
from app.utils.response import success_response

router = APIRouter(tags=["Instructor Quiz"])

@router.get("/instructor/courses/{course_id}/quiz")
async def get_instructor_quiz(course_id: UUID, current_user: User = Depends(require_roles(RoleNameEnum.INSTRUCTOR.value)), db: AsyncSession = Depends(get_db)):
    data = await QuizService.get_instructor_quiz(db, course_id, current_user.user_id)
    return success_response(message="Quiz fetched successfully", data=data.model_dump())


@router.post("/instructor/courses/{course_id}/quiz", status_code=status.HTTP_201_CREATED)
async def create_quiz(course_id: UUID, request: QuizCreateRequest, current_user: User = Depends(require_roles(RoleNameEnum.INSTRUCTOR.value)), db: AsyncSession = Depends(get_db)):
    data = await QuizService.create_quiz(db, course_id, current_user.user_id, request)
    return success_response(message="Quiz created successfully", data=data.model_dump())


@router.put("/instructor/courses/{course_id}/quiz")
async def update_quiz(course_id: UUID, request: QuizUpdateRequest, current_user: User = Depends(require_roles(RoleNameEnum.INSTRUCTOR.value)), db: AsyncSession = Depends(get_db)):
    data = await QuizService.update_quiz(db, course_id, current_user.user_id, request)
    return success_response(message="Quiz updated successfully", data=data.model_dump())


@router.delete("/instructor/courses/{course_id}/quiz", status_code=status.HTTP_200_OK)
async def delete_quiz(course_id: UUID, current_user: User = Depends(require_roles(RoleNameEnum.INSTRUCTOR.value)), db: AsyncSession = Depends(get_db)):
    await QuizService.delete_quiz(db, course_id, current_user.user_id)
    return success_response(message="Quiz deleted successfully")


@router.patch("/instructor/courses/{course_id}/quiz/status")
async def update_quiz_status(course_id: UUID, request: QuizStatusUpdateRequest, current_user: User = Depends(require_roles(RoleNameEnum.INSTRUCTOR.value)), db: AsyncSession = Depends(get_db)):
    data = await QuizService.update_quiz_status(db, course_id, current_user.user_id, request)
    return success_response(message="Quiz status updated successfully", data=data.model_dump())


@router.get("/instructor/courses/{course_id}/quiz/questions")
async def get_questions(course_id: UUID, current_user: User = Depends(require_roles(RoleNameEnum.INSTRUCTOR.value)), db: AsyncSession = Depends(get_db)):
    data = await QuizService.get_questions(db, course_id, current_user.user_id)
    return success_response(message="Questions fetched successfully", data=[item.model_dump() for item in data])


@router.post("/instructor/courses/{course_id}/quiz/questions", status_code=status.HTTP_201_CREATED)
async def add_question(course_id: UUID, request: QuizQuestionCreateRequest, current_user: User = Depends(require_roles(RoleNameEnum.INSTRUCTOR.value)), db: AsyncSession = Depends(get_db)):
    data = await QuizService.add_question(db, course_id, current_user.user_id, request)
    return success_response(message="Question added successfully", data=data.model_dump())


@router.put("/instructor/courses/{course_id}/quiz/questions/{id}")
async def update_question(course_id: UUID, id: UUID, request: QuizQuestionUpdateRequest, current_user: User = Depends(require_roles(RoleNameEnum.INSTRUCTOR.value)), db: AsyncSession = Depends(get_db)):
    data = await QuizService.update_question(db, course_id, id, current_user.user_id, request)
    return success_response(message="Question updated successfully", data=data.model_dump())


@router.delete("/instructor/courses/{course_id}/quiz/questions/{id}", status_code=status.HTTP_200_OK)
async def delete_question(course_id: UUID, id: UUID, current_user: User = Depends(require_roles(RoleNameEnum.INSTRUCTOR.value)), db: AsyncSession = Depends(get_db)):
    await QuizService.delete_question(db, course_id, id, current_user.user_id)
    return success_response(message="Question deleted successfully")

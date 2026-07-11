from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import QuizStatusEnum, QuizResultStatusEnum
from app.models.quiz import Quiz
from app.models.quiz_attempt import QuizAttempt
from app.models.quiz_answer import QuizAnswer
from app.models.quiz_question import QuizQuestion
from app.repositories.enrollment_repository import EnrollmentRepository
from app.repositories.quiz_repository import QuizRepository
from app.repositories.quiz_attempt_repository import QuizAttemptRepository
from app.repositories.quiz_question_repository import QuizQuestionRepository
from app.repositories.instructor_profile_repository import InstructorProfileRepository
from app.repositories.course_repository import CourseRepository
from app.services.certificate_service import CertificateService
from app.schemas.quiz.quiz import (
    QuizResponse,
    QuizQuestionResponse,
    QuizAttemptStartResponse,
    QuizSubmitRequest,
    QuizAttemptResultResponse,
    QuizAnswerResultResponse,
    QuizAttemptListItemResponse,
    QuizCreateRequest,
    QuizUpdateRequest,
    QuizStatusUpdateRequest,
    QuizQuestionCreateRequest,
    QuizQuestionUpdateRequest,
)


class QuizService:

    # instructor logic

    @staticmethod
    async def _verify_instructor_course_ownership(db: AsyncSession, course_id: UUID, user_id: UUID) -> UUID:
        """Verify that the user is an instructor and owns the course."""
        instructor = await InstructorProfileRepository.get_by_user_id(db, user_id)
        if not instructor:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Instructor profile not found.")
            
        course = await CourseRepository.get_by_id(db, course_id)
        if not course or course.instructor_id != instructor.instructor_profile_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have permission to manage this course.")
            
        return instructor.instructor_profile_id

    @staticmethod
    async def create_quiz(db: AsyncSession, course_id: UUID, user_id: UUID, request: QuizCreateRequest) -> QuizResponse:
        """Create a new draft quiz for a course."""
        instructor_id = await QuizService._verify_instructor_course_ownership(db, course_id, user_id)
        
        existing = await QuizRepository.get_by_course_id(db, course_id)
        if existing:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="A quiz already exists for this course.")

        if request.total_marks <= 0:
            raise HTTPException(status_code=400, detail="Total marks must be greater than zero.")
        if request.passing_marks <= 0:
            raise HTTPException(status_code=400, detail="Passing marks must be greater than zero.")
        if request.time_limit_minutes is not None and request.time_limit_minutes <= 0:
            raise HTTPException(status_code=400, detail="Time limit must be greater than zero.")
        if request.passing_marks > request.total_marks:
            raise HTTPException(status_code=400, detail="Passing marks cannot exceed total marks.")

        quiz = Quiz(
            course_id=course_id,
            title=request.title,
            description=request.description,
            total_marks=request.total_marks,
            passing_marks=request.passing_marks,
            time_limit_minutes=request.time_limit_minutes,
            status=QuizStatusEnum.DRAFT,
            created_by=instructor_id
        )
        quiz = await QuizRepository.create(db, quiz)
        
        return QuizResponse(
            quiz_id=quiz.quiz_id,
            title=quiz.title,
            description=quiz.description,
            total_marks=quiz.total_marks,
            passing_marks=quiz.passing_marks,
            time_limit_minutes=quiz.time_limit_minutes,
            questions=[]
        )

    @staticmethod
    async def get_instructor_quiz(db: AsyncSession, course_id: UUID, user_id: UUID) -> QuizResponse:
        """Get the quiz details for a specific course."""
        await QuizService._verify_instructor_course_ownership(db, course_id, user_id)
        
        quiz = await QuizRepository.get_by_course_id(db, course_id)
        if not quiz:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Quiz not found for this course.")
            
        return QuizService._build_quiz_response(quiz, is_instructor=True)

    @staticmethod
    async def update_quiz(db: AsyncSession, course_id: UUID, user_id: UUID, request: QuizUpdateRequest) -> QuizResponse:
        """Update quiz details. Only allowed if no students have attempted it and it's not published."""
        instructor_id = await QuizService._verify_instructor_course_ownership(db, course_id, user_id)
        
        quiz = await QuizRepository.get_by_course_id(db, course_id)
        if not quiz:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Quiz not found for this course.")

        has_attempts = await QuizAttemptRepository.has_any_attempt(db, quiz.quiz_id)
        if has_attempts:
            raise HTTPException(status_code=400, detail="Quiz cannot be modified because students have already attempted it.")
            
        if quiz.status == QuizStatusEnum.PUBLISHED:
            raise HTTPException(status_code=400, detail="Published quizzes cannot be modified.")

        if request.total_marks is not None and request.total_marks <= 0:
            raise HTTPException(status_code=400, detail="Total marks must be greater than zero.")
        if request.passing_marks is not None and request.passing_marks <= 0:
            raise HTTPException(status_code=400, detail="Passing marks must be greater than zero.")
        if request.time_limit_minutes is not None and request.time_limit_minutes <= 0:
            raise HTTPException(status_code=400, detail="Time limit must be greater than zero.")

        effective_total = request.total_marks if request.total_marks is not None else quiz.total_marks
        effective_passing = request.passing_marks if request.passing_marks is not None else quiz.passing_marks

        if effective_passing > effective_total:
            raise HTTPException(status_code=400, detail="Passing marks cannot exceed total marks.")

        # update fields
        if request.title is not None: quiz.title = request.title
        if request.description is not None: quiz.description = request.description
        if request.total_marks is not None: quiz.total_marks = request.total_marks
        if request.passing_marks is not None: quiz.passing_marks = request.passing_marks
        if request.time_limit_minutes is not None: quiz.time_limit_minutes = request.time_limit_minutes
        
        # Cache questions before update/refresh expires the relationship
        cached_questions = list(quiz.questions)

        quiz.updated_by = instructor_id
        quiz = await QuizRepository.update(db, quiz)
        
        # Filter and sort cached questions
        active_questions = sorted(
            [q for q in cached_questions if not getattr(q, "is_deleted", False)],
            key=lambda q: q.sort_order
        )

        return QuizResponse(
            quiz_id=quiz.quiz_id,
            title=quiz.title,
            description=quiz.description,
            total_marks=quiz.total_marks,
            passing_marks=quiz.passing_marks,
            time_limit_minutes=quiz.time_limit_minutes,
            questions=[QuizService._build_question_response(q, is_instructor=True) for q in active_questions]
        )

    @staticmethod
    async def delete_quiz(db: AsyncSession, course_id: UUID, user_id: UUID):
        """Delete a quiz. Only allowed if there are no student attempts."""
        instructor_id = await QuizService._verify_instructor_course_ownership(db, course_id, user_id)
        
        quiz = await QuizRepository.get_by_course_id(db, course_id)
        if not quiz:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Quiz not found for this course.")
            
        has_attempts = await QuizAttemptRepository.has_any_attempt(db, quiz.quiz_id)
        if has_attempts:
            raise HTTPException(status_code=400, detail="Quiz cannot be modified because students have already attempted it.")
            
        quiz.updated_by = instructor_id
        await QuizRepository.delete(db, quiz)

    @staticmethod
    async def update_quiz_status(db: AsyncSession, course_id: UUID, user_id: UUID, request: QuizStatusUpdateRequest) -> QuizResponse:
        """Update the quiz status (e.g., publish it). Validates marks and questions before publishing."""
        instructor_id = await QuizService._verify_instructor_course_ownership(db, course_id, user_id)
        
        quiz = await QuizRepository.get_by_course_id(db, course_id)
        if not quiz:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Quiz not found for this course.")
            
        if request.status == QuizStatusEnum.PUBLISHED:
            # validation for publish: must have questions
            active_questions = [q for q in quiz.questions if not getattr(q, "is_deleted", False)]
            if not active_questions:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot publish a quiz without questions.")

            if quiz.passing_marks > quiz.total_marks:
                raise HTTPException(status_code=400, detail="Passing marks cannot exceed total marks.")
                
            total_question_marks = sum(q.marks for q in active_questions)
            if total_question_marks != quiz.total_marks:
                raise HTTPException(status_code=400, detail="Quiz total marks must equal the sum of all question marks.")

        # Cache questions before update/refresh expires the relationship
        cached_questions = list(quiz.questions)
        
        quiz.status = request.status
        quiz.updated_by = instructor_id
        quiz = await QuizRepository.update(db, quiz)
        
        # Filter and sort cached questions
        active_questions = sorted(
            [q for q in cached_questions if not getattr(q, "is_deleted", False)],
            key=lambda q: q.sort_order
        )

        return QuizResponse(
            quiz_id=quiz.quiz_id,
            title=quiz.title,
            description=quiz.description,
            total_marks=quiz.total_marks,
            passing_marks=quiz.passing_marks,
            time_limit_minutes=quiz.time_limit_minutes,
            questions=[QuizService._build_question_response(q, is_instructor=True) for q in active_questions]
        )

    @staticmethod
    async def get_questions(db: AsyncSession, course_id: UUID, user_id: UUID) -> list[QuizQuestionResponse]:
        """Get all active questions for a quiz."""
        await QuizService._verify_instructor_course_ownership(db, course_id, user_id)
        quiz = await QuizRepository.get_by_course_id(db, course_id)
        if not quiz:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Quiz not found.")
            
        return [QuizService._build_question_response(q, is_instructor=True) for q in quiz.questions if not getattr(q, "is_deleted", False)]

    @staticmethod
    async def add_question(db: AsyncSession, course_id: UUID, user_id: UUID, request: QuizQuestionCreateRequest) -> QuizQuestionResponse:
        """Add a new question to an unpublished quiz."""
        instructor_id = await QuizService._verify_instructor_course_ownership(db, course_id, user_id)
        quiz = await QuizRepository.get_by_course_id(db, course_id)
        if not quiz:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Quiz not found.")

        if request.marks <= 0 or request.sort_order <= 0:
            raise HTTPException(status_code=400, detail="Marks and sort order must be greater than zero.")
            
        has_attempts = await QuizAttemptRepository.has_any_attempt(db, quiz.quiz_id)
        if has_attempts:
            raise HTTPException(status_code=400, detail="Quiz cannot be modified because students have already attempted it.")
            
        if quiz.status == QuizStatusEnum.PUBLISHED:
            raise HTTPException(status_code=400, detail="Published quizzes cannot be modified.")

        active_questions = [q for q in quiz.questions if not getattr(q, "is_deleted", False)]
        if any(q.sort_order == request.sort_order for q in active_questions):
            raise HTTPException(status_code=400, detail="Question sort order already exists.")
            
        question = QuizQuestion(
            quiz_id=quiz.quiz_id,
            question_text=request.question_text,
            correct_answer=request.correct_answer,
            marks=request.marks,
            sort_order=request.sort_order,
            created_by=instructor_id
        )
        question = await QuizQuestionRepository.create(db, question)
        return QuizService._build_question_response(question, is_instructor=True)

    @staticmethod
    async def update_question(db: AsyncSession, course_id: UUID, question_id: UUID, user_id: UUID, request: QuizQuestionUpdateRequest) -> QuizQuestionResponse:
        """Update an existing question in an unpublished quiz."""
        instructor_id = await QuizService._verify_instructor_course_ownership(db, course_id, user_id)
        quiz = await QuizRepository.get_by_course_id(db, course_id)
        if not quiz:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Quiz not found.")

        if (request.marks is not None and request.marks <= 0) or (request.sort_order is not None and request.sort_order <= 0):
            raise HTTPException(status_code=400, detail="Marks and sort order must be greater than zero.")
            
        has_attempts = await QuizAttemptRepository.has_any_attempt(db, quiz.quiz_id)
        if has_attempts:
            raise HTTPException(status_code=400, detail="Quiz cannot be modified because students have already attempted it.")
            
        if quiz.status == QuizStatusEnum.PUBLISHED:
            raise HTTPException(status_code=400, detail="Published quizzes cannot be modified.")
            
        question = await QuizQuestionRepository.get_by_id(db, question_id)
        if not question or question.quiz_id != quiz.quiz_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found in this quiz.")
            
        if request.sort_order is not None:
            active_questions = [q for q in quiz.questions if not getattr(q, "is_deleted", False) and q.question_id != question_id]
            if any(q.sort_order == request.sort_order for q in active_questions):
                raise HTTPException(status_code=400, detail="Question sort order already exists.")

        if request.question_text is not None: question.question_text = request.question_text
        if request.correct_answer is not None: question.correct_answer = request.correct_answer
        if request.marks is not None: question.marks = request.marks
        if request.sort_order is not None: question.sort_order = request.sort_order
        
        question.updated_by = instructor_id
        question = await QuizQuestionRepository.update(db, question)
        return QuizService._build_question_response(question, is_instructor=True)

    @staticmethod
    async def delete_question(db: AsyncSession, course_id: UUID, question_id: UUID, user_id: UUID):
        """Delete a question from an unpublished quiz."""
        instructor_id = await QuizService._verify_instructor_course_ownership(db, course_id, user_id)
        quiz = await QuizRepository.get_by_course_id(db, course_id)
        if not quiz:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Quiz not found.")
            
        has_attempts = await QuizAttemptRepository.has_any_attempt(db, quiz.quiz_id)
        if has_attempts:
            raise HTTPException(status_code=400, detail="Quiz cannot be modified because students have already attempted it.")
            
        if quiz.status == QuizStatusEnum.PUBLISHED:
            raise HTTPException(status_code=400, detail="Published quizzes cannot be modified.")
            
        question = await QuizQuestionRepository.get_by_id(db, question_id)
        if not question or question.quiz_id != quiz.quiz_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found in this quiz.")
            
        question.updated_by = instructor_id
        await QuizQuestionRepository.delete(db, question)

    @staticmethod
    def _build_quiz_response(quiz: Quiz, is_instructor: bool = False) -> QuizResponse:
        questions = sorted(
            [q for q in quiz.questions if not getattr(q, "is_deleted", False)],
            key=lambda q: q.sort_order
        ) if quiz.questions else []
        return QuizResponse(
            quiz_id=quiz.quiz_id,
            title=quiz.title,
            description=quiz.description,
            total_marks=quiz.total_marks,
            passing_marks=quiz.passing_marks,
            time_limit_minutes=quiz.time_limit_minutes,
            questions=[QuizService._build_question_response(q, is_instructor) for q in questions]
        )

    @staticmethod
    def _build_question_response(q: QuizQuestion, is_instructor: bool = False) -> QuizQuestionResponse:
        return QuizQuestionResponse(
            question_id=q.question_id,
            question_text=q.question_text,
            marks=q.marks,
            sort_order=q.sort_order,
            correct_answer=q.correct_answer if is_instructor else None
        )

    # student logic

    @staticmethod
    async def _verify_enrollment(db: AsyncSession, enrollment_id: UUID, user_id: UUID) -> tuple[UUID, UUID]:
        """Resolve student profile and verify enrollment."""
        student_profile_id = await EnrollmentRepository.get_student_profile_id(db, user_id)
        if not student_profile_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Student profile not found."
            )

        enrollment = await EnrollmentRepository.get_enrollment_by_id(db, enrollment_id, student_profile_id)
        if not enrollment:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You must be enrolled in this course to access the quiz."
            )

        return student_profile_id, enrollment.course_id

    @staticmethod
    async def _fetch_published_quiz(db: AsyncSession, course_id: UUID):
        """Fetch the quiz for a course and verify it is published."""
        quiz = await QuizRepository.get_by_course_id(db, course_id)
        if not quiz or quiz.status != QuizStatusEnum.PUBLISHED:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Quiz not found for this course."
            )
        return quiz

    @staticmethod
    async def get_quiz(db: AsyncSession, enrollment_id: UUID, user_id: UUID) -> QuizResponse:
        """Get the published quiz details for an enrolled student."""
        _, course_id = await QuizService._verify_enrollment(db, enrollment_id, user_id)
        quiz = await QuizService._fetch_published_quiz(db, course_id)
        return QuizService._build_quiz_response(quiz)

    @staticmethod
    async def start_attempt(db: AsyncSession, enrollment_id: UUID, user_id: UUID) -> QuizAttemptStartResponse:
        """Start a new quiz attempt for an enrolled student."""
        student_profile_id, course_id = await QuizService._verify_enrollment(db, enrollment_id, user_id)
        quiz = await QuizService._fetch_published_quiz(db, course_id)

        attempt = QuizAttempt(
            quiz_id=quiz.quiz_id,
            student_id=student_profile_id,
            enrollment_id=enrollment_id,
            started_at=datetime.now(timezone.utc),
            submitted_at=None,
            score=None,
            result_status=None,
            created_by=student_profile_id,
        )
        
        attempt = await QuizAttemptRepository.create(db, attempt)

        return QuizAttemptStartResponse(
            attempt_id=attempt.attempt_id,
            quiz_id=quiz.quiz_id,
            started_at=attempt.started_at,
            time_limit_minutes=quiz.time_limit_minutes
        )

    @staticmethod
    async def _verify_attempt_ownership(db: AsyncSession, attempt_id: UUID, user_id: UUID):
        student_profile_id = await EnrollmentRepository.get_student_profile_id(db, user_id)
        if not student_profile_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Quiz attempt not found."
            )

        attempt = await QuizAttemptRepository.get_by_id(db, attempt_id)
        if not attempt or attempt.student_id != student_profile_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Quiz attempt not found."
            )
            
        return attempt, student_profile_id

    @staticmethod
    async def submit_attempt(db: AsyncSession, enrollment_id: UUID, attempt_id: UUID, user_id: UUID, request: QuizSubmitRequest) -> QuizAttemptResultResponse:
        """Submit a quiz attempt and calculate the final score."""
        # verify enrollment just to ensure they still have access
        await QuizService._verify_enrollment(db, enrollment_id, user_id)
        
        attempt, student_profile_id = await QuizService._verify_attempt_ownership(db, attempt_id, user_id)
        
        if attempt.enrollment_id != enrollment_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Attempt does not belong to this enrollment."
            )

        if attempt.submitted_at is not None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This quiz attempt has already been submitted."
            )

        # Get all questions for the quiz
        quiz = attempt.quiz
        if quiz.time_limit_minutes is not None:
            from datetime import timedelta
            deadline = attempt.started_at + timedelta(minutes=quiz.time_limit_minutes)
            if datetime.now(timezone.utc) > deadline:
                raise HTTPException(status_code=400, detail="Quiz time has expired.")

        questions = {q.question_id: q for q in quiz.questions if not getattr(q, "is_deleted", False)}

        # Validate submitted questions
        submitted_answers = {a.question_id: a for a in request.answers}
        
        if any(qid not in questions for qid in submitted_answers.keys()):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="One or more answers reference questions that do not belong to this quiz."
            )
            
        if len(submitted_answers) != len(questions):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="All questions must be answered before submitting."
            )

        total_score = 0.0
        quiz_answers = []
        answer_responses = []

        # Process answers and score them using the correct sorted order for the response
        sorted_questions = sorted(questions.values(), key=lambda q: q.sort_order)
        for question in sorted_questions:
            given_answer = submitted_answers[question.question_id].given_answer
            is_correct = (given_answer == question.correct_answer)
            marks_obtained = float(question.marks) if is_correct else 0.0
            total_score += marks_obtained

            # Create DB model
            answer = QuizAnswer(
                attempt_id=attempt.attempt_id,
                question_id=question.question_id,
                given_answer=given_answer,
                is_correct=is_correct,
                marks_obtained=marks_obtained,
                created_by=student_profile_id,
            )
            quiz_answers.append(answer)

            # Build response item
            answer_responses.append(QuizAnswerResultResponse(
                question_id=question.question_id,
                question_text=question.question_text,
                given_answer=given_answer,
                correct_answer=question.correct_answer,
                is_correct=is_correct,
                marks_obtained=marks_obtained
            ))

        attempt.score = total_score
        
        if total_score >= quiz.passing_marks:
            attempt.result_status = QuizResultStatusEnum.PASSED
        else:
            attempt.result_status = QuizResultStatusEnum.FAILED
            
        attempt.submitted_at = datetime.now(timezone.utc)
        
        # Save attempt and all answers in one transaction
        attempt = await QuizAttemptRepository.submit_attempt(db, attempt, quiz_answers)
        if attempt.result_status == QuizResultStatusEnum.PASSED:
            await CertificateService.issue_for_enrollment_if_eligible(
                db,
                enrollment_id,
                student_profile_id,
            )

        return QuizAttemptResultResponse(
            attempt_id=attempt.attempt_id,
            score=float(attempt.score) if attempt.score is not None else 0.0,
            total_marks=quiz.total_marks,
            passing_marks=quiz.passing_marks,
            result_status=attempt.result_status.value if attempt.result_status else "",
            answers=answer_responses
        )

    @staticmethod
    async def get_attempt_result(db: AsyncSession, enrollment_id: UUID, attempt_id: UUID, user_id: UUID) -> QuizAttemptResultResponse:
        """Get the result and detailed answers for a submitted attempt."""
        await QuizService._verify_enrollment(db, enrollment_id, user_id)
        
        attempt, _ = await QuizService._verify_attempt_ownership(db, attempt_id, user_id)
        
        if attempt.enrollment_id != enrollment_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Attempt does not belong to this enrollment."
            )

        if attempt.submitted_at is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This quiz attempt has not been submitted yet."
            )

        quiz = attempt.quiz
        answer_responses = []
        
        # Build answer responses, sorting by question sort_order
        answers = sorted(attempt.answers, key=lambda a: a.question.sort_order if a.question else 0)
        
        for answer in answers:
            question = answer.question
            answer_responses.append(QuizAnswerResultResponse(
                question_id=answer.question_id,
                question_text=question.question_text if question else "",
                given_answer=answer.given_answer,
                correct_answer=question.correct_answer if question else False,
                is_correct=answer.is_correct,
                marks_obtained=float(answer.marks_obtained) if answer.marks_obtained is not None else 0.0
            ))

        return QuizAttemptResultResponse(
            attempt_id=attempt.attempt_id,
            score=float(attempt.score) if attempt.score is not None else 0.0,
            total_marks=quiz.total_marks,
            passing_marks=quiz.passing_marks,
            result_status=attempt.result_status.value if attempt.result_status else "",
            answers=answer_responses
        )

    @staticmethod
    async def get_attempts(db: AsyncSession, enrollment_id: UUID, user_id: UUID) -> list[QuizAttemptListItemResponse]:
        """Get a list of all quiz attempts for a student in a course, highlighting their best attempt."""
        student_profile_id, course_id = await QuizService._verify_enrollment(db, enrollment_id, user_id)
        quiz = await QuizService._fetch_published_quiz(db, course_id)

        attempts = await QuizAttemptRepository.get_all_for_student_quiz(db, student_profile_id, quiz.quiz_id)
        
        attempts = [a for a in attempts if a.enrollment_id == enrollment_id]

        # Find highest score among submitted attempts
        best_score = -1.0
        best_attempt_id = None
        latest_submission = None
        for attempt in attempts:
            if attempt.submitted_at is not None and attempt.score is not None:
                score_val = float(attempt.score)
                if score_val > best_score:
                    best_score = score_val
                    best_attempt_id = attempt.attempt_id
                    latest_submission = attempt.submitted_at
                elif score_val == best_score:
                    if latest_submission is None or attempt.submitted_at > latest_submission:
                        best_attempt_id = attempt.attempt_id
                        latest_submission = attempt.submitted_at

        response = []
        for attempt in attempts:
            response.append(QuizAttemptListItemResponse(
                attempt_id=attempt.attempt_id,
                started_at=attempt.started_at,
                submitted_at=attempt.submitted_at,
                score=float(attempt.score) if attempt.score is not None else None,
                result_status=attempt.result_status.value if attempt.result_status else None,
                is_best_attempt=(attempt.attempt_id == best_attempt_id) if best_attempt_id is not None else False
            ))

        return response

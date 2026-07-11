from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from secrets import token_urlsafe
from uuid import UUID

from fastapi import HTTPException, status
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, letter
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfgen import canvas
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import APP_NAME
from app.models.certificate import Certificate
from app.models.enrollment import Enrollment
from app.models.enums import EnrollmentStatusEnum, QuizResultStatusEnum, QuizStatusEnum
from app.models.quiz_attempt import QuizAttempt
from app.repositories.certificate_repository import CertificateRepository
from app.schemas.certificate import CertificateResponse, CertificateVerificationResponse


class CertificateService:
    @staticmethod
    async def get_student_certificates(
        db: AsyncSession,
        user_id: UUID,
    ) -> list[CertificateResponse]:
        student_id = await CertificateService._get_student_profile_id(db, user_id)
        enrollments = await CertificateRepository.get_student_enrollments(db, student_id)

        certificates = []
        for enrollment in enrollments:
            if await CertificateService._is_eligible(db, enrollment):
                certificate = await CertificateService._get_or_create_certificate(
                    db,
                    enrollment,
                    student_id,
                )
                certificate.student = enrollment.student
                certificate.course = enrollment.course
                certificate.enrollment = enrollment
                certificates.append(CertificateService._build_response(certificate))

        return certificates

    @staticmethod
    async def generate_student_certificate_pdf(
        db: AsyncSession,
        certificate_id: UUID,
        user_id: UUID,
    ) -> tuple[bytes, str]:
        student_id = await CertificateService._get_student_profile_id(db, user_id)
        certificate = await CertificateRepository.get_certificate_by_id(db, certificate_id)

        if not certificate or certificate.student_id != student_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Certificate not found.",
            )

        await CertificateService._validate_eligibility(db, certificate.enrollment)
        pdf_bytes = await CertificateService._generate_pdf(db, certificate)
        filename = f"certificate-{certificate.certificate_code}.pdf"
        return pdf_bytes, filename

    @staticmethod
    async def verify_certificate(
        db: AsyncSession,
        certificate_code: str,
    ) -> CertificateVerificationResponse:
        certificate = await CertificateRepository.get_certificate_by_code(db, certificate_code)
        if not certificate:
            return CertificateVerificationResponse(
                valid=False,
                certificate_code=certificate_code,
            )

        return CertificateVerificationResponse(
            valid=True,
            certificate_id=certificate.certificate_id,
            certificate_code=certificate.certificate_code,
            student_name=CertificateService._student_name(certificate),
            course_title=certificate.course.title,
            completion_date=certificate.enrollment.completed_at,
            issued_at=certificate.issued_at,
            instructor_name=CertificateService._instructor_name(certificate),
        )

    @staticmethod
    async def issue_for_enrollment_if_eligible(
        db: AsyncSession,
        enrollment_id: UUID,
        student_id: UUID,
    ) -> CertificateResponse | None:
        enrollment = await CertificateRepository.get_student_enrollment_by_id(
            db,
            enrollment_id,
            student_id,
        )
        if not enrollment or not await CertificateService._is_eligible(db, enrollment):
            return None

        certificate = await CertificateService._get_or_create_certificate(
            db,
            enrollment,
            student_id,
        )
        certificate.student = enrollment.student
        certificate.course = enrollment.course
        certificate.enrollment = enrollment
        return CertificateService._build_response(certificate)

    @staticmethod
    async def _get_student_profile_id(db: AsyncSession, user_id: UUID) -> UUID:
        student_id = await CertificateRepository.get_student_profile_id(db, user_id)
        if not student_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Student profile not found.",
            )
        return student_id

    @staticmethod
    async def _get_or_create_certificate(
        db: AsyncSession,
        enrollment: Enrollment,
        student_id: UUID,
    ) -> Certificate:
        existing = enrollment.certificate or await CertificateRepository.get_certificate_by_student_and_course(
            db,
            student_id,
            enrollment.course_id,
        )
        if existing:
            return existing

        for _ in range(5):
            certificate = Certificate(
                enrollment_id=enrollment.enrollment_id,
                student_id=student_id,
                course_id=enrollment.course_id,
                certificate_code=await CertificateService._generate_unique_code(db),
                issued_at=datetime.now(timezone.utc),
                created_by=student_id,
            )
            try:
                return await CertificateRepository.create(db, certificate)
            except IntegrityError:
                await db.rollback()
                existing = await CertificateRepository.get_certificate_by_student_and_course(
                    db,
                    student_id,
                    enrollment.course_id,
                )
                if existing:
                    return existing

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not create a unique certificate. Please try again.",
        )

    @staticmethod
    async def _generate_unique_code(db: AsyncSession) -> str:
        for _ in range(10):
            code = token_urlsafe(12).replace("-", "").replace("_", "").upper()[:16]
            existing = await CertificateRepository.get_certificate_by_code(db, code)
            if not existing:
                return code

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not generate a certificate verification code.",
        )

    @staticmethod
    async def _validate_eligibility(db: AsyncSession, enrollment: Enrollment) -> None:
        if not CertificateService._course_completed(enrollment):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Certificate is not available until the course is completed.",
            )

        quiz = enrollment.course.quiz if enrollment.course else None
        if not quiz or quiz.status != QuizStatusEnum.PUBLISHED:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Certificate is not available because the course quiz is not published.",
            )

        attempts = await CertificateRepository.get_quiz_attempts(
            db,
            enrollment.student_id,
            quiz.quiz_id,
        )
        if not CertificateService._has_passing_attempt(attempts, quiz.passing_marks):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Certificate is not available until the course quiz is passed.",
            )

    @staticmethod
    async def _is_eligible(db: AsyncSession, enrollment: Enrollment) -> bool:
        try:
            await CertificateService._validate_eligibility(db, enrollment)
            return True
        except HTTPException:
            return False

    @staticmethod
    def _course_completed(enrollment: Enrollment) -> bool:
        if enrollment.enrollment_status == EnrollmentStatusEnum.COMPLETED:
            return True
        if enrollment.completed_at is not None:
            return True
        if enrollment.progress_percentage is not None and float(enrollment.progress_percentage) >= 100:
            return True

        lessons = []
        if enrollment.course:
            for section in enrollment.course.sections:
                if getattr(section, "is_deleted", False):
                    continue
                lessons.extend(
                    lesson
                    for lesson in section.lessons
                    if not getattr(lesson, "is_deleted", False)
                )

        if not lessons:
            return False

        completed_lesson_ids = {
            progress.lesson_id
            for progress in enrollment.lesson_progress
            if not getattr(progress, "is_deleted", False)
            and getattr(progress.status, "value", progress.status) == "completed"
        }
        return all(lesson.lesson_id in completed_lesson_ids for lesson in lessons)

    @staticmethod
    def _has_passing_attempt(attempts: list[QuizAttempt], passing_marks: int) -> bool:
        return any(
            attempt.result_status == QuizResultStatusEnum.PASSED
            or (attempt.score is not None and float(attempt.score) >= passing_marks)
            for attempt in attempts
        )

    @staticmethod
    def _build_response(certificate: Certificate) -> CertificateResponse:
        return CertificateResponse(
            certificate_id=certificate.certificate_id,
            enrollment_id=certificate.enrollment_id,
            student_id=certificate.student_id,
            course_id=certificate.course_id,
            certificate_code=certificate.certificate_code,
            issued_at=certificate.issued_at,
            student_name=CertificateService._student_name(certificate),
            course_title=certificate.course.title,
            completion_date=certificate.enrollment.completed_at,
            instructor_name=CertificateService._instructor_name(certificate),
        )

    @staticmethod
    def _student_name(certificate: Certificate) -> str:
        user = certificate.student.user if certificate.student else None
        return user.full_name if user else "Student"

    @staticmethod
    def _instructor_name(certificate: Certificate) -> str | None:
        instructor = certificate.course.instructor if certificate.course else None
        user = instructor.user if instructor else None
        return user.full_name if user else None

    @staticmethod
    async def _platform_logo_path(db: AsyncSession) -> str | None:
        for key in ("platform_logo_path", "platform_logo", "logo_path", "logo_url"):
            setting = await CertificateRepository.get_platform_setting(db, key)
            if not setting:
                continue
            value = setting.setting_value
            if value.startswith(("http://", "https://")):
                continue
            path = Path(value)
            if not path.is_absolute():
                path = Path.cwd() / value
            if path.exists():
                return str(path)
        return None

    @staticmethod
    async def _generate_pdf(db: AsyncSession, certificate: Certificate) -> bytes:
        buffer = BytesIO()
        pdf = canvas.Canvas(buffer, pagesize=landscape(letter))
        width, height = landscape(letter)

        student_name = CertificateService._student_name(certificate)
        instructor_name = CertificateService._instructor_name(certificate) or "N/A"
        completion_date = CertificateService._format_date(certificate.enrollment.completed_at)
        issued_at = CertificateService._format_date(certificate.issued_at or certificate.created_at)
        course_title = certificate.course.title
        certificate_id = str(certificate.certificate_id)
        verification_code = certificate.certificate_code

        CertificateService._draw_certificate_background(pdf, width, height)

        CertificateService._draw_centered_fitted_text(
            pdf,
            "Certificate of Completion",
            y=455,
            font_name="Times-Bold",
            max_font_size=38,
            min_font_size=30,
            max_width=650,
            color=colors.HexColor("#182033"),
        )

        pdf.setFillColor(colors.black)
        pdf.setFont("Times-Italic", 17)
        pdf.drawCentredString(width / 2, 414, "This certifies that")

        CertificateService._draw_centered_fitted_text(
            pdf,
            student_name,
            y=365,
            font_name="Helvetica-Bold",
            max_font_size=27,
            min_font_size=19,
            max_width=540,
            color=colors.HexColor("#171717"),
        )

        pdf.setFillColor(colors.HexColor("#111111"))
        pdf.setFont("Helvetica", 14)
        pdf.drawCentredString(width / 2, 335, "has successfully completed the course")

        CertificateService._draw_centered_fitted_text(
            pdf,
            course_title,
            y=285,
            font_name="Times-Bold",
            max_font_size=32,
            min_font_size=22,
            max_width=620,
            color=colors.HexColor("#4D1615"),
        )

        details = [
            ("Completion Date", completion_date, "Issue Date", issued_at),
            ("Certificate Number", certificate_id, "Verification Code", verification_code),
            ("Instructor", instructor_name, "Platform", APP_NAME),
        ]

        CertificateService._draw_details_table(
            pdf,
            rows=details,
            x=52,
            y=171,
            widths=(128, 252, 128, 180),
            row_height=36,
        )

        pdf.setFillColor(colors.black)
        pdf.setFont("Times-Roman", 15)
        pdf.drawCentredString(
            width / 2,
            78,
            "Verify this certificate at: verify.elevateskills.com using the code below:",
        )
        CertificateService._draw_centered_fitted_text(
            pdf,
            verification_code,
            y=51,
            font_name="Helvetica",
            max_font_size=15,
            min_font_size=11,
            max_width=420,
            color=colors.black,
        )

        pdf.showPage()
        pdf.save()
        buffer.seek(0)
        return buffer.getvalue()

    @staticmethod
    def _draw_certificate_background(pdf: canvas.Canvas, width: float, height: float) -> None:
        pdf.setFillColor(colors.HexColor("#F6F0E3"))
        pdf.rect(0, 0, width, height, fill=1, stroke=0)

        pdf.setFillColor(colors.HexColor("#F9F5EA"))
        pdf.setStrokeColor(colors.HexColor("#B9AA8A"))
        pdf.setLineWidth(1.1)
        pdf.rect(31, 29, width - 62, height - 58, fill=1, stroke=1)

        pdf.setStrokeColor(colors.HexColor("#D7C9A9"))
        pdf.setLineWidth(0.7)
        pdf.rect(42, 40, width - 84, height - 80, fill=0, stroke=1)

        pdf.setStrokeColor(colors.HexColor("#EEE5D4"))
        pdf.setLineWidth(0.35)
        for offset in range(54, int(width - 54), 18):
            pdf.line(offset, 45, offset + 68, height - 45)
        for offset in range(48, int(height - 48), 16):
            pdf.line(45, offset, width - 45, offset + 10)

    @staticmethod
    def _draw_centered_fitted_text(
        pdf: canvas.Canvas,
        text: str,
        y: float,
        font_name: str,
        max_font_size: int,
        min_font_size: int,
        max_width: float,
        color,
    ) -> None:
        text = text or ""
        font_size = max_font_size
        while (
            font_size > min_font_size
            and pdfmetrics.stringWidth(text, font_name, font_size) > max_width
        ):
            font_size -= 1

        pdf.setFillColor(color)
        pdf.setFont(font_name, font_size)
        pdf.drawCentredString(landscape(letter)[0] / 2, y, text)

    @staticmethod
    def _draw_details_table(
        pdf: canvas.Canvas,
        rows: list[tuple[str, str, str, str]],
        x: float,
        y: float,
        widths: tuple[int, int, int, int],
        row_height: float,
    ) -> None:
        table_width = sum(widths)
        table_height = row_height * len(rows)

        pdf.setFillColor(colors.HexColor("#F6F1E6"))
        pdf.setStrokeColor(colors.HexColor("#B9AA8A"))
        pdf.setLineWidth(0.85)
        pdf.rect(x, y, table_width, table_height, fill=1, stroke=1)

        cursor_x = x
        for width in widths[:-1]:
            cursor_x += width
            pdf.line(cursor_x, y, cursor_x, y + table_height)

        for index in range(1, len(rows)):
            row_y = y + row_height * index
            pdf.line(x, row_y, x + table_width, row_y)

        top = y + table_height
        for row_index, row in enumerate(rows):
            row_top = top - (row_index * row_height)
            row_bottom = row_top - row_height
            cell_x = x
            for column_index, value in enumerate(row):
                is_label = column_index in (0, 2)
                font_name = "Helvetica-Bold" if is_label else "Helvetica"
                font_size = 11 if is_label else 10.8
                text_color = colors.black if is_label else colors.HexColor("#111111")
                CertificateService._draw_cell_text(
                    pdf,
                    text=value,
                    x=cell_x + 11,
                    y=row_bottom + 8,
                    width=widths[column_index] - 20,
                    font_name=font_name,
                    font_size=font_size,
                    color=text_color,
                    max_lines=2,
                )
                cell_x += widths[column_index]

    @staticmethod
    def _draw_cell_text(
        pdf: canvas.Canvas,
        text: str,
        x: float,
        y: float,
        width: float,
        font_name: str,
        font_size: float,
        color,
        max_lines: int,
    ) -> None:
        text = text or "N/A"
        words = text.split()
        if not words:
            words = ["N/A"]

        lines: list[str] = []
        current = ""
        for word in words:
            candidate = f"{current} {word}".strip()
            if pdfmetrics.stringWidth(candidate, font_name, font_size) <= width:
                current = candidate
                continue
            if current:
                lines.append(current)
            current = word
        if current:
            lines.append(current)

        if len(lines) > max_lines:
            lines = lines[:max_lines]
            while (
                lines[-1]
                and pdfmetrics.stringWidth(f"{lines[-1]}...", font_name, font_size) > width
            ):
                lines[-1] = lines[-1][:-1]
            lines[-1] = f"{lines[-1]}..."

        pdf.setFillColor(color)
        pdf.setFont(font_name, font_size)
        line_height = font_size + 3
        first_line_y = y + ((max_lines - len(lines)) * line_height / 2)
        for index, line in enumerate(lines):
            pdf.drawString(x, first_line_y + ((len(lines) - index - 1) * line_height), line)

    @staticmethod
    def _format_date(value: datetime | None) -> str:
        if value is None:
            return "N/A"
        return value.strftime("%B %d, %Y")

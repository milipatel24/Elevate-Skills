from uuid import UUID

from fastapi import APIRouter, Depends
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.dependencies import require_roles
from app.models.enums import RoleNameEnum
from app.models.user import User
from app.services.certificate_service import CertificateService
from app.utils.response import success_response

router = APIRouter(tags=["Certificates"])


@router.get("/student/certificates")
async def get_my_certificates(
    current_user: User = Depends(require_roles(RoleNameEnum.STUDENT.value)),
    db: AsyncSession = Depends(get_db),
):
    data = await CertificateService.get_student_certificates(db, current_user.user_id)
    return success_response(
        message="Certificates fetched successfully",
        data={"certificates": [item.model_dump() for item in data]},
    )


@router.get("/student/certificates/{certificate_id}")
async def download_certificate(
    certificate_id: UUID,
    current_user: User = Depends(require_roles(RoleNameEnum.STUDENT.value)),
    db: AsyncSession = Depends(get_db),
):
    pdf_bytes, filename = await CertificateService.generate_student_certificate_pdf(
        db,
        certificate_id,
        current_user.user_id,
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/certificates/verify/{certificate_code}")
async def verify_certificate(
    certificate_code: str,
    db: AsyncSession = Depends(get_db),
):
    data = await CertificateService.verify_certificate(db, certificate_code)
    return success_response(
        message="Certificate verification completed",
        data=data.model_dump(),
    )

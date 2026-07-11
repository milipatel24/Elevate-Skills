import hashlib
import secrets
from datetime import datetime, timedelta, timezone
import token
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import REFRESH_TOKEN_EXPIRE_DAYS
from app.core.jwt_handler import (
    create_access_token,
    create_refresh_token,
    verify_token,
)
from app.core.password import hash_password, verify_password
from app.models.enums import RoleNameEnum, AccountStatusEnum, GenderEnum
from app.models.user import User
from app.models.student_profile import StudentProfile
from app.models.instructor_profile import InstructorProfile
from app.models.refresh_token import RefreshToken
from app.repositories.user_repository import UserRepository
from app.repositories.role_repository import RoleRepository
from app.repositories.refresh_token_repository import RefreshTokenRepository
from app.schemas.auth.register_schema import RegisterRequest
from app.schemas.auth.login_schema import LoginRequest
from app.schemas.auth.token_schema import SignupUserData, TokenResponse, SignupResponse
from app.schemas.auth.password_schema import (
    ChangePasswordRequest,
    ForgotPasswordRequest,
    ForgotPasswordRequest,
    ResetPasswordRequest
)
from app.models.enums import SignupRoleEnum
from app.services.email_service import EmailService
from app.models.password_reset_token import PasswordResetToken
from app.repositories.password_reset_repository import (
    PasswordResetRepository,
)
from app.background_tasks.email_tasks import (
    send_password_reset_email_background,
)

class AuthService:

    @staticmethod
    def _hash_token(token: str) -> str:
        """Generate deterministic SHA256 hash for token lookup."""
        return hashlib.sha256(token.encode()).hexdigest()

    @staticmethod
    async def signup(payload: RegisterRequest, db: AsyncSession) -> SignupResponse:
        """Register a new user (student or instructor only)."""

        # Check if email already exists
        existing_user = await UserRepository.get_by_email(db, payload.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered.",
            )

        # Get role from database
        role_enum = RoleNameEnum(payload.role.lower())
        role = await RoleRepository.get_by_name(db, role_enum)

        if not role:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Role {payload.role} does not exist.",
            )

        # Create user
        user = User(
            full_name=payload.full_name,
            email=payload.email,
            password=hash_password(payload.password),
            phone=payload.phone,
            gender=GenderEnum(payload.gender),
            date_of_birth=payload.date_of_birth,
            role_id=role.role_id,
            account_status=AccountStatusEnum.ACTIVE,
        )

        await UserRepository.create_with_flush(db, user)

        # Create profile based on role
        if payload.role.lower() == SignupRoleEnum.STUDENT:
            profile = StudentProfile(user_id=user.user_id)
            db.add(profile)
        elif payload.role.lower() == SignupRoleEnum.INSTRUCTOR:
            profile = InstructorProfile(user_id=user.user_id)
            db.add(profile)

        await db.commit()
        await db.refresh(user)

        await EmailService.send_welcome_email(
            to_email=user.email,
            user_name=user.full_name,
        )

        return SignupResponse(
            success=True,
            message="User registered successfully",
            data=SignupUserData(
                user_id=user.user_id,
                full_name=user.full_name,
                email=user.email,
                account_status=user.account_status,
                role=payload.role.lower(),
            ),
        )

    @staticmethod
    async def login(payload: LoginRequest, db: AsyncSession) -> TokenResponse:
        """Authenticate user and return tokens."""

        # Find user by email
        user = await UserRepository.get_by_email(db, payload.email)

        # Validate user existence and password
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password.",
            )

        # Check if user is soft deleted
        if user.is_deleted:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="This account has been deleted."
            )

        # Check if account is active
        if user.account_status != AccountStatusEnum.ACTIVE:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is not active. Please contact support.",
            )

        # Verify password
        if not verify_password(payload.password, user.password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password.",
            )

        # Generate tokens
        access_token = create_access_token(
            {"sub": str(user.user_id), "role": user.role.role_name.value}
        )

        refresh_token_str = create_refresh_token({"sub": str(user.user_id)})
        refresh_token_hash = AuthService._hash_token(refresh_token_str)

        # Save refresh token
        expires_at = datetime.now(timezone.utc) + timedelta(
            days=REFRESH_TOKEN_EXPIRE_DAYS
        )
        refresh_token_record = RefreshToken(
            user_id=user.user_id,
            token=refresh_token_hash,
            expires_at=expires_at,
        )

        await RefreshTokenRepository.create(db, refresh_token_record)

        return TokenResponse(
            success=True,
            message="User login successfully",
            access_token=access_token,
            refresh_token=refresh_token_str,
            token_type="bearer",
            data=SignupUserData(
                user_id=user.user_id,
                full_name=user.full_name,
                email=user.email,
                account_status=user.account_status,
                role=user.role.role_name.value,
            ),
        )

    @staticmethod
    async def refresh_access_token(refresh_token_str: str, db: AsyncSession) -> TokenResponse:
        """Generate new access token from refresh token."""

        # Verify refresh token JWT
        payload = verify_token(refresh_token_str)
        if payload is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token.",
            )

        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token.",
            )

        refresh_token_hash = AuthService._hash_token(refresh_token_str)
        token_record = await RefreshTokenRepository.get_by_token(
            db,
            refresh_token_hash,
        )

        if not token_record:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token.",
            )

        if token_record.is_revoked:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token has been revoked.",
            )

        if str(token_record.user_id) != user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token.",
            )

        if token_record.expires_at <= datetime.now(timezone.utc):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token has expired.",
            )

        # Find user
        user = await UserRepository.get_by_id(db, UUID(user_id))
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found.",
            )
        
        if user.is_deleted:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="This account has been deleted."
            )

        if user.account_status != AccountStatusEnum.ACTIVE:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is not active.",
            )

        # Generate new tokens
        new_access_token = create_access_token(
            {"sub": str(user.user_id), "role": user.role.role_name.value}
        )

        new_refresh_token_str = create_refresh_token({"sub": str(user.user_id)})
        new_refresh_token_hash = AuthService._hash_token(new_refresh_token_str)

        # Revoke old refresh tokens and save new one
        await RefreshTokenRepository.revoke_all_user_tokens(db, user.user_id)

        expires_at = datetime.now(timezone.utc) + timedelta(
            days=REFRESH_TOKEN_EXPIRE_DAYS
        )
        new_refresh_token_record = RefreshToken(
            user_id=user.user_id,
            token=new_refresh_token_hash,
            expires_at=expires_at,
        )

        await RefreshTokenRepository.create(db, new_refresh_token_record)

        return TokenResponse(
            access_token=new_access_token,
            refresh_token=new_refresh_token_str,
        )

    @staticmethod
    async def logout(user: User, refresh_token_str: str, db: AsyncSession) -> dict:
        """Logout user by revoking refresh token."""

        # Verify refresh token JWT
        payload = verify_token(refresh_token_str)
        if payload is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token.",
            )
        
        token_user_id = payload.get("sub")

        if token_user_id != str(user.user_id):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token.",
            )

        refresh_token_hash = AuthService._hash_token(refresh_token_str)
        token_record = await RefreshTokenRepository.get_by_token(
            db,
            refresh_token_hash,
        )

        if not token_record:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token.",
            )

        if token_record.user_id != user.user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token.",
            )

        if token_record.is_revoked:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token has been revoked.",
            )

        # Revoke refresh token for the user
        await RefreshTokenRepository.revoke(db, refresh_token_hash)

        return {"message": "Logout successful"}

    @staticmethod
    async def change_password(user: User, payload: ChangePasswordRequest, db: AsyncSession) -> dict:
        """Change user password."""

        # Verify current password
        if not verify_password(payload.current_password, user.password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Current password is incorrect.",
            )

        # Update password
        user.password = hash_password(payload.new_password)
        await UserRepository.update(db, user)

        # Revoke all refresh tokens (force re-login)
        await RefreshTokenRepository.revoke_all_user_tokens(db, user.user_id)

        return {"message": "Password changed successfully"}
    
    @staticmethod
    async def forgot_password(payload: ForgotPasswordRequest, db: AsyncSession):
        user = await UserRepository.get_by_email(db, payload.email)

        if not user:
            raise HTTPException(
                status_code=404,
                detail="User not found",
            )

        token = secrets.token_urlsafe(32)

        token_hash = hashlib.sha256(
            token.encode()
        ).hexdigest()

        reset_token = PasswordResetToken(
            user_id=user.user_id,
            token=token_hash,
            expires_at=datetime.now(
                timezone.utc
            ) + timedelta(minutes=15),
        )

        await PasswordResetRepository.create(
            db,
            reset_token
        )

        await db.commit()

        send_password_reset_email_background(
            email=user.email,
            full_name=user.full_name,
            token=token,
        )

        return {
         "message":
            "Password reset email sent successfully."
        }
    
    @staticmethod
    async def reset_password(
        payload: ResetPasswordRequest,
        db: AsyncSession,
    ):

        token_hash = hashlib.sha256(
            payload.token.encode()
        ).hexdigest()

        reset_token = (
            await PasswordResetRepository.get_by_hash(
                db,
                token_hash,
            )
        )

        if (
            not reset_token
            or reset_token.is_used
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid token",
            )

        if (
            reset_token.expires_at
            < datetime.now(timezone.utc)
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Token expired",
            )

        user = await UserRepository.get_by_id(
            db,
            reset_token.user_id,
        )

        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )

        user.password = hash_password(
            payload.new_password
        )

        reset_token.is_used = True

        await db.commit()

        return {
            "message":
            "Password reset successful."
        }
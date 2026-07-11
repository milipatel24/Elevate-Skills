from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.user import User
from app.dependencies import get_current_user, require_roles
from app.schemas.auth.register_schema import RegisterRequest
from app.schemas.auth.login_schema import LoginRequest
from app.schemas.auth.token_schema import TokenResponse, SignupResponse, MessageResponse
from app.schemas.auth.password_schema import ChangePasswordRequest, ForgotPasswordRequest, ResetPasswordRequest   
from app.services.auth_service import AuthService
from app.models.enums import SignupRoleEnum
from pydantic import BaseModel

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class LogoutRequest(BaseModel):
    refresh_token: str


@router.post("/signup", response_model=SignupResponse, status_code=201)
async def signup(payload: RegisterRequest,db: AsyncSession = Depends(get_db)):
    """
    Signup a new user.
    After signup, a welcome email will be sent to the user's email address.
    """
    
    return await AuthService.signup(payload=payload, db=db)


@router.post("/login", response_model=TokenResponse, status_code=200)
async def login(payload: LoginRequest, db: AsyncSession = Depends(get_db)):
    """
    Login a user and return access and refresh tokens.
    """
    
    return await AuthService.login(payload=payload, db=db)


@router.post("/refresh-token", response_model=TokenResponse, status_code=200)
async def refresh_token(payload: RefreshTokenRequest, db: AsyncSession = Depends(get_db)):
    """
    Refresh access token using a valid refresh token.
    """
    
    return await AuthService.refresh_access_token( refresh_token_str=payload.refresh_token, db=db,)


@router.post("/logout", response_model=MessageResponse, status_code=200)
async def logout(payload: LogoutRequest, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """
    Logout a user by revoking the provided refresh token.
    Requires valid access token in Authorization header.
    """
    
    return await AuthService.logout(user=current_user, refresh_token_str=payload.refresh_token, db=db)


@router.patch("/change-password", response_model=MessageResponse, status_code=200)
async def change_password(payload: ChangePasswordRequest, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """
    Change the password of the currently authenticated user.
    Requires valid access token in Authorization header.
    """
    
    return await AuthService.change_password(user=current_user, payload=payload, db=db,)

@router.post("/forgot-password")
async def forgot_password(payload: ForgotPasswordRequest, db: AsyncSession = Depends(get_db)):
    """
    Initiate the password reset process for a user who has forgotten their password.
    This endpoint will generate a password reset token and send it to the user's email address.
    """
    
    return await AuthService.forgot_password(
        payload,
        db,
    )

@router.post("/reset-password")
async def reset_password(payload: ResetPasswordRequest,db: AsyncSession = Depends(get_db)):
    
    """
    Reset the password for a user who has initiated the password reset process.
    This endpoint will validate the reset token and update the user's password.
    """
    return await AuthService.reset_password(
        payload,
        db,
    )

@router.get("/me", status_code=200)
async def get_me(current_user: User = Depends(get_current_user)):
    """
    Get current user information.
    
    Requires valid access token in Authorization header.
    """
    return {
        "user_id": str(current_user.user_id),
        "email": current_user.email,
        "full_name": current_user.full_name,
        "role": current_user.role.role_name.value,
    }
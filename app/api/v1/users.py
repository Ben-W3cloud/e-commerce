from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user
from app.database import get_db
from app.models.user import User
from app.schemas.auth import (
    EmailVerificationConfirm,
    EmailVerificationRequest,
    LoginRequest,
    PasswordResetConfirm,
    PasswordResetRequest,
    TokenResponse,
)
from app.schemas.user import UserCreate, UserRead
from app.services.auth_service import AuthService

router = APIRouter()


@router.post("/signup", response_model=UserRead, status_code=201)
async def signup(payload: UserCreate, db: AsyncSession = Depends(get_db)) -> User:
    return await AuthService.signup(db, payload)


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest, db: AsyncSession = Depends(get_db)) -> TokenResponse:
    return await AuthService.login(db, payload.email, payload.password)


@router.get("/me", response_model=UserRead)
async def me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@router.post("/verify-email")
async def verify_email(
    token: str = Query(...),
    db: AsyncSession = Depends(get_db),
) -> dict[str, str]:
    return await AuthService.verify_email(db, token)


@router.post("/resend-verification")
async def resend_verification(
    payload: EmailVerificationRequest,
    db: AsyncSession = Depends(get_db),
) -> dict[str, str]:
    return await AuthService.request_email_verification(db, payload.email)


@router.post("/forgot-password")
async def forgot_password(
    payload: PasswordResetRequest,
    db: AsyncSession = Depends(get_db),
) -> dict[str, str]:
    return await AuthService.request_password_reset(db, payload.email)


@router.post("/reset-password")
async def reset_password(
    payload: PasswordResetConfirm,
    token: str = Query(...),
    db: AsyncSession = Depends(get_db),
) -> dict[str, str]:
    return await AuthService.reset_password(db, token, payload.new_password)

import secrets
from datetime import datetime, UTC
from typing import Any

from fastapi import status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import APIError
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.schemas.auth import TokenResponse
from app.schemas.user import UserCreate


class AuthService:
    @staticmethod
    async def signup(db: AsyncSession, payload: UserCreate) -> User:
        result = await db.execute(select(User).where(User.email == payload.email.lower()))
        existing_user = result.scalar_one_or_none()
        if existing_user:
            raise APIError("conflict", "Email already registered", status.HTTP_409_CONFLICT)

        user = User(email=payload.email.lower(), hashed_password=hash_password(payload.password))
        db.add(user)
        await db.commit()
        await db.refresh(user)
        return user

    @staticmethod
    async def login(db: AsyncSession, email: str, password: str) -> TokenResponse:
        result = await db.execute(select(User).where(User.email == email.lower()))
        user = result.scalar_one_or_none()
        if not user or not verify_password(password, user.hashed_password):
            raise APIError("unauthorized", "Invalid email or password", status.HTTP_401_UNAUTHORIZED)

        token = create_access_token(subject=str(user.id))
        return TokenResponse(access_token=token)

    @staticmethod
    async def request_email_verification(db: AsyncSession, email: str) -> dict[str, str]:
        result = await db.execute(select(User).where(User.email == email.lower()))
        user = result.scalar_one_or_none()
        if not user:
            raise APIError("not_found", "User not found", status.HTTP_404_NOT_FOUND)

        if user.is_verified:
            return {"message": "Email already verified"}

        token = secrets.token_urlsafe(32)
        user.verification_token = token
        await db.commit()
        await db.refresh(user)

        # Console logging for development (no email service)
        print(f"\n{'='*60}")
        print(f"EMAIL VERIFICATION TOKEN")
        print(f"{'='*60}")
        print(f"User: {user.email}")
        print(f"Token: {token}")
        print(f"Verify URL: http://localhost:8000/api/v1/users/verify-email?token={token}")
        print(f"{'='*60}\n")

        return {"message": "Verification email sent", "token": token}

    @staticmethod
    async def verify_email(db: AsyncSession, token: str) -> dict[str, str]:
        result = await db.execute(select(User).where(User.verification_token == token))
        user = result.scalar_one_or_none()
        if not user:
            raise APIError("invalid_token", "Invalid or expired verification token", status.HTTP_400_BAD_REQUEST)

        user.is_verified = True
        user.verification_token = None
        await db.commit()
        await db.refresh(user)

        return {"message": "Email verified successfully"}

    @staticmethod
    async def request_password_reset(db: AsyncSession, email: str) -> dict[str, str]:
        result = await db.execute(select(User).where(User.email == email.lower()))
        user = result.scalar_one_or_none()
        if not user:
            # Don't reveal if user exists or not
            return {"message": "If the email exists, a reset link will be sent"}

        token = secrets.token_urlsafe(32)
        expires_at = datetime.now(UTC).timestamp() + 3600  # 1 hour from now
        user.reset_token = token
        user.reset_token_expires_at = str(expires_at)
        await db.commit()
        await db.refresh(user)

        # Console logging for development (no email service)
        print(f"\n{'='*60}")
        print(f"PASSWORD RESET TOKEN")
        print(f"{'='*60}")
        print(f"User: {user.email}")
        print(f"Token: {token}")
        print(f"Reset URL: http://localhost:8000/api/v1/users/reset-password?token={token}")
        print(f"Expires: {datetime.fromtimestamp(expires_at, UTC)}")
        print(f"{'='*60}\n")

        return {"message": "If the email exists, a reset link will be sent"}

    @staticmethod
    async def reset_password(db: AsyncSession, token: str, new_password: str) -> dict[str, str]:
        result = await db.execute(select(User).where(User.reset_token == token))
        user = result.scalar_one_or_none()
        if not user:
            raise APIError("invalid_token", "Invalid or expired reset token", status.HTTP_400_BAD_REQUEST)

        # Check if token expired
        if user.reset_token_expires_at:
            expires_at = float(user.reset_token_expires_at)
            if datetime.now(UTC).timestamp() > expires_at:
                raise APIError("expired_token", "Reset token has expired", status.HTTP_400_BAD_REQUEST)

        user.hashed_password = hash_password(new_password)
        user.reset_token = None
        user.reset_token_expires_at = None
        await db.commit()
        await db.refresh(user)

        return {"message": "Password reset successfully"}

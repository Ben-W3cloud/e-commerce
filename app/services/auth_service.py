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

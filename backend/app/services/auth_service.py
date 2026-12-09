"""
Auth service.

Owns all authentication business logic: registration, login, and the
refresh token exchange/rotation flow. Routers only translate HTTP requests
into calls on this service - they contain no business logic themselves.
"""

import asyncio
import uuid

import jwt as pyjwt
from sqlalchemy.exc import IntegrityError

from app.core.config import settings
from app.core.security import hash_password, verify_password
from app.exceptions.custom_exceptions import (
    AuthenticationException,
    ConflictException,
    ForbiddenException,
)
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse
from app.services.cache_service import CacheService
from app.utils.jwt import create_access_token, create_refresh_token, decode_token


_DUMMY_HASH = hash_password("transly-timing-equalizer")


class AuthService:
    def __init__(self, user_repository: UserRepository, cache_service: CacheService) -> None:
        self._user_repository = user_repository
        self._cache_service = cache_service

    async def register(self, payload: RegisterRequest) -> User:
        if await self._user_repository.get_by_email(payload.email):
            raise ConflictException(
                "An account with this email already exists", {"field": "email"}
            )
        if await self._user_repository.get_by_username(payload.username):
            raise ConflictException(
                "This username is already taken", {"field": "username"}
            )

        user = User(
            full_name=payload.full_name,
            username=payload.username,
            email=payload.email.lower(),
            password_hash=await asyncio.to_thread(hash_password, payload.password),
        )
        try:
            return await self._user_repository.create(user)
        except IntegrityError as exc:
            # Two concurrent registrations passed the checks above; the unique
            # indexes on email/username are the real guard.
            raise ConflictException(
                "An account with this email or username already exists"
            ) from exc

    async def _issue_tokens(self, user_id: uuid.UUID) -> TokenResponse:
        access_token = create_access_token(str(user_id))
        refresh_token, jti, _expire = create_refresh_token(str(user_id))

        ttl_seconds = settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60
        await self._cache_service.store_refresh_token(jti, user_id, ttl_seconds)

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )

    async def login(self, payload: LoginRequest) -> TokenResponse:
        user = await self._user_repository.get_by_email(payload.email)
        # bcrypt is CPU-bound (~250ms): run it in a thread so it cannot
        # freeze the event loop. Always run one verification, even for an
        # unknown email, so response time does not reveal which emails exist.
        stored_hash = user.password_hash if user is not None else _DUMMY_HASH
        password_ok = await asyncio.to_thread(verify_password, payload.password, stored_hash)
        if user is None or not password_ok:
            raise AuthenticationException("Invalid email or password")

        if user.is_blocked:
            raise ForbiddenException("This account has been blocked")

        return await self._issue_tokens(user.id)

    async def refresh(self, refresh_token: str) -> TokenResponse:
        try:
            payload = decode_token(refresh_token)
        except pyjwt.PyJWTError as exc:
            raise AuthenticationException("Invalid or expired refresh token") from exc

        if payload.get("type") != "refresh":
            raise AuthenticationException("Invalid token type")

        jti = payload.get("jti")
        user_id = payload.get("sub")

        if not jti or not user_id:
            raise AuthenticationException("Invalid refresh token")

        stored_owner = await self._cache_service.consume_refresh_token(jti)
        if stored_owner is None or stored_owner != str(user_id):
            raise AuthenticationException("Refresh token has been revoked or has expired")

        user = await self._user_repository.get_by_id(uuid.UUID(user_id))
        if user is None:
            raise AuthenticationException("User no longer exists")
        if user.is_blocked:
            raise ForbiddenException("This account has been blocked")

        # Rotation: the old token was already consumed atomically above;
        # a brand-new access/refresh pair is issued.
        return await self._issue_tokens(user.id)

    async def logout(self, refresh_token: str) -> None:
        """Revoke a refresh token. Idempotent: invalid/expired tokens are
        ignored so logout never fails for the client. Only the token's own
        jti is revoked, so one cannot revoke somebody else's session."""
        try:
            payload = decode_token(refresh_token)
        except pyjwt.PyJWTError:
            return
        if payload.get("type") != "refresh" or not payload.get("jti"):
            return
        await self._cache_service.revoke_refresh_token(payload["jti"])

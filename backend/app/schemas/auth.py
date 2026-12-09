"""
Authentication request and response schemas.
"""

from pydantic import BaseModel, EmailStr, Field, field_validator


class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

    @field_validator("username")
    @classmethod
    def validate_username(cls, value: str) -> str:
        if not value.isalnum():
            raise ValueError("Username must contain only letters and numbers")
        lowered = value.lower()
        # Lowercasing can lengthen a string ("İ" -> 2 code points); the stored
        # value must still fit the String(50) column.
        if len(lowered) > 50:
            raise ValueError("Username must be at most 50 characters long")
        return lowered


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int

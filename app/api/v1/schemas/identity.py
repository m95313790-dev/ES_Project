"""Pydantic schemas for the identity API (F-002)."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class _StrictModel(BaseModel):
    """Reject unknown fields so clients cannot choose a role during registration."""

    model_config = ConfigDict(extra="forbid")


class RegisterRequest(_StrictModel):
    email: str = Field(min_length=1, max_length=320)
    password: str = Field(min_length=1, max_length=1000)


class LoginRequest(_StrictModel):
    email: str = Field(min_length=1, max_length=320)
    password: str = Field(min_length=1, max_length=1000)


class EmailRequest(_StrictModel):
    email: str = Field(min_length=1, max_length=320)


class TokenRequest(_StrictModel):
    token: str = Field(min_length=1, max_length=512)


class RefreshRequest(_StrictModel):
    refresh_token: str | None = None


class ResetPasswordRequest(_StrictModel):
    token: str = Field(min_length=1, max_length=512)
    new_password: str = Field(min_length=1, max_length=1000)


class RegisterResponse(BaseModel):
    id: str
    email: str
    role: str
    email_verified: bool


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "Bearer"
    expires_in: int


class MeResponse(BaseModel):
    id: str
    email: str
    role: str
    email_verified: bool
    status: str


class AcceptedResponse(BaseModel):
    message: str

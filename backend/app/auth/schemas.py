
"""
Pydantic schemas for authentication requests and responses.
"""

from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class RegisterRequest(BaseModel):
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=8, max_length=128)
    workspace_name: str = Field(min_length=2, max_length=150)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        value = value.strip().lower()

        if "@" not in value or value.startswith("@") or value.endswith("@"):
            raise ValueError("A valid email address is required")

        return value

    @field_validator("workspace_name")
    @classmethod
    def normalize_workspace_name(cls, value: str) -> str:
        value = value.strip()

        if len(value) < 2:
            raise ValueError("Workspace name must contain at least 2 characters")

        return value


class LoginRequest(BaseModel):
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.strip().lower()


class WorkspaceSummary(BaseModel):
    id: UUID
    name: str
    slug: str
    role: str


class AuthUser(BaseModel):
    id: UUID
    email: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: AuthUser
    workspaces: list[WorkspaceSummary]

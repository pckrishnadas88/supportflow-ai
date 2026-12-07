
"""
Authentication API routes.

Provides user registration and login.
"""

from fastapi import APIRouter, HTTPException, status

from app.auth.schemas import (
    AuthResponse,
    AuthUser,
    LoginRequest,
    RegisterRequest,
    WorkspaceSummary,
)
from app.auth.security import create_access_token
from app.auth.service import authenticate_user, register_user


router = APIRouter(prefix="/auth", tags=["Authentication"])


def build_auth_response(user, workspaces) -> AuthResponse:
    """Build a consistent authentication response."""

    return AuthResponse(
        access_token=create_access_token(user.id),
        user=AuthUser(
            id=user.id,
            email=user.email,
        ),
        workspaces=[
            WorkspaceSummary(
                id=workspace.id,
                name=workspace.name,
                slug=workspace.slug,
                role=role,
            )
            for workspace, role in workspaces
        ],
    )


@router.post(
    "/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register(request: RegisterRequest) -> AuthResponse:
    """Register a user and create their first workspace."""

    try:
        user, workspaces = await register_user(
            email=request.email,
            password=request.password,
            workspace_name=request.workspace_name,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    return build_auth_response(user, workspaces)


@router.post("/login", response_model=AuthResponse)
async def login(request: LoginRequest) -> AuthResponse:
    """Authenticate a user and issue an access token."""

    result = await authenticate_user(
        email=request.email,
        password=request.password,
    )

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user, workspaces = result

    return build_auth_response(user, workspaces)

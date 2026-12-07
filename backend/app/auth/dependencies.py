
"""
Authentication and workspace authorization dependencies.

Validates JWT access tokens and ensures users can only access
workspaces where they have an active membership.
"""

from dataclasses import dataclass
from uuid import UUID

import jwt
from fastapi import Depends, Header, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select

from app.auth.security import decode_access_token
from app.db.models import User, Workspace, WorkspaceMembership
from app.db.session import AsyncSessionFactory


bearer_scheme = HTTPBearer(auto_error=False)


@dataclass
class WorkspaceContext:
    """Authenticated workspace and the user's membership."""

    workspace: Workspace
    membership: WorkspaceMembership


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        bearer_scheme
    ),
) -> User:
    """Validate the bearer token and return its active user."""

    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise unauthorized

    try:
        user_id = decode_access_token(credentials.credentials)
    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise unauthorized

    async with AsyncSessionFactory() as session:
        result = await session.execute(
            select(User).where(
                User.id == user_id,
                User.is_active.is_(True),
            )
        )

        user = result.scalar_one_or_none()

        if user is None:
            raise unauthorized

        return user


async def get_current_workspace(
    workspace_id: UUID = Header(alias="X-Workspace-ID"),
    current_user: User = Depends(get_current_user),
) -> WorkspaceContext:
    """Verify that the authenticated user belongs to the requested workspace."""

    async with AsyncSessionFactory() as session:
        result = await session.execute(
            select(Workspace, WorkspaceMembership)
            .join(
                WorkspaceMembership,
                WorkspaceMembership.workspace_id == Workspace.id,
            )
            .where(
                Workspace.id == workspace_id,
                WorkspaceMembership.user_id == current_user.id,
            )
        )

        row = result.one_or_none()

        if row is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have access to this workspace",
            )

        workspace, membership = row

        return WorkspaceContext(
            workspace=workspace,
            membership=membership,
        )

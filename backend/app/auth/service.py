
"""
Authentication application services.

Handles user registration, workspace creation and login.
"""

import re
import uuid

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.auth.security import hash_password, verify_password
from app.db.models import User, Workspace, WorkspaceMembership
from app.db.session import AsyncSessionFactory


def create_workspace_slug(name: str) -> str:
    """Create a unique, URL-friendly workspace slug."""

    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    slug = slug[:110] or "workspace"

    return f"{slug}-{uuid.uuid4().hex[:8]}"


async def register_user(
    *,
    email: str,
    password: str,
    workspace_name: str,
) -> tuple[User, list[tuple[Workspace, str]]]:
    """Create a user, workspace and owner membership atomically."""

    async with AsyncSessionFactory() as session:
        try:
            async with session.begin():
                existing_user = await session.execute(
                    select(User).where(User.email == email)
                )

                if existing_user.scalar_one_or_none() is not None:
                    raise ValueError("An account with this email already exists")

                user = User(
                    email=email,
                    password_hash=hash_password(password),
                )

                workspace = Workspace(
                    name=workspace_name,
                    slug=create_workspace_slug(workspace_name),
                )

                session.add_all([user, workspace])
                await session.flush()

                membership = WorkspaceMembership(
                    user_id=user.id,
                    workspace_id=workspace.id,
                    role="owner",
                )

                session.add(membership)

            return user, [(workspace, "owner")]

        except IntegrityError as exc:
            raise ValueError(
                "An account with this email already exists"
            ) from exc


async def authenticate_user(
    *,
    email: str,
    password: str,
) -> tuple[User, list[tuple[Workspace, str]]] | None:
    """Validate credentials and return the user's workspaces."""

    async with AsyncSessionFactory() as session:
        result = await session.execute(
            select(User).where(User.email == email)
        )
        user = result.scalar_one_or_none()

        if user is None or not user.is_active:
            return None

        if not verify_password(password, user.password_hash):
            return None

        membership_result = await session.execute(
            select(Workspace, WorkspaceMembership.role)
            .join(
                WorkspaceMembership,
                WorkspaceMembership.workspace_id == Workspace.id,
            )
            .where(WorkspaceMembership.user_id == user.id)
            .order_by(Workspace.name)
        )

        workspaces = [
            (workspace, role)
            for workspace, role in membership_result.all()
        ]

        return user, workspaces


"""
Assign an existing registered user as owner of the demo workspace.

This preserves the existing workspace and all its documents.
"""

import asyncio

from sqlalchemy import select

from app.db.models import User, Workspace, WorkspaceMembership
from app.db.session import AsyncSessionFactory


async def main() -> None:
    email = "admin@example.com"
    workspace_slug = "supportflow-demo"

    async with AsyncSessionFactory() as session:
        async with session.begin():
            user_result = await session.execute(
                select(User).where(User.email == email)
            )
            user = user_result.scalar_one_or_none()

            if user is None:
                raise ValueError(f"User not found: {email}")

            workspace_result = await session.execute(
                select(Workspace).where(
                    Workspace.slug == workspace_slug
                )
            )
            workspace = workspace_result.scalar_one_or_none()

            if workspace is None:
                raise ValueError(
                    f"Workspace not found: {workspace_slug}"
                )

            membership_result = await session.execute(
                select(WorkspaceMembership).where(
                    WorkspaceMembership.user_id == user.id,
                    WorkspaceMembership.workspace_id == workspace.id,
                )
            )
            membership = membership_result.scalar_one_or_none()

            if membership is None:
                membership = WorkspaceMembership(
                    user_id=user.id,
                    workspace_id=workspace.id,
                    role="owner",
                )
                session.add(membership)
            else:
                membership.role = "owner"

        print(
            f"{email} is now an owner of workspace "
            f"'{workspace.name}' ({workspace.slug})."
        )


if __name__ == "__main__":
    asyncio.run(main())

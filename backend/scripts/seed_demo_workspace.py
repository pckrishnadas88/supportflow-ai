
"""
Create the initial demo workspace.

This script is safe to run multiple times:
it creates the workspace only if it does not already exist.
"""

import asyncio

from sqlalchemy import select

from app.db.models import Workspace
from app.db.session import AsyncSessionFactory


async def seed_demo_workspace() -> None:
    async with AsyncSessionFactory() as session:
        result = await session.execute(
            select(Workspace).where(Workspace.slug == "supportflow-demo")
        )

        workspace = result.scalar_one_or_none()

        if workspace:
            print(f"Demo workspace already exists: {workspace.id}")
            return

        workspace = Workspace(
            name="SupportFlow Demo",
            slug="supportflow-demo",
        )

        session.add(workspace)
        await session.commit()
        await session.refresh(workspace)

        print(f"Demo workspace created: {workspace.id}")


if __name__ == "__main__":
    asyncio.run(seed_demo_workspace())

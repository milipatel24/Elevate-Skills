from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.role import Role
from app.models.enums import RoleNameEnum


class RoleRepository:

    @staticmethod
    async def get_by_name( db: AsyncSession, role_name: str) -> Role | None:

        stmt = select(Role).where(
            Role.role_name == RoleNameEnum(role_name)
        )

        result = await db.execute(stmt)

        return result.scalar_one_or_none()
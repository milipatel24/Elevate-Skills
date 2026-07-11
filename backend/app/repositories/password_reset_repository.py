from sqlalchemy.ext.asyncio import AsyncSession
from app.models.password_reset_token import PasswordResetToken
from sqlalchemy import select


class PasswordResetRepository:

    @staticmethod
    async def create(
        db: AsyncSession,
        token_obj: PasswordResetToken,
    ):
        db.add(token_obj)

    @staticmethod
    async def get_by_hash(
        db: AsyncSession,
        token_hash: str,
    ) -> PasswordResetToken | None:

        stmt = select(
            PasswordResetToken
        ).where(
            PasswordResetToken.token == token_hash
        )

        result = await db.execute(stmt)

        return result.scalar_one_or_none()
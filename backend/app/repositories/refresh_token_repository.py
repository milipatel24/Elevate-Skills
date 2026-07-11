from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.refresh_token import RefreshToken


class RefreshTokenRepository:

    @staticmethod
    async def create(db: AsyncSession, refresh_token: RefreshToken) -> RefreshToken:

        db.add(refresh_token)

        await db.commit()

        await db.refresh(refresh_token)

        return refresh_token

    @staticmethod
    async def get_by_token(db: AsyncSession, token: str) -> RefreshToken | None:

        stmt = select(RefreshToken).where(
            RefreshToken.token == token
        )

        result = await db.execute(stmt)

        return result.scalar_one_or_none()

    @staticmethod
    async def revoke( db: AsyncSession, token: str) -> None:

        token_obj = await RefreshTokenRepository.get_by_token(
            db,
            token,
        )

        if not token_obj:
            return

        token_obj.is_revoked = True
        token_obj.revoked_at = datetime.now(timezone.utc)

        await db.commit()

    @staticmethod
    async def revoke_all_user_tokens( db: AsyncSession, user_id: UUID) -> None:

        stmt = select(RefreshToken).where(
            RefreshToken.user_id == user_id,
            RefreshToken.is_revoked.is_(False),
        )

        result = await db.execute(stmt)

        tokens = result.scalars().all()

        for token in tokens:
            token.is_revoked = True
            token.revoked_at = datetime.now(timezone.utc)

        await db.commit()
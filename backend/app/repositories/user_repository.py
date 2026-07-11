from uuid import UUID
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import AccountStatusEnum, RoleNameEnum
from app.models.role import Role
from app.models.user import User


class UserRepository:

    @staticmethod
    async def get_user_detail(db: AsyncSession, user_id: UUID) -> User | None:
        """Fetch a user with role and profile data for the admin view."""

        stmt = (
            select(User)
            .options(
                selectinload(User.role),
                selectinload(User.student_profile),
                selectinload(User.instructor_profile),
            )
            .where(
                User.user_id == user_id,
                User.is_deleted.is_(False),
            )
        )

        result = await db.execute(stmt)

        return result.scalar_one_or_none()

    @staticmethod
    async def soft_delete( db: AsyncSession, user: User, deleted_by) -> User:
        """Soft delete a user. Sets is_deleted flag instead of removing."""

        user.is_deleted = True
        user.deleted_at = datetime.now(timezone.utc)
        user.deleted_by = deleted_by

        return await UserRepository.update(db=db, user=user)

    @staticmethod
    async def toggle_status( db: AsyncSession, user: User, updated_by) -> User:
        """Toggle a user's account status and save the change."""

        if user.account_status == AccountStatusEnum.ACTIVE:
            user.account_status = AccountStatusEnum.DEACTIVATED

        else:
            user.account_status = AccountStatusEnum.ACTIVE

        user.updated_by = updated_by

        return await UserRepository.update(db=db, user=user)

    @staticmethod
    async def get_all_users( db: AsyncSession, role: str | None, account_status: str | None, search: str | None, page: int, limit: int) -> tuple[list[User], int]:
        """Fetch paginated non-admin users for the admin panel."""

        filters = [
            User.is_deleted.is_(False),
            Role.role_name != RoleNameEnum.ADMIN,
        ]

        if role:
            filters.append(Role.role_name == role)

        if account_status:
            filters.append(User.account_status == account_status)

        if search:
            search_term = f"%{search.strip()}%"

            filters.append(
                User.full_name.ilike(search_term)
                | User.email.ilike(search_term)
            )

        count_stmt = (
            select(func.count())
            .select_from(User)
            .join(Role)
            .where(*filters)
        )

        total_records = await db.scalar(count_stmt) or 0

        stmt = (
            select(User)
            .options(selectinload(User.role))
            .join(Role)
            .where(*filters)
            .order_by(User.created_at.desc())
            .offset((page - 1) * limit)
            .limit(limit)
        )

        result = await db.execute(stmt)

        return list(result.scalars().all()), total_records

    @staticmethod
    async def get_by_email(db: AsyncSession, email: str) -> User | None:
        """Fetch a user by email, including their role information."""

        stmt = (
            select(User)
            .options(selectinload(User.role))
            .where(User.email == email)
        )

        result = await db.execute(stmt)

        return result.scalar_one_or_none()


    @staticmethod
    async def get_by_id(db: AsyncSession, user_id: UUID) -> User | None:
        """Fetch a user by ID, including their role and profile information."""

        stmt = (
            select(User)
            .options(
                selectinload(User.role),
                selectinload(User.instructor_profile),
                selectinload(User.student_profile),
            )
            .where(
                User.user_id == user_id,
                User.is_deleted.is_(False),
            )
        )

        result = await db.execute(stmt)

        return result.scalar_one_or_none()


    @staticmethod
    async def create(db: AsyncSession, user: User) -> User:
        """Add a new user to the database and return the created user instance."""
        
        db.add(user)

        await db.commit()

        await db.refresh(user)

        return user


    @staticmethod
    async def create_with_flush(db: AsyncSession, user: User) -> User:
        """Add a new user to the database, flush the session, and return the user instance."""

        db.add(user)

        await db.flush()

        return user


    @staticmethod
    async def update(db: AsyncSession, user: User) -> User:
        """Update a user in the database and return the updated user instance."""

        await db.commit()

        await db.refresh(user)

        return user

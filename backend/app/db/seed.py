from datetime import date
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
import asyncio
 
from app.db.session import SessionLocal
from app.models.role import Role
from app.models.user import User
from app.models.enums import RoleNameEnum, AccountStatusEnum, GenderEnum
from app.core.config import (
    ADMIN_EMAIL,
    ADMIN_PASSWORD,
    ADMIN_FULL_NAME,
    ADMIN_PHONE,
    ADMIN_GENDER,
    ADMIN_DOB,
)
from app.core.password import hash_password
 
 
async def seed_roles(db: AsyncSession):
    """Seed all roles if they don't exist yet."""
 
    roles = [RoleNameEnum.ADMIN, RoleNameEnum.INSTRUCTOR, RoleNameEnum.STUDENT]
 
    for role_name in roles:
 
        stmt = select(Role).where(Role.role_name == role_name)
        result = await db.execute(stmt)
        existing = result.scalar_one_or_none()
 
        if existing is None:
            db.add(Role(role_name=role_name, status="active"))
 
    await db.commit()
    print("Roles seeded")
 
 
async def seed_admin(db: AsyncSession):
    """Create default admin user if not already present."""
 
    # never want two admins in the system
    stmt = select(User).where(User.email == ADMIN_EMAIL)
    result = await db.execute(stmt)
    existing_admin = result.scalar_one_or_none()
 
    if existing_admin:
        print("Admin already exists, skipping")
        return
 
    # grab admin role before creating user
    role_stmt = select(Role).where(Role.role_name == RoleNameEnum.ADMIN.value)
    role_result = await db.execute(role_stmt)
    admin_role = role_result.scalar_one_or_none()
 
    if admin_role is None:
        print("Admin role not found, run seed_roles first")
        return
 
    admin_user = User(
        full_name=ADMIN_FULL_NAME,
        email=ADMIN_EMAIL,
        password=hash_password(ADMIN_PASSWORD),
        role_id=admin_role.role_id,
        account_status=AccountStatusEnum.ACTIVE,
        phone=ADMIN_PHONE,
        gender=GenderEnum(ADMIN_GENDER),
        date_of_birth=date.fromisoformat(ADMIN_DOB),
    )
    
    db.add(admin_user)
    await db.commit()
 
    print("Admin user seeded")
 
 
async def main():
    """Run all seeds in order - roles first, then admin."""
 
    async with SessionLocal() as db:
        await seed_roles(db)
        await seed_admin(db)
 
 
if __name__ == "__main__":
    asyncio.run(main())
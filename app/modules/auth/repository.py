
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.auth.models import User


class UserRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    # Find a user using email
    async def get_by_email(self, email: str):
        result = await self.session.execute(
            select(User).where(User.email == email)
        )

        return result.scalar_one_or_none()

    # Find a user using ID
    async def get_by_id(self, user_id: int):
        result = await self.session.execute(
            select(User).where(User.id == user_id)
        )

        return result.scalar_one_or_none()

    # Create a new user
    async def create(self, user: User):
        self.session.add(user)

        await self.session.commit()
        await self.session.refresh(user)

        return user

    # Save changes to an existing user
    async def save(self, user: User):
        await self.session.commit()

        return user

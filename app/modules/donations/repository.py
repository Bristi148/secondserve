
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.donations.models import Donation


class DonationRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, donation: Donation):
        self.session.add(donation)
        await self.session.commit()
        await self.session.refresh(donation)
        return donation

    async def get_by_id(self, donation_id: int):
        result = await self.session.execute(
            select(Donation).where(Donation.id == donation_id)
        )
        return result.scalar_one_or_none()

    async def list(
        self,
        category=None,
        status=None,
        location=None,
        search=None
    ):
        query = select(Donation)

        if category:
            query = query.where(Donation.category == category)

        if status:
            query = query.where(Donation.status == status)

        if location:
            query = query.where(Donation.location.ilike(f"%{location}%"))

        if search:
            query = query.where(Donation.food_name.ilike(f"%{search}%"))

        query = query.order_by(Donation.created_at.desc())

        result = await self.session.execute(query)
        return result.scalars().all()

    async def save(self, donation: Donation):
        await self.session.commit()
        await self.session.refresh(donation)
        return donation

    async def delete(self, donation: Donation):
        await self.session.delete(donation)
        await self.session.commit()

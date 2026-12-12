
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.donations.models import Donation
from app.modules.donations.repository import DonationRepository
from app.modules.donations.schemas import DonationCreate, DonationUpdate
from app.core.errors import NotFoundError


class DonationService:
    def __init__(self, session: AsyncSession):
        self.repository = DonationRepository(session)

    async def create(self, data: DonationCreate, user):
        donation = Donation(
            food_name=data.food_name,
            category=data.category,
            quantity=data.quantity,
            unit=data.unit,
            location=data.location,
            expiry_date=data.expiry_date,
            created_by=user.id
        )
        return await self.repository.create(donation)

    async def list(
        self,
        category=None,
        status=None,
        location=None,
        search=None
    ):
        return await self.repository.list(
            category=category,
            status=status,
            location=location,
            search=search
        )

    async def get(self, donation_id: int):
        donation = await self.repository.get_by_id(donation_id)

        if donation is None:
            raise NotFoundError("Donation not found")

        return donation

    async def update(self, donation_id: int, data: DonationUpdate):
        donation = await self.get(donation_id)

        update_data = data.model_dump(exclude_unset=True)

        for key, value in update_data.items():
            if value is not None:
             setattr(donation, key, value)

        return await self.repository.save(donation)

    async def delete(self, donation_id: int):
        donation = await self.get(donation_id)
        await self.repository.delete(donation)

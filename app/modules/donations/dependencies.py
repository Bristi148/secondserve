
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.modules.donations.service import DonationService


def get_donation_service(
    session: AsyncSession = Depends(get_db)
):
    return DonationService(session)

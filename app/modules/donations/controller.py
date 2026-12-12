
from fastapi import APIRouter, Depends, Query, status

from app.modules.donations.schemas import (
    DonationCreate,
    DonationUpdate,
    DonationResponse
)
from app.modules.donations.dependencies import get_donation_service
from app.modules.donations.service import DonationService
from app.modules.auth.dependencies import get_current_user, require_role
from app.modules.auth.models import User


router = APIRouter(prefix="/donations", tags=["Donations"])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=DonationResponse
)
async def create_donation(
    data: DonationCreate,
    donation_service: DonationService = Depends(get_donation_service),
    current_user: User = Depends(require_role("admin"))
):
    return await donation_service.create(data, current_user)


@router.get(
    "",
    response_model=list[DonationResponse]
)
async def list_donations(
    category: str | None = None,
    status: str | None = None,
    location: str | None = None,
    search: str | None = None,
    donation_service: DonationService = Depends(get_donation_service),
    current_user: User = Depends(get_current_user)
):
    return await donation_service.list(
        category=category,
        status=status,
        location=location,
        search=search
    )


@router.get(
    "/{donation_id}",
    response_model=DonationResponse
)
async def get_donation(
    donation_id: int,
    donation_service: DonationService = Depends(get_donation_service),
    current_user: User = Depends(get_current_user)
):
    return await donation_service.get(donation_id)


@router.put(
    "/{donation_id}",
    response_model=DonationResponse
)
async def update_donation(
    donation_id: int,
    data: DonationUpdate,
    donation_service: DonationService = Depends(get_donation_service),
    current_user: User = Depends(require_role("admin"))
):
    return await donation_service.update(donation_id, data)


@router.delete("/{donation_id}")
async def delete_donation(
    donation_id: int,
    donation_service: DonationService = Depends(get_donation_service),
    current_user: User = Depends(require_role("admin"))
):
    await donation_service.delete(donation_id)
    return {"message": "Donation deleted successfully"}

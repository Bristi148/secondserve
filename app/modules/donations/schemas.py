
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class DonationCreate(BaseModel):
    food_name: str
    category: str
    quantity: float = Field(gt=0)
    unit: str
    location: str
    expiry_date: date


class DonationUpdate(BaseModel):
    food_name: str | None = None
    category: str | None = None
    quantity: float | None = Field(default=None, gt=0)
    unit: str | None = None
    location: str | None = None
    expiry_date: date | None = None
    status: Literal["pending", "approved", "rejected", "cancelled"] | None = None


class DonationResponse(BaseModel):
    id: int
    food_name: str
    category: str
    quantity: float
    unit: str
    location: str
    expiry_date: date
    status: str
    created_by: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

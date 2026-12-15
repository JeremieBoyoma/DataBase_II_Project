"""Pydantic models (schemas) matching the Music Festival PostgreSQL database."""

from datetime import date, datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field, model_validator


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1, examples=["administrator"])
    password: str = Field(..., min_length=1, examples=["admin12345"])


class UserCreate(BaseModel):
    username: str = Field(..., min_length=1, examples=["newuser"])
    password: str = Field(..., min_length=1, examples=["secret123"])
    full_name: str = Field(..., min_length=1, examples=["Alex Martin"])
    email: str = Field(..., min_length=3, examples=["alex@festival.com"])
    role_id: int = Field(..., ge=1, examples=[4])


class UserUpdate(BaseModel):
    username: str = Field(..., min_length=1)
    password: Optional[str] = Field(default="", description="Leave empty to keep the current password")
    full_name: str = Field(..., min_length=1)
    email: str = Field(..., min_length=3)
    role_id: int = Field(..., ge=1)


class FestivalInput(BaseModel):
    festival_name: str = Field(..., min_length=1, examples=["Summer Beats Festival"])
    location: str = Field(..., min_length=1, examples=["Miami"])
    start_date: date = Field(..., examples=["2026-06-12"])
    end_date: date = Field(..., examples=["2026-06-14"])

    @model_validator(mode="after")
    def check_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("End date cannot be before start date.")
        return self


class ArtistInput(BaseModel):
    artist_name: str = Field(..., min_length=1, examples=["Taylor Swift"])
    genre: str = Field(..., min_length=1, examples=["Pop"])
    country: str = Field(..., min_length=1, examples=["USA"])


class ConcertInput(BaseModel):
    festival_id: int = Field(..., ge=1, examples=[1])
    concert_name: str = Field(..., min_length=1, examples=["Opening Night Concert"])
    concert_date: datetime = Field(..., examples=["2026-06-12T18:00:00"])
    venue: str = Field(..., min_length=1, examples=["Madison Arena"])
    artist_ids: list[int] = Field(default_factory=list, examples=[[301]])


class TicketCreate(BaseModel):
    concert_id: int = Field(..., ge=1, examples=[201])
    customer_name: str = Field(..., min_length=1, examples=["James Smith"])
    ticket_type: Literal["Regular", "VIP", "Student", "Standard"] = Field(..., examples=["VIP"])
    price: float = Field(..., gt=0, examples=[150.0])

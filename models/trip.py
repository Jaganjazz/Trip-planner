"""
Data models and schemas for TRIVIVA AI Travel Planner.
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, field_validator


class TripRequest(BaseModel):
    """Schema for incoming travel planning requests."""
    destination: str = Field(
        ...,
        description="Target travel destination",
        min_length=1,
        max_length=150,
    )
    days: int = Field(
        ...,
        description="Duration in days",
        ge=1,
        le=30,
    )
    persons: int = Field(
        ...,
        description="Number of travelers",
        ge=1,
        le=10,
    )
    budget: float = Field(
        ...,
        description="Total user budget in currency",
        gt=0,
    )
    interests: Optional[str] = Field(
        default="General sightseeing, local food, and iconic attractions",
        description="Optional traveler preferences and interests",
        max_length=500,
    )
    package: str = Field(
        default="Medium ⭐",
        description="Selected travel style package (Low, Medium, Premium)",
    )
    transport: str = Field(
        default="Flight ✈️",
        description="Primary transport mode (Flight, Train, Bus, Car)",
    )

    @field_validator("destination")
    @classmethod
    def validate_destination(cls, v: str) -> str:
        clean = v.strip()
        if not clean:
            raise ValueError("Destination cannot be empty.")
        return clean

    @field_validator("interests")
    @classmethod
    def validate_interests(cls, v: Optional[str]) -> str:
        if not v or not v.strip():
            return "General sightseeing, local food, and iconic attractions"
        return v.strip()


class BudgetBreakdown(BaseModel):
    """Itemized trip cost breakdown."""
    transport: int
    hotel: int
    food: int
    activities: int
    total: int
    budget: float
    remaining: float
    within_budget: bool
    currency_symbol: str = "₹"


class DayPlan(BaseModel):
    """Itinerary schedule for a single day."""
    day: int
    title: str
    morning: str
    afternoon: str
    evening: str
    food: str
    estimated_cost: str


class Recommendations(BaseModel):
    """Curated travel recommendations."""
    food: List[str] = Field(default_factory=list)
    places: List[str] = Field(default_factory=list)
    tips: List[str] = Field(default_factory=list)


class TripSummary(BaseModel):
    """High-level summary of the planned journey."""
    destination: str
    duration: str
    travelers: str
    style: str


class TripResponse(BaseModel):
    """Standardized response from the TRIVIVA AI engine."""
    success: bool
    trip_summary: Optional[TripSummary] = None
    overview: Optional[str] = None
    budget: Optional[BudgetBreakdown] = None
    days: List[DayPlan] = Field(default_factory=list)
    recommendations: Optional[Recommendations] = None
    error: Optional[str] = None

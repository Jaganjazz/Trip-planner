"""
TRIVIVA Budget Calculation Engine.
Calculates realistic parametric estimates for transport, hotel, food, and activities.
"""

from typing import Dict, Any
from models.trip import BudgetBreakdown


def calculate_trip_cost(
    days: int,
    persons: int,
    package: str,
    transport: str,
    user_budget: float,
    currency_symbol: str = "₹",
) -> BudgetBreakdown:
    """
    Computes an itemized breakdown of estimated trip costs based on duration,
    traveler count, package tier, and transport mode.
    """
    transport_rates = {
        "Flight ✈️": 5000,
        "Train 🚆": 1000,
        "Bus 🚌": 700,
        "Car 🚗": 2000,
    }

    # Rates per traveler per day
    if "Low" in package:
        hotel_rate, food_rate, activity_rate = 1200, 600, 700
    elif "Premium" in package:
        hotel_rate, food_rate, activity_rate = 4000, 1800, 2500
    else:  # Medium / Balanced
        hotel_rate, food_rate, activity_rate = 2200, 1000, 1200

    base_transport = transport_rates.get(transport, 2000)
    transport_cost = base_transport * persons
    hotel_cost = hotel_rate * days * persons
    food_cost = food_rate * days * persons
    activity_cost = activity_rate * days * persons
    total_cost = transport_cost + hotel_cost + food_cost + activity_cost

    remaining = user_budget - total_cost
    within_budget = total_cost <= user_budget

    return BudgetBreakdown(
        transport=transport_cost,
        hotel=hotel_cost,
        food=food_cost,
        activities=activity_cost,
        total=total_cost,
        budget=user_budget,
        remaining=remaining,
        within_budget=within_budget,
        currency_symbol=currency_symbol,
    )

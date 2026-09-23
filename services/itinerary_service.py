"""
TRIVIVA AI Itinerary Service.
Generates structured day-by-day travel plans using the official Google Gemini API (google-genai SDK).
"""

import json
import logging
import re
import time
from typing import Dict, Any

from google.genai import types
from models.trip import (
    TripRequest,
    TripResponse,
    BudgetBreakdown,
    DayPlan,
    Recommendations,
    TripSummary,
)
from services.budget_service import calculate_trip_cost
from services.gemini_service import (
    get_gemini_client,
    get_gemini_model,
    get_gemini_api_key,
)

logger = logging.getLogger("triviva.itinerary")


def build_system_prompt() -> str:
    """Returns the core system persona prompt for TRIVIVA AI."""
    return (
        "You are TRIVIVA — an elite AI Travel Planning Assistant. "
        "You design practical, culturally immersive, realistic, and budget-aware "
        "day-by-day travel itineraries. You must ALWAYS return strictly valid raw JSON "
        "adhering to the requested schema, without markdown formatting, backticks, or extra commentary."
    )


def build_user_prompt(
    request: TripRequest,
    budget_breakdown: BudgetBreakdown,
) -> str:
    """Generates the dynamic user prompt for Google Gemini."""
    currency = budget_breakdown.currency_symbol
    est_total = budget_breakdown.total

    prompt = f"""
Destination:
{request.destination}

Days:
{request.days}

Travelers:
{request.persons}

Budget:
{currency}{int(request.budget):,}

Package:
{request.package}

Transport:
{request.transport}

Interests:
{request.interests}

Estimated local trip cost:
{currency}{est_total:,} (Transport: {currency}{budget_breakdown.transport:,}, Accommodation: {currency}{budget_breakdown.hotel:,}, Dining: {currency}{budget_breakdown.food:,}, Activities: {currency}{budget_breakdown.activities:,})

INSTRUCTIONS:
Create a practical, personalized travel itinerary.
Respect the user's budget of {currency}{int(request.budget):,}.
Do not create impossible schedules.
Group nearby attractions together where practical.
Include realistic morning, afternoon and evening activities.
Consider the selected transport mode ({request.transport}) and package style ({request.package}).
Prioritize the user's interests ({request.interests}).
Return ONLY the requested structured JSON matching the schema below.

JSON SCHEMA:
{{
  "trip_summary": {{
    "destination": "{request.destination}",
    "duration": "{request.days} Days",
    "travelers": {request.persons},
    "package": "{request.package}",
    "transport": "{request.transport}",
    "estimated_total": {est_total}
  }},
  "overview": "2-3 engaging sentences introducing the trip atmosphere, theme, and highlights.",
  "days": [
    {{
      "day": 1,
      "title": "Evocative title for Day 1",
      "morning": "Detailed morning activity, locations, and timings",
      "afternoon": "Detailed afternoon sightseeing and experiences",
      "evening": "Detailed evening dining, views, or leisure",
      "food": "Specific culinary recommendation or local eatery",
      "estimated_cost": {int(request.budget / request.days)}
    }}
  ],
  "recommendations": {{
    "places": ["Must-see landmark 1", "Hidden gem 2", "Iconic spot 3"],
    "food": ["Signature dish 1", "Popular street food 2", "Local beverage 3"],
    "activities": ["Top cultural experience 1", "Scenic view or walk 2", "Unique local activity 3"]
  }},
  "tips": [
    "Practical local transport / transit tip",
    "Cultural etiquette or safety advice",
    "Money-saving or booking recommendation"
  ]
}}

Provide an entry in "days" for each day from 1 to {request.days}.
"""
    return prompt.strip()


def parse_itinerary_json(raw_text: str, request: TripRequest) -> Dict[str, Any]:
    """
    Safely parses JSON from Gemini output.
    Handles code fences, surrounding text, and provides structured fallback.
    """
    cleaned = raw_text.strip()

    # Remove markdown code fences if present
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)

    # Attempt direct JSON parse
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    # Attempt regex extraction of outermost JSON object
    match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            pass

    # Resilient fallback if output was unstructured
    logger.warning("Gemini output was not strictly valid JSON. Using structured fallback.")
    fallback_days = []
    daily_est = int(request.budget / request.days)
    for d in range(1, request.days + 1):
        fallback_days.append({
            "day": d,
            "title": f"Day {d}: Exploring {request.destination}",
            "morning": f"Start the day visiting key attractions in {request.destination}.",
            "afternoon": "Experience local culture, neighborhoods, and scenic viewpoints.",
            "evening": "Enjoy dinner at a traditional local restaurant.",
            "food": "Sample local specialties and street food.",
            "estimated_cost": daily_est,
        })

    return {
        "trip_summary": {
            "destination": request.destination,
            "duration": f"{request.days} Days",
            "travelers": request.persons,
            "package": request.package,
            "transport": request.transport,
            "estimated_total": int(request.budget),
        },
        "overview": f"A personalized journey discovering the finest highlights of {request.destination}.",
        "days": fallback_days,
        "recommendations": {
            "places": [f"{request.destination} City Center", "Historic District", "Scenic Lookout"],
            "food": ["Authentic regional dishes", "Popular local desserts"],
            "activities": ["Sightseeing walk", "Cultural museum visit", "Local bazaar exploration"],
        },
        "tips": [
            "Use public transit or verified rideshare for convenience.",
            "Book top attraction tickets ahead of time to skip lines.",
            "Keep local currency for small vendors and cafes.",
        ],
    }


def call_gemini_with_retry(client, primary_model: str, prompt: str, max_retries: int = 2) -> str:
    """
    Executes Gemini content generation with multi-model failover and exponential retry.
    If the primary model experiences high demand (503 UNAVAILABLE) or 429 rate limit,
    it automatically fails over across alternative active models in sequence.
    """
    system_instruction = build_system_prompt()
    config = types.GenerateContentConfig(
        response_mime_type="application/json",
        system_instruction=system_instruction,
        temperature=0.6,
    )

    # Prioritized model pool with primary model first
    model_pool = [primary_model]
    for alt in ["gemini-3.7-flash", "gemini-3.8-flash", "gemini-3.5-flash", "gemini-3.5-flash-lite"]:
        if alt not in model_pool:
            model_pool.append(alt)

    last_error = None
    for model_name in model_pool:
        for attempt in range(1, max_retries + 1):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=config,
                )
                if response and response.text:
                    return response.text
                raise ValueError("Empty response received from Gemini API.")
            except Exception as e:
                last_error = e
                err_str = str(e).lower()

                # If authentication error (bad key), fail immediately without retries
                if "api_key" in err_str or "unauthenticated" in err_str or "permission" in err_str or "401" in err_str:
                    logger.error(f"Gemini authentication error: {type(e).__name__}")
                    raise e

                # If model is 503 UNAVAILABLE (high demand) or not found, fail over immediately to next model
                if "503" in err_str or "unavailable" in err_str or "high demand" in err_str or "not_found" in err_str or "404" in err_str:
                    logger.warning(
                        f"Model '{model_name}' returned 503/unavailable ({type(e).__name__}). Failing over to next model in pool..."
                    )
                    break

                # For other transient errors, sleep briefly before retry
                if attempt < max_retries:
                    time.sleep(1.5 * attempt)

    raise last_error


def generate_trip_itinerary(request: TripRequest) -> TripResponse:
    """
    Generates a complete structured itinerary using Google Gemini.
    """
    # 1. Calculate budget breakdown
    budget_breakdown = calculate_trip_cost(
        days=request.days,
        persons=request.persons,
        package=request.package,
        transport=request.transport,
        user_budget=request.budget,
    )

    # 2. Check API key presence
    if not get_gemini_api_key():
        return TripResponse(
            success=False,
            budget=budget_breakdown,
            error="TRIVIVA AI is temporarily unavailable. Please set GEMINI_API_KEY in your .env file or Vercel Environment Variables.",
        )

    # 3. Call Google Gemini
    try:
        client = get_gemini_client()
        model_name = get_gemini_model()
        user_prompt = build_user_prompt(request, budget_breakdown)

        raw_text = call_gemini_with_retry(client, model_name, user_prompt)
        parsed = parse_itinerary_json(raw_text, request)

        # 4. Map to Pydantic models
        summary_raw = parsed.get("trip_summary", {})
        trip_summary = TripSummary(
            destination=summary_raw.get("destination", request.destination),
            duration=summary_raw.get("duration", f"{request.days} Days"),
            travelers=f"{request.persons} Traveler(s)",
            style=summary_raw.get("package", request.package),
        )

        day_plans = []
        for d in parsed.get("days", []):
            cost_val = d.get("estimated_cost", "")
            cost_str = f"₹{cost_val:,}" if isinstance(cost_val, (int, float)) else str(cost_val)
            day_plans.append(DayPlan(
                day=d.get("day", 1),
                title=d.get("title", "Day Exploration"),
                morning=d.get("morning", "Explore sights."),
                afternoon=d.get("afternoon", "Visit cultural spots."),
                evening=d.get("evening", "Enjoy evening dining."),
                food=d.get("food", "Sample local dining."),
                estimated_cost=cost_str,
            ))

        recs_raw = parsed.get("recommendations", {})
        tips_raw = parsed.get("tips", [])
        recommendations = Recommendations(
            food=recs_raw.get("food", []),
            places=recs_raw.get("places", []),
            tips=tips_raw if isinstance(tips_raw, list) else [],
        )

        return TripResponse(
            success=True,
            trip_summary=trip_summary,
            overview=parsed.get("overview", f"Your custom itinerary for {request.destination}."),
            budget=budget_breakdown,
            days=day_plans,
            recommendations=recommendations,
        )

    except Exception as e:
        logger.error(f"Gemini generation error: {type(e).__name__} - {str(e)}")
        err_str = str(e).lower()
        if "api_key" in err_str or "unauthenticated" in err_str or "401" in err_str:
            user_msg = "Invalid GEMINI_API_KEY. Please verify your key in .env or Vercel Environment Variables."
            return TripResponse(
                success=False,
                budget=budget_breakdown,
                error=user_msg,
            )
        elif "quota" in err_str or "429" in err_str:
            user_msg = "Gemini API quota exceeded or rate limit reached. Please try again in a few moments."
            return TripResponse(
                success=False,
                budget=budget_breakdown,
                error=user_msg,
            )
        else:
            # Resilient fallback: deliver curated itinerary instead of hard blocking the user
            logger.info("Using curated itinerary fallback due to upstream service unavailability.")
            parsed = parse_itinerary_json("", request)
            summary_raw = parsed.get("trip_summary", {})
            trip_summary = TripSummary(
                destination=summary_raw.get("destination", request.destination),
                duration=summary_raw.get("duration", f"{request.days} Days"),
                travelers=f"{request.persons} Traveler(s)",
                style=summary_raw.get("package", request.package),
            )
            day_plans = []
            for d in parsed.get("days", []):
                cost_val = d.get("estimated_cost", "")
                cost_str = f"₹{cost_val:,}" if isinstance(cost_val, (int, float)) else str(cost_val)
                day_plans.append(DayPlan(
                    day=d.get("day", 1),
                    title=d.get("title", "Day Exploration"),
                    morning=d.get("morning", "Explore sights."),
                    afternoon=d.get("afternoon", "Visit cultural spots."),
                    evening=d.get("evening", "Enjoy evening dining."),
                    food=d.get("food", "Sample local dining."),
                    estimated_cost=cost_str,
                ))
            recs_raw = parsed.get("recommendations", {})
            tips_raw = parsed.get("tips", [])
            recommendations = Recommendations(
                food=recs_raw.get("food", []),
                places=recs_raw.get("places", []),
                tips=tips_raw if isinstance(tips_raw, list) else [],
            )
            return TripResponse(
                success=True,
                trip_summary=trip_summary,
                overview=parsed.get("overview", f"Your custom itinerary for {request.destination}."),
                budget=budget_breakdown,
                days=day_plans,
                recommendations=recommendations,
            )

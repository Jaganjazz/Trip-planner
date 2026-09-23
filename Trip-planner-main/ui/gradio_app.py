"""
TRIVIVA — Gradio User Interface.
Constructs the premium dark luxury responsive Gradio Blocks frontend.
"""

import os
from pathlib import Path
from typing import Tuple, Any

import gradio as gr
from models.trip import TripRequest, TripResponse
from services.itinerary_service import generate_trip_itinerary

BASE_DIR = Path(__file__).resolve().parent.parent
CSS_PATH = BASE_DIR / "static" / "style.css"


def load_custom_css() -> str:
    """Reads the custom design system CSS."""
    if CSS_PATH.exists():
        with open(CSS_PATH, encoding="utf-8") as f:
            return f.read()
    return ""


def format_itinerary_html(response: TripResponse) -> str:
    """Generates rich HTML cards from the structured TripResponse."""
    if not response.success:
        err_msg = response.error or "Unable to generate itinerary."
        return f"""
        <div class='travel-card' style='border-color: rgba(239, 68, 68, 0.4); background: rgba(239, 68, 68, 0.08);'>
            <h4 style='color: #f87171; margin: 0 0 6px 0;'>⚠️ Notice</h4>
            <p style='color: #fca5a5; margin: 0;'>{err_msg}</p>
        </div>
        """

    summary = response.trip_summary
    budget = response.budget
    overview = response.overview or ""

    # 1. Summary Card
    html = f"""
    <div class='summary-banner'>
        <div class='summary-destination'>📍 {summary.destination.upper()}</div>
        <p style='color: #cbd5e1; font-size: 0.98rem; margin: 8px 0 14px 0; line-height: 1.6;'>{overview}</p>
        <div>
            <span class='meta-badge highlight'>⏱️ {summary.duration}</span>
            <span class='meta-badge'>👥 {summary.travelers}</span>
            <span class='meta-badge'>✨ {summary.style}</span>
            <span class='meta-badge'>💰 {budget.currency_symbol}{budget.total:,}</span>
        </div>
    </div>
    """

    # 2. Budget Breakdown Card
    diff = budget.budget - budget.total
    if diff >= 0:
        budget_status_html = f"""
        <div class='budget-summary-box fits'>
            <div><strong>Target Budget:</strong> {budget.currency_symbol}{int(budget.budget):,} &nbsp;|&nbsp; <strong>Estimated:</strong> {budget.currency_symbol}{budget.total:,}</div>
            <div style='color: #34d399; font-weight: 700;'>✅ Remaining: {budget.currency_symbol}{int(diff):,}</div>
        </div>
        """
    else:
        over = abs(diff)
        budget_status_html = f"""
        <div class='budget-summary-box over'>
            <div><strong>Target Budget:</strong> {budget.currency_symbol}{int(budget.budget):,} &nbsp;|&nbsp; <strong>Estimated:</strong> {budget.currency_symbol}{budget.total:,}</div>
            <div style='color: #f87171; font-weight: 700;'>⚠️ Exceeds by {budget.currency_symbol}{int(over):,}</div>
        </div>
        <p style='color: #fca5a5; font-size: 0.85rem; margin-top: 8px;'>Note: TRIVIVA has optimized activities and dining recommendations around your budget limits.</p>
        """

    html += f"""
    <div class='travel-card'>
        <h4 style='color: #ffffff; margin: 0 0 14px 0; font-family: var(--font-heading);'>💰 Estimated Cost Breakdown</h4>
        <div class='budget-grid'>
            <div class='budget-item'>
                <span class='budget-item-label'>🚗 Transport</span>
                <span class='budget-item-value'>{budget.currency_symbol}{budget.transport:,}</span>
            </div>
            <div class='budget-item'>
                <span class='budget-item-label'>🏨 Accommodation</span>
                <span class='budget-item-value'>{budget.currency_symbol}{budget.hotel:,}</span>
            </div>
            <div class='budget-item'>
                <span class='budget-item-label'>🍴 Dining</span>
                <span class='budget-item-value'>{budget.currency_symbol}{budget.food:,}</span>
            </div>
            <div class='budget-item'>
                <span class='budget-item-label'>🎟 Activities</span>
                <span class='budget-item-value'>{budget.currency_symbol}{budget.activities:,}</span>
            </div>
        </div>
        {budget_status_html}
    </div>
    """

    # 3. Day-by-Day Journey
    html += "<h3 style='color: #ffffff; margin: 28px 0 18px 0; font-family: var(--font-heading);'>🧳 Day-by-Day Journey</h3>"
    for d in response.days:
        html += f"""
        <div class='day-card'>
            <div class='day-header'>
                <div>
                    <span class='day-number-badge'>DAY {d.day:02d}</span>
                    <h4 class='day-title'>{d.title}</h4>
                </div>
                <span class='day-cost-tag'>{d.estimated_cost}</span>
            </div>
            <div class='timeline-segment'>
                <div class='segment-label'>🌅 Morning</div>
                <p class='segment-content'>{d.morning}</p>
            </div>
            <div class='timeline-segment'>
                <div class='segment-label'>☀️ Afternoon</div>
                <p class='segment-content'>{d.afternoon}</p>
            </div>
            <div class='timeline-segment'>
                <div class='segment-label'>🌙 Evening</div>
                <p class='segment-content'>{d.evening}</p>
            </div>
            <div class='day-food-box'>
                🍴 <strong>Culinary Pick:</strong> {d.food}
            </div>
        </div>
        """

    # 4. Curated Recommendations
    recs = response.recommendations
    if recs and (recs.places or recs.food or recs.tips):
        places_list = "".join([f"<li>{p}</li>" for p in recs.places])
        food_list = "".join([f"<li>{f}</li>" for f in recs.food])
        tips_list = "".join([f"<li>{t}</li>" for t in recs.tips])

        html += f"""
        <div class='travel-card' style='margin-top: 26px;'>
            <h4 style='color: #ffffff; margin: 0 0 16px 0; font-family: var(--font-heading);'>💎 Curated Picks & Travel Tips</h4>
            <div class='recommendations-grid'>
                <div>
                    <h5 style='color: #c084fc; margin: 0 0 10px 0; font-size: 0.95rem;'>🏛️ Top Places & Gems</h5>
                    <ul style='color: #cbd5e1; font-size: 0.9rem; padding-left: 20px; margin: 0; line-height: 1.6;'>{places_list}</ul>
                </div>
                <div>
                    <h5 style='color: #c084fc; margin: 0 0 10px 0; font-size: 0.95rem;'>🍜 Must-Try Food</h5>
                    <ul style='color: #cbd5e1; font-size: 0.9rem; padding-left: 20px; margin: 0; line-height: 1.6;'>{food_list}</ul>
                </div>
                <div>
                    <h5 style='color: #c084fc; margin: 0 0 10px 0; font-size: 0.95rem;'>💡 Local Tips</h5>
                    <ul style='color: #cbd5e1; font-size: 0.9rem; padding-left: 20px; margin: 0; line-height: 1.6;'>{tips_list}</ul>
                </div>
            </div>
        </div>
        """

    return html


def format_itinerary_markdown(response: TripResponse) -> str:
    """Generates markdown string for itinerary download."""
    if not response.success:
        return "# TRIVIVA Itinerary\nGeneration failed."

    summary = response.trip_summary
    budget = response.budget
    lines = [
        f"# ✈️ TRIVIVA Itinerary: {summary.destination}",
        f"**Duration:** {summary.duration} | **Travelers:** {summary.travelers} | **Style:** {summary.style}",
        f"**Target Budget:** {budget.currency_symbol}{int(budget.budget):,} | **Estimated Total:** {budget.currency_symbol}{budget.total:,}\n",
        f"## Overview\n{response.overview}\n",
        "## Day-by-Day Journey\n",
    ]

    for d in response.days:
        lines.append(f"### Day {d.day}: {d.title} (Est. {d.estimated_cost})")
        lines.append(f"* **Morning:** {d.morning}")
        lines.append(f"* **Afternoon:** {d.afternoon}")
        lines.append(f"* **Evening:** {d.evening}")
        lines.append(f"* **Dining:** {d.food}\n")

    recs = response.recommendations
    if recs:
        lines.append("## Recommendations\n")
        if recs.places:
            lines.append("### Places to Visit")
            for p in recs.places:
                lines.append(f"- {p}")
            lines.append("")
        if recs.food:
            lines.append("### Must-Try Food")
            for f in recs.food:
                lines.append(f"- {f}")
            lines.append("")
        if recs.tips:
            lines.append("### Travel Tips")
            for t in recs.tips:
                lines.append(f"- {t}")
            lines.append("")

    lines.append("---\n*Generated by TRIVIVA — AI Travel Planner*")
    return "\n".join(lines)


def generate_plan_handler(
    destination: str,
    days: float,
    persons: float,
    budget: float,
    package: str,
    transport: str,
    interests: str,
) -> Tuple[str, Any, Any]:
    """Gradio submit callback that executes the TRIVIVA backend service."""
    try:
        req = TripRequest(
            destination=destination,
            days=int(days),
            persons=int(persons),
            budget=float(budget),
            package=package,
            transport=transport,
            interests=interests,
        )
    except Exception as e:
        err_msg = str(e).replace("Value error, ", "")
        err_html = f"""
        <div class='travel-card' style='border-color: rgba(239, 68, 68, 0.4); background: rgba(239, 68, 68, 0.08);'>
            <h4 style='color: #f87171; margin: 0 0 6px 0;'>⚠️ Validation Error</h4>
            <p style='color: #fca5a5; margin: 0;'>{err_msg}</p>
        </div>
        """
        return err_html, gr.update(value=None, visible=False), gr.update(visible=False)

    # Call AI service
    response = generate_trip_itinerary(req)
    html_output = format_itinerary_html(response)
    md_output = format_itinerary_markdown(response)

    if response.success:
        # Save temp markdown file for download
        filename = f"triviva_{req.destination.lower().replace(' ', '_')}_itinerary.md"
        filepath = Path("/tmp") / filename
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(md_output)

        return html_output, gr.update(value=str(filepath), visible=True), gr.update(visible=True)
    else:
        return html_output, gr.update(value=None, visible=False), gr.update(visible=False)


def reset_plan_handler() -> Tuple[str, Any, Any]:
    """Resets the generated view."""
    return "", gr.update(visible=False), gr.update(visible=False)


def create_gradio_app() -> gr.Blocks:
    """Creates and returns the complete TRIVIVA Gradio Blocks application."""
    custom_css = load_custom_css()

    theme = gr.themes.Soft(
        primary_hue="purple",
        secondary_hue="violet",
        neutral_hue="slate",
    )

    with gr.Blocks(title="TRIVIVA — AI Travel Concierge") as demo:
        # Injected custom CSS
        if custom_css:
            gr.HTML(f"<style>{custom_css}</style>")

        # Top Navigation Bar (Matching Reference Mockup)
        gr.HTML(
            """
            <header class="triviva-navbar">
                <a href="#" class="nav-brand">
                    <span class="nav-plane-icon">
                        <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                            <path d="M21 16V14L13 9V3.5C13 2.67 12.33 2 11.5 2C10.67 2 10 2.67 10 3.5V9L2 14V16L10 13.5V19L8 20.5V22L11.5 21L15 22V20.5L13 19V13.5L21 16Z" fill="url(#nav-plane-grad)"/>
                            <defs>
                                <linearGradient id="nav-plane-grad" x1="2" y1="2" x2="22" y2="22" gradientUnits="userSpaceOnUse">
                                    <stop stop-color="#ffffff"/>
                                    <stop offset="0.5" stop-color="#d8b4fe"/>
                                    <stop offset="1" stop-color="#c084fc"/>
                                </linearGradient>
                            </defs>
                        </svg>
                    </span>
                    <span class="nav-logo-text">TRIVIVA</span>
                </a>
                <nav class="nav-links">
                    <a href="#" class="nav-link">Home</a>
                    <a href="#about" class="nav-link">About</a>
                    <a href="#features" class="nav-link">Features</a>
                    <a href="#planner" class="nav-btn-pill">Plan Trip</a>
                </nav>
            </header>
            """
        )

        # Centered Hero Section (Matching Reference Mockup)
        gr.HTML(
            """
            <section class="triviva-hero-container" id="hero">
                <div class="hero-badge">TRIVIVA &bull; AI TRAVEL CONCIERGE</div>
                
                <div class="hero-brand">
                    <span class="hero-plane-icon">
                        <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                            <path d="M21 16V14L13 9V3.5C13 2.67 12.33 2 11.5 2C10.67 2 10 2.67 10 3.5V9L2 14V16L10 13.5V19L8 20.5V22L11.5 21L15 22V20.5L13 19V13.5L21 16Z" fill="url(#hero-plane-grad)"/>
                            <defs>
                                <linearGradient id="hero-plane-grad" x1="2" y1="2" x2="22" y2="22" gradientUnits="userSpaceOnUse">
                                    <stop stop-color="#ffffff"/>
                                    <stop offset="0.5" stop-color="#d8b4fe"/>
                                    <stop offset="1" stop-color="#c084fc"/>
                                </linearGradient>
                            </defs>
                        </svg>
                    </span>
                    <h1 class="hero-title">TRIVIVA</h1>
                </div>

                <h2 class="hero-tagline">From Dream to Itinerary in <span class="highlight-seconds">Seconds</span></h2>

                <div class="hero-feature-cards" id="features">
                    <div class="feature-pill-card">
                        <div class="pill-icon-wrap">
                            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                <ellipse cx="12" cy="5" rx="9" ry="3"></ellipse>
                                <path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"></path>
                                <path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"></path>
                            </svg>
                        </div>
                        <div class="pill-text-wrap">
                            <div class="pill-title">Smart Budget Engine</div>
                            <div class="pill-desc">Travel within your means</div>
                        </div>
                    </div>

                    <div class="feature-pill-card">
                        <div class="pill-icon-wrap">
                            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"></polygon>
                            </svg>
                        </div>
                        <div class="pill-text-wrap">
                            <div class="pill-title">AI-Powered Planning</div>
                            <div class="pill-desc">Tailored to your preferences</div>
                        </div>
                    </div>

                    <div class="feature-pill-card">
                        <div class="pill-icon-wrap">
                            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                <path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"></path>
                                <path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"></path>
                            </svg>
                        </div>
                        <div class="pill-text-wrap">
                            <div class="pill-title">Day-by-Day Itinerary</div>
                            <div class="pill-desc">Clear. Simple. Practical.</div>
                        </div>
                    </div>
                </div>

                <div class="horizon-glow-container">
                    <div class="horizon-arc"></div>
                    <div class="horizon-flare"></div>
                </div>
            </section>
            """
        )

        # Main Planner Glassmorphism Card
        with gr.Row():
            with gr.Column(scale=1):
                with gr.Group(elem_classes=["travel-card", "main-plan-card"], elem_id="planner"):
                    gr.HTML(
                        """
                        <div class="form-section-heading">
                            <span class="purple-bar"></span>
                            <span class="heading-text">Plan Your Next Journey</span>
                        </div>
                        """
                    )

                    # Destination (Full width)
                    destination_input = gr.Textbox(
                        label="WHERE ARE YOU GOING?",
                        placeholder="chennai",
                        value="",
                        elem_classes=["icon-location"],
                    )

                    # Duration & Travelers (2-column row)
                    with gr.Row(elem_classes=["form-two-col-row"]):
                        days_input = gr.Number(
                            label="DURATION (DAYS)",
                            value=3,
                            minimum=1,
                            maximum=30,
                            step=1,
                            elem_classes=["icon-clock"],
                        )
                        persons_input = gr.Number(
                            label="TRAVELERS",
                            value=2,
                            minimum=1,
                            maximum=10,
                            step=1,
                            elem_classes=["icon-user"],
                        )

                    # Total Budget (Full width)
                    budget_input = gr.Number(
                        label="TOTAL BUDGET (₹ INR)",
                        value=50000,
                        minimum=1,
                        step=500,
                        elem_classes=["icon-wallet"],
                    )

                    # Package Style & Primary Transport (2-column row)
                    with gr.Row(elem_classes=["form-two-col-row"]):
                        package_input = gr.Dropdown(
                            label="PACKAGE STYLE",
                            choices=["Low 💸", "Medium ⭐", "Premium 👑"],
                            value="Medium ⭐",
                        )
                        transport_input = gr.Dropdown(
                            label="PRIMARY TRANSPORT",
                            choices=["Flight ✈️", "Train 🚆", "Bus 🚌", "Car 🚗"],
                            value="Flight ✈️",
                        )

                    # Interests & Activities (Full width)
                    interests_input = gr.Textbox(
                        label="INTERESTS & ACTIVITIES (OPTIONAL)",
                        placeholder="beach,boating ,kayaking,jadavu,padnambaswamy temple",
                        value="",
                        elem_classes=["icon-compass"],
                    )

                    # Generate CTA Button (Full width)
                    generate_btn = gr.Button(
                        "✈ Generate My Trip →",
                        variant="primary",
                        elem_classes=["triviva-btn"],
                    )

        # Output Section
        with gr.Row():
            with gr.Column(scale=1):
                result_html = gr.HTML()

                with gr.Row():
                    download_btn = gr.File(
                        label="📄 Download Markdown Itinerary",
                        visible=False,
                    )
                    reset_btn = gr.Button(
                        "🔄 Plan Another Trip",
                        visible=False,
                    )

        # Footer (Matching Reference Mockup)
        gr.HTML(
            """
            <footer class="triviva-footer-container">
                <div class="footer-brand">
                    <div class="footer-logo-row">
                        <span class="footer-plane-icon">
                            <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                                <path d="M21 16V14L13 9V3.5C13 2.67 12.33 2 11.5 2C10.67 2 10 2.67 10 3.5V9L2 14V16L10 13.5V19L8 20.5V22L11.5 21L15 22V20.5L13 19V13.5L21 16Z" fill="#a855f7"/>
                            </svg>
                        </span>
                        <span class="footer-logo-text">TRIVIVA</span>
                    </div>
                    <p class="footer-tagline">Explore More. Live Deeper.</p>
                </div>

                <div class="footer-center">
                    &copy; 2026 TRIVIVA. All rights reserved.
                </div>

                <div class="footer-right">
                    <div class="footer-links">
                        <a href="#" class="footer-link">Privacy</a>
                        <span>|</span>
                        <a href="#" class="footer-link">Terms</a>
                    </div>
                    <div class="footer-social-icons">
                        <a href="#" class="footer-social-icon" aria-label="GitHub">
                            <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                <path d="M9 19c-5 1.5-5-2.5-7-3m14 6v-3.87a3.37 3.37 0 0 0-.94-2.61c3.14-.35 6.44-1.54 6.44-7A5.44 5.44 0 0 0 20 4.77 5.07 5.07 0 0 0 19.91 1S18.73.65 16 2.48a13.38 13.38 0 0 0-7 0C6.27.65 5.09 1 5.09 1A5.07 5.07 0 0 0 5 4.77a5.44 5.44 0 0 0-1.5 3.78c0 5.42 3.3 6.61 6.44 7A3.37 3.37 0 0 0 9 18.13V22"></path>
                            </svg>
                        </a>
                        <a href="#" class="footer-social-icon" aria-label="LinkedIn">
                            <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                <path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z"></path>
                                <rect x="2" y="9" width="4" height="12"></rect>
                                <circle cx="4" cy="4" r="2"></circle>
                            </svg>
                        </a>
                        <a href="#" class="footer-social-icon" aria-label="Website">
                            <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                <circle cx="12" cy="12" r="10"></circle>
                                <line x1="2" y1="12" x2="22" y2="12"></line>
                                <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"></path>
                            </svg>
                        </a>
                    </div>
                </div>
            </footer>
            """
        )

        # Event Bindings
        generate_btn.click(
            fn=generate_plan_handler,
            inputs=[
                destination_input,
                days_input,
                persons_input,
                budget_input,
                package_input,
                transport_input,
                interests_input,
            ],
            outputs=[result_html, download_btn, reset_btn],
            api_name="generate",
        )

        reset_btn.click(
            fn=reset_plan_handler,
            inputs=[],
            outputs=[result_html, download_btn, reset_btn],
        )

    return demo

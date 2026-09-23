"""
Vercel Serverless Entrypoint & FastAPI Application.
Exposes POST /api/generate, GET /api/health, and mounts the TRIVIVA web application.
"""

import os
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles

from models.trip import TripRequest, TripResponse
from services.gemini_service import check_gemini_configuration
from services.itinerary_service import generate_trip_itinerary
from ui.gradio_app import create_gradio_app
import gradio as gr

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(
    title="TRIVIVA API",
    description="AI Travel Planning Concierge API (Powered by Google Gemini)",
    version="2.0.0",
)

# CORS Configuration
# For production on Vercel, allow same-origin and configurable domains
allowed_origins = os.getenv("ALLOWED_ORIGINS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check():
    """Health status and diagnostic endpoint."""
    is_healthy, diag_msg = check_gemini_configuration()
    return {
        "status": "online" if is_healthy else "degraded",
        "service": "TRIVIVA AI Travel Planner",
        "version": "2.0.0",
        "ai_provider": "Google Gemini",
        "gemini_status": diag_msg,
    }


@app.post("/api/generate", response_model=TripResponse)
def generate_itinerary_endpoint(request: TripRequest):
    """
    Generate an AI itinerary for the requested travel specifications.
    The Gemini API key is retrieved securely from the backend environment.
    """
    try:
        response = generate_trip_itinerary(request)
        return response
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail="Failed to generate itinerary. Please try again later.",
        )


# Serve root landing UI
@app.get("/", response_class=HTMLResponse)
def root_ui():
    """Serves the responsive TRIVIVA UI."""
    index_path = STATIC_DIR / "index.html"
    if index_path.exists():
        with open(index_path, encoding="utf-8") as f:
            return f.read()
    return "<h1>TRIVIVA AI Travel Planner</h1><p>Visit /gradio for the Gradio Interface</p>"


# Serve static CSS
@app.get("/static/style.css")
def serve_css():
    css_path = STATIC_DIR / "style.css"
    if css_path.exists():
        return FileResponse(css_path, media_type="text/css")
    raise HTTPException(status_code=404, detail="CSS not found")


# Mount Gradio interface at /gradio
try:
    gradio_demo = create_gradio_app()
    app = gr.mount_gradio_app(app, gradio_demo, path="/gradio")
except Exception as e:
    # Graceful degradation if running in constrained serverless cold start
    pass

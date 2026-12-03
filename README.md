
<img width="1366" height="768" alt="triviva" src="https://github.com/user-attachments/assets/690fd4d8-bf0a-4960-965f-a87f8c159233" />

# ✈️ TRIVIVA — AI Travel Planner
**From Dream to Itinerary in Seconds**

TRIVIVA is a modern, production-grade AI travel planning concierge. Built with **Gradio**, **FastAPI**, and powered by **Google Gemini** via the official `google-genai` SDK, TRIVIVA transforms traveler preferences, budgets, and styles into beautifully structured day-by-day itineraries in seconds.

---

## 🏗️ Architecture Overview

```text
                 ┌────────────────────────────────┐
                 │       TRAVELER / CLIENT        │
                 │                                │
                 │  Destination · Duration · Days │
                 │  Travelers · Budget · Style    │
                 └───────────────┬────────────────┘
                                 │
                 ┌───────────────┴────────────────┐
                 │                                │
                 ▼                                ▼
       ┌───────────────────┐            ┌───────────────────┐
       │   Gradio Blocks   │            │   FastAPI ASGI    │
       │    Interactive    │            │ Vercel Serverless │
       │  (ui/gradio_app)  │            │   (api/index.py)  │
       └─────────┬─────────┘            └─────────┬─────────┘
                 │                                │
                 └───────────────┬────────────────┘
                                 │
                                 ▼
                 ┌────────────────────────────────┐
                 │      PYTHON SERVICES LAYER     │
                 │                                │
                 │  • models/trip.py (Validation) │
                 │  • services/budget_service.py  │
                 │  • services/itinerary_service  │
                 │  • services/gemini_service.py  │
                 └───────────────┬────────────────┘
                                 │
                                 ▼
                 ┌────────────────────────────────┐
                 │       GOOGLE GEMINI API        │
                 │      Official google-genai     │
                 └───────────────┬────────────────┘
                                 │
                                 ▼
                 ┌────────────────────────────────┐
                 │  Structured Travel Itinerary   │
                 │  & Itemized Budget Breakdown   │
                 └────────────────────────────────┘
```

---

## 🌟 Key Features

- **Zero-Friction User Experience**: Travelers never enter an API key. All credentials remain securely on the developer's server or Vercel environment.
- **Smart Budget Engine**: Parametric cost breakdown across Transport, Accommodation, Food, and Activities with budget monitoring.
- **Day-by-Day Precision**: Morning, afternoon, and evening segments with authentic culinary recommendations and estimated daily costs.
- **Local Gems & Advice**: Curated landmark recommendations, hidden spots, and essential cultural travel tips.
- **Powered by Google Gemini**: High-speed, structured JSON generation with built-in retry handling for transient API events.
- **Dual Runtime Support**:
  - **Gradio Blocks**: Run locally or on Hugging Face Spaces via `python app.py`.
  - **Vercel Serverless**: Deploy natively to Vercel via `vercel.json` and `api/index.py`.

---

## 🚀 Local Development Setup

### 1. Clone the repository
```bash
git clone https://github.com/your-username/triviva.git
cd triviva
```

### 2. Create and activate a virtual environment
**On Linux / macOS:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

**On Windows:**
```powershell
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Open `.env` (or copy from `.env.example`):
```bash
cp .env.example .env
```

Paste your Google Gemini API key into `.env`:
```env
GEMINI_API_KEY=your_actual_gemini_api_key_here
GEMINI_MODEL=gemini-2.5-flash
```
*(Get a free Gemini API key at [Google AI Studio](https://aistudio.google.com/app/apikey)).*

### 5. Run the Application

**Option A: Run Gradio Blocks Interface**
```bash
python app.py
```
Open your browser at `http://localhost:7860`.

**Option B: Run FastAPI Server (with Vercel API & Web UI)**
```bash
uvicorn api.index:app --reload --port 8000
```
Open your browser at `http://localhost:8000`.

---

## ⚡ Vercel Deployment Guide

TRIVIVA is designed for native deployment to **Vercel Serverless Functions**:

### Step 1: Push to GitHub
```bash
git add .
git commit -m "Configure TRIVIVA with Google Gemini and Vercel"
git push origin main
```

### Step 2: Import into Vercel
1. Log in to your [Vercel Dashboard](https://vercel.com).
2. Click **Add New...** &rarr; **Project**.
3. Import your `triviva` GitHub repository.

### Step 3: Configure Environment Variables
In the Vercel project configuration screen (or **Settings** &rarr; **Environment Variables**):
- **`GEMINI_API_KEY`**: `your_actual_gemini_api_key_here`
- **`GEMINI_MODEL`**: `gemini-2.5-flash` *(optional, defaults to gemini-2.5-flash)*

### Step 4: Deploy
Click **Deploy**. Vercel will build the serverless functions via `vercel.json` and `api/index.py`.
Your app will be live at `https://your-project.vercel.app`!

---

## 📡 API Specification

### `POST /api/generate`
Generates a structured travel itinerary.

#### Request Body
```json
{
  "destination": "Paris",
  "days": 4,
  "persons": 2,
  "budget": 50000,
  "interests": "food, art, architecture, cafes",
  "package": "Medium ⭐",
  "transport": "Flight ✈️"
}
```

#### Response Body
```json
{
  "success": true,
  "trip_summary": {
    "destination": "Paris",
    "duration": "4 Days",
    "travelers": "2 Traveler(s)",
    "style": "Medium ⭐"
  },
  "overview": "A captivating 4-day journey exploring Parisian art, cafe culture, and historic landmarks.",
  "budget": {
    "transport": 10000,
    "hotel": 17600,
    "food": 8000,
    "activities": 9600,
    "total": 45200,
    "budget": 50000.0,
    "remaining": 4800.0,
    "within_budget": true,
    "currency_symbol": "₹"
  },
  "days": [
    {
      "day": 1,
      "title": "Arrival & Latin Quarter Charm",
      "morning": "Check in, stroll through Luxembourg Gardens, and enjoy fresh espresso.",
      "afternoon": "Explore Notre-Dame Cathedral perimeter and Shakespeare & Co.",
      "evening": "Sunset walk along the Seine and bistro dinner in Saint-Germain.",
      "food": "Classic French Onion Soup at a traditional bistro.",
      "estimated_cost": "₹6,000"
    }
  ],
  "recommendations": {
    "places": ["Louvre Museum", "Sainte-Chapelle", "Montmartre"],
    "food": ["Croissant au beurre", "Duck Confit", "Macarons"],
    "activities": ["Seine River Cruise", "Artisan Bakery Tour"]
  },
  "tips": [
    "Use Navigo Easy card for subway access.",
    "Book Louvre and Eiffel Tower slots at least 2 weeks in advance."
  ]
}
```

### `GET /api/health`
Checks API health and Google Gemini configuration status.
```json
{
  "status": "online",
  "service": "TRIVIVA AI Travel Planner",
  "version": "2.0.0",
  "ai_provider": "Google Gemini",
  "gemini_status": "Google Gemini configured successfully with model 'gemini-2.5-flash'."
}
```

---

## 🔒 Security Guarantee

- **Zero Client API Key Leakage**: The user interface, client JavaScript, HTML, and network requests NEVER require or handle API keys.
- **Git Safety**: `.env`, `.env.local`, and `.vercel/` are completely excluded in `.gitignore`.
- **Safe Error Messages**: In the event of backend or provider failure, user-facing error messages hide technical stack traces and internal credential details.

---

## 📦 Project Directory Structure

```text
TRIVIVA/
│
├── api/
│   └── index.py                # Vercel Serverless ASGI / FastAPI application
│
├── services/
│   ├── gemini_service.py       # Google Gemini client & diagnostics
│   ├── itinerary_service.py    # Prompt engine, Gemini LLM execution & JSON parsing
│   └── budget_service.py       # Parametric travel cost calculation engine
│
├── models/
│   └── trip.py                 # Pydantic schemas (TripRequest, TripResponse)
│
├── ui/
│   └── gradio_app.py           # Modern Gradio Blocks application
│
├── static/
│   ├── style.css               # Luxury dark design system (glassmorphism)
│   └── index.html              # Responsive Vercel web UI
│
├── app.py                      # Main entrypoint: launches Gradio locally
├── requirements.txt            # Production dependencies (google-genai, gradio, fastapi)
├── .env.example                # Environment variable configuration template
├── .gitignore                  # Git ignore rules protecting secrets
├── vercel.json                 # Vercel Serverless routing configuration
└── README.md                   # Documentation & deployment guide
```

---

## 📄 License
This project is licensed for educational and personal use.

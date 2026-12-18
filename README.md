# AI Lead Triage Pipeline (Python + Gemini + Pydantic + n8n)

Automated inbound lead qualification pipeline that converts unstructured client inquiries into validated JSON, logs every lead to a CRM spreadsheet, and triggers instant alerts plus reply drafts for high-priority buyers.

## Architecture

    Unstructured Inquiry
            │
            ▼
    Python (Gemini API + Pydantic Schema)
            │  Structured JSON via HTTP POST
            ▼
    n8n Production Webhook
       ├──► Google Sheets (Logs all leads)
       └──► Priority == "High" ──► Telegram Alert + Gmail Reply Draft

## Key Features

* **Strict Structured Outputs:** Uses `google-genai` (`gemini-3.5-flash-lite`) with Pydantic `BaseModel` and `Literal["High", "Medium", "Low"]` validation to eliminate brittle text parsing.
* **Production Error Handling:** Wraps API and webhook calls in `try/except` with explicit HTTP timeouts (`timeout=10`) and `raise_for_status()`.
* **Smart Priority Routing:** Logs every inquiry while filtering out low-priority noise from instant alerts.
* **Environment-Based Config:** Keeps API keys and webhook endpoints outside source control via `.env`.

## Quick Start

Copy `.env.example` to `.env`, add your `GEMINI_API_KEY` and `N8N_WEBHOOK_URL`, then install dependencies and run:

    pip install -r requirements.txt
    python lead_triage.py
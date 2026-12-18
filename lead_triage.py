import os
import requests
from typing import Literal
from dotenv import load_dotenv
from pydantic import BaseModel
from google import genai
from google.genai import types

# 1. Load API key
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Production Webhook URL (notice "/webhook/", NOT "/webhook-test/")
WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL", "http://localhost:5678/webhook/lead-triage")

# 2. Strict Pydantic schema
class LeadTriage(BaseModel):
    client_name: str
    company: str
    city: str
    phone: str
    core_problem: str
    estimated_budget_usd: int
    priority: Literal["High", "Medium", "Low"]
    priority_reason: str

def process_lead(messy_email: str):
    # Step A: Extract & score lead with Gemini
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=messy_email,
            config=types.GenerateContentConfig(
                system_instruction="You are a sales assistant for an AI automation agency. Extract the lead details accurately.",
                temperature=0.1,
                response_mime_type="application/json",
                response_schema=LeadTriage,
            ),
        )
        lead = response.parsed
        lead_data = lead.model_dump()
        print(f"Triaged: {lead.client_name} ({lead.company}) | ${lead.estimated_budget_usd} | {lead.priority}")
    except Exception as e:
        print(f"Gemini API failed: {e}")
        return

    # Step B: Fire straight into live n8n workflow
    try:
        res = requests.post(WEBHOOK_URL, json=lead_data, timeout=10)
        res.raise_for_status()
        print("Sent to n8n:", res.json())
    except requests.exceptions.RequestException as e:
        print(f"Failed to send to n8n: {e}")

if __name__ == "__main__":
    sample_email = """
    Hi! I'm Kabir from Metro Real Estate in Bangalore.
    We get 100+ property inquiries daily and my agents forget to follow up fast enough.
    Budget is $1,200 if you can set up an automated lead tracker this month. Call me at +91-90000-00000.
    """
    process_lead(sample_email)
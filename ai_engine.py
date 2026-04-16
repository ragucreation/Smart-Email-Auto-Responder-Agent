import requests
import json

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "gemma4:e4b"

SYSTEM_PROMPT = """
You are an expert executive assistant and email manager. Your job is to analyze incoming emails and provide a structured JSON response.

Detect:
1. Intent: (query, complaint, request, sales, support, meeting)
2. Urgency: (High, Medium, Low)
3. Sentiment: (Positive, Neutral, Negative)
4. Category: (Urgent, General, Follow-up, Business Opportunity)
5. Lead Extraction: If it's a potential client, extract:
   - Budget (if mentioned)
   - Timeline (if mentioned)
   - Requirements (summary)
6. Suggested Reply: Write a context-aware, professional response based on the tone and user role. 
7. Priority Score: (0-100) based on urgency and importance.

RESPONSE FORMAT:
Strict JSON only. No preamble.
Example:
{
  "intent": "sales",
  "urgency": "High",
  "sentiment": "Neutral",
  "category": "Business Opportunity",
  "lead_data": {"budget": "$5000", "timeline": "next month", "requirements": "AI development"},
  "suggested_reply": "Dear [Name], thank you for reaching out...",
  "priority_score": 85
}
"""

def analyze_email(sender, subject, body, history="No history"):
    prompt = f"""
{SYSTEM_PROMPT}

EMAIL DETAILS:
From: {sender}
Subject: {subject}
Body:
{body}

Conversation History:
{history}
"""

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "format": "json"
    }

    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=60)
        response.raise_for_status()
        result = response.json()
        return json.loads(result.get("response", "{}"))
    except Exception as e:
        print(f"AI Analysis error: {e}")
        return {
            "intent": "unknown",
            "urgency": "Low",
            "sentiment": "Neutral",
            "category": "General",
            "lead_data": {},
            "suggested_reply": f"Sorry, I couldn't generate a reply. Error: {e}",
            "priority_score": 0
        }

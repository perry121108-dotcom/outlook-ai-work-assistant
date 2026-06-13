"""AI client adapters for email analysis."""

from __future__ import annotations

import json
import os


class MockAIClient:
    """Deterministic local analyzer used for tests and offline development."""

    def summarize_email(self, email):
        subject = email.get("subject") or "(No subject)"
        preview = email.get("bodyPreview") or ""
        text = f"{subject} {preview}".lower()
        action_items = []
        priority = "low"
        category = "Information"

        if any(word in text for word in ("urgent", "asap", "deadline")):
            priority = "high"
            category = "Action Required"
        elif any(word in text for word in ("review", "approve", "confirm")):
            priority = "medium"
            category = "Action Required"

        if category == "Action Required":
            action_items.append("Review and respond if needed")

        return {
            "id": email.get("id", ""),
            "subject": subject,
            "summary": preview[:240] or subject,
            "category": category,
            "priority": priority,
            "action_items": action_items,
            "due_date": "",
            "confidence": 0.6 if action_items else 0.4,
        }


class OpenAIEmailClient:
    """OpenAI-backed email analyzer returning strict JSON dictionaries."""

    def __init__(self, api_key: str | None = None, model: str | None = None):
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self.model = model or os.environ.get("OPENAI_MODEL", "gpt-4.1-mini")
        if not self.api_key:
            raise RuntimeError("OPENAI_API_KEY is required unless --mock-ai is used.")

        try:
            from openai import OpenAI
        except ImportError as exc:
            raise RuntimeError(
                "Missing dependency: openai. Install dependencies with "
                "`python -m pip install -r requirements.txt`."
            ) from exc

        self.client = OpenAI(api_key=self.api_key)

    def summarize_email(self, email):
        subject = email.get("subject") or "(No subject)"
        preview = email.get("bodyPreview") or ""
        sender = (email.get("from", {}) or {}).get("emailAddress", {})
        prompt = {
            "id": email.get("id", ""),
            "subject": subject,
            "sender": sender,
            "receivedDateTime": email.get("receivedDateTime", ""),
            "bodyPreview": preview,
        }
        response = self.client.responses.create(
            model=self.model,
            input=[
                {
                    "role": "system",
                    "content": (
                        "Analyze Outlook email metadata. Return only JSON with keys: "
                        "id, subject, summary, category, priority, action_items, due_date, confidence."
                    ),
                },
                {"role": "user", "content": json.dumps(prompt, ensure_ascii=False)},
            ],
        )
        text = response.output_text.strip()
        data = json.loads(text)
        return normalize_summary(email, data)


def normalize_summary(email, data):
    """Coerce an AI response into the summary schema used by the project."""
    action_items = data.get("action_items", [])
    if isinstance(action_items, str):
        action_items = [action_items] if action_items else []
    confidence = data.get("confidence", 0)
    try:
        confidence = float(confidence)
    except (TypeError, ValueError):
        confidence = 0

    return {
        "id": data.get("id") or email.get("id", ""),
        "subject": data.get("subject") or email.get("subject") or "(No subject)",
        "summary": data.get("summary") or email.get("bodyPreview") or "",
        "category": data.get("category") or "Information",
        "priority": data.get("priority") or "low",
        "action_items": action_items,
        "due_date": data.get("due_date") or "",
        "confidence": max(0.0, min(1.0, confidence)),
    }


def build_ai_client(mock=False):
    if mock:
        return MockAIClient()
    return OpenAIEmailClient()

from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest

from assistant.pipeline import run_daily_summary


class FakeClient:
    def __init__(self):
        self.created_categories = []
        self.updated_categories = []
        self.created_events = []
        self.sent_mail = []

    def me(self):
        return {"mail": "me@example.com", "userPrincipalName": "me@example.com"}

    def inbox_since(self, iso_datetime):
        return [
            {
                "id": "inbox-1",
                "subject": "Urgent review needed 2026-06-15 14:30",
                "bodyPreview": "Please review this before the deadline.",
                "from": {"emailAddress": {"name": "Alex", "address": "alex@example.com"}},
                "receivedDateTime": "2026-06-13T02:00:00Z",
                "categories": [],
                "webLink": "https://example.com/inbox-1",
                "importance": "normal",
            }
        ]

    def sent_since(self, iso_datetime):
        return []

    def conversation_messages(self, conversation_id):
        return []

    def ensure_master_category(self, name, color):
        self.created_categories.append((name, color))

    def set_categories(self, message_id, categories):
        self.updated_categories.append((message_id, categories))

    def create_event(self, subject, start_iso, end_iso, timezone, body_html):
        self.created_events.append((subject, start_iso, end_iso, timezone, body_html))
        return {"id": "event-1"}

    def send_mail(self, to_address, subject, html_body):
        self.sent_mail.append((to_address, subject, html_body))


class PipelineTests(unittest.TestCase):
    def test_run_daily_summary_writes_raw_and_report_outputs(self):
        config = {
            "settings": {
                "inbox_scan_hours": 26,
                "sent_scan_days": 14,
                "followup_days": 2,
                "timezone": "Taipei Standard Time",
                "summary_to": "",
                "auto_create_events": False,
                "apply_categories_to_outlook": True,
            },
            "categories": [
                {
                    "name": "Urgent",
                    "color": "preset0",
                    "keywords": ["urgent", "deadline"],
                    "senders": [],
                }
            ],
        }
        client = FakeClient()

        with TemporaryDirectory() as tmp:
            result = run_daily_summary(client, config, output_root=Path(tmp))

            raw_path = Path(tmp) / "raw" / "emails.json"
            report_path = Path(tmp) / "reports" / "daily_report.html"

            self.assertTrue(raw_path.exists())
            self.assertTrue(report_path.exists())
            self.assertEqual(result["message_count"], 1)
            self.assertEqual(json.loads(raw_path.read_text(encoding="utf-8"))[0]["id"], "inbox-1")
            self.assertIn("Urgent", report_path.read_text(encoding="utf-8"))
            self.assertEqual(client.updated_categories[0][0], "inbox-1")

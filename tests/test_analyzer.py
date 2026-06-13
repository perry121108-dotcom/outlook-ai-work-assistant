from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest

from assistant.analyzer import analyze_raw_emails


class FakeAIClient:
    def summarize_email(self, email):
        return {
            "id": email["id"],
            "subject": email["subject"],
            "summary": "A short summary.",
            "category": "Action Required",
            "priority": "medium",
            "action_items": ["Review the message"],
            "due_date": "",
            "confidence": 0.75,
        }


class AnalyzerTests(unittest.TestCase):
    def test_analyze_raw_emails_writes_mail_summaries(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            raw_path = root / "raw" / "emails.json"
            raw_path.parent.mkdir(parents=True)
            raw_path.write_text(
                json.dumps(
                    [
                        {
                            "id": "m1",
                            "subject": "Please review the proposal",
                            "bodyPreview": "Can you review by Friday?",
                            "from": {"emailAddress": {"name": "Alex", "address": "alex@example.com"}},
                            "receivedDateTime": "2026-06-13T02:00:00Z",
                        }
                    ]
                ),
                encoding="utf-8",
            )

            result = analyze_raw_emails(root, FakeAIClient())

            output_path = root / "processed" / "mail_summaries.json"
            summaries = json.loads(output_path.read_text(encoding="utf-8"))
            self.assertEqual(result["summary_count"], 1)
            self.assertEqual(summaries[0]["id"], "m1")
            self.assertEqual(summaries[0]["action_items"], ["Review the message"])

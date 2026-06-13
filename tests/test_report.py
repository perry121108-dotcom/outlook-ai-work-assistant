import unittest

from assistant.report import build_report


class BuildReportTests(unittest.TestCase):
    def test_build_report_uses_readable_section_titles(self):
        html = build_report(
            grouped={
                "Urgent": [
                    {
                        "subject": "Contract review",
                        "sender": "Alex",
                        "received": "2026-06-13T02:00:00Z",
                        "webLink": "https://example.com/message",
                    }
                ]
            },
            pending_followups=[],
            created_events=[],
            suggestions=[],
        )

        self.assertIn("Outlook AI Work Assistant", html)
        self.assertIn("Inbox Categories", html)
        self.assertIn("Follow-ups", html)
        self.assertIn("Calendar", html)


if __name__ == "__main__":
    unittest.main()

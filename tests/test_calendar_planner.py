from datetime import datetime
import unittest

from assistant.calendar_planner import extract_event_candidates


class ExtractEventCandidatesTests(unittest.TestCase):
    def test_detects_iso_date_and_24_hour_time(self):
        messages = [
            {
                "id": "m1",
                "subject": "Project meeting 2026-06-15 14:30",
                "bodyPreview": "Let's meet to review status.",
                "from": {"emailAddress": {"name": "Alex"}},
                "webLink": "https://example.com/message",
            }
        ]

        auto_events, suggestions = extract_event_candidates(
            messages,
            today=datetime(2026, 6, 13, 9, 0),
        )

        self.assertEqual(suggestions, [])
        self.assertEqual(len(auto_events), 1)
        self.assertEqual(auto_events[0]["start"], datetime(2026, 6, 15, 14, 30))
        self.assertEqual(auto_events[0]["end"], datetime(2026, 6, 15, 15, 30))

    def test_returns_suggestion_when_date_has_no_time(self):
        messages = [
            {
                "id": "m1",
                "subject": "Submit report by 2026/06/20",
                "bodyPreview": "No meeting time yet.",
                "from": {"emailAddress": {"name": "Alex"}},
                "webLink": "https://example.com/message",
            }
        ]

        auto_events, suggestions = extract_event_candidates(
            messages,
            today=datetime(2026, 6, 13, 9, 0),
        )

        self.assertEqual(auto_events, [])
        self.assertEqual(len(suggestions), 1)
        self.assertEqual(suggestions[0]["date"], datetime(2026, 6, 20))


if __name__ == "__main__":
    unittest.main()

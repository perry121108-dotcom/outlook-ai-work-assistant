import unittest

from assistant.classify import classify_message


class ClassifyMessageTests(unittest.TestCase):
    def test_matches_keyword_rule(self):
        msg = {
            "subject": "Quarterly invoice is ready",
            "bodyPreview": "Please review the attached invoice.",
            "from": {"emailAddress": {"address": "billing@example.com"}},
        }
        rules = [
            {"name": "Finance", "keywords": ["invoice"], "senders": []},
            {"name": "Urgent", "keywords": ["urgent"], "senders": []},
        ]

        self.assertEqual(classify_message(msg, rules), "Finance")

    def test_matches_sender_rule_before_keyword_rule(self):
        msg = {
            "subject": "Newsletter invoice roundup",
            "bodyPreview": "",
            "from": {"emailAddress": {"address": "no-reply@example.com"}},
        }
        rules = [
            {"name": "Newsletter", "keywords": [], "senders": ["no-reply"]},
            {"name": "Finance", "keywords": ["invoice"], "senders": []},
        ]

        self.assertEqual(classify_message(msg, rules), "Newsletter")

    def test_returns_readable_uncategorized_default(self):
        msg = {
            "subject": "Plain update",
            "bodyPreview": "No matching words.",
            "from": {"emailAddress": {"address": "person@example.com"}},
            "importance": "normal",
        }

        self.assertEqual(classify_message(msg, []), "Uncategorized")


if __name__ == "__main__":
    unittest.main()

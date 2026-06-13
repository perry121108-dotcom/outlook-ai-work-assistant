from datetime import datetime, timedelta, timezone
import unittest

from assistant.followup import find_unanswered


class FakeClient:
    def __init__(self, sent_messages, threads):
        self._sent_messages = sent_messages
        self._threads = threads

    def sent_since(self, since):
        return self._sent_messages

    def conversation_messages(self, conversation_id):
        return self._threads[conversation_id]


class FindUnansweredTests(unittest.TestCase):
    def test_returns_old_external_sent_messages_without_reply(self):
        old_sent = datetime.now(timezone.utc) - timedelta(days=5)
        sent_time = old_sent.strftime("%Y-%m-%dT%H:%M:%SZ")
        client = FakeClient(
            sent_messages=[
                {
                    "subject": "Follow up on contract",
                    "sentDateTime": sent_time,
                    "conversationId": "c1",
                    "toRecipients": [
                        {"emailAddress": {"address": "client@example.com"}},
                    ],
                    "webLink": "https://example.com/message",
                }
            ],
            threads={
                "c1": [
                    {
                        "from": {"emailAddress": {"address": "me@example.com"}},
                        "sentDateTime": sent_time,
                        "subject": "Follow up on contract",
                    }
                ]
            },
        )
        config = {"settings": {"sent_scan_days": 14, "followup_days": 2}}

        pending = find_unanswered(client, config, "me@example.com")

        self.assertEqual(len(pending), 1)
        self.assertEqual(pending[0]["subject"], "Follow up on contract")
        self.assertEqual(pending[0]["to"], "client@example.com")

    def test_skips_when_external_sender_replied_after_sent_time(self):
        sent_time = (datetime.now(timezone.utc) - timedelta(days=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
        reply_time = (datetime.now(timezone.utc) - timedelta(days=4)).strftime("%Y-%m-%dT%H:%M:%SZ")
        client = FakeClient(
            sent_messages=[
                {
                    "subject": "Follow up on contract",
                    "sentDateTime": sent_time,
                    "conversationId": "c1",
                    "toRecipients": [
                        {"emailAddress": {"address": "client@example.com"}},
                    ],
                    "webLink": "https://example.com/message",
                }
            ],
            threads={
                "c1": [
                    {
                        "from": {"emailAddress": {"address": "client@example.com"}},
                        "receivedDateTime": reply_time,
                        "subject": "Re: Follow up on contract",
                    }
                ]
            },
        )
        config = {"settings": {"sent_scan_days": 14, "followup_days": 2}}

        self.assertEqual(find_unanswered(client, config, "me@example.com"), [])


if __name__ == "__main__":
    unittest.main()

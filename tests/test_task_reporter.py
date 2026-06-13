from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest

from assistant.task_reporter import build_task_report


class TaskReporterTests(unittest.TestCase):
    def test_build_task_report_writes_tasks_and_markdown_report(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            processed_path = root / "processed" / "mail_summaries.json"
            processed_path.parent.mkdir(parents=True)
            processed_path.write_text(
                json.dumps(
                    [
                        {
                            "id": "m1",
                            "subject": "Approve proposal",
                            "summary": "Alex needs proposal approval.",
                            "category": "Action Required",
                            "priority": "high",
                            "action_items": ["Approve the proposal", "Reply to Alex"],
                            "due_date": "2026-06-20",
                            "confidence": 0.9,
                        },
                        {
                            "id": "m2",
                            "subject": "Newsletter",
                            "summary": "FYI only.",
                            "category": "Information",
                            "priority": "low",
                            "action_items": [],
                            "due_date": "",
                            "confidence": 0.4,
                        },
                    ]
                ),
                encoding="utf-8",
            )

            result = build_task_report(root)

            tasks_path = root / "task" / "tasks.json"
            report_path = root / "reports" / "daily_report.md"
            tasks = json.loads(tasks_path.read_text(encoding="utf-8"))
            markdown = report_path.read_text(encoding="utf-8")

            self.assertEqual(result["task_count"], 2)
            self.assertEqual(tasks[0]["source_message_id"], "m1")
            self.assertEqual(tasks[0]["title"], "Approve the proposal")
            self.assertIn("# Daily Outlook Work Report", markdown)
            self.assertIn("Approve the proposal", markdown)
            self.assertIn("Newsletter", markdown)

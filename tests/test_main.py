import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from unittest.mock import patch

import main


class MainCliTests(unittest.TestCase):
    def test_build_parser_accepts_output_root(self):
        args = main.build_parser().parse_args(["--output-root", "tmp-data"])

        self.assertEqual(args.output_root, "tmp-data")
        self.assertFalse(args.interactive_login)

    def test_build_parser_accepts_analyze_mode_and_mock_ai(self):
        args = main.build_parser().parse_args(["--analyze", "--mock-ai"])

        self.assertTrue(args.analyze)
        self.assertTrue(args.mock_ai)

    def test_build_parser_accepts_report_mode(self):
        args = main.build_parser().parse_args(["--report"])

        self.assertTrue(args.report)

    def test_build_parser_accepts_all_mode(self):
        args = main.build_parser().parse_args(["--all", "--mock-ai"])

        self.assertTrue(args.all)
        self.assertTrue(args.mock_ai)

    def test_main_analyze_mock_ai_writes_summaries(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            raw_path = root / "raw" / "emails.json"
            raw_path.parent.mkdir(parents=True)
            raw_path.write_text(
                json.dumps(
                    [
                        {
                            "id": "m1",
                            "subject": "Urgent approval needed",
                            "bodyPreview": "Please approve by the deadline.",
                        }
                    ]
                ),
                encoding="utf-8",
            )

            with redirect_stdout(StringIO()):
                exit_code = main.main(["--analyze", "--mock-ai", "--output-root", str(root)])

            self.assertEqual(exit_code, 0)
            self.assertTrue((root / "processed" / "mail_summaries.json").exists())

    def test_main_report_writes_tasks_and_markdown(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            summaries_path = root / "processed" / "mail_summaries.json"
            summaries_path.parent.mkdir(parents=True)
            summaries_path.write_text(
                json.dumps(
                    [
                        {
                            "id": "m1",
                            "subject": "Approve proposal",
                            "summary": "Approval is needed.",
                            "category": "Action Required",
                            "priority": "high",
                            "action_items": ["Approve the proposal"],
                            "due_date": "",
                            "confidence": 0.9,
                        }
                    ]
                ),
                encoding="utf-8",
            )

            with redirect_stdout(StringIO()):
                exit_code = main.main(["--report", "--output-root", str(root)])

            self.assertEqual(exit_code, 0)
            self.assertTrue((root / "task" / "tasks.json").exists())
            self.assertTrue((root / "reports" / "daily_report.md").exists())

    def test_main_all_runs_fetch_analyze_and_report_in_order(self):
        calls = []

        class FakeGraphClient:
            def __init__(self, token):
                self.token = token

        def fake_run_daily_summary(client, config, output_root):
            calls.append(("fetch", client.token, config["settings"]["summary_to"], str(output_root)))
            return {"message_count": 1}

        def fake_analyze_raw_emails(output_root, ai_client):
            calls.append(("analyze", str(output_root), type(ai_client).__name__))
            return {"summary_count": 1}

        def fake_build_task_report(output_root):
            calls.append(("report", str(output_root)))
            return {"task_count": 1}

        with patch("main.load_config", return_value={"settings": {"summary_to": ""}}), patch(
            "main.get_token", return_value="token"
        ), patch("main._build_graph_client", side_effect=FakeGraphClient), patch(
            "main.run_daily_summary", side_effect=fake_run_daily_summary
        ), patch(
            "main.analyze_raw_emails", side_effect=fake_analyze_raw_emails
        ), patch(
            "main.build_task_report", side_effect=fake_build_task_report
        ), redirect_stdout(
            StringIO()
        ):
            exit_code = main.main(["--all", "--mock-ai", "--output-root", "tmp-data"])

        self.assertEqual(exit_code, 0)
        self.assertEqual(
            calls,
            [
                ("fetch", "token", "", "tmp-data"),
                ("analyze", "tmp-data", "MockAIClient"),
                ("report", "tmp-data"),
            ],
        )

    def test_load_dotenv_if_available_is_optional(self):
        with patch.dict("sys.modules", {"dotenv": None}):
            main._load_dotenv_if_available()


if __name__ == "__main__":
    unittest.main()

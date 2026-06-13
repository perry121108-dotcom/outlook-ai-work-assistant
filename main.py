"""Command line entry point for Outlook AI Work Assistant."""

from __future__ import annotations

from pathlib import Path
import argparse
import json
import sys

from assistant.auth import get_token, load_config
from assistant.ai_client import build_ai_client
from assistant.analyzer import analyze_raw_emails
from assistant.pipeline import run_daily_summary
from assistant.task_reporter import build_task_report


def _load_dotenv_if_available():
    try:
        from dotenv import load_dotenv
    except ImportError:
        return
    load_dotenv()


def _build_graph_client(token):
    from assistant.graph import GraphClient

    return GraphClient(token)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the Outlook AI Work Assistant workflow.")
    parser.add_argument(
        "--output-root",
        default="data",
        help="Directory where raw, processed, and report outputs will be written.",
    )
    parser.add_argument(
        "--interactive-login",
        action="store_true",
        help="Allow device-code login if no cached Microsoft token is available.",
    )
    parser.add_argument(
        "--analyze",
        action="store_true",
        help="Analyze data/raw/emails.json and write data/processed/mail_summaries.json.",
    )
    parser.add_argument(
        "--mock-ai",
        action="store_true",
        help="Use deterministic local analysis instead of calling an AI provider.",
    )
    parser.add_argument(
        "--report",
        action="store_true",
        help="Build data/task/tasks.json and data/reports/daily_report.md from mail summaries.",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Run fetch, analyze, and report phases in order.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    _load_dotenv_if_available()
    args = build_parser().parse_args(argv)
    try:
        if args.all:
            output_root = Path(args.output_root)
            config = load_config()
            token = get_token(config, interactive=args.interactive_login)
            fetch_result = run_daily_summary(
                _build_graph_client(token),
                config,
                output_root=output_root,
            )
            analyze_result = analyze_raw_emails(
                output_root=output_root,
                ai_client=build_ai_client(mock=args.mock_ai),
            )
            report_result = build_task_report(output_root=output_root)
            result = {
                "fetch": fetch_result,
                "analyze": analyze_result,
                "report": report_result,
            }
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0

        if args.report:
            result = build_task_report(output_root=Path(args.output_root))
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0

        if args.analyze:
            result = analyze_raw_emails(
                output_root=Path(args.output_root),
                ai_client=build_ai_client(mock=args.mock_ai),
            )
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0

        config = load_config()
        token = get_token(config, interactive=args.interactive_login)
        result = run_daily_summary(_build_graph_client(token), config, output_root=Path(args.output_root))
    except Exception as exc:
        print(f"Run failed: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

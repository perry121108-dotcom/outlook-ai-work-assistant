"""Phase 3 task extraction and Markdown reporting."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
import json

from assistant.storage import write_json, write_text


def _read_summaries(output_root: Path) -> list[dict]:
    summaries_path = output_root / "processed" / "mail_summaries.json"
    if not summaries_path.exists():
        raise FileNotFoundError(
            f"Missing analyzed summaries: {summaries_path}. Run `python main.py --analyze` first."
        )
    return json.loads(summaries_path.read_text(encoding="utf-8"))


def _priority_rank(priority: str) -> int:
    return {"high": 0, "medium": 1, "low": 2}.get((priority or "").lower(), 3)


def _make_task(summary: dict, action_item: str, index: int) -> dict:
    return {
        "id": f"{summary.get('id', 'message')}-{index + 1}",
        "source_message_id": summary.get("id", ""),
        "title": action_item,
        "source_subject": summary.get("subject", "(No subject)"),
        "priority": summary.get("priority", "low"),
        "due_date": summary.get("due_date", ""),
        "category": summary.get("category", "Information"),
        "status": "open",
        "confidence": summary.get("confidence", 0),
    }


def extract_tasks(summaries: list[dict]) -> list[dict]:
    tasks = []
    for summary in summaries:
        for index, action_item in enumerate(summary.get("action_items") or []):
            if action_item:
                tasks.append(_make_task(summary, action_item, index))
    tasks.sort(key=lambda task: (_priority_rank(task["priority"]), task["due_date"] or "9999-12-31"))
    return tasks


def render_markdown_report(summaries: list[dict], tasks: list[dict]) -> str:
    lines = [
        "# Daily Outlook Work Report",
        "",
        f"Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        "",
        "## Open Tasks",
        "",
    ]

    if tasks:
        for task in tasks:
            due = f" due {task['due_date']}" if task.get("due_date") else ""
            lines.append(
                f"- [{task['priority'].upper()}]{due} {task['title']} "
                f"(from: {task['source_subject']})"
            )
    else:
        lines.append("- No open tasks found.")

    lines.extend(["", "## Message Summaries", ""])
    for summary in summaries:
        lines.append(f"### {summary.get('subject', '(No subject)')}")
        lines.append(f"- Category: {summary.get('category', 'Information')}")
        lines.append(f"- Priority: {summary.get('priority', 'low')}")
        lines.append(f"- Summary: {summary.get('summary', '')}")
        action_items = summary.get("action_items") or []
        if action_items:
            lines.append("- Action items:")
            for action_item in action_items:
                lines.append(f"  - {action_item}")
        else:
            lines.append("- Action items: none")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def build_task_report(output_root: Path | str = "data"):
    output_root = Path(output_root)
    summaries = _read_summaries(output_root)
    tasks = extract_tasks(summaries)
    markdown = render_markdown_report(summaries, tasks)

    tasks_path = write_json(output_root / "task" / "tasks.json", tasks)
    report_path = write_text(output_root / "reports" / "daily_report.md", markdown)

    return {
        "summary_count": len(summaries),
        "task_count": len(tasks),
        "tasks_path": str(tasks_path),
        "report_path": str(report_path),
    }

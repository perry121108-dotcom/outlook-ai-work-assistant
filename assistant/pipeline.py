"""Executable assistant workflows composed from smaller helper modules."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

from assistant.calendar_planner import create_events, extract_event_candidates
from assistant.classify import classify_inbox
from assistant.followup import find_unanswered
from assistant.report import build_report
from assistant.storage import write_json, write_text


def _utc_since(hours: int) -> str:
    since = datetime.now(timezone.utc) - timedelta(hours=hours)
    return since.strftime("%Y-%m-%dT%H:%M:%SZ")


def _my_address(client) -> str:
    profile = client.me()
    return profile.get("mail") or profile.get("userPrincipalName") or ""


def run_daily_summary(client, config, output_root: Path | str = "data"):
    """Run the local daily summary workflow and persist outputs under output_root."""
    output_root = Path(output_root)
    settings = config.get("settings", {})
    inbox_since = _utc_since(settings.get("inbox_scan_hours", 26))

    messages = client.inbox_since(inbox_since)
    grouped = classify_inbox(client, config, messages)
    my_address = _my_address(client)
    pending_followups = find_unanswered(client, config, my_address)
    auto_events, suggestions = extract_event_candidates(messages)

    processed_ids = set()
    created_events = []
    if settings.get("auto_create_events", True):
        created_events = create_events(client, config, auto_events, processed_ids)

    report_html = build_report(grouped, pending_followups, created_events, suggestions)

    raw_path = write_json(output_root / "raw" / "emails.json", messages)
    grouped_path = write_json(output_root / "processed" / "classified_messages.json", grouped)
    followups_path = write_json(output_root / "processed" / "pending_followups.json", pending_followups)
    suggestions_path = write_json(
        output_root / "processed" / "calendar_suggestions.json",
        {"auto_events": auto_events, "suggestions": suggestions},
    )
    report_path = write_text(output_root / "reports" / "daily_report.html", report_html)

    summary_to = settings.get("summary_to")
    if summary_to:
        client.send_mail(summary_to, "Outlook AI Work Assistant Daily Report", report_html)

    return {
        "message_count": len(messages),
        "pending_followup_count": len(pending_followups),
        "auto_event_count": len(auto_events),
        "created_event_count": len(created_events),
        "raw_path": str(raw_path),
        "grouped_path": str(grouped_path),
        "followups_path": str(followups_path),
        "suggestions_path": str(suggestions_path),
        "report_path": str(report_path),
    }

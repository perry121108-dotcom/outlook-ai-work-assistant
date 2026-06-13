"""Phase 2 email analysis workflow."""

from __future__ import annotations

from pathlib import Path
import json

from assistant.ai_client import normalize_summary
from assistant.storage import write_json


def _read_raw_emails(output_root: Path) -> list[dict]:
    raw_path = output_root / "raw" / "emails.json"
    if not raw_path.exists():
        raise FileNotFoundError(
            f"Missing raw email export: {raw_path}. Run `python main.py` before `--analyze`."
        )
    return json.loads(raw_path.read_text(encoding="utf-8"))


def analyze_raw_emails(output_root: Path | str = "data", ai_client=None):
    if ai_client is None:
        from assistant.ai_client import build_ai_client

        ai_client = build_ai_client(mock=True)

    output_root = Path(output_root)
    emails = _read_raw_emails(output_root)
    summaries = []
    for email in emails:
        summaries.append(normalize_summary(email, ai_client.summarize_email(email)))

    output_path = write_json(output_root / "processed" / "mail_summaries.json", summaries)
    return {
        "summary_count": len(summaries),
        "summaries_path": str(output_path),
    }

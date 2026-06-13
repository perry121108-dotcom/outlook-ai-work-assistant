"""HTML report rendering for assistant summaries."""

from datetime import datetime
from html import escape


def _fmt_dt(iso):
    try:
        return datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone().strftime("%m/%d %H:%M")
    except (ValueError, AttributeError):
        return iso or ""


def _link(text, url):
    safe = escape(text or "")
    if not url:
        return safe
    return f'<a href="{escape(url)}" style="color:#0b62a4;text-decoration:none;">{safe}</a>'


def build_report(grouped, pending_followups, created_events, suggestions):
    parts = [
        """
    <div style="font-family:'Segoe UI',Arial,sans-serif;max-width:680px;color:#222;">
    <h2 style="border-bottom:2px solid #0b62a4;padding-bottom:6px;">Outlook AI Work Assistant</h2>
    """
    ]

    parts.append('<h3 style="color:#c0392b;">Follow-ups</h3>')
    if pending_followups:
        parts.append('<table style="width:100%;border-collapse:collapse;font-size:14px;">')
        parts.append(
            '<tr style="background:#f6e7e5;">'
            '<th style="text-align:left;padding:6px;">Subject</th>'
            '<th style="text-align:left;padding:6px;">To</th>'
            '<th style="padding:6px;">Sent</th>'
            '<th style="padding:6px;">Days</th></tr>'
        )
        for item in pending_followups:
            parts.append(
                f'<tr style="border-bottom:1px solid #eee;">'
                f'<td style="padding:6px;">{_link(item["subject"], item["webLink"])}</td>'
                f'<td style="padding:6px;">{escape(item["to"])}</td>'
                f'<td style="padding:6px;text-align:center;">{_fmt_dt(item["sent"])}</td>'
                f'<td style="padding:6px;text-align:center;color:#c0392b;font-weight:bold;">'
                f'{item["days_waiting"]}</td></tr>'
            )
        parts.append("</table>")
    else:
        parts.append('<p style="color:#888;">No pending follow-ups.</p>')

    parts.append('<h3 style="color:#0b62a4;">Inbox Categories</h3>')
    if grouped:
        for category in sorted(grouped):
            messages = grouped[category]
            parts.append(
                f'<p style="margin:10px 0 4px;font-weight:bold;">'
                f'{escape(category)} ({len(messages)} messages)</p>'
                '<ul style="margin:4px 0;font-size:14px;">'
            )
            for msg in messages[:10]:
                parts.append(
                    f'<li>{_link(msg["subject"], msg["webLink"])} - '
                    f'{escape(msg["sender"])} ({_fmt_dt(msg["received"])})</li>'
                )
            if len(messages) > 10:
                parts.append(f'<li style="color:#888;">Plus {len(messages) - 10} more.</li>')
            parts.append("</ul>")
    else:
        parts.append('<p style="color:#888;">No new Inbox messages found.</p>')

    parts.append('<h3 style="color:#1e8449;">Calendar</h3>')
    if created_events:
        parts.append("<p><strong>Created tentative events:</strong></p><ul>")
        for event in created_events:
            parts.append(
                f'<li>{event["start"].strftime("%m/%d %H:%M")} - '
                f'{_link(event["subject"], event["webLink"])}</li>'
            )
        parts.append("</ul>")
    if suggestions:
        parts.append("<p><strong>Needs manual scheduling:</strong></p><ul>")
        for suggestion in suggestions:
            parts.append(
                f'<li>{suggestion["date"].strftime("%m/%d")} - '
                f'{_link(suggestion["subject"], suggestion["webLink"])}</li>'
            )
        parts.append("</ul>")
    if not created_events and not suggestions:
        parts.append('<p style="color:#888;">No calendar candidates detected.</p>')

    parts.append(
        f'<p style="color:#aaa;font-size:12px;margin-top:24px;">'
        f'Generated at {datetime.now().strftime("%Y-%m-%d %H:%M")}</p></div>'
    )
    return "".join(parts)

# -*- coding: utf-8 -*-
"""從信件內容偵測日期時間，自動在行事曆建立暫定事件。

規則：同時找到「明確日期 + 明確時間」才自動建立事件；
只有日期沒有時間的，列入摘要信的建議清單，由你自己決定。
"""
import re
from datetime import datetime, timedelta

DATE_PATTERNS = [
    # 2026/6/15, 2026-06-15
    (re.compile(r"(20\d{2})[/\-年](\d{1,2})[/\-月](\d{1,2})日?"), "ymd"),
    # 6/15, 6月15日（無年份 → 推算最近的未來日期）
    (re.compile(r"(?<![\d/\-])(\d{1,2})[/月](\d{1,2})日?(?![\d/\-])"), "md"),
]

TIME_PATTERNS = [
    # 14:00, 14：30
    (re.compile(r"(?<!\d)([01]?\d|2[0-3])[:：]([0-5]\d)(?!\d)"), "hm24"),
    # 下午2點, 下午2:30, 晚上7點半
    (re.compile(r"(上午|早上|中午|下午|晚上)\s*(\d{1,2})(?:[:：點時](\d{0,2})|點半?)?"), "zh"),
    # 2pm, 10 am
    (re.compile(r"(?<!\d)(\d{1,2})\s*(am|pm|AM|PM)(?!\w)"), "ampm"),
]


def _resolve_date(kind, m, today):
    try:
        if kind == "ymd":
            return datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        month, day = int(m.group(1)), int(m.group(2))
        d = datetime(today.year, month, day)
        if d.date() < today.date() - timedelta(days=1):
            d = datetime(today.year + 1, month, day)  # 應指明年
        return d
    except ValueError:
        return None


def _resolve_time(kind, m):
    try:
        if kind == "hm24":
            return int(m.group(1)), int(m.group(2))
        if kind == "ampm":
            h = int(m.group(1)) % 12
            if m.group(2).lower() == "pm":
                h += 12
            return h, 0
        period, h = m.group(1), int(m.group(2))
        minute = int(m.group(3)) if m.group(3) else (30 if "半" in m.group(0) else 0)
        if period in ("下午", "晚上") and h < 12:
            h += 12
        if period == "中午" and h <= 2:
            h += 12
        return h, minute
    except (ValueError, IndexError):
        return None


def extract_event_candidates(messages, today=None):
    """回傳 (auto_events, suggestions)。auto = 日期+時間都明確。"""
    today = today or datetime.now()
    auto, suggestions = [], []
    for msg in messages:
        text = (msg.get("subject") or "") + "\n" + (msg.get("bodyPreview") or "")
        found_date = None
        for pattern, kind in DATE_PATTERNS:
            m = pattern.search(text)
            if m:
                found_date = _resolve_date(kind, m, today)
                if found_date:
                    break
        if not found_date or found_date.date() < today.date():
            continue

        found_time = None
        for pattern, kind in TIME_PATTERNS:
            m = pattern.search(text)
            if m:
                found_time = _resolve_time(kind, m)
                if found_time:
                    break

        item = {
            "message_id": msg["id"],
            "subject": msg.get("subject") or "(無主旨)",
            "sender": (msg.get("from", {}) or {}).get("emailAddress", {}).get("name", ""),
            "webLink": msg.get("webLink", ""),
            "preview": (msg.get("bodyPreview") or "")[:120],
        }
        if found_time:
            start = found_date.replace(hour=found_time[0], minute=found_time[1])
            item["start"] = start
            item["end"] = start + timedelta(hours=1)
            auto.append(item)
        else:
            item["date"] = found_date
            suggestions.append(item)
    return auto, suggestions


def create_events(client, config, auto_events, processed_ids):
    """建立暫定行事曆事件，用 state 檔避免同一封信重複建立。"""
    tz = config["settings"].get("timezone", "Taipei Standard Time")
    created = []
    for ev in auto_events:
        if ev["message_id"] in processed_ids:
            continue
        subject = "【信件排程】" + ev["subject"]
        body = (
            f"<p>由 Outlook 助理依信件內容自動建立（暫定）。</p>"
            f"<p>寄件人：{ev['sender']}</p>"
            f"<p>信件摘要：{ev['preview']}</p>"
            f"<p><a href=\"{ev['webLink']}\">開啟原始信件</a></p>"
        )
        try:
            client.create_event(
                subject,
                ev["start"].strftime("%Y-%m-%dT%H:%M:%S"),
                ev["end"].strftime("%Y-%m-%dT%H:%M:%S"),
                tz,
                body,
            )
            processed_ids.add(ev["message_id"])
            created.append(ev)
        except Exception:
            pass  # 單一事件失敗不影響其他事件
    return created

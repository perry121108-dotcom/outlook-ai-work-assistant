# -*- coding: utf-8 -*-
"""掃描寄件備份，找出寄出超過 N 天但對方還沒回覆的信。"""
from datetime import datetime, timedelta, timezone


def _parse_dt(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def find_unanswered(client, config, my_address):
    settings = config["settings"]
    scan_days = settings.get("sent_scan_days", 14)
    followup_days = settings.get("followup_days", 2)
    now = datetime.now(timezone.utc)
    since = (now - timedelta(days=scan_days)).strftime("%Y-%m-%dT%H:%M:%SZ")

    sent = client.sent_since(since)
    my_address = my_address.lower()

    # 每個對話串只看最後一封自己寄出的信
    latest_by_conversation = {}
    for msg in sent:
        recipients = [
            r.get("emailAddress", {}).get("address", "").lower()
            for r in msg.get("toRecipients", [])
        ]
        external = [r for r in recipients if r and r != my_address]
        if not external:
            continue  # 寄給自己的不追蹤
        cid = msg.get("conversationId")
        if not cid:
            continue
        prev = latest_by_conversation.get(cid)
        if not prev or msg["sentDateTime"] > prev["sentDateTime"]:
            msg["_external_recipients"] = external
            latest_by_conversation[cid] = msg

    pending = []
    for cid, sent_msg in latest_by_conversation.items():
        sent_time = _parse_dt(sent_msg["sentDateTime"])
        if now - sent_time < timedelta(days=followup_days):
            continue  # 還沒到追蹤門檻

        try:
            thread = client.conversation_messages(cid)
        except Exception:
            continue
        replied = False
        for m in thread:
            frm = (m.get("from", {}) or {}).get("emailAddress", {}).get("address", "").lower()
            received = m.get("receivedDateTime") or m.get("sentDateTime")
            if not frm or not received or frm == my_address:
                continue
            if _parse_dt(received) > sent_time:
                replied = True
                break
        if not replied:
            pending.append({
                "subject": sent_msg.get("subject") or "(無主旨)",
                "to": ", ".join(sent_msg["_external_recipients"]),
                "sent": sent_msg["sentDateTime"],
                "days_waiting": (now - sent_time).days,
                "webLink": sent_msg.get("webLink", ""),
            })

    pending.sort(key=lambda x: -x["days_waiting"])
    return pending

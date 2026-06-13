"""Rule-based message classification helpers."""

UNCATEGORIZED = "Uncategorized"
HIGH_IMPORTANCE = "High Importance"


def _sender_address(msg):
    try:
        return (msg.get("from", {}).get("emailAddress", {}).get("address") or "").lower()
    except AttributeError:
        return ""


def _sender_name(msg):
    try:
        return msg.get("from", {}).get("emailAddress", {}).get("name") or ""
    except AttributeError:
        return ""


def classify_message(msg, rules):
    """Return the first matching category name for a Microsoft Graph message."""
    text = ((msg.get("subject") or "") + " " + (msg.get("bodyPreview") or "")).lower()
    sender = _sender_address(msg)
    for rule in rules:
        if any(s.lower() in sender for s in rule.get("senders", []) if s):
            return rule["name"]
        if any(k.lower() in text for k in rule.get("keywords", []) if k):
            return rule["name"]
    if msg.get("importance") == "high":
        return HIGH_IMPORTANCE
    return UNCATEGORIZED


def classify_inbox(client, config, messages):
    """Group messages by category and optionally apply Outlook categories."""
    rules = config["categories"]
    apply_tags = config["settings"].get("apply_categories_to_outlook", True)

    if apply_tags:
        for rule in rules:
            client.ensure_master_category(rule["name"], rule.get("color", "preset0"))

    grouped = {}
    for msg in messages:
        category = classify_message(msg, rules)
        grouped.setdefault(category, []).append(
            {
                "subject": msg.get("subject") or "(No subject)",
                "sender": _sender_name(msg) or _sender_address(msg),
                "received": msg.get("receivedDateTime", ""),
                "webLink": msg.get("webLink", ""),
            }
        )
        if apply_tags and category != UNCATEGORIZED and category not in (msg.get("categories") or []):
            try:
                client.set_categories(msg["id"], list(set((msg.get("categories") or []) + [category])))
            except Exception:
                pass
    return grouped

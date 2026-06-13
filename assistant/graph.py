# -*- coding: utf-8 -*-
"""Microsoft Graph API 的輕量包裝。"""
import requests

GRAPH = "https://graph.microsoft.com/v1.0"


class GraphClient:
    def __init__(self, token):
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": "Bearer " + token,
            "Accept": "application/json",
        })

    def get(self, path, params=None):
        url = path if path.startswith("http") else GRAPH + path
        r = self.session.get(url, params=params, timeout=30)
        r.raise_for_status()
        return r.json()

    def get_all(self, path, params=None, max_items=500):
        """自動翻頁，最多取 max_items 筆。"""
        items = []
        data = self.get(path, params)
        items.extend(data.get("value", []))
        while "@odata.nextLink" in data and len(items) < max_items:
            data = self.get(data["@odata.nextLink"])
            items.extend(data.get("value", []))
        return items[:max_items]

    def post(self, path, json_body):
        r = self.session.post(GRAPH + path, json=json_body, timeout=30)
        r.raise_for_status()
        return r.json() if r.text else None

    def patch(self, path, json_body):
        r = self.session.patch(GRAPH + path, json=json_body, timeout=30)
        r.raise_for_status()
        return r.json() if r.text else None

    # ---- 常用端點 ----

    def me(self):
        return self.get("/me")

    def inbox_since(self, iso_datetime):
        return self.get_all(
            "/me/mailFolders/inbox/messages",
            params={
                "$filter": f"receivedDateTime ge {iso_datetime}",
                "$orderby": "receivedDateTime desc",
                "$select": "id,subject,from,receivedDateTime,bodyPreview,conversationId,categories,webLink,importance",
                "$top": "50",
            },
        )

    def sent_since(self, iso_datetime):
        return self.get_all(
            "/me/mailFolders/sentitems/messages",
            params={
                "$filter": f"sentDateTime ge {iso_datetime}",
                "$orderby": "sentDateTime desc",
                "$select": "id,subject,toRecipients,sentDateTime,conversationId,bodyPreview,webLink",
                "$top": "50",
            },
        )

    def conversation_messages(self, conversation_id):
        cid = conversation_id.replace("'", "''")
        return self.get_all(
            "/me/messages",
            params={
                "$filter": f"conversationId eq '{cid}'",
                "$select": "id,from,receivedDateTime,sentDateTime,subject",
                "$top": "50",
            },
        )

    def set_categories(self, message_id, categories):
        return self.patch(f"/me/messages/{message_id}", {"categories": categories})

    def ensure_master_category(self, name, color):
        """在帳號的主分類清單中建立分類（已存在則略過）。"""
        existing = self.get_all("/me/outlook/masterCategories")
        if any(c["displayName"] == name for c in existing):
            return
        try:
            self.post("/me/outlook/masterCategories", {"displayName": name, "color": color})
        except requests.HTTPError:
            pass  # 同名分類已存在時 Graph 會回 409，忽略即可

    def events_between(self, start_iso, end_iso):
        return self.get_all(
            "/me/calendarView",
            params={
                "startDateTime": start_iso,
                "endDateTime": end_iso,
                "$select": "id,subject,start,end",
                "$top": "50",
            },
        )

    def create_event(self, subject, start_iso, end_iso, timezone, body_html):
        return self.post("/me/events", {
            "subject": subject,
            "start": {"dateTime": start_iso, "timeZone": timezone},
            "end": {"dateTime": end_iso, "timeZone": timezone},
            "body": {"contentType": "HTML", "content": body_html},
            "showAs": "tentative",
            "isReminderOn": True,
            "reminderMinutesBeforeStart": 30,
        })

    def send_mail(self, to_address, subject, html_body):
        self.post("/me/sendMail", {
            "message": {
                "subject": subject,
                "body": {"contentType": "HTML", "content": html_body},
                "toRecipients": [{"emailAddress": {"address": to_address}}],
            },
            "saveToSentItems": False,
        })

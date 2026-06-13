# 03_DATA_SCHEMA — 資料格式

## EmailRecord

```json
{
  "entry_id": "outlook_entry_id",
  "subject": "郵件主旨",
  "sender_name": "寄件者名稱",
  "sender_email": "sender@example.com",
  "received_time": "2026-06-13T09:00:00",
  "body_preview": "前 300 字",
  "body": "完整或截斷後內文",
  "processed_at": "2026-06-13T09:30:00"
}
```

## MailAnalysis

```json
{
  "entry_id": "outlook_entry_id",
  "summary": [
    "重點一",
    "重點二"
  ],
  "requires_action": true,
  "priority": "high",
  "category": "PSI / 訂單 / PI / 行政 / 主管交辦 / 客戶回報 / 其他",
  "deadline": "2026-06-20",
  "questions_to_ask": [
    "是否需要確認新版 PSI 格式？"
  ],
  "reason": "判斷原因"
}
```

## TaskRecord

```json
{
  "task_id": "task_20260613_001",
  "task_title": "核對 PI 與訂單差異",
  "task_detail": "根據郵件內容核對指定訂單與 PI 細項",
  "owner": "me",
  "deadline": "2026-06-20",
  "priority": "high",
  "status": "open",
  "source_mail_entry_id": "outlook_entry_id",
  "created_at": "2026-06-13T09:35:00"
}
```

## KnowledgeItem

```json
{
  "topic": "PSI 格式",
  "content": "PSI 需使用統一格式，不可自行更改欄位。",
  "source_mail_entry_id": "outlook_entry_id",
  "confidence": "medium",
  "last_updated": "2026-06-13"
}
```

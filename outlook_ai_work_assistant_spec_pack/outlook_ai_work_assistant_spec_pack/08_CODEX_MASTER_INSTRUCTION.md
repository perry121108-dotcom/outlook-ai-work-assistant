# 08_CODEX_MASTER_INSTRUCTION — 給 Codex 的主控開發指令

你現在是本專案的工程開發助手。

## 專案名稱

Outlook AI Work Assistant

## 任務目標

建立一個本機 Outlook AI 工作助理，使用 Python + pywin32 讀取本機 Outlook Desktop 郵件，並輸出本地 JSON / Markdown 報告。

## 嚴格限制

你必須遵守：

1. 禁止使用 Microsoft Graph API
2. 禁止使用 Azure App Registration
3. 禁止使用 OAuth 登入
4. 禁止要求公司管理員權限
5. 禁止修改 Outlook 郵件
6. 禁止自動回信
7. 禁止刪除郵件
8. 禁止移動郵件
9. 禁止上傳附件
10. 禁止自行擴大需求

## Phase 1 開發目標

只完成：

1. 建立 Python 專案結構
2. 建立 requirements.txt
3. 使用 pywin32 讀取 Outlook Inbox 最近 50 封郵件
4. 擷取：
   - entry_id
   - subject
   - sender_name
   - sender_email
   - received_time
   - body_preview
   - body
5. 儲存為 data/raw/emails.json
6. 建立 README 使用說明
7. 建立基礎測試
8. 完成後停止，等待確認

## 不要做

- 不要接 AI API
- 不要做自動摘要
- 不要做任務提取
- 不要做行事曆
- 不要做 GUI
- 不要做 Web App
- 不要改 Outlook 郵件

## 驗收標準

執行：

```bash
python main.py
```

可以成功輸出：

```text
data/raw/emails.json
```

並包含最近郵件資料。

若本機沒有 Outlook 或 pywin32 不可用，程式需輸出清楚錯誤訊息，不可崩潰。

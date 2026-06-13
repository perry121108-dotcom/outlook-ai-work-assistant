# Outlook AI Work Assistant — Codex 開發前文件包

本文件包用途：交給 Codex / Claude Code / Cursor 進行本機 Outlook AI 工作助理開發。

定位：
- 本機工具
- 新人工作助理
- 只讀 Outlook 郵件
- 產出郵件摘要、任務清單、知識庫草稿
- 不做自動回信、不刪信、不搬移信件

核心技術：
- Python
- pywin32
- 本機 Outlook Desktop COM
- Markdown / JSON 本地儲存
- 可選 AI API：OpenAI / Claude / Gemini / LiteLLM

重要限制：
- 禁止使用 Microsoft Graph API
- 禁止 Azure App Registration
- 禁止需要公司管理員權限
- 禁止修改公司郵件資料
- 禁止自動寄信
- 禁止上傳附件
- 禁止保存敏感個資到雲端

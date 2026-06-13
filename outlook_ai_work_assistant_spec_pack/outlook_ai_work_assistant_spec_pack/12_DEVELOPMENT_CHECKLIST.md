# 12_DEVELOPMENT_CHECKLIST — 開發檢查表

## 開發前確認

- [ ] 公司電腦是 Windows
- [ ] 有安裝傳統 Outlook Desktop
- [ ] Outlook 已登入公司帳號
- [ ] 可執行 Python
- [ ] 可安裝 pywin32
- [ ] 專案資料夾不放在公司共享資料夾
- [ ] .env 不上傳 GitHub

## Phase 1 驗收

- [ ] 可讀取 Inbox
- [ ] 可抓最近 50 封
- [ ] 可輸出 emails.json
- [ ] 沒有 Outlook 時有友善錯誤
- [ ] 不修改任何郵件

## Phase 2 驗收

- [ ] 可讀取 emails.json
- [ ] 可產生 mail_summaries.json
- [ ] AI 回傳格式有驗證
- [ ] API key 不寫死

## Phase 3 驗收

- [ ] 可產生 tasks.json
- [ ] 可產生 daily_report.md
- [ ] 可標出高優先郵件
- [ ] 可標出截止日期

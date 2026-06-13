# 01_SCOPE_AND_CONSTRAINTS — 範圍與限制

## 必做範圍

### Phase 1：Outlook 讀取

- 讀取 Outlook Inbox 最近 50 封郵件
- 擷取：
  - subject
  - sender_name
  - sender_email
  - received_time
  - body_preview
  - body
  - entry_id
- 存成本地 JSON

### Phase 2：AI 摘要與分類

- 對每封信產生：
  - 核心重點
  - 是否需要我處理
  - 優先級
  - 建議分類
  - 是否含任務
  - 是否含截止日期

### Phase 3：任務提取

- 從郵件中提取：
  - task_title
  - task_detail
  - owner
  - deadline
  - priority
  - source_mail_id
- 存成 tasks.json

### Phase 4：每日報告

輸出 daily_report.md：

- 今日重要郵件
- 今日待辦
- 本週截止
- 需要詢問主管的事項
- 新增知識點

## 禁止範圍

- 禁止使用 Microsoft Graph API
- 禁止 OAuth 登入
- 禁止要求 Azure 權限
- 禁止修改 Outlook 信件
- 禁止自動回信
- 禁止刪除郵件
- 禁止移動郵件
- 禁止處理附件內容
- 禁止把完整郵件長期上傳到第三方服務

## 安全原則

AI 請求前應做最小化處理：

- 只傳必要內容
- 可先截斷 body
- 不傳附件
- 可選擇遮蔽電話、Email、客戶名稱

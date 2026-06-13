# 02_SYSTEM_ARCHITECTURE — 系統架構

## 架構圖

```text
Outlook Desktop
      │
      ▼
pywin32 COM Reader
      │
      ▼
Email Normalizer
      │
      ▼
Local JSON Cache
      │
      ▼
AI Analyzer
      │
      ├─ Summary Generator
      ├─ Classifier
      ├─ Task Extractor
      └─ Knowledge Extractor
      │
      ▼
Local Outputs
      ├─ daily_report.md
      ├─ mail_summaries.json
      ├─ tasks.json
      └─ knowledge_base.md
```

## 模組說明

### outlook_reader.py

責任：
- 連接本機 Outlook Desktop
- 讀取 Inbox 郵件
- 輸出標準化 Email 物件

### email_normalizer.py

責任：
- 清理郵件內容
- 去除過長簽名檔
- 截斷過長 body
- 建立穩定資料格式

### ai_client.py

責任：
- 封裝 AI API 呼叫
- 支援 mock mode
- 支援重試
- 支援錯誤處理

### analyzer.py

責任：
- 郵件摘要
- 任務提取
- 分類
- 優先級判斷

### report_generator.py

責任：
- 產出 Markdown 報告
- 彙整每日待辦
- 彙整重要郵件

### storage.py

責任：
- 讀寫 JSON
- 去重
- 儲存已處理 entry_id

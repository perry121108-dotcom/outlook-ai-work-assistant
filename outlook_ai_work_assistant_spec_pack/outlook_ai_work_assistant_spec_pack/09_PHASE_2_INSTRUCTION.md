# 09_PHASE_2_INSTRUCTION — 第二階段開發指令

僅在 Phase 1 完成後執行。

## 目標

加入 AI 郵件分析功能。

## 功能

1. 讀取 data/raw/emails.json
2. 對每封郵件產生摘要
3. 分類郵件
4. 判斷是否需要我處理
5. 判斷優先級
6. 輸出 data/processed/mail_summaries.json

## 技術限制

- AI client 需封裝在 src/ai_client.py
- API key 必須從 .env 讀取
- 不可硬編碼 API key
- 必須支援 mock mode
- AI 回傳必須驗證 JSON 格式

## 驗收標準

執行：

```bash
python main.py --analyze
```

產出：

```text
data/processed/mail_summaries.json
```

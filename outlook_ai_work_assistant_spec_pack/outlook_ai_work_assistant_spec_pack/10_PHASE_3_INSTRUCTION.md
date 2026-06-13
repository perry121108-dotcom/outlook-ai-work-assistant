# 10_PHASE_3_INSTRUCTION — 第三階段開發指令

僅在 Phase 2 完成後執行。

## 目標

加入任務提取與每日報告。

## 功能

1. 從 mail_summaries.json 提取任務
2. 建立 tasks.json
3. 建立 daily_report.md
4. 報告包含：
   - 今日重要郵件
   - 待處理事項
   - 截止日期
   - 需要詢問主管的問題
   - 新增知識點

## 驗收標準

執行：

```bash
python main.py --report
```

產出：

```text
data/task/tasks.json
data/reports/daily_report.md
```

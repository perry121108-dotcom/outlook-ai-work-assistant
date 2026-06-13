# 07_SECURITY_POLICY — 安全與公司資料保護

## 核心原則

本工具僅作為個人工作輔助，不應成為公司正式郵件處理系統。

## 資料保護

### 禁止

- 上傳附件
- 上傳完整大量郵件歷史
- 上傳客戶個資
- 上傳公司機密合約
- 自動轉寄郵件
- 自動回覆郵件
- 自動刪除郵件

### 建議

- 預設只分析最近 24 小時或最近 50 封
- 每封郵件 body 限制字數
- 可增加敏感資訊遮蔽
- 本地資料夾加入 .gitignore
- .env 不可提交 GitHub

## GitHub 注意

以下資料不可 commit：

```text
.env
data/
logs/
*.jsonl
mail_summaries.json
tasks.json
daily_report.md
knowledge_base.md
```

## .gitignore 建議

```gitignore
.env
data/
logs/
__pycache__/
*.pyc
.vscode/
```

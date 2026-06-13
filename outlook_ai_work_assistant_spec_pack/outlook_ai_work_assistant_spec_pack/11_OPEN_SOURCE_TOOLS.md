# 11_OPEN_SOURCE_TOOLS — 可參考的開源工具

## pywin32

用途：
- 操作 Windows COM
- 讀取 Outlook Desktop
- 讀取 Office 應用程式

建議：
- MVP 必用

## LiteLLM

用途：
- 統一 OpenAI、Claude、Gemini 等模型呼叫
- 未來可切換模型

建議：
- Phase 2 可考慮
- MVP 初期也可以先直接用 OpenAI SDK

## LangChain

用途：
- Prompt chain
- Agent workflow
- Memory

建議：
- 不建議 MVP 使用
- 等工具穩定後再評估

## Chroma

用途：
- 本地向量資料庫
- 郵件知識庫搜尋

建議：
- Phase 4 後再加入
- 不要第一版就導入

## Pydantic

用途：
- 驗證 AI JSON 回傳格式
- 定義資料 schema

建議：
- Phase 1 就可使用

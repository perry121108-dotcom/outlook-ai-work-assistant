# 06_DEPENDENCIES — 套件需求

## 必要套件

```txt
pywin32
python-dotenv
pydantic
pyyaml
rich
```

## AI API 選配

OpenAI：

```txt
openai
```

或 LiteLLM：

```txt
litellm
```

## 測試套件

```txt
pytest
```

## requirements.txt 建議

```txt
pywin32
python-dotenv
pydantic
pyyaml
rich
pytest
openai
```

## 注意事項

pywin32 只適用 Windows。

此專案依賴本機傳統 Outlook Desktop。
若公司使用 New Outlook 或純網頁 Outlook，pywin32 COM 可能無法運作。

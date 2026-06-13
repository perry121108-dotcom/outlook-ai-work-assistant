# 05_FOLDER_STRUCTURE — 建議資料夾結構

```text
outlook-ai-work-assistant/

├─ README.md
├─ .env.example
├─ requirements.txt
├─ main.py

├─ config/
│  └─ settings.yaml

├─ prompts/
│  ├─ system_prompt.txt
│  ├─ analyze_mail.txt
│  └─ extract_task.txt

├─ src/
│  ├─ __init__.py
│  ├─ outlook_reader.py
│  ├─ email_normalizer.py
│  ├─ ai_client.py
│  ├─ analyzer.py
│  ├─ task_manager.py
│  ├─ knowledge_builder.py
│  ├─ report_generator.py
│  └─ storage.py

├─ data/
│  ├─ raw/
│  ├─ processed/
│  ├─ reports/
│  └─ knowledge/

├─ tests/
│  ├─ test_email_normalizer.py
│  ├─ test_storage.py
│  └─ test_report_generator.py

└─ logs/
```

# Outlook AI Work Assistant

Local Python assistant for Microsoft Outlook and Microsoft Graph workflows.

## Current Capabilities

- Authenticate to Microsoft Graph with delegated user permissions.
- Read recent Inbox and Sent messages through Graph API helpers.
- Categorize Inbox messages by configurable keyword and sender rules.
- Find sent messages that likely need follow-up.
- Extract simple date/time candidates from email subjects and previews.
- Build an HTML summary report.

## Setup

1. Create a virtual environment.
2. Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

3. Copy `config.example.json` to `config.json`.
4. Fill in `azure.client_id` and `azure.tenant_id`.
5. Run the interactive login bootstrap:

```powershell
python setup_login.py
```

`config.json` and `token_cache.bin` are local-only files and are ignored by Git.

## Development

Run the standard-library test suite:

```powershell
python -m unittest discover -s tests -v
```

When `pytest` is installed, this also works:

```powershell
python -m pytest
```

Recommended checks before pushing:

```powershell
python -m compileall assistant tests
python -m unittest discover -s tests -v
python -m ruff check .
python -m pip_audit -r requirements.txt
```

Analyze exported raw emails with deterministic local mock analysis:

```powershell
python main.py --analyze --mock-ai
```

Analyze with OpenAI by setting `OPENAI_API_KEY` and omitting `--mock-ai`:

```powershell
python main.py --analyze
```

Build tasks and a Markdown daily report from analyzed summaries:

```powershell
python main.py --report
```

Run the full fetch, analyze, and report workflow in one command:

```powershell
python main.py --all --interactive-login --mock-ai
```

For OpenAI analysis, set values in your local `.env` or shell environment:

```powershell
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4.1-mini
```

## Run

After `config.json` is ready and login has been completed:

```powershell
python main.py --interactive-login
```

Outputs are written under `data/`:

- `data/raw/emails.json`
- `data/processed/classified_messages.json`
- `data/processed/pending_followups.json`
- `data/processed/calendar_suggestions.json`
- `data/processed/mail_summaries.json`
- `data/reports/daily_report.html`

The `data/` directory is ignored by Git because it can contain private email content.

## GitHub Development Tools

This project is prepared for GitHub with:

- `.github/workflows/python.yml` for Windows CI.
- `ruff` for linting and formatting.
- `pre-commit` for local commit hooks.
- `pip-audit` for dependency vulnerability scanning.

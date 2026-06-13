"""Interactive Microsoft Graph login bootstrap."""

from __future__ import annotations

import sys


def main() -> int:
    try:
        from assistant.auth import get_token, load_config

        config = load_config()
        get_token(config, interactive=True)
    except Exception as exc:
        print(f"Login setup failed: {exc}", file=sys.stderr)
        return 1

    print("Login setup completed. Token cache saved to token_cache.bin.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

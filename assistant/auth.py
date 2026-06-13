# -*- coding: utf-8 -*-
"""Microsoft Graph 驗證：裝置代碼流程 + 本機 token 快取，排程執行時免再次登入。"""
import json
import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOKEN_CACHE_PATH = os.path.join(BASE_DIR, "token_cache.bin")
CONFIG_PATH = os.path.join(BASE_DIR, "config.json")

SCOPES = [
    "Mail.ReadWrite",
    "Mail.Send",
    "Calendars.ReadWrite",
    "User.Read",
]


def load_config():
    with open(CONFIG_PATH, encoding="utf-8") as f:
        return json.load(f)


def _build_app(config):
    try:
        import msal
    except ImportError as exc:
        raise RuntimeError(
            "Missing dependency: msal. Install project dependencies with "
            "`python -m pip install -r requirements.txt`."
        ) from exc

    cache = msal.SerializableTokenCache()
    if os.path.exists(TOKEN_CACHE_PATH):
        with open(TOKEN_CACHE_PATH, encoding="utf-8") as f:
            cache.deserialize(f.read())
    app = msal.PublicClientApplication(
        config["azure"]["client_id"],
        authority="https://login.microsoftonline.com/" + config["azure"]["tenant_id"],
        token_cache=cache,
    )
    return app, cache


def _save_cache(cache):
    if cache.has_state_changed:
        with open(TOKEN_CACHE_PATH, "w", encoding="utf-8") as f:
            f.write(cache.serialize())


def get_token(config, interactive=False):
    """取得 access token。排程模式下只用快取的 refresh token，不會卡住等輸入。"""
    app, cache = _build_app(config)
    accounts = app.get_accounts()
    if accounts:
        result = app.acquire_token_silent(SCOPES, account=accounts[0])
        if result and "access_token" in result:
            _save_cache(cache)
            return result["access_token"]

    if not interactive:
        raise RuntimeError(
            "找不到有效的登入憑證。請先手動執行: python setup_login.py"
        )

    flow = app.initiate_device_flow(scopes=SCOPES)
    if "user_code" not in flow:
        raise RuntimeError("無法啟動裝置代碼登入: " + json.dumps(flow, ensure_ascii=False))
    print()
    print("=" * 60)
    print("請用瀏覽器開啟:", flow["verification_uri"])
    print("並輸入代碼:", flow["user_code"])
    print("=" * 60)
    sys.stdout.flush()
    result = app.acquire_token_by_device_flow(flow)
    if "access_token" not in result:
        raise RuntimeError("登入失敗: " + result.get("error_description", str(result)))
    _save_cache(cache)
    return result["access_token"]

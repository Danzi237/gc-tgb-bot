# -*- coding: utf-8 -*-
"""Polling bot for @GlobalCommunityApp_bot (runs on Railway / any host).

Answers /app with a button that opens the GlobalCommunity Telegram Mini App.
In private chats the button is a native web_app button, in groups/channels it
is a t.me direct link (Telegram allows web_app inline buttons only in private
chats).

Environment:
  TG_BOT_TOKEN  bot token from BotFather (required)
"""
import http.client
import json
import os
import socket
import ssl
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
TOKEN_FILE = os.path.join(HERE, "tg_bot_token.txt")

HOST = "api.telegram.org"
FALLBACK_IPS = ["149.154.167.220", "149.154.167.197", "149.154.175.53"]

WEBAPP_URL = "https://danzi237.github.io/gc-miniapp/"
DIRECT_LINK = "https://t.me/GlobalCommunityApp_bot/gcapp"

TEXT = (
    "GlobalCommunity — приватный Minecraft-сервер. "
    "Сезоны, галерея, соц-сети и письмо Деду Морозу — всё в мини-аппе."
)


def log(msg):
    line = time.strftime("%Y-%m-%d %H:%M:%S ") + str(msg)
    try:
        print(line, flush=True)
    except Exception:
        pass


def load_token():
    token = os.environ.get("TG_BOT_TOKEN", "").strip()
    if token:
        return token
    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, "r", encoding="utf-8") as f:
            return f.read().strip()
    return ""


def _post(host, path, params, timeout, sock=None):
    """POST a JSON body and return the parsed response."""
    body = json.dumps(params).encode("utf-8")
    headers = {
        "Content-Type": "application/json; charset=utf-8",
        "Content-Length": str(len(body)),
        "Connection": "close",
    }
    if sock is not None:
        conn = http.client.HTTPSConnection(
            host, timeout=timeout, context=ssl.create_default_context()
        )
        conn.sock = sock
    else:
        conn = http.client.HTTPSConnection(
            host, port=443, timeout=timeout, context=ssl.create_default_context()
        )
    try:
        conn.request("POST", path, body=body, headers=headers)
        res = conn.getresponse()
        raw = res.read().decode("utf-8", "replace")
        try:
            return json.loads(raw)
        except Exception:
            return {"ok": False, "description": raw[:200]}
    finally:
        try:
            conn.close()
        except Exception:
            pass


def api(token, method, params=None, timeout=40, quick=False):
    """Call a Bot API method, trying fallback IPs first (api.telegram.org is
    blocked from some networks)."""
    path = "/bot%s/%s" % (token, method)
    params = params or {}
    last = None
    for ip in FALLBACK_IPS:
        try:
            sock = socket.create_connection((ip, 443), timeout=min(timeout, 15))
            ctx = ssl.create_default_context()
            return _post(HOST, path, params, timeout,
                         sock=ctx.wrap_socket(sock, server_hostname=HOST))
        except Exception as e:  # noqa: BLE001
            last = e
            if quick:
                break
    try:
        return _post(HOST, path, params, timeout)
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "description": "network error: %r" % (e or last,)}


def open_keyboard(chat_type):
    if chat_type == "private":
        return {
            "inline_keyboard": [[{
                "text": "Открыть GlobalCommunity",
                "web_app": {"url": WEBAPP_URL},
            }]]
        }
    return {
        "inline_keyboard": [[{
            "text": "Открыть GlobalCommunity",
            "url": DIRECT_LINK,
        }]]
    }


def send_app(token, chat_id, chat_type):
    return api(token, "sendMessage", {
        "chat_id": chat_id,
        "text": TEXT,
        "reply_markup": open_keyboard(chat_type),
    })


def handle_update(token, upd):
    msg = upd.get("message") or upd.get("edited_message") or {}
    chat = msg.get("chat") or {}
    chat_id = chat.get("id")
    chat_type = chat.get("type") or "private"
    text = (msg.get("text") or "").strip()
    cmd = text.split()[0] if text else ""
    cmd = cmd.split("@")[0].lower()

    if cmd == "/app":
        send_app(token, chat_id, chat_type)
    elif cmd == "/id":
        api(token, "sendMessage", {"chat_id": chat_id, "text": "chat_id: %s" % chat_id})


def setup_commands(token):
    res = api(token, "setMyCommands", {
        "commands": [
            {"command": "app", "description": "Открыть мини-апп GlobalCommunity"},
        ]
    })
    log("setMyCommands: %s" % res.get("ok"))


def main():
    token = load_token()
    if not token:
        log("no token (set TG_BOT_TOKEN)")
        sys.exit(1)

    me = api(token, "getMe", quick=True)
    log("getMe: %s %s" % (me.get("ok"), (me.get("result") or {}).get("username")))

    log("bot started")
    try:
        setup_commands(token)
    except Exception as e:  # noqa: BLE001
        log("setup commands failed: %r" % (e,))

    offset = None
    while True:
        try:
            params = {"timeout": 30, "allowed_updates": ["message"]}
            if offset is not None:
                params["offset"] = offset
            res = api(token, "getUpdates", params, timeout=45)
            if not res.get("ok"):
                log("getUpdates error: %s" % res.get("description"))
                time.sleep(3)
                continue
            for upd in res.get("result", []):
                offset = upd.get("update_id", 0) + 1
                try:
                    handle_update(token, upd)
                except Exception as e:  # noqa: BLE001
                    log("handle error: %r" % (e,))
        except Exception as e:  # noqa: BLE001
            log("poll error: %r" % (e,))
            time.sleep(3)


if __name__ == "__main__":
    main()

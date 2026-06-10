"""Telegram auto-approve bot.

Receives chat_join_request updates via webhook and approves them immediately.
Zero dependencies - Python stdlib only.
"""
import json
import os
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

BOT_TOKEN = os.environ["BOT_TOKEN"]
WEBHOOK_SECRET = os.environ.get("WEBHOOK_SECRET", "")
API = f"https://api.telegram.org/bot{BOT_TOKEN}"


def approve(chat_id, user_id):
    data = json.dumps({"chat_id": chat_id, "user_id": user_id}).encode()
    req = urllib.request.Request(
        f"{API}/approveChatJoinRequest",
        data=data,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            print(f"approved user {user_id} in chat {chat_id}: {resp.read().decode()}", flush=True)
    except urllib.error.HTTPError as e:
        print(f"FAILED to approve user {user_id} in chat {chat_id}: {e.read().decode()}", flush=True)
    except Exception as e:
        print(f"FAILED to approve user {user_id} in chat {chat_id}: {e}", flush=True)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        # health check / keep-alive endpoint
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok")

    def do_POST(self):
        if WEBHOOK_SECRET and self.headers.get("X-Telegram-Bot-Api-Secret-Token") != WEBHOOK_SECRET:
            self.send_response(403)
            self.end_headers()
            return
        length = int(self.headers.get("Content-Length", 0))
        try:
            update = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            update = {}
        # ack Telegram first so it never retries, then approve
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok")
        join_request = update.get("chat_join_request")
        if join_request:
            approve(join_request["chat"]["id"], join_request["from"]["id"])

    def log_message(self, fmt, *args):
        pass  # silence per-request access logs


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    print(f"auto-approve bot listening on :{port}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()

# Telegram Auto-Approve Bot

Approves all join requests sent to channels/groups where the bot is an admin.

Runs as a webhook server. Required env vars:

- `BOT_TOKEN` - Telegram bot token
- `WEBHOOK_SECRET` - shared secret, must match the `secret_token` passed to Telegram's `setWebhook`

Start: `python bot.py` (binds to `$PORT`, default 10000).

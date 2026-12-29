# Channels

One normalised record, three adapters. Each adapter reads the payload its
provider documents; the rest of the app only sees `channel`, `handle`, `name`,
`text` and `external_ref`.

## Web widget

```bash
curl -s -X POST https://wared-crm.vercel.app/api/chat \
  -H 'Content-Type: application/json' \
  -d '{"session_id":"visitor-1","name":"Nour","message":"I need bookkeeping, how much?"}' | jq
```

`session_id` is required: it is what stops two visitors becoming one lead.

## Telegram

1. Open @BotFather in Telegram, send `/newbot`, follow it, copy the token.
2. Set `TELEGRAM_BOT_TOKEN` on the project.
3. Point the bot at the webhook:

```bash
curl -s "https://api.telegram.org/bot<TOKEN>/setWebhook" \
  -d "url=https://wared-crm.vercel.app/api/webhook/telegram"
```

From then on every message to the bot is a lead, and the reply goes back to the
same chat. Without the token the reply is composed and stored with the delivery
state `queued_in_app`.

## WhatsApp Cloud API

1. Create a Meta app with the WhatsApp product, and a test number (free, no card
   for the test number).
2. Set `WHATSAPP_TOKEN` and `WHATSAPP_VERIFY_TOKEN`, then set the callback URL to
   `https://wared-crm.vercel.app/api/webhook/whatsapp` and the verify token to the
   same value.
3. Incoming messages become leads. Sending back needs the phone number id of the
   business number, which is why `_deliver()` in `app/service.py` returns
   `queued_in_app` for WhatsApp until that id is configured.

## Payloads the tests assert

- Telegram: `message.chat.id`, `message.from.first_name`, `message.text`
- WhatsApp: `entry[0].changes[0].value.messages[0]` plus `contacts[0].profile.name`
- A WhatsApp status callback (delivered/read receipts) is refused, not treated as
  an enquiry.

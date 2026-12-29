# API

Base URL: `https://wared-crm.vercel.app`

| Method | Path | Body | What it does |
| --- | --- | --- | --- |
| GET | `/api/health` | — | liveness and database |
| GET | `/api/status` | — | checks, which channels can actually send, and the counts |
| POST | `/api/chat` | `{"session_id","name","message"}` | the web widget: creates or updates a lead |
| POST | `/api/webhook/telegram` | a Telegram update | same, from Telegram |
| GET | `/api/webhook/whatsapp` | — | Meta verification handshake |
| POST | `/api/webhook/whatsapp` | a WhatsApp Cloud API payload | same, from WhatsApp |
| GET | `/api/leads?stage=` | — | the CRM, ordered by score |
| GET | `/api/leads/{id}` | — | lead, conversation, activity |
| POST | `/api/leads/{id}/stage` | `{"stage"}` | move a lead; 400 on an unknown stage |
| GET | `/api/stats` | — | counts by stage, channel, service |
| GET | `/api/export.csv` | — | the CRM as CSV |
| GET | `/api/reply/preview?text=` | — | classification and reply, writes nothing |

## Example

```bash
curl -s -X POST https://wared-crm.vercel.app/api/chat \
  -H 'Content-Type: application/json' \
  -d '{"session_id":"visitor-demo","name":"Nour","message":"محتاجة مسك دفاتر، كام السعر؟"}' | jq '.reasoning, .reply.delivery'
```

```json
{
  "language": "ar",
  "service": "accounting",
  "intent": "pricing",
  "budget": null,
  "score": 60,
  "stage": "qualified"
}
```

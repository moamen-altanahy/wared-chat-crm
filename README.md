# Wared — a chat enquiry becomes a CRM record

A message arrives on Telegram, WhatsApp or the website chat box. It becomes a
lead, a score, a stage, and an automatic reply in the language it was written
in — and the delivery state is a column, never a claim.

- **Live app:** https://wared-crm.vercel.app
- **Case study:** https://wared-crm.vercel.app/case-study
- **API docs:** https://wared-crm.vercel.app/docs
- **Status:** https://wared-crm.vercel.app/api/status

## What it does

| Step | Detail |
| --- | --- |
| Normalise | Three adapters (Telegram, WhatsApp Cloud API, web widget) produce one record: channel, handle, name, text, reference |
| Identify | The handle is the identity; a unique index means a returning visitor updates their lead instead of creating a second one |
| Classify | Language by script, service (accounting, ERP, web, data), intent (pricing, timeline, spam, general), budget when a number carries a currency |
| Score | service +30, pricing +20, timeline +15, budget +20, second message +5, base 10, capped at 100 |
| Stage | service + pricing/timeline → `qualified`; service alone → `new`; nothing recognised → `needs_info`; spam → `spam` |
| Reply | Built from the real portfolio: field of work, two openable projects, portfolio and GitHub links, one qualifying question |
| Deliver | Telegram and WhatsApp send when a token is set; otherwise the reply is stored as `queued_in_app` |

A manual stage (`contacted`, `won`, `lost`) is never dragged backwards by a new
message. The person's judgement is the later information.

## Endpoints

| Method | Path | What it does |
| --- | --- | --- |
| POST | `/api/chat` | web widget: `{"session_id": "...", "name": "...", "message": "..."}` |
| POST | `/api/webhook/telegram` | a Telegram update |
| GET | `/api/webhook/whatsapp` | Meta's verification handshake (`hub.challenge`) |
| POST | `/api/webhook/whatsapp` | a WhatsApp Cloud API message |
| GET | `/api/leads` | the CRM, ordered by score |
| GET | `/api/leads/{id}` | one lead with its conversation and activity |
| POST | `/api/leads/{id}/stage` | move a lead |
| GET | `/api/stats` | counts by stage, channel and service |
| GET | `/api/export.csv` | the CRM as a spreadsheet |
| GET | `/api/reply/preview?text=...` | classification and reply without writing anything |

## Run it locally

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload     # http://127.0.0.1:8000
```

Without `DATABASE_URL` it uses SQLite in `/tmp/wared.db`.

## Tests

```bash
pytest -q                                    # 33 tests on SQLite
TEST_DATABASE_URL=postgresql://... pytest -q  # also runs against a real PostgreSQL
```

CI runs the suite on SQLite and again against a PostgreSQL service container.

## Configuration

| Variable | Needed for |
| --- | --- |
| `DATABASE_URL` | the hosted PostgreSQL (SQLite is used without it) |
| `TELEGRAM_BOT_TOKEN` | actually sending the reply back on Telegram |
| `WHATSAPP_TOKEN` | sending on WhatsApp (see `docs/CHANNELS.md`) |
| `WHATSAPP_VERIFY_TOKEN` | the Meta verification handshake (defaults to `wared-verify`) |

Without the tokens, nothing pretends to be sent: the reply is stored with the
delivery state `queued_in_app` and the status page says which channels are live.

## Data

The six sample enquiries are invented. The reply quotes only what the portfolio
already says — no price, no availability, no client name.

# Star export

Written by `scripts/export_star.py` out of the app's own database (`../wared.db`). No row is typed by hand; an empty table is written with its header and says 0 rows.

| file | table | rows | columns |
| --- | --- | --- | --- |
| `events` | events | 12 | id, lead_id, kind, detail, created_at |
| `leads` | leads | 6 | id, channel, handle, handle_key, name, company, language, intent, service, budget_hint, stage, score, first_seen, last_seen, message_count, replied_at |
| `messages` | messages | 12 | id, lead_id, direction, channel, body, created_at, external_ref |

Fact tables keep the grain of their source table: one row per record. Dimension tables are the tables marked `dim_`; join them on the id column they share with the fact table (`party_id`, `invoice_id`, `code`, ...).

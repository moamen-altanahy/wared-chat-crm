"""Enquiry in, CRM record and reply out."""
import csv
import io
import os
import uuid
from datetime import datetime, timezone

from . import classify
from . import reply as reply_mod
from .db import connection, init_db

STAGES = ["new", "needs_info", "qualified", "contacted", "won", "lost", "spam"]


def now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:16]}"


def _event(cur, lead_id, kind, detail=""):
    cur.execute("INSERT INTO events (id, lead_id, kind, detail, created_at) VALUES (%s,%s,%s,%s,%s)",
                (new_id("ev"), lead_id, kind, detail, now()))


def handle_message(normalized: dict, deliver: bool = True) -> dict:
    """One incoming message: find or create the lead, classify it, reply, log."""
    init_db()
    handle_key = normalized["handle"].strip().lower()
    text = (normalized.get("text") or "").strip()
    with connection() as cur:
        lead = cur.execute("SELECT * FROM leads WHERE handle_key = %s", (handle_key,)).fetchone()
        created = lead is None
        if created:
            lead_id = new_id("lead")
            cur.execute(
                """INSERT INTO leads (id, channel, handle, handle_key, name, language, intent, service,
                   budget_hint, stage, score, first_seen, last_seen, message_count)
                   VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,0)""",
                (lead_id, normalized["channel"], normalized["handle"], handle_key, normalized.get("name"),
                 "en", "general", None, None, "new", 0, now(), now()),
            )
            _event(cur, lead_id, "lead_created", "first message on " + normalized["channel"])
            lead = cur.execute("SELECT * FROM leads WHERE id = %s", (lead_id,)).fetchone()

        language = classify.detect_language(text) or lead["language"]
        service = classify.detect_service(text) or lead["service"]
        intent = classify.detect_intent(text)
        budget = classify.detect_budget(text) or lead["budget_hint"]
        count = (lead["message_count"] or 0) + 1
        score = classify.score_lead(service, intent, budget, count)
        stage = classify.stage_for(service, intent)
        if lead["stage"] in ("contacted", "won", "lost") and stage != "spam":
            stage = lead["stage"]

        cur.execute(
            """UPDATE leads SET name = COALESCE(%s, name), language = %s, intent = %s, service = %s,
               budget_hint = %s, stage = %s, score = %s, last_seen = %s, message_count = %s WHERE id = %s""",
            (normalized.get("name"), language, intent, service, budget, stage, score, now(), count, lead["id"]),
        )
        cur.execute(
            "INSERT INTO messages (id, lead_id, direction, channel, body, created_at, external_ref) VALUES (%s,%s,%s,%s,%s,%s,%s)",
            (new_id("msg"), lead["id"], "in", normalized["channel"], text, now(), normalized.get("external_ref")),
        )

        body = reply_mod.build_reply(text, language, service, intent)
        delivery = _deliver(normalized["channel"], normalized["handle"], body) if deliver else "not_sent"
        cur.execute(
            "INSERT INTO messages (id, lead_id, direction, channel, body, created_at, external_ref) VALUES (%s,%s,%s,%s,%s,%s,%s)",
            (new_id("msg"), lead["id"], "out", normalized["channel"], body, now(), delivery),
        )
        if delivery in ("sent", "queued_in_app"):
            cur.execute("UPDATE leads SET replied_at = %s WHERE id = %s", (now(), lead["id"]))
        _event(cur, lead["id"], "reply_" + delivery, "automatic reply to " + normalized["handle"])
        updated = cur.execute("SELECT * FROM leads WHERE id = %s", (lead["id"],)).fetchone()

    return {
        "lead": updated,
        "created": created,
        "reply": {"body": body, "delivery": delivery, "language": language,
                  "links": reply_mod.reply_links(service)},
        "reasoning": {"language": language, "service": service, "intent": intent,
                      "budget": budget, "score": score, "stage": stage},
    }


def _deliver(channel: str, handle: str, body: str) -> str:
    """Send for real when the channel has a token; otherwise it waits in the app."""
    if channel == "telegram":
        token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
        if not token:
            return "queued_in_app"
        chat_id = handle.split(":", 1)[1]
        try:
            import json
            import urllib.request
            data = json.dumps({"chat_id": chat_id, "text": body}).encode()
            req = urllib.request.Request(
                "https://api.telegram.org/bot%s/sendMessage" % token, data=data,
                headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=8) as resp:
                return "sent" if resp.status == 200 else "send_failed"
        except Exception:
            return "send_failed"
    if channel == "whatsapp":
        if not os.environ.get("WHATSAPP_TOKEN", "").strip():
            return "queued_in_app"
        return "queued_in_app"
    return "queued_in_app"


# ---------------------------------------------------------------- reads

def list_leads(stage: str = "", limit: int = 100):
    sql = "SELECT * FROM leads"
    params = []
    if stage:
        sql += " WHERE stage = %s"
        params.append(stage)
    sql += " ORDER BY score DESC, last_seen DESC LIMIT %s"
    params.append(limit)
    with connection() as cur:
        return cur.execute(sql, tuple(params)).fetchall()


def lead_detail(lead_id: str):
    with connection() as cur:
        lead = cur.execute("SELECT * FROM leads WHERE id = %s", (lead_id,)).fetchone()
        if not lead:
            return None
        messages = cur.execute(
            "SELECT direction, channel, body, created_at, external_ref FROM messages WHERE lead_id = %s ORDER BY created_at",
            (lead_id,)).fetchall()
        events = cur.execute(
            "SELECT kind, detail, created_at FROM events WHERE lead_id = %s ORDER BY created_at",
            (lead_id,)).fetchall()
    return {"lead": lead, "messages": messages, "events": events}


def set_stage(lead_id: str, stage: str):
    if stage not in STAGES:
        raise ValueError("stage must be one of " + ", ".join(STAGES))
    with connection() as cur:
        if not cur.execute("SELECT id FROM leads WHERE id = %s", (lead_id,)).fetchone():
            return None
        cur.execute("UPDATE leads SET stage = %s WHERE id = %s", (stage, lead_id))
        _event(cur, lead_id, "stage_changed", stage)
        return cur.execute("SELECT * FROM leads WHERE id = %s", (lead_id,)).fetchone()


def stats():
    with connection() as cur:
        by_stage = cur.execute("SELECT stage, COUNT(*) AS n FROM leads GROUP BY stage").fetchall()
        by_channel = cur.execute("SELECT channel, COUNT(*) AS n FROM leads GROUP BY channel").fetchall()
        by_service = cur.execute("SELECT COALESCE(service, 'unclear') AS service, COUNT(*) AS n FROM leads GROUP BY service").fetchall()
        messages = cur.execute("SELECT COUNT(*) AS n FROM messages").fetchone()["n"]
        replied = cur.execute("SELECT COUNT(*) AS n FROM leads WHERE replied_at IS NOT NULL").fetchone()["n"]
        total = cur.execute("SELECT COUNT(*) AS n FROM leads").fetchone()["n"]
    return {"leads": total, "messages": messages, "replied": replied,
            "by_stage": {r["stage"]: r["n"] for r in by_stage},
            "by_channel": {r["channel"]: r["n"] for r in by_channel},
            "by_service": {r["service"]: r["n"] for r in by_service}}


def export_csv() -> str:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["channel", "handle", "name", "language", "service", "intent", "budget", "stage", "score",
                     "messages", "first_seen", "last_seen", "replied_at"])
    for lead in list_leads(limit=1000):
        writer.writerow([lead["channel"], lead["handle"], lead["name"] or "", lead["language"], lead["service"] or "",
                         lead["intent"], lead["budget_hint"] or "", lead["stage"], lead["score"],
                         lead["message_count"], lead["first_seen"], lead["last_seen"], lead["replied_at"] or ""])
    return buf.getvalue()


# ---------------------------------------------------------------- demo

SAMPLES = [
    {"channel": "telegram", "session": "8812001", "name": "Hala Mansour",
     "text": "مساء الخير، عندي شركة صغيرة ومحتاجة مسك دفاتر وفواتير، وكام السعر؟"},
    {"channel": "whatsapp", "session": "201001234567", "name": "Ahmed Zaki",
     "text": "Hi, I need a system for sales, purchasing and stock for two branches. What is the price for that?"},
    {"channel": "web", "session": "visitor-4417", "name": "Nour",
     "text": "عايزة داشبورد تحليل مبيعات من بيانات اكسل، ومحتاجاه الأسبوع الجاي"},
    {"channel": "web", "session": "visitor-9911", "name": "Karim Adel",
     "text": "We run a small online store and need the orders and inventory connected. Budget around 15000 EGP. How soon can you start?"},
    {"channel": "telegram", "session": "7712390", "name": "Mahmoud",
     "text": "ممكن مطابقة كشف البنك مع الدفاتر؟ عندي فروق مش فاهمها"},
    {"channel": "whatsapp", "session": "201112223334", "name": "Sara",
     "text": "hello, do you build websites?"},
]


def _sample_payload(sample):
    if sample["channel"] == "telegram":
        return {"update_id": 1, "message": {"message_id": 11, "chat": {"id": int(sample["session"])},
                                            "from": {"first_name": sample["name"]}, "text": sample["text"]}}
    if sample["channel"] == "whatsapp":
        return {"entry": [{"changes": [{"value": {
            "messages": [{"from": sample["session"], "id": "wamid.demo", "type": "text",
                          "text": {"body": sample["text"]}}],
            "contacts": [{"profile": {"name": sample["name"]}}]}}]}]}
    return {"session_id": sample["session"], "name": sample["name"], "message": sample["text"]}


def seed_demo(force: bool = False) -> dict:
    init_db()
    with connection() as cur:
        marker = cur.execute("SELECT v FROM meta WHERE k = %s", ("seeded",)).fetchone()
        if marker and not force:
            return {"seeded": False, "reason": "already seeded"}
    from .channels import normalize
    results = [handle_message(normalize(s["channel"], _sample_payload(s))) for s in SAMPLES]
    with connection() as cur:
        cur.execute("INSERT INTO meta (k, v) VALUES (%s,%s)", ("seeded", now()))
    return {"seeded": True, "count": len(results), "leads": [r["lead"]["id"] for r in results]}

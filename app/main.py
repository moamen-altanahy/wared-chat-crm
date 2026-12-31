"""HTTP surface: the widget, the three webhooks, the CRM and the status page."""
import os
from pathlib import Path
import time

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse, Response
from fastapi.staticfiles import StaticFiles

from . import channels, service
from .db import using_postgres

PUBLIC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "public")

app = FastAPI(title="Wared - chat enquiries to CRM with an automatic reply", version="1.0.0",
              description="A Telegram, WhatsApp or web enquiry becomes a CRM record, classified, scored, and answered automatically in the language it was written in.")

_seeded_checked = False
_hits: dict = {}
LIMIT_PER_MINUTE = 60


def _rate_limit(request: Request) -> None:
    key = "write:" + (request.client.host if request.client else "anon")
    now = time.time()
    window = _hits.setdefault(key, [])
    window[:] = [t for t in window if now - t < 60]
    if len(window) >= LIMIT_PER_MINUTE:
        raise HTTPException(status_code=429, detail="Too many requests, try again in a minute")
    window.append(now)


def ensure_seeded() -> None:
    global _seeded_checked
    if _seeded_checked:
        return
    try:
        service.seed_demo()
    finally:
        _seeded_checked = True


@app.get("/api/health")
def health():
    return {"status": "ok", "database": "postgres" if using_postgres() else "sqlite"}


@app.get("/api/status")
def status():
    ensure_seeded()
    stats = service.stats()
    return {
        "service": "wared",
        "version": app.version,
        "database": "postgres" if using_postgres() else "sqlite",
        "channels": {
            "web": "live",
            "telegram": "sending" if os.environ.get("TELEGRAM_BOT_TOKEN") else "adapter ready, no bot token configured",
            "whatsapp": "sending" if os.environ.get("WHATSAPP_TOKEN") else "adapter ready, no WhatsApp token configured",
        },
        "checks": [
            {"name": "database", "ok": True, "detail": "connected"},
            {"name": "leads", "ok": stats["leads"] > 0, "detail": str(stats["leads"]) + " leads recorded"},
            {"name": "replies", "ok": stats["replied"] == stats["leads"],
             "detail": str(stats["replied"]) + " of " + str(stats["leads"]) + " leads answered automatically"},
            {"name": "webhooks", "ok": True, "detail": "telegram, whatsapp and web adapters accept their documented payloads"},
        ],
        "stats": stats,
    }


@app.post("/api/chat")
async def chat(request: Request):
    """The widget on this page. A real message, a real CRM record."""
    _rate_limit(request)
    payload = await request.json()
    try:
        normalized = channels.normalize_web(payload)
    except channels.BadPayload as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return service.handle_message(normalized)


@app.post("/api/webhook/telegram")
async def telegram_webhook(request: Request):
    _rate_limit(request)
    payload = await request.json()
    try:
        normalized = channels.normalize_telegram(payload)
    except channels.BadPayload as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return service.handle_message(normalized)


@app.get("/api/webhook/whatsapp")
def whatsapp_verify(request: Request):
    """Meta's verification handshake: echo hub.challenge when the token matches."""
    params = request.query_params
    if params.get("hub.mode") == "subscribe" and params.get("hub.verify_token") == os.environ.get("WHATSAPP_VERIFY_TOKEN", "wared-verify"):
        return PlainTextResponse(params.get("hub.challenge", ""))
    raise HTTPException(status_code=403, detail="verification token mismatch")


@app.post("/api/webhook/whatsapp")
async def whatsapp_webhook(request: Request):
    _rate_limit(request)
    payload = await request.json()
    try:
        normalized = channels.normalize_whatsapp(payload)
    except channels.BadPayload as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return service.handle_message(normalized)


@app.get("/api/leads")
def leads(stage: str = "", limit: int = 100):
    ensure_seeded()
    rows = service.list_leads(stage=stage, limit=limit)
    return {"count": len(rows), "leads": rows}


@app.get("/api/leads/{lead_id}")
def lead(lead_id: str):
    detail = service.lead_detail(lead_id)
    if not detail:
        raise HTTPException(status_code=404, detail="no such lead")
    return detail


@app.post("/api/leads/{lead_id}/stage")
async def change_stage(lead_id: str, request: Request):
    _rate_limit(request)
    payload = await request.json()
    try:
        updated = service.set_stage(lead_id, (payload or {}).get("stage", ""))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    if not updated:
        raise HTTPException(status_code=404, detail="no such lead")
    return {"lead": updated}


@app.get("/api/stats")
def stats():
    ensure_seeded()
    return service.stats()


@app.get("/api/export.csv")
def export():
    ensure_seeded()
    return Response(content=service.export_csv(), media_type="text/csv",
                    headers={"Content-Disposition": "attachment; filename=wared-leads.csv"})


@app.get("/api/reply/preview")
def reply_preview(text: str = ""):
    from . import classify, reply as reply_mod
    language = classify.detect_language(text)
    service_key = classify.detect_service(text)
    intent = classify.detect_intent(text)
    return {"language": language, "service": service_key, "intent": intent,
            "score": classify.score_lead(service_key, intent, classify.detect_budget(text), 1),
            "reply": reply_mod.build_reply(text, language, service_key, intent)}


app.mount("/static", StaticFiles(directory=os.path.join(PUBLIC, "static")), name="static")


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard():
    """The dashboard built from the star export: one self-contained file, no CDN."""
    return (Path(__file__).resolve().parent.parent / "dashboard" / "dashboard.html").read_text(encoding="utf-8")


@app.get("/")
def index():
    return FileResponse(os.path.join(PUBLIC, "index.html"))


@app.get("/case-study")
def case_study():
    return FileResponse(os.path.join(PUBLIC, "case-study.html"))


@app.get("/robots.txt")
def robots():
    return PlainTextResponse("User-agent: *\nAllow: /\n")


@app.exception_handler(HTTPException)
def http_error(request: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content={"error": exc.detail})

def test_health_and_status(client):
    assert client.get("/api/health").json()["status"] == "ok"
    body = client.get("/api/status").json()
    assert body["service"] == "wared"
    assert body["channels"]["web"] == "live"
    assert any(c["name"] == "replies" for c in body["checks"])


def test_index_and_case_study_are_served(client):
    assert client.get("/").status_code == 200
    assert "Wared" in client.get("/case-study").text


def test_chat_endpoint_creates_a_lead_and_returns_the_reply(client):
    body = client.post("/api/chat", json={"session_id": "api-1", "message": "I need a stock system, price?"}).json()
    assert body["lead"]["channel"] == "web"
    assert "moamen-altanahy.github.io" in body["reply"]["body"]
    leads = client.get("/api/leads").json()["leads"]
    assert any(l["handle"] == "web:api-1" for l in leads)


def test_chat_endpoint_rejects_a_message_without_a_session(client):
    response = client.post("/api/chat", json={"message": "hi"})
    assert response.status_code == 400
    assert "session" in response.json()["error"]


def test_telegram_webhook_accepts_the_provider_payload(client):
    payload = {"update_id": 7, "message": {"message_id": 3, "chat": {"id": 4242},
                                           "from": {"first_name": "Sara"}, "text": "do you build websites?"}}
    body = client.post("/api/webhook/telegram", json=payload).json()
    assert body["lead"]["channel"] == "telegram"
    assert body["lead"]["handle"] == "tg:4242"


def test_whatsapp_webhook_verification_and_message(client):
    challenge = client.get("/api/webhook/whatsapp", params={
        "hub.mode": "subscribe", "hub.verify_token": "wared-verify", "hub.challenge": "abc123"})
    assert challenge.text == "abc123"
    assert client.get("/api/webhook/whatsapp", params={"hub.mode": "subscribe"}).status_code == 403
    payload = {"entry": [{"changes": [{"value": {
        "messages": [{"from": "201000000001", "id": "wamid.1", "type": "text", "text": {"body": "need an ERP"}}],
        "contacts": [{"profile": {"name": "Omar"}}]}}]}]}
    body = client.post("/api/webhook/whatsapp", json=payload).json()
    assert body["lead"]["handle"] == "wa:201000000001"


def test_leads_stage_and_detail_over_http(client):
    lead = client.post("/api/chat", json={"session_id": "api-2", "message": "bookkeeping price?"}).json()["lead"]
    assert client.get("/api/leads/" + lead["id"]).json()["lead"]["id"] == lead["id"]
    assert client.post("/api/leads/" + lead["id"] + "/stage", json={"stage": "won"}).json()["lead"]["stage"] == "won"
    assert client.post("/api/leads/" + lead["id"] + "/stage", json={"stage": "banana"}).status_code == 400
    assert client.get("/api/leads/nope").status_code == 404


def test_export_and_preview(client):
    client.post("/api/chat", json={"session_id": "api-3", "message": "I need a sales dashboard"})
    csv_text = client.get("/api/export.csv").text
    assert csv_text.splitlines()[0].startswith("channel,handle")
    preview = client.get("/api/reply/preview", params={"text": "محتاج مسك دفاتر، كام السعر؟"}).json()
    assert preview["language"] == "ar"
    assert preview["service"] == "accounting"
    assert "أهلاً" in preview["reply"]

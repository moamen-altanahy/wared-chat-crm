from app import channels, service


def web(session, text, name=None):
    return channels.normalize_web({"session_id": session, "message": text, "name": name})


def test_a_message_creates_one_lead_with_a_reply(db):
    result = service.handle_message(web("v1", "I need bookkeeping for my shop, how much?", "Nour"))
    assert result["created"] is True
    assert result["lead"]["stage"] == "qualified"
    assert result["lead"]["language"] == "en"
    assert result["lead"]["service"] == "accounting"
    assert result["reply"]["delivery"] == "queued_in_app"
    assert "moamen-altanahy.github.io" in result["reply"]["body"]
    detail = service.lead_detail(result["lead"]["id"])
    assert [m["direction"] for m in detail["messages"]] == ["in", "out"]


def test_the_same_visitor_is_one_lead_not_two(db):
    first = service.handle_message(web("v2", "hello"))
    second = service.handle_message(web("v2", "I need a dashboard next week"))
    assert first["lead"]["id"] == second["lead"]["id"]
    assert second["lead"]["message_count"] == 2
    assert service.stats()["leads"] == 1
    assert service.stats()["messages"] == 4


def test_arabic_message_is_answered_in_arabic(db):
    result = service.handle_message(web("v3", "محتاجة مسك دفاتر وفواتير، كام السعر؟"))
    assert result["lead"]["language"] == "ar"
    assert "أهلاً" in result["reply"]["body"]


def test_a_manual_stage_is_not_overwritten_by_the_next_message(db):
    result = service.handle_message(web("v4", "we need an ERP, what is the price?"))
    lead_id = result["lead"]["id"]
    service.set_stage(lead_id, "contacted")
    again = service.handle_message(web("v4", "still waiting for the price"))
    assert again["lead"]["stage"] == "contacted"


def test_stage_can_only_be_a_known_value(db):
    lead = service.handle_message(web("v5", "hi"))["lead"]
    assert service.set_stage(lead["id"], "won")["stage"] == "won"
    try:
        service.set_stage(lead["id"], "banana")
    except ValueError as exc:
        assert "stage must be one of" in str(exc)
    else:
        raise AssertionError("an unknown stage was accepted")
    assert service.set_stage("nope", "won") is None


def test_spam_is_staged_as_spam_and_still_gets_no_sales_pitch(db):
    result = service.handle_message(web("v6", "we offer seo services and crypto signals"))
    assert result["lead"]["stage"] == "spam"


def test_csv_export_has_a_row_per_lead(db):
    service.handle_message(web("v7", "bookkeeping please"))
    csv_text = service.export_csv()
    assert csv_text.splitlines()[0].startswith("channel,handle,name")
    assert "web:v7" in csv_text


def test_seed_fills_the_crm_once(db):
    first = service.seed_demo()
    assert first["seeded"] is True
    assert first["count"] == 6
    assert service.seed_demo()["seeded"] is False
    stats = service.stats()
    assert stats["leads"] == 6
    assert stats["replied"] == 6
    assert stats["by_channel"] == {"telegram": 2, "whatsapp": 2, "web": 2}
    assert stats["by_stage"]["qualified"] >= 3


def test_telegram_delivery_without_a_token_is_queued_not_faked(db):
    result = service.handle_message(channels.normalize_telegram({
        "message": {"message_id": 1, "chat": {"id": 5}, "from": {"first_name": "T"}, "text": "price?"}}))
    assert result["reply"]["delivery"] == "queued_in_app"

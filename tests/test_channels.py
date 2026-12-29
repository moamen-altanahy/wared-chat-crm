import pytest

from app import channels

TELEGRAM = {"update_id": 1, "message": {"message_id": 11, "chat": {"id": 8812001},
                                        "from": {"first_name": "Hala", "last_name": "Mansour"},
                                        "text": "محتاجة مسك دفاتر"}}
WHATSAPP = {"entry": [{"changes": [{"value": {
    "messages": [{"from": "201001234567", "id": "wamid.X", "type": "text", "text": {"body": "need a stock system"}}],
    "contacts": [{"profile": {"name": "Ahmed"}}]}}]}]}


def test_telegram_update_becomes_one_shape():
    out = channels.normalize_telegram(TELEGRAM)
    assert out["channel"] == "telegram"
    assert out["handle"] == "tg:8812001"
    assert out["name"] == "Hala Mansour"
    assert out["text"].startswith("محتاجة")


def test_whatsapp_cloud_payload_becomes_the_same_shape():
    out = channels.normalize_whatsapp(WHATSAPP)
    assert out["handle"] == "wa:201001234567"
    assert out["name"] == "Ahmed"
    assert out["text"] == "need a stock system"


def test_whatsapp_status_callback_is_not_an_enquiry():
    payload = {"entry": [{"changes": [{"value": {"statuses": [{"id": "x"}]}}]}]}
    with pytest.raises(channels.BadPayload):
        channels.normalize_whatsapp(payload)


def test_web_widget_needs_a_session_so_two_visitors_are_not_one_lead():
    with pytest.raises(channels.BadPayload):
        channels.normalize_web({"message": "hi"})
    with pytest.raises(channels.BadPayload):
        channels.normalize_web({"session_id": "s1", "message": "   "})
    out = channels.normalize_web({"session_id": "s1", "message": "hi", "name": "Nour"})
    assert out["handle"] == "web:s1"


def test_unknown_channel_is_refused():
    with pytest.raises(channels.BadPayload):
        channels.normalize("sms", {"x": 1})

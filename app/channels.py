"""Three ways a message can arrive, normalised into one shape.

Each adapter reads the documented payload of its provider. Nothing else in the
app knows which channel a lead came from beyond the label it carries.
"""


class BadPayload(ValueError):
    pass


def normalize_telegram(payload: dict) -> dict:
    message = (payload or {}).get("message") or (payload or {}).get("edited_message")
    if not message:
        raise BadPayload("a Telegram update must carry a message object")
    chat = message.get("chat") or {}
    sender = message.get("from") or {}
    chat_id = chat.get("id", sender.get("id"))
    if chat_id is None:
        raise BadPayload("the Telegram message has no chat id")
    name = " ".join(x for x in (sender.get("first_name"), sender.get("last_name")) if x) or sender.get("username")
    return {
        "channel": "telegram",
        "handle": f"tg:{chat_id}",
        "name": name,
        "text": message.get("text") or message.get("caption") or "",
        "external_ref": str(message.get("message_id") or ""),
        "language_hint": sender.get("language_code"),
    }


def normalize_whatsapp(payload: dict) -> dict:
    try:
        value = payload["entry"][0]["changes"][0]["value"]
    except (KeyError, IndexError, TypeError):
        raise BadPayload("a WhatsApp Cloud API payload must carry entry[0].changes[0].value")
    messages = value.get("messages") or []
    if not messages:
        raise BadPayload("the WhatsApp payload carries no message (a status callback is not an enquiry)")
    message = messages[0]
    sender = message.get("from")
    if not sender:
        raise BadPayload("the WhatsApp message has no sender")
    contacts = value.get("contacts") or [{}]
    name = (contacts[0].get("profile") or {}).get("name")
    return {
        "channel": "whatsapp",
        "handle": f"wa:{sender}",
        "name": name,
        "text": (message.get("text") or {}).get("body", ""),
        "external_ref": str(message.get("id") or ""),
        "language_hint": None,
    }


def normalize_web(payload: dict) -> dict:
    payload = payload or {}
    session = payload.get("session_id") or payload.get("email") or payload.get("name")
    text = payload.get("message") or payload.get("text") or ""
    if not session:
        raise BadPayload("the web widget needs a session_id so two visitors are not one lead")
    if not str(text).strip():
        raise BadPayload("the web widget message is empty")
    return {
        "channel": "web",
        "handle": f"web:{session}",
        "name": payload.get("name"),
        "text": str(text),
        "external_ref": payload.get("email"),
        "language_hint": None,
    }


ADAPTERS = {
    "telegram": normalize_telegram,
    "whatsapp": normalize_whatsapp,
    "web": normalize_web,
}


def normalize(channel: str, payload: dict) -> dict:
    if channel not in ADAPTERS:
        raise BadPayload(f"unknown channel {channel!r}")
    return ADAPTERS[channel](payload)

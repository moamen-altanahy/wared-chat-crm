"""The same CRM code against a real PostgreSQL, when one is configured."""
import os

import pytest

DATABASE_URL = os.environ.get("TEST_DATABASE_URL") or os.environ.get("DATABASE_URL")

pytestmark = pytest.mark.skipif(
    not DATABASE_URL or not DATABASE_URL.startswith(("postgres://", "postgresql://")),
    reason="no PostgreSQL configured (set TEST_DATABASE_URL to run this)",
)


def test_lead_lifecycle_on_postgres():
    import app.db as db_module
    from app import channels, service

    os.environ["DATABASE_URL"] = DATABASE_URL
    db_module.reset_cache()
    db_module.init_db(force=True)
    handle = "web:pg-%s" % os.urandom(4).hex()
    result = service.handle_message(channels.normalize_web(
        {"session_id": handle.split(":", 1)[1], "message": "I need bookkeeping, what is the price?"}))
    assert result["created"] is True
    assert result["lead"]["stage"] == "qualified"
    again = service.handle_message(channels.normalize_web(
        {"session_id": handle.split(":", 1)[1], "message": "and do you do VAT?"}))
    assert again["lead"]["id"] == result["lead"]["id"]
    assert again["lead"]["message_count"] == 2
    assert "moamen-altanahy.github.io" in again["reply"]["body"]

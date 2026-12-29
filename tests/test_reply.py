from app.reply import build_reply, reply_links


def test_arabic_enquiry_gets_an_arabic_reply_with_real_links():
    body = build_reply("محتاجة مسك دفاتر وفواتير، كام السعر؟", "ar", "accounting", "pricing")
    assert "أهلاً" in body
    assert "https://moamen-altanahy.github.io/" in body
    assert "hisabati-pro.vercel.app" in body
    assert "كام فاتورة" in body


def test_english_enquiry_gets_an_english_reply():
    body = build_reply("We need orders and inventory connected", "en", "erp", "general")
    assert "Hello" in body
    assert "Full portfolio: https://moamen-altanahy.github.io/" in body
    assert "erp-accounting-two.vercel.app" in body


def test_no_service_still_gets_a_useful_reply():
    body = build_reply("hello", "en", None, "general")
    assert "whole portfolio" in body.lower()
    assert "https://github.com/moamen-altanahy" in body


def test_reply_never_invents_a_price_or_a_client():
    body = build_reply("how much for bookkeeping?", "en", "accounting", "pricing")
    assert "EGP" not in body and "$" not in body
    assert "client" not in body.lower()


def test_links_list_carries_the_projects_for_the_service():
    links = reply_links("data")
    assert "https://online-retail-sales-analysis-nine.vercel.app" in links

from app import classify


def test_arabic_and_english_are_told_apart():
    assert classify.detect_language("محتاج مسك دفاتر وفواتير") == "ar"
    assert classify.detect_language("I need bookkeeping for my shop") == "en"
    assert classify.detect_language("Hello, I need bookkeeping please - محتاج") == "en"
    assert classify.detect_language("محتاج bookkeeping") == "ar"


def test_service_detection_across_domains():
    assert classify.detect_service("محتاجة مسك دفاتر وفواتير") == "accounting"
    assert classify.detect_service("we need sales, purchasing and stock") == "erp"
    assert classify.detect_service("do you build websites and APIs") == "web"
    assert classify.detect_service("I need a sales dashboard in Power BI") == "data"
    assert classify.detect_service("hello there") is None


def test_intent_pricing_timeline_spam_general():
    assert classify.detect_intent("what is the price?") == "pricing"
    assert classify.detect_intent("كام السعر؟") == "pricing"
    assert classify.detect_intent("I need it next week, is that possible?") == "timeline"
    assert classify.detect_intent("we offer seo services to your business") == "spam"
    assert classify.detect_intent("do you do bookkeeping") == "general"


def test_budget_is_money_not_a_count():
    assert classify.detect_budget("Budget around 15000 EGP") == "15000 EGP"
    assert classify.detect_budget("I have 500 invoices a month") is None
    assert classify.detect_budget("around 5k") == "5k"


def test_score_rewards_a_named_service_and_a_budget():
    assert classify.score_lead(None, "general", None, 1) == 10
    assert classify.score_lead("accounting", "general", None, 1) == 40
    assert classify.score_lead("accounting", "pricing", "15000 EGP", 1) == 80
    assert classify.score_lead("erp", "pricing", "5k", 3) == 85


def test_stage_follows_service_and_intent():
    assert classify.stage_for("accounting", "pricing") == "qualified"
    assert classify.stage_for("accounting", "general") == "new"
    assert classify.stage_for(None, "general") == "needs_info"
    assert classify.stage_for("web", "spam") == "spam"

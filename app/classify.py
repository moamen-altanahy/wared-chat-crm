"""Reading an enquiry: language, what it is about, and how warm it is.

Rules, not a model. Every rule is written down here and asserted by a test, so
the CRM can explain why a lead got the score it got.
"""
import re

ARABIC = re.compile(r"[\u0600-\u06FF]")

SERVICE_WORDS = {
    "accounting": ["accounting", "bookkeeping", "محاسب", "محاسبة", "دفاتر", "قوائم مالية", "ميزان",
                   "فواتير", "ضريبة", "vat", "invoice", "ledger", "reconcil", "مطابق"],
    "erp": ["erp", "نظام متكامل", "مخزون", "inventory", "purchasing", "مشتريات"],
    "web": ["website", "web app", "api", "backend", "موقع", "تطبيق", "متجر", "store", "shop"],
    "data": ["data", "analysis", "تحليل", "تقرير", "report", "excel", "power bi", "sql", "dashboard", "داشبورد"],
}

PRICING = ["price", "pricing", "cost", "how much", "rate", "quote", "budget", "سعر", "كم", "تكلفة", "ميزانية", "عرض سعر"]
TIMELINE = ["when", "how soon", "deadline", "urgent", "asap", "week", "month", "امتى", "متى", "مستعجل", "بكرة", "أسبوع", "شهر"]
SPAM = ["seo services", "crypto", "loan offer", "bitcoin", "casino", "forex signals"]

BUDGET = re.compile(r"(?i)(\d[\d,\.]*)\s*(k|usd|egp|sar|aed|\$|ج\.م|جنيه|دولار)?")


def detect_language(text: str) -> str:
    """Arabic if the message carries Arabic script, otherwise English."""
    if not text:
        return "en"
    arabic = len(ARABIC.findall(text))
    letters = len(re.findall(r"[A-Za-z\u0600-\u06FF]", text))
    if letters == 0:
        return "en"
    return "ar" if arabic / letters > 0.3 else "en"


def detect_service(text: str):
    low = (text or "").lower()
    scores = {}
    for service, words in SERVICE_WORDS.items():
        hit = sum(1 for w in words if w in low)
        if hit:
            scores[service] = hit
    if not scores:
        return None
    return max(scores.items(), key=lambda kv: (kv[1], -list(SERVICE_WORDS).index(kv[0])))[0]


def detect_intent(text: str) -> str:
    low = (text or "").lower()
    if any(w in low for w in SPAM):
        return "spam"
    if any(w in low for w in PRICING):
        return "pricing"
    if any(w in low for w in TIMELINE):
        return "timeline"
    return "general"


def detect_budget(text: str):
    """A number with a currency or a k suffix, so '3 reports' is not read as money."""
    for match in BUDGET.finditer(text or ""):
        number, unit = match.group(1), (match.group(2) or "").lower()
        if unit or (number.replace(",", "").isdigit() and len(number) >= 4):
            return match.group(0).strip()
    return None


def score_lead(service, intent, budget, message_count: int) -> int:
    score = 10
    if service:
        score += 30
    if intent == "pricing":
        score += 20
    if intent == "timeline":
        score += 15
    if budget:
        score += 20
    if message_count > 1:
        score += 5
    return min(score, 100)


def stage_for(service, intent) -> str:
    if intent == "spam":
        return "spam"
    if service and intent in ("pricing", "timeline"):
        return "qualified"
    if service:
        return "new"
    return "needs_info"

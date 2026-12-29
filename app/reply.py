"""The automatic reply.

It answers in the language the person wrote in, names the service that matches
what they asked about, links two real projects, and asks one qualifying
question. It never invents availability, a price, or a client.
"""
from .profile import GITHUB, OWNER, PORTFOLIO

SIGNOFF = {
    "en": "Moamen Altanahy\n{portfolio}\n{github}",
    "ar": "مؤمن الطناحي\n{portfolio}\n{github}",
}

QUESTION = {
    "pricing": {
        "en": "So I can give you a number instead of a range: how many invoices or transactions a month, and do you need it in Arabic?",
        "ar": "عشان أديك رقم مش نطاق: كام فاتورة أو حركة في الشهر، ومحتاجه بالعربي؟",
    },
    "timeline": {
        "en": "What date do you need it working by, and is anything already in a spreadsheet?",
        "ar": "إيه التاريخ اللي محتاج الشغل يشتغل فيه، وفيه حاجة متسجلة في شيت بالفعل؟",
    },
    "general": {
        "en": "Which part matters most right now: the books, the reports, or one system that does both?",
        "ar": "أهم جزء دلوقتي إيه: الدفاتر، ولا التقارير، ولا نظام بيعمل الاتنين؟",
    },
}


def build_reply(text: str, language: str, service, intent: str) -> str:
    lang = language if language in ("en", "ar") else "en"
    lines = []
    if lang == "ar":
        lines.append("أهلاً، وصلتني رسالتك.")
        lines.append(OWNER["role"]["ar"])
    else:
        lines.append("Hello, your message came through.")
        lines.append(OWNER["role"]["en"])

    if service:
        lines.append(("أنا بشتغل في " if lang == "ar" else "I work on ") + OWNER["services"][service]["label"][lang] + ".")
        keys = OWNER["services"][service]["projects"][:2]
        names = [OWNER["projects"][k]["name"][lang] + " - " + OWNER["projects"][k]["link"] for k in keys]
        lines.append("من الشغل اللي تقدر تفتحه دلوقتي:" if lang == "ar" else "Work you can open right now:")
        lines.extend("  - " + n for n in names)
    else:
        lines.append(("مش متأكد إيه الخدمة اللي محتاجها بالظبط، فدي نظرة سريعة على الشغل كله: " if lang == "ar"
                      else "I am not sure which service you need yet, so here is the whole portfolio: ") + PORTFOLIO)

    lines.append(("البورتفوليو كامل: " if lang == "ar" else "Full portfolio: ") + PORTFOLIO)
    lines.append(QUESTION.get(intent, QUESTION["general"])[lang])
    lines.append(SIGNOFF[lang].format(portfolio=PORTFOLIO, github=GITHUB))
    return "\n".join(lines)


def reply_links(service) -> list:
    links = [PORTFOLIO, GITHUB]
    if service:
        links += [OWNER["projects"][k]["link"] for k in OWNER["services"][service]["projects"][:2]]
    return links

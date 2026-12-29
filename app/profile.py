"""What the automatic reply is allowed to say about its owner.

Everything here is a fact that appears on the portfolio itself: the fields he
works in, the projects that exist, and where they can be opened. Nothing is
invented, and nothing claims client work the portfolio does not claim.
"""

OWNER = {
    "name": {"en": "Moamen Altanahy", "ar": "مؤمن الطناحي"},
    "role": {
        "en": "Business Information Systems student in Egypt, working remotely in accounting, ERP, backend and data analysis.",
        "ar": "طالب نظم معلومات الأعمال في مصر، بيعمل عن بُعد في المحاسبة وأنظمة ERP والباك إند وتحليل البيانات.",
    },
    "portfolio": "https://moamen-altanahy.github.io/",
    "github": "https://github.com/moamen-altanahy",
    "email": "moamen2006computer@gmail.com",
    "projects": {
        "erp": {
            "name": {"en": "ERP for sales, purchasing and accounting", "ar": "نظام ERP للمبيعات والمشتريات والمحاسبة"},
            "link": "https://erp-accounting-two.vercel.app",
        },
        "accounting": {
            "name": {"en": "Hisabati Pro - Arabic bookkeeping with VAT and trial balance", "ar": "حسابي برو - مسك دفاتر عربي بضريبة وميزان مراجعة"},
            "link": "https://hisabati-pro.vercel.app",
        },
        "invoices": {
            "name": {"en": "Fatoura - invoice emails parsed, written to a sheet and posted to the ledger", "ar": "فاتورة - إيميلات الفواتير تتفك وتتكتب في الشيت وتترحّل على الدفتر"},
            "link": "https://fatoura-invoices.vercel.app",
        },
        "reconciliation": {
            "name": {"en": "Mizan - bank reconciliation with every difference explained", "ar": "ميزان - مطابقة بنكية وكل فرق مفسّر"},
            "link": "https://mizan-reconciliation.vercel.app",
        },
        "data": {
            "name": {"en": "Sales analysis dashboards on real public datasets", "ar": "داشبوردات تحليل مبيعات على بيانات عامة حقيقية"},
            "link": "https://online-retail-sales-analysis-nine.vercel.app",
        },
        "store": {
            "name": {"en": "Bazaar El-Nil - a working online store with stock and orders", "ar": "بازار النيل - متجر شغال بمخزون وطلبات"},
            "link": "https://bazaar-el-nil.vercel.app",
        },
        "backend": {
            "name": {"en": "Django orders and bookings API with roles, states and 65 tests", "ar": "واجهة طلبات وحجوزات بـDjango بصلاحيات وحالات و٦٥ اختبار"},
            "link": "https://django-orders-bookings-api.vercel.app",
        },
    },
    "services": {
        "accounting": {
            "label": {"en": "bookkeeping, invoices and financial statements", "ar": "مسك دفاتر وفواتير وقوائم مالية"},
            "projects": ["accounting", "invoices", "reconciliation"],
        },
        "erp": {
            "label": {"en": "ERP work: sales, purchasing, stock and accounting in one system", "ar": "شغل ERP: مبيعات ومشتريات ومخزون ومحاسبة في نظام واحد"},
            "projects": ["erp"],
        },
        "web": {
            "label": {"en": "web apps and APIs", "ar": "تطبيقات ويب وواجهات API"},
            "projects": ["store", "backend"],
        },
        "data": {
            "label": {"en": "data analysis and dashboards", "ar": "تحليل بيانات وداشبوردات"},
            "projects": ["data"],
        },
    },
}

PORTFOLIO = OWNER["portfolio"]
GITHUB = OWNER["github"]

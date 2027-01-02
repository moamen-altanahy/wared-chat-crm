(function () {
  var T = {
    en: {
      nav_chat: "Chat", nav_crm: "CRM", nav_channels: "Channels", nav_case: "Case study",
      kick: "Enquiry to CRM automation",
      h1: "An enquiry arrives on Telegram, WhatsApp or the website. It becomes a lead, a score, a stage, and an answer in the language it was written in.",
      lede: "Type in the box below and you are using the live pipeline: the message is classified, a CRM record is created or updated, the reply is composed from his real profile and portfolio, and the lead is staged by rules you can read in the code. Six sample enquiries from three channels are already in the table.",
      chat_h: "Talk to it", chat_p: "Write in Arabic or English. The reply you get back is the same one a real enquiry would receive.",
      chat_note: "Each message here creates or updates a real record in the CRM on the right.",
      cls_empty: "Send a message and the classification appears here.",
      crm_h: "The CRM", crm_p: "Every enquiry, its score and its stage. Click a row to see the conversation and change the stage.",
      ch_h: "The same enquiry, three ways in", ch_p: "One normaliser, three adapters. These are the payload shapes each provider posts, and they are what the tests assert.",
      honest_h: "What is real here, and what is not",
      honest_1: "The web channel is fully live: the box above writes to the same PostgreSQL the table reads.",
      honest_2: "The Telegram and WhatsApp adapters accept their real payload shapes and are covered by tests, but sending needs a bot token (Telegram) or a verified WhatsApp Business number. Without them the reply is stored with the delivery state queued in the app, and it is never pretended to have been sent.",
      honest_3: "Classification is rules, not a language model: keywords, language detection, a score and a stage. Every rule is in app/classify.py and has a test.",
      honest_4: "The six sample enquiries are invented. The reply quotes only what the portfolio already says: no price, no availability, no client is invented.",
      foot_built: "Built by",
      s_leads: "leads recorded", s_replied: "answered automatically", s_qualified: "qualified", s_msgs: "messages stored",
      send: "Send", you: "You", bot: "Automatic reply",
      cls_h: "What the pipeline decided", cls_lang: "Language", cls_service: "Service", cls_intent: "Intent", cls_score: "Score", cls_stage: "Stage", cls_delivery: "Delivery",
      stage_new: "new", stage_qualified: "qualified", stage_needs_info: "needs info",
      stage_contacted: "contacted", stage_won: "won", stage_lost: "lost", stage_spam: "spam",
      col_name: "Lead", col_channel: "Channel", col_service: "Service", col_intent: "Intent", col_stage: "Stage", col_score: "Score", col_msgs: "Msgs",
      detail_h: "Conversation", stage_actions: "Move to", events: "Activity",
      err: "Something went wrong", sending: "sending…"
    },
    ar: {
      nav_chat: "الشات", nav_crm: "العملاء", nav_channels: "القنوات", nav_case: "دراسة الحالة",
      kick: "أتمتة تحويل الاستفسارات لعملاء",
      h1: "استفسار بيوصل على تليجرام أو واتساب أو الموقع. بيتحول لعميل محتمل، وتقييم، ومرحلة، وردّ بنفس اللغة اللي اتكتب بيها.",
      lede: "اكتب في الصندوق تحت وانت بتستخدم المسار الحقيقي: الرسالة بتتصنّف، وسجل العميل بيتعمل أو بيتحدّث، والردّ بيتبني من بروفايله وبورتفوليوه الحقيقي، والمرحلة بتتحدد بقواعد مكتوبة في الكود. وفيه ست استفسارات تجريبية من تلات قنوات في الجدول.",
      chat_h: "جرّبه", chat_p: "اكتب بالعربي أو الإنجليزي. الردّ اللي هتاخده هو نفسه اللي أي استفسار حقيقي هياخده.",
      chat_note: "كل رسالة هنا بتعمل أو بتحدّث سجل حقيقي في جدول العملاء.",
      cls_empty: "ابعت رسالة والتصنيف هيظهر هنا.",
      crm_h: "جدول العملاء", crm_p: "كل استفسار وتقييمه ومرحلته. اضغط على صف تشوف المحادثة وتغيّر المرحلة.",
      ch_h: "نفس الاستفسار من تلات طرق", ch_p: "محوّل واحد وتلات مُهايئات. دي أشكال البيانات اللي كل مزود بيبعتها، والاختبارات بتتحقق منها.",
      honest_h: "إيه الحقيقي هنا وإيه اللي مش حقيقي",
      honest_1: "قناة الويب شغالة بالكامل: الصندوق اللي فوق بيكتب في نفس قاعدة PostgreSQL اللي الجدول بيقرأ منها.",
      honest_2: "مُهايئات تليجرام وواتساب بتستقبل أشكال البيانات الحقيقية وليها اختبارات، لكن الإرسال محتاج توكن بوت (تليجرام) أو رقم واتساب أعمال موثّق. من غيرهم الردّ بيتخزن بحالة «في انتظار الإرسال جوه التطبيق»، ومش بيتقال إنه اتبعت.",
      honest_3: "التصنيف قواعد مش موديل لغوي: كلمات مفتاحية، وكشف لغة، وتقييم، ومرحلة. كل قاعدة في app/classify.py وليها اختبار.",
      honest_4: "الاستفسارات الستة متخيّلة. والردّ بيقول بس اللي البورتفوليو بيقوله: مفيش سعر ولا مواعيد ولا عميل متخيّل.",
      foot_built: "من عمل",
      s_leads: "عميل مسجّل", s_replied: "اتردّ عليه آليًا", s_qualified: "مؤهل", s_msgs: "رسالة متخزنة",
      send: "ابعت", you: "أنت", bot: "رد آلي",
      cls_h: "المسار قرر إيه", cls_lang: "اللغة", cls_service: "الخدمة", cls_intent: "النية", cls_score: "التقييم", cls_stage: "المرحلة", cls_delivery: "التسليم",
      stage_new: "جديدة", stage_qualified: "مؤهّلة", stage_needs_info: "محتاجة بيانات",
      stage_contacted: "تم التواصل", stage_won: "مكسب", stage_lost: "خسارة", stage_spam: "سبام",
      col_name: "العميل", col_channel: "القناة", col_service: "الخدمة", col_intent: "النية", col_stage: "المرحلة", col_score: "التقييم", col_msgs: "رسائل",
      detail_h: "المحادثة", stage_actions: "انقله لـ", events: "النشاط",
      err: "حصل خطأ", sending: "بيبعت…"
    }
  };
  var lang = "en";
  try { var s = localStorage.getItem("wared_lang"); if (s === "ar" || s === "en") lang = s; } catch (e) {}
  var q = new URLSearchParams(location.search).get("lang"); if (q === "ar" || q === "en") lang = q;
  function st(v) { var k = "stage_" + v; return T[lang][k] || v; }
  function t(k) { return (T[lang] && T[lang][k]) || T.en[k] || k; }
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  function api(path, opts) {
    return fetch(path, opts).then(function (r) { return r.json().then(function (j) { if (!r.ok) throw new Error(j.error || r.status); return j; }); });
  }
  var session = (function () {
    var key = "wared_session";
    try { var v = localStorage.getItem(key); if (!v) { v = "visitor-" + Math.random().toString(36).slice(2, 8); localStorage.setItem(key, v); } return v; }
    catch (e) { return "visitor-demo"; }
  })();

  function applyLang() {
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
    document.querySelectorAll("[data-t]").forEach(function (n) { var k = n.getAttribute("data-t"); if (T[lang][k]) n.textContent = T[lang][k]; });
    document.getElementById("lang").textContent = lang === "ar" ? "English" : "العربية";
  }

  function renderStats(s) {
    var box = document.getElementById("stats");
    box.innerHTML = "";
    [[s.leads, t("s_leads")], [s.replied, t("s_replied")],
     [(s.by_stage.qualified || 0), t("s_qualified")], [s.messages, t("s_msgs")]].forEach(function (p) {
      var d = el("div", "stat"); d.appendChild(el("b", null, p[0])); d.appendChild(el("span", null, p[1])); box.appendChild(d);
    });
  }

  function bubble(kind, text) {
    var b = el("div", "bubble " + kind);
    b.textContent = text;
    document.getElementById("chatlog").appendChild(b);
    var log = document.getElementById("chatlog");
    log.scrollTop = log.scrollHeight;
  }

  function renderClassification(d) {
    var box = document.getElementById("classification");
    box.innerHTML = "";
    var r = d.reasoning || {};
    box.appendChild(el("div", "verdict posted", t("cls_h")));
    var tb = el("table");
    [["cls_lang", r.language], ["cls_service", r.service || "—"], ["cls_intent", r.intent],
     ["cls_score", r.score], ["cls_stage", st(r.stage)], ["cls_delivery", d.reply.delivery]].forEach(function (row) {
      var tr = el("tr");
      tr.appendChild(el("th", null, t(row[0])));
      tr.appendChild(el("td", null, row[1]));
      tb.appendChild(tr);
    });
    box.appendChild(tb);
    var links = el("p", "muted tiny", d.reply.links.join(" · "));
    box.appendChild(links);
  }

  function send() {
    var input = document.getElementById("chatinput");
    var text = input.value.trim();
    if (!text) return;
    bubble("in", text);
    input.value = "";
    var box = document.getElementById("classification");
    box.innerHTML = "";
    box.appendChild(el("p", "muted", t("sending")));
    api("/api/chat", { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: session, message: text, name: null }) })
      .then(function (d) {
        bubble("out", d.reply.body);
        renderClassification(d);
        refresh();
      })
      .catch(function (e) {
        box.innerHTML = "";
        box.appendChild(el("p", "muted", t("err") + ": " + e.message));
      });
  }

  function renderLeads(d) {
    var tb = document.getElementById("lead-table");
    tb.innerHTML = "";
    var hr = el("tr");
    [t("col_name"), t("col_channel"), t("col_service"), t("col_intent"), t("col_stage"), t("col_score"), t("col_msgs")].forEach(function (h) { hr.appendChild(el("th", null, h)); });
    tb.appendChild(hr);
    d.leads.forEach(function (l) {
      var tr = el("tr", "lead-row");
      tr.appendChild(el("td", null, l.name || l.handle));
      tr.appendChild(el("td", null, l.channel));
      tr.appendChild(el("td", null, l.service || "—"));
      tr.appendChild(el("td", null, l.intent));
      var st = el("td");
      st.appendChild(el("span", "stage " + l.stage, st(l.stage)));
      tr.appendChild(st);
      tr.appendChild(el("td", "score", l.score));
      tr.appendChild(el("td", null, l.message_count));
      tr.addEventListener("click", function () { showLead(l.id); });
      tb.appendChild(tr);
    });
  }

  function showLead(id) {
    api("/api/leads/" + id).then(function (d) {
      var box = document.getElementById("lead-detail");
      box.innerHTML = "";
      var card = el("div", "detail-card");
      card.appendChild(el("h3", null, (d.lead.name || d.lead.handle) + " · " + st(d.lead.stage) + " · " + d.lead.score));
      d.messages.forEach(function (m) {
        var b = el("div", "msg " + m.direction, (m.direction === "in" ? "→ " : "← ") + m.body);
        card.appendChild(b);
      });
      var actions = el("div", "actions");
      actions.appendChild(el("span", "muted tiny", t("stage_actions") + ": "));
      ["contacted", "won", "lost"].forEach(function (stage) {
        var b = el("button", null, stage);
        b.addEventListener("click", function () {
          api("/api/leads/" + id + "/stage", { method: "POST", headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ stage: stage }) }).then(function () { refresh(); showLead(id); });
        });
        actions.appendChild(b);
      });
      card.appendChild(actions);
      box.appendChild(card);
    });
  }

  function refresh() {
    return Promise.all([api("/api/stats"), api("/api/leads")]).then(function (r) {
      renderStats(r[0]);
      renderLeads(r[1]);
    });
  }

  document.getElementById("lang").addEventListener("click", function () {
    lang = lang === "ar" ? "en" : "ar";
    try { localStorage.setItem("wared_lang", lang); } catch (e) {}
    applyLang();
    refresh();
  });
  document.getElementById("chatsend").addEventListener("click", send);
  document.getElementById("chatinput").addEventListener("keydown", function (e) { if (e.key === "Enter") send(); });

  applyLang();
  refresh().catch(function () {});
})();

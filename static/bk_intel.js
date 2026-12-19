/* Intelligence agency view — replaces the base intelligence page with a
   dossier-style command screen. Party numbers come from the same
   server field (political_support) the target player sees on their home page. */
(function () {
  "use strict";
  var COSTS = { establish: 25000, recruit: 3000, protest: 4000, counterintel: 6000, influence: 10000, sources: 7000, sabotage: 12000, spy_hunt: 8000 };
  var UPGRADE = { 2: 15000, 3: 25000, 4: 40000, 5: 60000, 6: 85000, 7: 115000, 8: 150000, 9: 190000, 10: 240000 };
  var IDEO = { democracy: "دموکراسی", fascism: "فاشیسم", communism: "کمونیسم" };
  var IDEO_COLOR = { democracy: "#3b82f6", communism: "#ef4444", fascism: "#a855f7", monarchy: "#eab308" };
  var CODENAMES = ["شاهین", "سایه", "روباه", "جغد", "پلنگ", "کلاغ", "آذرخش", "گرگ", "عقاب", "شبح"];
  var PORTRAITS = [
    "https://upload.wikimedia.org/wikipedia/commons/3/38/British_Intelligence_Agent_ST-1_Sidney_Reilly.jpg",
    "https://upload.wikimedia.org/wikipedia/commons/2/2f/Photograph_of_Noor_Inayat_Khan.jpg",
    "https://upload.wikimedia.org/wikipedia/commons/d/d0/FBI_agent%2C_1939.jpg",
    "https://upload.wikimedia.org/wikipedia/commons/f/ff/Virginia_Hall_%28cropped%29.jpg",
    "https://upload.wikimedia.org/wikipedia/commons/9/9e/Toifl_1934.jpg"
  ];
  var STATUS = { available: ["آماده", "ok"], mission: ["در مأموریت", "busy"], infiltrating: ["مستقر در شبکه", "busy"], detained: ["بازداشت", "bad"] };
  var PAGES = [["overview", "ستاد"], ["spies", "مأموران"], ["detention", "بازداشتگاه"], ["internal", "ضد اطلاعات"], ["influence", "نفوذ سیاسی"], ["network", "گردآوری اطلاعات"], ["sabotage", "خرابکاری"], ["reports", "بایگانی"]];
  var search = { influence: "", sources: "", sabotage: "" };
  var sabotageTarget = "", sabotageCount = 1;
  var BAND_COLOR = { "بی‌دفاع": "#94a3b8", "ضعیف": "#34d399", "متوسط": "#fbbf24", "قوی": "#fb923c", "نفوذناپذیر": "#f87171" };
  function bandTag(t) { var b = (t && t.counterintel_band) || "بی‌دفاع"; return '<em class="ix-band" style="--c:' + (BAND_COLOR[b] || "#94a3b8") + '">ضد اطلاعات: ' + b + "</em>"; }
  function factorOf(t) { var f = Number(t && t.counterintel_factor); return f > 0 ? f : 1; }
  var timer = null, refreshAsked = false, lastPage = null;

  function g(name, fallback) { try { return eval(name); } catch (e) { return fallback; } } // reads page-level let/const bindings
  function st() { return g("S", {}) || {}; }
  function esc(v) { return String(v == null ? "" : v).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function num(v) { return new Intl.NumberFormat("fa-IR").format(Math.round(Number(v) || 0)); }
  function money(v) { return num(v) + " دلار"; }
  function dur(s) { s = Math.max(0, Math.floor(s)); var h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = s % 60; return (h ? num(h) + ":" : "") + String(m).padStart(2, "0").replace(/\d/g, function (d) { return "۰۱۲۳۴۵۶۷۸۹"[d]; }) + ":" + String(x).padStart(2, "0").replace(/\d/g, function (d) { return "۰۱۲۳۴۵۶۷۸۹"[d]; }); }
  function nowS() { return Math.floor(Date.now() / 1000); }
  function flagOf(code) { var c = (g("COUNTRIES", {}) || {})[code] || {}; return c.flag_url || g("FALLBACK_FLAG", "static/flags/default.svg"); }
  function nameOf(code) { var list = st().active_countries || []; var a = list.find(function (x) { return x.code === code; }) || {}; var c = (g("COUNTRIES", {}) || {})[code] || {}; return a.name_fa || c.name_fa || code; }
  function icon(kind) {
    var p = {
      overview: '<path d="M3 21h18M5 21V8l7-5 7 5v13M9 11h2m2 0h2m-6 4h2m2 0h2"/>',
      spies: '<circle cx="12" cy="7" r="3.2"/><path d="M5 21v-2a7 7 0 0 1 14 0v2"/>',
      detention: '<rect x="4" y="4" width="16" height="16" rx="2"/><path d="M9 4v16m6-16v16M4 9h16m-16 6h16"/>',
      internal: '<path d="M12 22s8-4 8-11V5l-8-3-8 3v6c0 7 8 11 8 11Z"/><path d="m9 12 2 2 4-4"/>',
      influence: '<path d="M3 11l18-7-7 18-2.5-8.5z"/>',
      network: '<circle cx="12" cy="12" r="9"/><path d="M12 3v18M3 12h18M5.6 5.6c3.5 3.5 9.3 3.5 12.8 0M5.6 18.4c3.5-3.5 9.3-3.5 12.8 0"/>',
      reports: '<path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5M9 12h7m-7 4h7"/>',
      clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
      coin: '<circle cx="12" cy="12" r="9"/><path d="M15 9.5c-.5-1-1.6-1.5-3-1.5-1.7 0-3 .8-3 2s1.3 1.7 3 2 3 .8 3 2-1.3 2-3 2c-1.4 0-2.5-.5-3-1.5M12 6v2m0 8v2"/>',
      lock: '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>'
    };
    return '<svg class="ix-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + (p[kind] || "") + "</svg>";
  }
  function supportOf(country) {
    // Match the live revolution popularity first; political_support is only
    // a fallback for the monarchy field when legacy party_popularity lacks it.
    // This is display-only: never mutate or persist either source object.
    var party = country && country.party_popularity;
    var political = country && country.political_support;
    var source = party && typeof party === "object" ? party :
      (political && typeof political === "object" ? political : {});
    var keys = ["democracy", "fascism", "communism", "monarchy"];
    var raw = keys.map(function (k) {
      var value = source[k];
      if (k === "monarchy" && (!Object.prototype.hasOwnProperty.call(source, k)) &&
          political && typeof political === "object") value = political[k];
      return Math.max(0, Number(value) || 0);
    });
    var total = raw.reduce(function (sum, value) { return sum + value; }, 0);
    if (total > 0) {
      var exact = raw.map(function (value) { return value * 100 / total; });
      var whole = exact.map(function (value) { return Math.floor(value); });
      var remaining = 100 - whole.reduce(function (sum, value) { return sum + value; }, 0);
      exact.map(function (value, index) { return { index: index, fraction: value - whole[index] }; })
        .sort(function (a, b) { return b.fraction - a.fraction; })
        .slice(0, remaining)
        .forEach(function (part) { whole[part.index] += 1; });
      raw = whole;
    }
    return keys.map(function (k, i) {
      return { key: k, value: raw[i], label: k === "monarchy" ? "شاهنشاهی / پادشاهی" : IDEO[k], color: IDEO_COLOR[k] };
    });
  }
  function stack(country, tall) {
    return '<div class="ix-stack' + (tall ? " is-tall" : "") + '">' + supportOf(country).map(function (p) { return p.value ? '<i style="width:' + p.value + "%;background:" + p.color + '" title="' + p.label + " " + p.value + '٪"></i>' : ""; }).join("") + "</div>";
  }
  function progress(start, end) {
    var pct = Math.min(100, Math.max(0, (nowS() - start) / Math.max(1, end - start) * 100));
    return '<div class="ix-prog"><i data-ix-start="' + start + '" data-ix-end="' + end + '" style="width:' + pct.toFixed(1) + '%"></i></div>';
  }
  function countdown(end) { return '<b class="ix-count" data-ix-left="' + end + '">' + dur(end - nowS()) + "</b>"; }
  function empty(t) { return '<div class="ix-empty">' + t + "</div>"; }
  function head(title, sub) { return '<div class="ix-h"><strong>' + title + "</strong>" + (sub ? "<small>" + sub + "</small>" : "") + "</div>"; }

  function model() {
    var S = st(), p = S.p || {}, intel = p.intelligence || {};
    var level = Math.max(1, Math.min(10, Number(intel.level) || 1));
    var roster = intel.spy_roster || [];
    var m = {
      S: S, p: p, intel: intel, level: level, roster: roster,
      established: !!p.intelligence_agency_established,
      available: roster.filter(function (x) { return x.status === "available"; }).length,
      detained: (S.detained_spies || []).filter(function (x) { return x && x.id; }).length,
      training: (intel.recruiting || []).filter(function (x) { return x.status === "training"; }),
      missions: (intel.missions || []).filter(function (x) { return x.status === "active"; }),
      done: (intel.missions || []).filter(function (x) { return x.status === "completed" && x.kind !== "influence"; }).slice(-6).reverse(),
      nets: (intel.infiltrations || []).filter(function (x) { return x.status === "active"; }),
      security: Math.max(0, Math.min(100, Number(intel.security_index) || 0)),
      targets: (S.active_countries || []).filter(function (x) { return x.code !== p.c; }),
      rules: S.influence_rules || { rate_per_spy: 2, cap: 75 },
      self: S.intel_self || {},
      agency: (g("INTELLIGENCE_AGENCIES", {}) || {})[p.c] || ["سازمان اطلاعات ملی", "/intel-seal/" + p.c + ".svg", "گردآوری و تحلیل اطلاعات مرتبط با امنیت ملی."]
    };
    m.capacity = level;
    m.used = roster.length + m.training.length;
    return m;
  }

  function hero(m) {
    var sealSrc = m.agency[1] || ("/intel-seal/" + m.p.c + ".svg");
    var seal = '<img src="' + esc(sealSrc) + '" alt="" onerror="this.onerror=null;this.src=\'/intel-seal/' + esc(m.p.c) + '.svg\'">';
    return '<section class="ix-hero"><div class="ix-hero-bg" style="background-image:url(\'' + esc(g("INTELLIGENCE_BUILDING_IMAGE", "")) + '\')"></div>' +
      '<div class="ix-hero-top"><div class="ix-seal">' + seal + '</div><div class="ix-hero-txt"><small>سرویس اطلاعاتی · ' + esc(nameOf(m.p.c)) + "</small><strong>" + esc(m.agency[0]) + "</strong><span>" + esc(m.agency[2] || "") + "</span></div></div>" +
      (m.established ? '<div class="ix-hero-stats">' +
        '<div><small>سطح سازمان</small><b>' + num(m.level) + '<em>/۱۰</em></b><div class="ix-pips">' + Array.from({ length: 10 }, function (_, i) { return "<i" + (i < m.level ? ' class="on"' : "") + "></i>"; }).join("") + "</div></div>" +
        "<div><small>مأموران</small><b>" + num(m.used) + "<em>/" + num(m.capacity) + "</em></b><span>" + num(m.available) + " آماده</span></div>" +
        "<div><small>شبکه و مأموریت</small><b>" + num(m.nets.length + m.missions.length) + "</b><span>" + num(m.detained) + " بازداشتی</span></div>" +
        '<div><small>شاخص ضد اطلاعات</small><b>' + num(m.security) + '<em>/۱۰۰</em></b><div class="ix-secbar"><i style="width:' + m.security + '%"></i></div></div>' +
        "</div>" : "") + "</section>";
  }
  function tabs(page) {
    return '<nav class="ix-tabs" role="tablist">' + PAGES.map(function (t) {
      return '<button type="button" role="tab" class="ix-tab' + (t[0] === page ? " is-on" : "") + '" onclick="bkIntelGo(\'' + t[0] + '\')">' + icon(t[0]) + "<span>" + t[1] + "</span></button>";
    }).join("") + "</nav>";
  }

  function establishView(m) {
    var money_ = Number(m.p.money) || 0;
    var perks = [["spies", "استخدام مأمور", "تا ۱۰ مأمور با ارتقای سازمان"], ["influence", "نفوذ سیاسی", "تقویت یک حزب در کشور دیگر"], ["network", "گردآوری اطلاعات", "پرونده اقتصاد، ارتش و ثبات کشور هدف"], ["internal", "ضد اطلاعات", "شناسایی و بازداشت مأموران دشمن"]];
    return '<section class="ix-card ix-establish">' + head("تأسیس سازمان اطلاعاتی", "کشور شما هنوز سرویس اطلاعاتی ندارد.") +
      '<div class="ix-perks">' + perks.map(function (x) { return '<div class="ix-perk">' + icon(x[0]) + "<strong>" + x[1] + "</strong><small>" + x[2] + "</small></div>"; }).join("") + "</div>" +
      '<button class="ix-btn ix-btn-gold ix-wide" ' + (money_ < COSTS.establish ? "disabled" : "") + ' onclick="establishIntelligenceAgency()">تأسیس سازمان · ' + money(COSTS.establish) + "</button>" +
      (money_ < COSTS.establish ? '<p class="ix-warn">خزانه کافی نیست؛ موجودی ' + money(money_) + "</p>" : "") + "</section>";
  }

  function activeOps(m) {
    var rows = [];
    m.training.forEach(function (t) { rows.push('<div class="ix-op">' + icon("spies") + '<div class="ix-op-main"><strong>آموزش مأمور تازه</strong>' + progress(Number(t.started_at) || (Number(t.finish_at) - 3600), Number(t.finish_at)) + "</div>" + countdown(Number(t.finish_at)) + "</div>"); });
    var names = { protest: "مدیریت اعتراضات", counterintel: "عملیات ضد اطلاعات", sources: "گردآوری اطلاعات" };
    m.missions.forEach(function (x) {
      var tgt = x.target_code ? " · " + esc(nameOf(x.target_code)) : "";
      rows.push('<div class="ix-op">' + icon(x.kind === "sources" ? "network" : "internal") + '<div class="ix-op-main"><strong>' + (names[x.kind] || x.kind) + tgt + "</strong><small>" + num(x.spies_used || 1) + " مأمور</small>" + progress(Number(x.started_at), Number(x.finish_at)) + "</div>" + countdown(Number(x.finish_at)) + "</div>");
    });
    return rows.join("");
  }

  function overview(m) {
    var ops = activeOps(m);
    var nets = m.nets.map(netRow.bind(null, m)).join("");
    var lvl = m.level < 10 ? '<div class="ix-upgrade"><div><small>ارتقا به سطح ' + num(m.level + 1) + "</small><strong>" + money(UPGRADE[m.level + 1]) + "</strong><span>+۱ ظرفیت مأمور و اثر بیشتر عملیات</span></div><button class=\"ix-btn ix-btn-gold\" " + ((Number(m.p.money) || 0) < UPGRADE[m.level + 1] ? "disabled" : "") + ' onclick="intelligenceUpgrade()">ارتقای سازمان</button></div>' : '<div class="ix-upgrade"><div><strong>سازمان در بالاترین سطح است</strong></div></div>';
    return '<section class="ix-card">' + head("عملیات جاری", "زمان‌ها خودکار به‌روز می‌شوند") + (ops || empty("عملیات یا آموزشی در جریان نیست.")) + "</section>" +
      '<section class="ix-card">' + head("شبکه‌های نفوذ فعال", "اثر هر ساعت روی محبوبیت حزب منتخب") + (nets || empty("شبکه نفوذی مستقر نیست.")) + "</section>" +
      '<section class="ix-card">' + head("ساختار سازمان") + lvl + "</section>";
  }

  function spies(m) {
    var full = m.used >= m.capacity;
    var cards = m.roster.map(function (s, i) {
      var stt = STATUS[s.status] || ["نامشخص", "busy"];
      var extra = s.status === "detained" && s.captured_at ? '<small class="ix-mini">آزادی تا ' + new Date((Number(s.captured_at) + 172800) * 1000).toLocaleString("fa-IR", { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" }) + "</small>" : "";
      return '<article class="ix-agent is-' + stt[1] + '"><div class="ix-agent-img"><img src="' + PORTRAITS[Math.abs(Number(s.portrait) || i) % PORTRAITS.length] + '" alt="" loading="lazy" onerror="this.style.visibility=\'hidden\'"><span class="ix-agent-no">' + String(i + 1).padStart(3, "0") + '</span></div><strong>مأمور «' + CODENAMES[i % CODENAMES.length] + '»</strong><span class="ix-pill is-' + stt[1] + '">' + stt[0] + "</span>" + extra + "</article>";
    }).join("");
    var training = m.training.map(function (t) { return '<div class="ix-op">' + icon("clock") + '<div class="ix-op-main"><strong>در حال آموزش</strong>' + progress(Number(t.started_at) || (Number(t.finish_at) - 3600), Number(t.finish_at)) + "</div>" + countdown(Number(t.finish_at)) + "</div>"; }).join("");
    return '<section class="ix-card"><div class="ix-recruit"><div><small>ظرفیت سطح ' + num(m.level) + "</small><strong>" + num(m.used) + " از " + num(m.capacity) + ' مأمور</strong><span>مأموران بازداشتی هم ظرفیت را اشغال می‌کنند. آموزش هر مأمور یک ساعت است.</span></div><button class="ix-btn ix-btn-gold" ' + (full ? "disabled" : "") + ' onclick="intelligenceRecruit()">' + (full ? "ظرفیت پر است" : "استخدام · " + money(COSTS.recruit)) + "</button></div>" + training + "</section>" +
      '<section class="ix-card">' + head("پرونده مأموران", num(m.roster.length) + " نفر") + (cards ? '<div class="ix-agents">' + cards + "</div>" : empty("هنوز مأموری استخدام نکرده‌اید.")) + "</section>";
  }

  function detention(m) {
    var detained = (m.S.detained_spies || []).filter(function (s) { return s && s.id; });
    var cards = detained.map(function (s, i) {
      var captor = s.source_code || "", capturedAt = Number(s.captured_at) || 0;
      var source = s.source_name ? esc(s.source_name) + " (" + esc(captor) + ")" : esc(captor || "کشور ناشناس");
      var time = capturedAt ? new Date(capturedAt * 1000).toLocaleString("fa-IR") : "نامشخص";
      var deadline = s.detention_held ? '<small class="ix-mini">بازداشت تمدیدشده · بدون آزادی خودکار</small>' : '<small class="ix-mini">آزادی خودکار پس از ۴۸ ساعت، مگر با تمدید بازداشت</small>';
      var portrait = PORTRAITS[Math.abs(Number(s.portrait) || i) % PORTRAITS.length];
      var sourceUid = Number(s.source_uid) || 0;
      return '<article class="ix-detainee"><div class="ix-agent-img"><img src="' + portrait + '" alt="" loading="lazy" onerror="this.style.visibility=\'hidden\'"><span class="ix-agent-no">' + String(i + 1).padStart(3, "0") + '</span></div><div class="ix-detainee-info"><strong>جاسوس خارجی · ' + esc(s.source_name || captor) + '</strong><span>کشور مبدأ: ' + source + '</span><span>زمان دستگیری: ' + time + '</span>' + deadline + '<div class="ix-detainee-actions"><button class="ix-btn ix-btn-gold" onclick="bkIntelDetainee(\'' + esc(s.id) + '\',\'release\',' + sourceUid + ')">آزادسازی</button><button class="ix-btn" onclick="bkIntelDetainee(\'' + esc(s.id) + '\',\'hold\',' + sourceUid + ')">ادامه بازداشت</button><button class="ix-btn ix-btn-red" onclick="bkIntelDetainee(\'' + esc(s.id) + '\',\'execute\',' + sourceUid + ')">اعدام</button></div></div></article>';
    }).join("");
    return '<section class="ix-card">' + head("بازداشتگاه سازمان", num(detained.length) + " جاسوس خارجی بازداشت‌شده") + '<p class="ix-note">فهرست مأمورانی که سازمان اطلاعاتی کشور شما از کشورهای دیگر دستگیر کرده است.</p>' + (cards || empty("هیچ جاسوس خارجی در کشور شما بازداشت نیست.")) + "</section>";
  }

  function internal(m) {
    var noSpy = m.available < 1;
    function op(kind, title, desc, time) {
      var busy = m.missions.find(function (x) { return x.kind === kind; });
      return '<article class="ix-opcard">' + icon(kind === "protest" ? "overview" : "internal") + "<strong>" + title + "</strong><p>" + desc + '</p><div class="ix-meta"><span>' + icon("clock") + time + "</span><span>" + icon("coin") + money(COSTS[kind]) + "</span><span>" + icon("spies") + "۱ مأمور</span></div>" +
        (busy ? '<div class="ix-busy">در جریان · ' + countdown(Number(busy.finish_at)) + "</div>" : '<button class="ix-btn ix-btn-gold ix-wide" ' + (noSpy ? "disabled" : "") + " onclick=\"runIntelligenceOperation('" + kind + "')\">" + (noSpy ? "مأمور آماده ندارید" : "آغاز عملیات") + "</button>") + "</article>";
    }
    var self = m.self || {}, eff = Math.max(0, Math.min(100, Number(self.effective_security) || m.security));
    var alert = Number(self.alert_until || (m.intel || {}).counterintel_until) || 0, alertOn = alert > nowS();
    var slow = Math.round((1 - (Number(self.influence_factor) || 1)) * 100);
    var hunts = (m.intel.reports || []).filter(function (r) { return r && r.type === "hunt"; }).slice(-3).reverse().map(function (r) {
      return '<div class="ix-log"><strong>شکار جاسوس · ' + new Date(Number(r.created_at || 0) * 1000).toLocaleString("fa-IR", { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" }) + "</strong><span>" +
        (r.found ? num(r.found) + " شبکهٔ خارجی شناسایی شد" + (r.suspects && r.suspects.length ? " (" + r.suspects.map(nameOf).map(esc).join("، ") + ")" : "") + " · " + num(r.dismantled || 0) + " شبکه متلاشی شد" : "هیچ شبکهٔ نفوذ خارجی پیدا نشد") + "</span><small>شانس کشف هر شبکه: " + num(r.chance || 0) + "٪</small></div>";
    }).join("");
    return '<section class="ix-card">' + head("شاخص ضد اطلاعات", "امنیتی که مأموران خارجی در کشور شما با آن روبه‌رو می‌شوند") +
      '<div class="ix-gauge"><div class="ix-gauge-bar"><i style="width:' + eff + '%"></i></div><b>' + num(eff) + " / ۱۰۰</b></div>" +
      '<div class="ix-ci-grid"><div><small>شاخص پایه</small><b>' + num(m.security) + '</b></div><div><small>سطح سازمان</small><b>+' + num(Math.max(0, m.level - 1)) + '</b></div><div><small>هشدار امنیتی</small><b>' + (alertOn ? "+۱۵ · " + countdown(alert) : "خاموش") + "</b></div></div>" +
      '<div class="ix-ci-effects"><div><strong>کند شدن نفوذ سیاسی دشمن</strong><span>شبکه‌های نفوذ خارجی ' + num(slow) + '٪ کندتر محبوبیت احزاب کشور شما را تغییر می‌دهند.</span></div><div><strong>بازداشت جاسوسان</strong><span>هر چه شاخص بالاتر باشد، مأموران خارجی در مأموریت‌ها و شبکه‌های نفوذ بیشتر دستگیر می‌شوند.</span></div><div><strong>فرسایش</strong><span>شاخص در صلح روزی ۱، در جنگ ۳ و در جنگ داخلی ۴ واحد کم می‌شود.</span></div></div></section>' +
      '<div class="ix-grid2">' + op("counterintel", "پاک‌سازی ضد اطلاعاتی", "+۱۵ شاخص امنیت و هشدار امنیتی ۲۴ ساعته (+۱۵ موقت).", "۱ ساعت") + op("spy_hunt", "شکار جاسوس", "شبکه‌های نفوذ خارجی فعال در کشور را جست‌وجو و متلاشی می‌کند؛ کشور مبدأ همیشه افشا می‌شود.", "۳۰ دقیقه") + op("protest", "مدیریت اعتراضات", "کاهش ناآرامی و بهبود ثبات داخلی.", "۳۰ دقیقه") + "</div>" +
      (hunts ? '<section class="ix-card">' + head("نتایج شکار جاسوس") + hunts + "</section>" : "");
  }

  function sabotage(m) {
    var t = m.targets.find(function (x) { return x.code === sabotageTarget; });
    var count = Math.max(1, Math.min(Math.max(1, m.available), sabotageCount));
    var running = m.missions.filter(function (x) { return x.kind === "sabotage"; }).map(function (x) { return '<div class="ix-op">' + icon("network") + '<div class="ix-op-main"><strong>' + esc(nameOf(x.target_code)) + "</strong><small>" + num(x.spies_used || 1) + " مأمور</small>" + progress(Number(x.started_at), Number(x.finish_at)) + "</div>" + countdown(Number(x.finish_at)) + "</div>"; }).join("");
    return (running ? '<section class="ix-card">' + head("عملیات در جریان") + running + "</section>" : "") +
      '<section class="ix-card">' + head("خرابکاری صنعتی", "انفجار در کارخانه‌ها و انبارهای کشور هدف؛ عامل آن در روزنامه افشا نمی‌شود مگر مأموران دستگیر شوند") + picker(m, "sabotage") + "</section>" +
      '<section class="ix-card">' + (t ? '<div class="ix-target-head"><img src="' + esc(t.flag_url || flagOf(t.code)) + '" alt=""><div><small>هدف انتخاب‌شده</small><strong>' + esc(t.name_fa || t.code) + "</strong>" + bandTag(t) + "</div></div>" : empty("یک کشور را از فهرست بالا انتخاب کنید.")) +
      '<div class="ix-ci-effects"><div><strong>اثر در صورت موفقیت</strong><span>کاهش ' + num(12 + 2 * m.level) + ' قدرت سیاسی و ۴ واحد رضایت، و ۱۵٪ تولید کمتر کارخانه‌های نظامی هدف به مدت ۲۴ ساعت.</span></div></div>' +
      '<div class="ix-launch"><div><small>تعداد مأمور</small><div class="ix-step"><button type="button" onclick="bkIntelSabotageStep(-1,' + Math.max(1, m.available) + ')" ' + (count <= 1 ? "disabled" : "") + '>−</button><b>' + num(count) + ' مأمور</b><button type="button" onclick="bkIntelSabotageStep(1,' + Math.max(1, m.available) + ')" ' + (count >= m.available ? "disabled" : "") + '>+</button></div></div><div><small>هزینه</small><b>' + money(COSTS.sabotage) + '</b></div><div><small>مدت</small><b>۴۵ دقیقه</b></div></div>' +
      '<p class="ix-note">ضد اطلاعات قوی‌تر در کشور هدف، خطر شکست و بازداشت را بالا می‌برد. مأموران بیشتر و سطح بالاتر سازمان این خطر را کم می‌کنند.</p>' +
      '<button class="ix-btn ix-btn-gold ix-wide" ' + (t && m.available > 0 ? "" : "disabled") + ' onclick="bkIntelSabotage()">' + (m.available < 1 ? "مأمور آماده ندارید" : "آغاز خرابکاری") + "</button></section>";
  }

  function picker(m, page) {
    var q = (search[page] || "").trim().toLowerCase();
    var sel = page === "sabotage" ? sabotageTarget : (g("intelTargetSelections", {}) || {})[page];
    var rows = m.targets.filter(function (x) { var hay = ((x.name_fa || "") + " " + (x.name_en || "") + " " + x.code + " " + (x.ruler || "")).toLowerCase(); return !q || hay.indexOf(q) >= 0; }).map(function (x) {
      return '<button type="button" class="ix-row' + (x.code === sel ? " is-on" : "") + "\" onclick=\"bkIntelPick('" + page + "','" + x.code + "')\"><img src=\"" + esc(x.flag_url || flagOf(x.code)) + '" alt="" onerror="this.src=\'' + g("FALLBACK_FLAG", "") + '\'"><span class="ix-row-main"><strong>' + esc(x.name_fa || x.code) + "</strong><small>" + esc(x.ruler || "") + "</small>" + (page === "influence" ? stack(x) : "") + "</span>" + (page !== "sources" ? bandTag(x) : "") + "</button>";
    }).join("");
    return '<div class="ix-picker"><input class="ix-search" type="search" value="' + esc(search[page]) + '" placeholder="جست‌وجوی کشور یا فرمانروا" oninput="bkIntelSearch(\'' + page + "',this.value)\"><div class=\"ix-rows\" id=\"ix-rows-" + page + '">' + (rows || empty(m.targets.length ? "کشوری با این نام پیدا نشد." : "کشور فعال دیگری در بازی نیست.")) + "</div></div>";
  }
  function stepper(id, value, max) {
    return '<div class="ix-step"><button type="button" onclick="bkIntelStep(\'' + id + "',-1," + max + ')" ' + (value <= 1 ? "disabled" : "") + '>−</button><b>' + num(value) + ' مأمور</b><button type="button" onclick="bkIntelStep(\'' + id + "',1," + max + ')" ' + (value >= max ? "disabled" : "") + ">+</button></div>";
  }
  function netRow(m, net) {
    var t = m.targets.find(function (x) { return x.code === net.target_code; }) || (m.S.active_countries || []).find(function (x) { return x.code === net.target_code; }) || {};
    var sup = supportOf(t).find(function (x) { return x.key === net.ideology; }) || { value: 0 };
    var rate = Math.round(Math.max(1, Number(net.spies_used) || 1) * m.rules.rate_per_spy * (Number(net.counterintel_factor) || factorOf(t)) * 10) / 10;
    return '<div class="ix-net"><img src="' + esc(t.flag_url || flagOf(net.target_code)) + '" alt=""><div class="ix-net-main"><strong>' + esc(nameOf(net.target_code)) + ' <em style="--c:' + IDEO_COLOR[net.ideology] + '">' + (IDEO[net.ideology] || net.ideology) + "</em></strong><small>" + num(net.spies_used || 1) + " مأمور · +" + num(rate) + " واحد در ساعت · اکنون " + num(sup.value) + "٪" + (net.total_gain ? " · مجموع +" + num(net.total_gain) : "") + "</small>" + stack(t) + "</div><button class=\"ix-btn ix-btn-red\" onclick=\"cancelIntelligenceInfluence('" + esc(net.id) + "')\">لغو</button></div>";
  }

  function influence(m) {
    var sel = (g("intelTargetSelections", {}) || {}).influence;
    var t = m.targets.find(function (x) { return x.code === sel; });
    var ideo = g("intelSelectedIdeology", "democracy");
    var count = Math.max(1, Math.min(Math.max(1, m.available), Number(g("intelInfluenceCount", 1)) || 1));
    var detail = "";
    if (t) {
      var parts = supportOf(t), share = (t.party_popularity || {}), ruling = t.ruling_party || "", banned = t.banned_parties || [];
      detail = '<section class="ix-card ix-target">' + '<div class="ix-target-head"><img src="' + esc(t.flag_url || flagOf(t.code)) + '" alt=""><div><small>محبوبیت احزاب — همان عددی که فرمانروای این کشور می‌بیند</small><strong>' + esc(t.name_fa || t.code) + "</strong></div></div>" + stack(t, true) +
        '<div class="ix-parties">' + parts.map(function (x) {
          var tags = (x.key === ruling ? '<em class="ix-tag">حاکم</em>' : "") + (banned.indexOf(x.key) >= 0 ? '<em class="ix-tag is-bad">ممنوع</em>' : "");
          return '<div class="ix-party"><i style="background:' + x.color + '"></i><span>' + x.label + tags + "</span><b>" + num(x.value) + "٪</b></div>";
        }).join("") + "</div>";
      var blockedIdeo = function (k) { return m.nets.some(function (n) { return n.target_code === t.code && n.ideology === k; }) || (Number(share[k]) || 0) >= m.rules.cap; };
      if (blockedIdeo(ideo)) { var alt = Object.keys(IDEO).find(function (k) { return !blockedIdeo(k); }); if (alt) { ideo = alt; try { eval("intelSelectedIdeology=" + JSON.stringify(alt)); } catch (e) {} } }
      var choices = Object.keys(IDEO).map(function (k) {
        var cur = (parts.find(function (x) { return x.key === k; }) || {}).value || 0;
        var dup = m.nets.some(function (n) { return n.target_code === t.code && n.ideology === k; });
        var capped = (Number(share[k]) || 0) >= m.rules.cap;
        var off = dup || capped;
        return '<button type="button" class="ix-choice' + (ideo === k ? " is-on" : "") + '" style="--c:' + IDEO_COLOR[k] + '" ' + (off ? "disabled" : "") + " onclick=\"bkIntelIdeo('" + k + "')\"><strong>" + IDEO[k] + "</strong><small>" + (dup ? "شبکه فعال دارید" : capped ? "به سقف رسیده" : "اکنون " + num(cur) + "٪") + "</small></button>";
      }).join("");
      var fac = factorOf(t);
      var curShare = Number(share[ideo]) || 0, room = Math.max(0, m.rules.cap - curShare), rate = Math.max(0.1, count * m.rules.rate_per_spy * fac);
      var eta = room > 0 ? '<p class="ix-note">با ' + num(count) + " مأمور، سهم " + IDEO[ideo] + " هر ساعت حدود " + num(rate) + " واحد بیشتر می‌شود و حدود " + num(Math.ceil(room / rate)) + " ساعت تا سقف نفوذ خارجی (" + num(m.rules.cap) + "٪ سهم احزاب) فاصله دارد. سهم احزاب دیگر به نسبت کم می‌شود.</p>" + '<div class="ix-ci-effects"><div><strong>ضد اطلاعات کشور هدف: ' + esc(t.counterintel_band || "بی‌دفاع") + '</strong><span>' + (fac < 1 ? "سرعت نفوذ شما به " + num(Math.round(fac * 100)) + "٪ کاهش می‌یابد و خطر بازداشت مأموران شبکه بیشتر است." : "این کشور ضد اطلاعات فعالی ندارد؛ شبکهٔ نفوذ با سرعت کامل کار می‌کند.") + "</span></div></div>" : '<p class="ix-warn">این حزب به سقف نفوذ خارجی رسیده است.</p>';
      var can = m.available > 0 && room > 0 && !m.nets.some(function (n) { return n.target_code === t.code && n.ideology === ideo; });
      detail += head("حزب مورد حمایت") + '<div class="ix-choices">' + choices + "</div>" +
        '<div class="ix-launch"><div><small>تعداد مأمور</small>' + stepper("influence", count, Math.max(1, m.available)) + "</div><div><small>هزینه استقرار</small><b>" + money(COSTS.influence) + "</b></div></div>" + eta +
        '<button class="ix-btn ix-btn-gold ix-wide" ' + (can ? "" : "disabled") + ' onclick="bkIntelInfluence()">' + (m.available < 1 ? "مأمور آماده ندارید" : "استقرار شبکه نفوذ") + "</button></section>";
    }
    return (m.nets.length ? '<section class="ix-card">' + head("شبکه‌های فعال") + m.nets.map(netRow.bind(null, m)).join("") + "</section>" : "") +
      '<section class="ix-card">' + head("انتخاب کشور هدف", "نوار رنگی، محبوبیت فعلی احزاب هر کشور است") + picker(m, "influence") + "</section>" + detail;
  }

  function network(m) {
    var sel = (g("intelTargetSelections", {}) || {}).sources;
    var t = m.targets.find(function (x) { return x.code === sel; });
    var count = Math.max(1, Math.min(Math.max(1, m.available), Number(g("intelSourcesCount", 1)) || 1));
    var running = m.missions.filter(function (x) { return x.kind === "sources"; }).map(function (x) { return '<div class="ix-op">' + icon("network") + '<div class="ix-op-main"><strong>' + esc(nameOf(x.target_code)) + "</strong><small>" + num(x.spies_used || 1) + " مأمور</small>" + progress(Number(x.started_at), Number(x.finish_at)) + "</div>" + countdown(Number(x.finish_at)) + "</div>"; }).join("");
    var received = (m.intel.reports || []).filter(function (r) { return r && r.money !== undefined; }).slice(-5).reverse().map(function (r) {
      var details = '<div class="ix-parties"><div class="ix-party"><span>خزانه</span><b>' + money(r.money) + '</b></div><div class="ix-party"><span>قدرت سیاسی</span><b>' + num(r.power) + '</b></div><div class="ix-party"><span>رضایت عمومی</span><b>' + num(r.satisfaction) + '٪</b></div><div class="ix-party"><span>نیروی زمینی</span><b>' + num(r.infantry) + '</b></div><div class="ix-party"><span>نفت</span><b>' + num(r.oil) + '</b></div><div class="ix-party"><span>غذا</span><b>' + num(r.food) + '</b></div></div>';
      return '<div class="ix-log"><strong>' + esc(nameOf(r.country)) + ' · گزارش اطلاعاتی</strong><small>' + (r.government ? 'حکومت: ' + esc(r.government) + ' · ' : '') + (r.created_at ? new Date(Number(r.created_at) * 1000).toLocaleString("fa-IR") : '') + '</small>' + details + '</div>';
    }).join("");
    return (running ? '<section class="ix-card">' + head("مأموریت‌های در جریان") + running + "</section>" : "") +
      '<section class="ix-card">' + head("کشور هدف", "پرونده خزانه، ارتش، منابع و ثبات کشور هدف تهیه می‌شود") + picker(m, "sources") + "</section>" +
      '<section class="ix-card">' + (t ? '<div class="ix-target-head"><img src="' + esc(t.flag_url || flagOf(t.code)) + '" alt=""><div><small>هدف انتخاب‌شده</small><strong>' + esc(t.name_fa || t.code) + "</strong></div></div>" : empty("یک کشور را از فهرست بالا انتخاب کنید.")) +
      '<div class="ix-launch"><div><small>تعداد مأمور</small>' + stepper("sources", count, Math.max(1, m.available)) + '</div><div><small>هزینه</small><b>' + money(COSTS.sources) + '</b></div><div><small>مدت</small><b>۳۰ دقیقه</b></div></div><p class="ix-note">مأموران بیشتر شانس موفقیت را بالا و خطر بازداشت را پایین می‌آورند. شاخص امنیت کشور هدف محرمانه است. گزارش موفق پس از پایان مأموریت در همین صفحه و بایگانی نمایش داده می‌شود.</p>' +
      '<button class="ix-btn ix-btn-gold ix-wide" ' + (t && m.available > 0 ? "" : "disabled") + ' onclick="bkIntelSources()">' + (m.available < 1 ? "مأمور آماده ندارید" : "اعزام تیم اطلاعاتی") + "</button></section>" +
      (received ? '<section class="ix-card">' + head("گزارش‌های دریافت‌شده", "آخرین اطلاعات موفق گردآوری‌شده از کشورهای هدف") + received + "</section>" : "");
  }

  function reports(m) {
    var all = m.intel.reports || [];
    var files = all.slice(-10).map(function (r, i) { return [r, all.length - Math.min(10, all.length) + i]; }).reverse().map(function (pair) {
      var r = pair[0], idx = pair[1], cap = r.type === "capture", hunt = r.type === "hunt";
      return '<button type="button" class="ix-file' + (cap ? " is-alert" : "") + '" onclick="openIntelReport(' + idx + ')"><img src="' + esc(flagOf(r.country)) + '" alt=""><div><small>پرونده BK-' + String(idx + 1).padStart(4, "0") + " · " + new Date(Number(r.created_at || 0) * 1000).toLocaleString("fa-IR", { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" }) + "</small><strong>" + esc(nameOf(r.country)) + " · " + (cap ? "بازداشت مأمور" : hunt ? "شکار جاسوس" : "گزارش وضعیت کشور") + '</strong></div><span class="ix-open">باز کردن</span></button>';
    }).join("");
    var names = { protest: "مدیریت اعتراضات", counterintel: "ضد اطلاعات", sources: "گردآوری اطلاعات", sabotage: "خرابکاری صنعتی", spy_hunt: "شکار جاسوس" };
    var done = m.done.map(function (x) {
      var odds = (x.kind === "sources" || x.kind === "sabotage") ? "<small>موفقیت " + num(x.success_chance || 0) + "٪ · بازداشت " + num(x.capture_chance || 0) + "٪" + (x.captured_spies ? " · " + num(x.captured_spies) + " مأمور بازداشت شد" : "") + "</small>" : "";
      return '<div class="ix-log"><strong>' + (names[x.kind] || x.kind) + (x.target_code ? " · " + esc(nameOf(x.target_code)) : "") + "</strong><span>" + esc(x.result || "مأموریت پایان یافت.") + "</span>" + odds + "</div>";
    }).join("");
    return '<section class="ix-card">' + head("پرونده‌های محرمانه") + (files || empty("هنوز پرونده‌ای ثبت نشده است.")) + "</section>" +
      '<section class="ix-card">' + head("نتایج اخیر عملیات") + (done || empty("عملیات پایان‌یافته‌ای نیست.")) + "</section>";
  }

  function render() {
    var dossier = document.getElementById("player-command-dossier");
    if (!dossier) return;
    var m = model();
    var page = g("intelligencePage", "overview");
    if (!m.established) page = "overview";
    var views = { overview: overview, spies: spies, detention: detention, internal: internal, influence: influence, network: network, sabotage: sabotage, reports: reports };
    if (!views[page]) page = "overview";
    var body = m.established ? tabs(page) + '<div class="ix-page">' + views[page](m) + "</div>" : establishView(m);
    dossier.innerHTML = '<div class="management-dashboard ix-root"><button class="management-back" onclick="setManagementSection(\'overview\')">بازگشت به مدیریت کشور</button>' + hero(m) + body + "</div>";
    if (page !== lastPage) {
      lastPage = page;
      var on = dossier.querySelector(".ix-tab.is-on"), bar = dossier.querySelector(".ix-tabs");
      var center = function () { if (on && bar && on.isConnected) bar.scrollLeft += (on.getBoundingClientRect().left + on.offsetWidth / 2) - (bar.getBoundingClientRect().left + bar.clientWidth / 2); };
      center(); requestAnimationFrame(function () { center(); setTimeout(center, 80); });
    }
    if (!timer) timer = setInterval(tick, 1000);
  }

  function tick() {
    if (!document.querySelector(".ix-root")) { clearInterval(timer); timer = null; return; }
    var now = nowS(), finished = false;
    document.querySelectorAll("[data-ix-left]").forEach(function (el) { var left = Number(el.getAttribute("data-ix-left")) - now; el.textContent = left > 0 ? dur(left) : "پایان"; if (left <= 0) finished = true; });
    document.querySelectorAll("[data-ix-end]").forEach(function (el) { var s = Number(el.getAttribute("data-ix-start")), e = Number(el.getAttribute("data-ix-end")); el.style.width = Math.min(100, Math.max(0, (now - s) / Math.max(1, e - s) * 100)).toFixed(1) + "%"; });
    if (finished && !refreshAsked && typeof window.fetchState === "function") {
      refreshAsked = true;
      Promise.resolve(window.fetchState()).then(function () { setTimeout(function () { refreshAsked = false; }, 5000); });
    }
  }

  function rerender() { if (typeof window.showManagementView === "function") window.showManagementView(); }
  window.bkIntelGo = function (page) { if (typeof window.openIntelligencePage === "function") window.openIntelligencePage(page); };
  window.bkIntelPick = function (page, code) { if (page === "sabotage") { sabotageTarget = code; rerender(); return; } var sel = g("intelTargetSelections", null); if (sel) sel[page] = code; rerender(); };
  window.bkIntelSearch = function (page, value) {
    search[page] = value;
    var m = model(), box = document.getElementById("ix-rows-" + page);
    if (!box) return;
    var tmp = document.createElement("div"); tmp.innerHTML = picker(m, page);
    var fresh = tmp.querySelector(".ix-rows"); if (fresh) box.innerHTML = fresh.innerHTML;
  };
  window.bkIntelIdeo = function (k) { try { eval("intelSelectedIdeology=" + JSON.stringify(k)); } catch (e) {} rerender(); };
  window.bkIntelStep = function (id, delta, max) {
    var name = id === "influence" ? "intelInfluenceCount" : "intelSourcesCount";
    var v = Math.max(1, Math.min(max, (Number(g(name, 1)) || 1) + delta));
    try { eval(name + "=" + v); } catch (e) {}
    rerender();
  };
  window.bkIntelDetainee = function (spyId, decision, sourceUid) {
    var labels = { release: "آزادسازی", hold: "ادامه بازداشت", execute: "اعدام" };
    var run = function () { window.gameAction("intelligence_detainee", { spy_id: spyId, source_uid: Number(sourceUid) || 0, decision: decision }); };
    if (decision === "execute") {
      if (window.confirm("این تصمیم برگشت‌پذیر نیست. آیا تأیید می‌کنید؟")) run();
    } else {
      run();
    }
  };
  window.bkIntelInfluence = function () {
    var sel = g("intelTargetSelections", {}) || {};
    if (!sel.influence) { if (window.showToast) showToast("کشور هدف را انتخاب کنید."); return; }
    window.gameAction("intelligence_influence", { target_code: sel.influence, ideology: g("intelSelectedIdeology", "democracy"), spy_count: Number(g("intelInfluenceCount", 1)) || 1 });
  };
  window.bkIntelSabotageStep = function (delta, max) { sabotageCount = Math.max(1, Math.min(max, sabotageCount + delta)); rerender(); };
  window.bkIntelSabotage = function () {
    if (!sabotageTarget) { if (window.showToast) showToast("کشور هدف را انتخاب کنید."); return; }
    window.gameAction("intelligence_sabotage", { target_code: sabotageTarget, spy_count: sabotageCount });
  };
  window.bkIntelSources = function () {
    var sel = g("intelTargetSelections", {}) || {};
    if (!sel.sources) { if (window.showToast) showToast("کشور هدف را انتخاب کنید."); return; }
    window.gameAction("intelligence_sources", { target_code: sel.sources, spy_count: Number(g("intelSourcesCount", 1)) || 1 });
  };

  var css = document.createElement("style");
  css.textContent = [
    ".ix-root{--ix-gold:#e3bd6a;--ix-line:rgba(227,189,106,.22);--ix-panel:linear-gradient(160deg,#111c30,#0a1220);display:flex;flex-direction:column;gap:12px}",
    ".ix-ico{width:20px;height:20px;flex:0 0 20px}",
    ".ix-detainee{display:flex;gap:12px;align-items:flex-start;padding:12px 0;border-top:1px solid rgba(148,163,184,.13)}.ix-detainee .ix-agent-img{width:76px;flex:0 0 76px;height:94px}.ix-detainee-info{display:flex;min-width:0;flex:1;flex-direction:column;gap:6px}.ix-detainee-info>strong{color:#f8fafc;font-size:12px}.ix-detainee-info>span,.ix-detainee-info .ix-mini{color:#aebdd0;font-size:10px;line-height:1.7}.ix-detainee-actions{display:flex;flex-wrap:wrap;gap:6px;margin-top:5px}.ix-detainee-actions .ix-btn{min-height:34px;padding:7px 9px;font:inherit;font-size:10px}.ix-detainee-actions .ix-btn-red{background:#7f1d1d;border-color:#b45353;color:#fff}@media(max-width:420px){.ix-detainee{gap:8px}.ix-detainee .ix-agent-img{width:60px;flex-basis:60px;height:82px}.ix-detainee-actions{display:grid;grid-template-columns:1fr 1fr}.ix-detainee-actions button:last-child{grid-column:1/-1}}",
    ".ix-hero{position:relative;overflow:hidden;border-radius:18px;border:1px solid var(--ix-line);background:#0a1220;box-shadow:0 18px 40px rgba(0,0,0,.45)}",
    ".ix-hero-bg{position:absolute;inset:0;background-size:cover;background-position:center;opacity:.28;filter:grayscale(.6) contrast(1.1)}",
    ".ix-hero:after{content:'';position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,11,20,.35),rgba(6,11,20,.95));pointer-events:none}",
    ".ix-hero-top,.ix-hero-stats{position:relative;z-index:1}",
    ".ix-hero-top{display:flex;gap:14px;align-items:center;padding:18px 16px 10px}",
    ".ix-seal{width:64px;height:64px;flex:0 0 64px;border-radius:50%;background:radial-gradient(circle,#1b2a44,#0b1322);border:2px solid var(--ix-gold);display:grid;place-items:center;overflow:hidden;box-shadow:0 0 0 4px rgba(227,189,106,.12)}",
    ".ix-seal img{width:80%;height:80%;object-fit:contain}",
    ".ix-hero-txt{display:flex;flex-direction:column;gap:3px;min-width:0}",
    ".ix-hero-txt small{color:var(--ix-gold);font-size:11px;letter-spacing:.3px}",
    ".ix-hero-txt strong{font-size:17px;line-height:1.5;color:#f8fafc}",
    ".ix-hero-txt span{font-size:12px;color:#94a3b8;line-height:1.7}",
    ".ix-hero-stats{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;padding:6px 12px 14px;align-items:stretch}",
    ".ix-secbar{height:4px;border-radius:2px;background:rgba(148,163,184,.2);overflow:hidden;margin-top:3px}.ix-secbar i{display:block;height:100%;background:#34d399}",
    ".ix-hero-stats>div{background:rgba(8,14,26,.75);border:1px solid rgba(148,163,184,.14);border-radius:12px;padding:9px 10px;display:flex;flex-direction:column;gap:2px;min-width:0}",
    ".ix-hero-stats small{font-size:10.5px;color:#94a3b8}.ix-hero-stats b{font-size:19px;color:#f8fafc;line-height:1.3}.ix-hero-stats em{font-style:normal;font-size:12px;color:#64748b}.ix-hero-stats span{font-size:10.5px;color:#cbd5e1}",
    ".ix-pips{display:flex;gap:2px;margin-top:3px}.ix-pips i{flex:1;height:4px;border-radius:2px;background:rgba(148,163,184,.2)}.ix-pips i.on{background:var(--ix-gold)}",
    ".ix-ring{width:74px;height:74px;border-radius:50%;align-self:center;display:grid;place-items:center;background:conic-gradient(#34d399 calc(var(--v)*1%),rgba(148,163,184,.18) 0)}",
    ".ix-ring>span{width:60px;height:60px;border-radius:50%;background:#0a1220;display:flex;flex-direction:column;align-items:center;justify-content:center}.ix-ring b{font-size:17px;color:#f8fafc;line-height:1.1}.ix-ring small{font-size:8.5px;color:#94a3b8}",
    ".ix-tabs{display:flex;gap:6px;overflow-x:auto;scrollbar-width:none;padding:2px 0 4px;position:sticky;top:0;z-index:3;background:linear-gradient(#060b14 70%,transparent)}.ix-tabs::-webkit-scrollbar{display:none}",
    ".ix-tab{flex:0 0 auto;display:flex;align-items:center;gap:6px;padding:9px 13px;border-radius:11px;border:1px solid rgba(148,163,184,.18);background:#0d1626;color:#cbd5e1;font:inherit;font-size:12.5px;cursor:pointer;transition:.15s}",
    ".ix-tab .ix-ico{width:17px;height:17px;flex-basis:17px}.ix-tab.is-on{background:linear-gradient(135deg,#3a2e12,#1c1608);border-color:var(--ix-gold);color:#fde7b0}",
    ".ix-page{display:flex;flex-direction:column;gap:12px}",
    ".ix-card{background:var(--ix-panel);border:1px solid rgba(148,163,184,.14);border-radius:16px;padding:14px;display:flex;flex-direction:column;gap:10px}",
    ".ix-h{display:flex;flex-direction:column;gap:2px;border-right:3px solid var(--ix-gold);padding-right:9px}.ix-h strong{font-size:14px;color:#f8fafc}.ix-h small{font-size:11px;color:#94a3b8;line-height:1.6}",
    ".ix-empty{padding:14px;border:1px dashed rgba(148,163,184,.22);border-radius:12px;text-align:center;color:#64748b;font-size:12px}",
    ".ix-btn{font:inherit;font-size:13px;font-weight:700;border-radius:11px;padding:10px 14px;border:1px solid transparent;cursor:pointer;transition:.15s;white-space:nowrap}",
    ".ix-btn:disabled{opacity:.42;cursor:not-allowed;filter:grayscale(.5)}",
    ".ix-btn-gold{background:linear-gradient(180deg,#f2cf7c,#c99a3c);color:#1a1205;border-color:#f6dc9c}.ix-btn-red{background:rgba(239,68,68,.12);color:#fca5a5;border-color:rgba(239,68,68,.4);padding:8px 12px;font-size:12px}",
    ".ix-wide{width:100%}",
    ".ix-warn{margin:0;font-size:11.5px;color:#fca5a5}.ix-note{margin:0;font-size:11.5px;line-height:1.8;color:#94a3b8}",
    ".ix-perks{display:grid;grid-template-columns:1fr 1fr;gap:8px}.ix-perk{display:flex;flex-direction:column;gap:4px;padding:11px;border-radius:12px;background:rgba(8,14,26,.7);border:1px solid rgba(148,163,184,.12);color:var(--ix-gold)}.ix-perk strong{color:#f8fafc;font-size:13px}.ix-perk small{color:#94a3b8;font-size:11px;line-height:1.6}",
    ".ix-op{display:flex;align-items:center;gap:10px;padding:10px;border-radius:12px;background:rgba(8,14,26,.7);border:1px solid rgba(148,163,184,.12);color:var(--ix-gold)}",
    ".ix-op-main{flex:1;min-width:0;display:flex;flex-direction:column;gap:3px}.ix-op-main strong{font-size:12.5px;color:#f1f5f9}.ix-op-main small{font-size:10.5px;color:#94a3b8}",
    ".ix-count{font-variant-numeric:tabular-nums;font-size:13px;color:#fde7b0;min-width:52px;text-align:left}",
    ".ix-prog{height:5px;border-radius:5px;background:rgba(148,163,184,.16);overflow:hidden}.ix-prog i{display:block;height:100%;background:linear-gradient(90deg,#c99a3c,#f2cf7c);transition:width 1s linear}",
    ".ix-upgrade,.ix-recruit{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}",
    ".ix-upgrade>div,.ix-recruit>div{display:flex;flex-direction:column;gap:2px;flex:1;min-width:160px}.ix-upgrade small,.ix-recruit small{font-size:11px;color:#94a3b8}.ix-upgrade strong,.ix-recruit strong{font-size:15px;color:#f8fafc}.ix-upgrade span,.ix-recruit span{font-size:11px;color:#94a3b8;line-height:1.7}",
    ".ix-agents{display:grid;grid-template-columns:repeat(auto-fill,minmax(104px,1fr));gap:9px}",
    ".ix-agent{display:flex;flex-direction:column;align-items:center;gap:5px;padding:9px 7px 11px;border-radius:13px;background:rgba(8,14,26,.75);border:1px solid rgba(148,163,184,.14);text-align:center}",
    ".ix-agent strong{font-size:12px;color:#f1f5f9}.ix-agent-img{position:relative;width:100%;aspect-ratio:1/1.1;border-radius:9px;overflow:hidden;background:#111c2e}",
    ".ix-agent-img img{width:100%;height:100%;object-fit:cover;filter:grayscale(1) sepia(.25) contrast(1.05)}.ix-agent.is-bad .ix-agent-img img{filter:grayscale(1) brightness(.5)}",
    ".ix-agent-no{position:absolute;bottom:4px;left:4px;font-size:10px;font-family:monospace;color:#fde7b0;background:rgba(0,0,0,.6);padding:1px 5px;border-radius:5px}",
    ".ix-pill{font-size:10.5px;padding:2px 8px;border-radius:20px}.ix-pill.is-ok{background:rgba(52,211,153,.15);color:#6ee7b7}.ix-pill.is-busy{background:rgba(227,189,106,.15);color:#fde7b0}.ix-pill.is-bad{background:rgba(239,68,68,.15);color:#fca5a5}",
    ".ix-mini{font-size:9.5px;color:#94a3b8}",
    ".ix-gauge{display:flex;align-items:center;gap:12px}.ix-gauge-bar{flex:1;height:10px;border-radius:6px;background:rgba(148,163,184,.16);overflow:hidden}.ix-gauge-bar i{display:block;height:100%;background:linear-gradient(90deg,#10b981,#34d399)}.ix-gauge b{font-size:14px;color:#f8fafc}",
    ".ix-grid2{display:grid;grid-template-columns:1fr 1fr;gap:10px}",
    ".ix-opcard{display:flex;flex-direction:column;gap:7px;padding:13px;border-radius:15px;background:var(--ix-panel);border:1px solid rgba(148,163,184,.14);color:var(--ix-gold)}.ix-opcard strong{color:#f8fafc;font-size:14px}.ix-opcard p{margin:0;font-size:11.5px;line-height:1.7;color:#94a3b8;flex:1}",
    ".ix-meta{display:flex;flex-wrap:wrap;gap:6px}.ix-meta span{display:flex;align-items:center;gap:4px;font-size:10.5px;color:#cbd5e1;background:rgba(8,14,26,.7);padding:3px 7px;border-radius:7px}.ix-meta .ix-ico{width:13px;height:13px;flex-basis:13px;color:var(--ix-gold)}",
    ".ix-busy{text-align:center;font-size:12px;color:#fde7b0;padding:9px;border-radius:10px;background:rgba(227,189,106,.08);border:1px solid var(--ix-line)}",
    ".ix-search{width:100%;box-sizing:border-box;font:inherit;font-size:13px;padding:10px 12px;border-radius:11px;border:1px solid rgba(148,163,184,.22);background:#070d18;color:#f1f5f9;outline:none}.ix-search:focus{border-color:var(--ix-gold)}",
    ".ix-picker{display:flex;flex-direction:column;gap:8px}.ix-rows{display:flex;flex-direction:column;gap:6px;max-height:300px;overflow:auto;overscroll-behavior:contain}",
    ".ix-row{display:flex;align-items:center;gap:10px;width:100%;padding:9px 10px;border-radius:12px;border:1px solid rgba(148,163,184,.12);background:rgba(8,14,26,.7);color:inherit;font:inherit;text-align:right;cursor:pointer}",
    ".ix-row.is-on{border-color:var(--ix-gold);background:rgba(227,189,106,.08)}.ix-row>img,.ix-target-head img,.ix-net>img,.ix-file>img{width:38px;height:26px;object-fit:cover;border-radius:4px;flex:0 0 38px;box-shadow:0 0 0 1px rgba(255,255,255,.12)}",
    ".ix-row-main{flex:1;min-width:0;display:flex;flex-direction:column;gap:3px}.ix-row-main strong{font-size:13px;color:#f1f5f9}.ix-row-main small{font-size:10.5px;color:#94a3b8}",
    ".ix-stack{display:flex;height:6px;border-radius:4px;overflow:hidden;background:rgba(148,163,184,.15)}.ix-stack.is-tall{height:14px;border-radius:7px}.ix-stack i{display:block;height:100%}",
    ".ix-target-head{display:flex;align-items:center;gap:11px}.ix-target-head img{width:52px;height:35px;flex-basis:52px}.ix-target-head div{display:flex;flex-direction:column;gap:2px}.ix-target-head small{font-size:10.5px;color:#94a3b8}.ix-target-head strong{font-size:16px;color:#f8fafc}",
    ".ix-parties{display:grid;grid-template-columns:1fr 1fr;gap:6px}.ix-party{display:flex;align-items:center;gap:7px;padding:8px 10px;border-radius:10px;background:rgba(8,14,26,.7)}.ix-party i{width:10px;height:10px;border-radius:3px;flex:0 0 10px}.ix-party span{flex:1;font-size:12px;color:#cbd5e1;display:flex;gap:4px;align-items:center;flex-wrap:wrap}.ix-party b{font-size:14px;color:#f8fafc}",
    ".ix-tag{font-style:normal;font-size:9.5px;padding:1px 6px;border-radius:6px;background:rgba(227,189,106,.15);color:#fde7b0}.ix-tag.is-bad{background:rgba(239,68,68,.15);color:#fca5a5}",
    ".ix-choices{display:grid;grid-template-columns:repeat(3,1fr);gap:7px}.ix-choice{font:inherit;display:flex;flex-direction:column;gap:3px;align-items:center;padding:11px 6px;border-radius:12px;border:1px solid rgba(148,163,184,.16);background:rgba(8,14,26,.7);color:#e2e8f0;cursor:pointer;border-top:3px solid var(--c)}",
    ".ix-choice strong{font-size:13px}.ix-choice small{font-size:10.5px;color:#94a3b8}.ix-choice.is-on{background:color-mix(in srgb,var(--c) 18%,#0a1220);border-color:var(--c)}.ix-choice:disabled{opacity:.4;cursor:not-allowed}",
    ".ix-launch{display:flex;gap:10px;flex-wrap:wrap}.ix-launch>div{flex:1;min-width:110px;display:flex;flex-direction:column;gap:5px;padding:9px 10px;border-radius:11px;background:rgba(8,14,26,.7)}.ix-launch small{font-size:10.5px;color:#94a3b8}.ix-launch b{font-size:14px;color:#f8fafc}",
    ".ix-step{display:flex;align-items:center;justify-content:space-between;gap:6px}.ix-step button{width:30px;height:30px;border-radius:9px;border:1px solid var(--ix-line);background:#111c30;color:#fde7b0;font-size:17px;cursor:pointer}.ix-step button:disabled{opacity:.35}.ix-step b{font-size:13px!important}",
    ".ix-net{display:flex;align-items:center;gap:10px;padding:10px;border-radius:12px;background:rgba(8,14,26,.7);border:1px solid rgba(148,163,184,.12)}.ix-net-main{flex:1;min-width:0;display:flex;flex-direction:column;gap:4px}.ix-net-main strong{font-size:12.5px;color:#f1f5f9}.ix-net-main strong em{font-style:normal;font-size:10.5px;padding:1px 7px;border-radius:6px;background:color-mix(in srgb,var(--c) 22%,transparent);color:#fff;margin-right:4px}.ix-net-main small{font-size:10.5px;color:#94a3b8}",
    ".ix-file{display:flex;align-items:center;gap:10px;width:100%;padding:11px;border-radius:12px;border:1px solid rgba(227,189,106,.18);background:linear-gradient(135deg,#1a170f,#0d0c09);font:inherit;color:inherit;text-align:right;cursor:pointer}.ix-file.is-alert{border-color:rgba(239,68,68,.35);background:linear-gradient(135deg,#1f0f10,#0d0909)}",
    ".ix-file>div{flex:1;min-width:0;display:flex;flex-direction:column;gap:2px}.ix-file small{font-size:10px;color:#a8a29e;font-family:inherit}.ix-file strong{font-size:12.5px;color:#f5f5f4}.ix-open{font-size:11px;color:var(--ix-gold)}",
    ".ix-log{display:flex;flex-direction:column;gap:3px;padding:10px;border-radius:11px;background:rgba(8,14,26,.7);border-right:3px solid rgba(227,189,106,.5)}.ix-log strong{font-size:12.5px;color:#f1f5f9}.ix-log span{font-size:11.5px;color:#cbd5e1;line-height:1.7}.ix-log small{font-size:10.5px;color:#94a3b8}",
    ".ix-band{display:inline-block;font-style:normal;font-size:9.5px;font-weight:700;padding:2px 7px;border-radius:6px;color:var(--c);background:color-mix(in srgb,var(--c) 14%,transparent);border:1px solid color-mix(in srgb,var(--c) 35%,transparent);white-space:nowrap;align-self:flex-start}",
    ".ix-row .ix-band{align-self:center}",
    ".ix-ci-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}.ix-ci-grid>div{padding:8px 9px;border-radius:10px;background:rgba(8,14,26,.7);display:flex;flex-direction:column;gap:2px;min-width:0}.ix-ci-grid small{font-size:10px;color:#94a3b8}.ix-ci-grid b{font-size:13px;color:#f8fafc;display:flex;gap:4px;align-items:center;flex-wrap:wrap}.ix-ci-grid .ix-count{min-width:0;font-size:11px}",
    ".ix-ci-effects{display:flex;flex-direction:column;gap:6px}.ix-ci-effects>div{padding:9px 11px;border-radius:11px;background:rgba(8,14,26,.7);border-right:3px solid #34d399;display:flex;flex-direction:column;gap:2px}.ix-ci-effects strong{font-size:12px;color:#f1f5f9}.ix-ci-effects span{font-size:11px;color:#94a3b8;line-height:1.7}",
    "@media (max-width:520px){.ix-hero-stats{grid-template-columns:1fr 1fr}.ix-grid2{grid-template-columns:1fr}.ix-perks{grid-template-columns:1fr 1fr}}"
  ].join("\n");
  document.head.appendChild(css);

  var tries = 0;
  (function install() {
    if (window.__bkIntelInstalled) return;
    if (typeof window.showManagementView === "function") {
      var orig = window.showManagementView;
      window.showManagementView = function () {
        var inIntel = g("managementSection", "") === "intelligence";
        // Don't wipe the page while the player is typing a country name.
        var a = document.activeElement;
        if (inIntel && a && a.classList && a.classList.contains("ix-search") && document.querySelector(".ix-root")) return;
        var rows = document.querySelector(".ix-rows"), rowsTop = rows ? rows.scrollTop : 0;
        var res = orig.apply(this, arguments);
        if (inIntel) {
          try { render(); var r2 = document.querySelector(".ix-rows"); if (r2) r2.scrollTop = rowsTop; } catch (e) { if (window.console) console.error("[bk-intel]", e); }
        }
        return res;
      };
      window.__bkIntelInstalled = true;
      return;
    }
    if (++tries < 200) setTimeout(install, 200);
  })();
})();

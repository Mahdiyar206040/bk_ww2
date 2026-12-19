/* BK trade: land / sea / air convoys between player countries. */
(function () {
  "use strict";
  var fa = new Intl.NumberFormat("fa-IR");
  function num(v) { return fa.format(Math.round(Number(v) || 0)); }
  function esc(v) { return (typeof escapeHtml === "function") ? escapeHtml(v) : String(v == null ? "" : v).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  var FLAG = (typeof FALLBACK_FLAG !== "undefined") ? FALLBACK_FLAG : "/static/flags/default.svg";
  var HERO = "https://commons.wikimedia.org/wiki/Special:FilePath/Statek_%22Morska_Wola%22_podczas_za%C5%82adunku_w_porcie_w_Gdyni_(1939).jpg?width=1100";
  var UNIT = { oil: "بشکه", food: "واحد", uranium: "کیلوگرم" };
  var ICON = {
    land: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="1" y="6" width="14" height="10" rx="1.5"/><path d="M15 9h4l3 3v4h-7z"/><circle cx="6" cy="18" r="2"/><circle cx="18" cy="18" r="2"/></svg>',
    sea: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M2 20c2 1 4 1 6 0s4-1 6 0 4 1 6 0"/><path d="M4 16 3 12h18l-2 4"/><path d="M7 12V7h6l2 5"/><path d="M10 7V3"/></svg>',
    air: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/></svg>',
    swap: '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M7 4 3 8l4 4"/><path d="M3 8h14"/><path d="m17 20 4-4-4-4"/><path d="M21 16H7"/></svg>'
  };
  var tab = "new";
  var draft = { partner: "", route: "", mode: "barter", give: { money: 0, resources: {}, equipment: {} }, take: { money: 0, resources: {}, equipment: {} }, note: "" };
  var partnerQuery = "";

  function T() { return (typeof S !== "undefined" && S && S.trade) || null; }
  function country(code) { return (typeof COUNTRIES !== "undefined" && COUNTRIES[code]) || {}; }
  function flag(code) { return esc(country(code).flag_url || FLAG); }
  function cname(code) { return esc(country(code).name_fa || code); }
  function resName(k) { var t = T(); return (t && t.resources && t.resources[k]) || k; }
  function unit(k) { return UNIT[k] || "تن"; }

  function bundleChips(b, manifest) {
    var out = [];
    if (b && b.money) out.push('<span class="bkt-chip is-money">' + num(b.money) + " دلار</span>");
    Object.keys((b && b.resources) || {}).forEach(function (k) { out.push('<span class="bkt-chip">' + num(b.resources[k]) + " " + unit(k) + " " + esc(resName(k)) + "</span>"); });
    Object.keys((b && b.equipment) || {}).forEach(function (k) { var m = (manifest || {})[k] || {}; out.push('<span class="bkt-chip is-eq">' + num(b.equipment[k]) + " × " + esc(m.name || k) + "</span>"); });
    return out.join("") || '<span class="bkt-chip is-empty">هیچ</span>';
  }
  function weightOf(side) {
    var t = T(); if (!t) return 0;
    var b = draft[side], pts = 0;
    Object.keys(b.resources).forEach(function (k) { pts += (t.resource_weight[k] || 1) * (Number(b.resources[k]) || 0); });
    var list = side === "give" ? (t.my_equipment || []) : (((t.partners || {})[draft.partner] || {}).equipment || []);
    Object.keys(b.equipment).forEach(function (k) { var it = list.find(function (x) { return x.id === k; }) || {}; pts += (t.equipment_weight[it.kind] || 4) * (Number(b.equipment[k]) || 0); });
    return pts;
  }
  function hasGoods(b) { return Object.keys(b.resources).some(function (k) { return b.resources[k] > 0; }) || Object.keys(b.equipment).some(function (k) { return b.equipment[k] > 0; }); }
  function fmtHours(h) { h = Number(h) || 0; var hh = Math.floor(h), mm = Math.round((h - hh) * 60); return (hh ? num(hh) + " ساعت" : "") + (hh && mm ? " و " : "") + (mm ? num(mm) + " دقیقه" : (hh ? "" : "کمتر از یک دقیقه")); }
  function left(ts) { var s = Math.max(0, Number(ts) - Math.floor(Date.now() / 1000)); var h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = s % 60; return (h ? num(h) + ":" : "") + String(m).padStart(2, "0").replace(/\d/g, function (d) { return "۰۱۲۳۴۵۶۷۸۹"[d]; }) + ":" + String(x).padStart(2, "0").replace(/\d/g, function (d) { return "۰۱۲۳۴۵۶۷۸۹"[d]; }); }

  /* ---------- views ---------- */
  function summaryStrip(t) {
    return '<div class="bkt-fleet">' + ["land", "sea", "air"].map(function (r) {
      var R = t.routes[r], busy = (t.busy || {})[r] || 0, blocked = r === "sea" && !t.coastal;
      return '<div class="bkt-fleet-item is-' + r + (blocked ? " is-blocked" : "") + '"><i>' + ICON[r] + '</i><span><small>کاروان ' + esc(R.fa) + "</small><strong>" + (blocked ? "بدون بندر" : num(R.slots - busy) + " از " + num(R.slots) + " آماده") + "</strong></span></div>";
    }).join("") + '</div><div class="bkt-bank ' + (t.has_bank ? "is-ok" : "is-off") + '">' + (t.has_bank ? "بانک ملی فعال است؛ معاملهٔ پولی برای شما باز است." : "بانک ملی ندارید؛ فقط معاملهٔ کالا در برابر کالا ممکن است. بانک را از «اقتصاد و رفاهیات» بسازید.") + "</div>";
  }
  function tabs(t) {
    var me = String((S.p || {}).c || "").toUpperCase();
    var inbox = t.trades.filter(function (x) { return x.status === "pending" && x.to_code === me; }).length;
    var moving = t.trades.filter(function (x) { return x.status === "in_transit" || x.status === "returning"; }).length;
    var items = [["new", "پیشنهاد جدید", 0], ["inbox", "پیشنهادها", inbox], ["moving", "محموله‌ها", moving], ["history", "تاریخچه", 0]];
    return '<div class="bkt-tabs" role="tablist">' + items.map(function (i) { return '<button type="button" role="tab" class="' + (tab === i[0] ? "is-active" : "") + '" onclick="bktTab(\'' + i[0] + '\')">' + i[1] + (i[2] ? "<b>" + num(i[2]) + "</b>" : "") + "</button>"; }).join("") + "</div>";
  }
  function partnerStep(t) {
    var codes = Object.keys(t.partners || {});
    if (!codes.length) return '<div class="bkt-empty"><strong>هنوز کشور دیگری فرمانروا ندارد</strong><span>وقتی بازیکنان دیگر کشور بگیرند، اینجا می‌توانید با آن‌ها تجارت کنید.</span></div>';
    var q = partnerQuery.trim().toLowerCase();
    var list = codes.filter(function (c) { var C = country(c); return !q || ((C.name_fa || "") + " " + (C.name_en || "") + " " + c).toLowerCase().indexOf(q) >= 0; })
      .sort(function (a, b) { return (country(a).name_fa || a).localeCompare(country(b).name_fa || b, "fa"); });
    return '<div class="bkt-step"><div class="bkt-step-head"><em>۱</em><strong>طرف معامله</strong>' + (draft.partner ? '<button type="button" class="bkt-link" onclick="bktPartner(\'\')">تغییر</button>' : "") + "</div>" +
      (draft.partner ? selectedPartner(t) :
        '<input class="bkt-search" type="search" placeholder="جست‌وجوی کشور" value="' + esc(partnerQuery) + '" oninput="bktQuery(this.value)"><div class="bkt-partners">' +
        list.map(function (c) { var P = t.partners[c]; return '<button type="button" class="bkt-partner" onclick="bktPartner(\'' + c + '\')"><img src="' + flag(c) + '" alt="" onerror="this.onerror=null;this.src=\'' + FLAG + '\'"><span><strong>' + cname(c) + "</strong><small>" + (P.has_bank ? "بانک دارد" : "بدون بانک") + " · " + ["land", "sea", "air"].filter(function (r) { return P.routes[r].available; }).map(function (r) { return t.routes[r].fa; }).join("، ") + "</small></span></button>"; }).join("") +
        (list.length ? "" : '<div class="bkt-empty-inline">کشوری با این نام پیدا نشد.</div>') + "</div>") + "</div>";
  }
  function selectedPartner(t) {
    var c = draft.partner, P = t.partners[c] || {};
    var ruler = ((S.active_countries || []).find(function (x) { return x.code === c; }) || {}).ruler || "";
    return '<div class="bkt-selected"><img src="' + flag(c) + '" alt=""><span><strong>' + cname(c) + "</strong><small>" + esc(ruler) + " · " + (P.has_bank ? "بانک ملی دارد" : "بانک ملی ندارد") + "</small></span></div>";
  }
  function routeStep(t) {
    if (!draft.partner) return "";
    var P = t.partners[draft.partner];
    return '<div class="bkt-step"><div class="bkt-step-head"><em>۲</em><strong>مسیر حمل</strong></div><div class="bkt-routes">' + ["land", "sea", "air"].map(function (r) {
      var R = t.routes[r], o = P.routes[r], busy = (t.busy || {})[r] || 0, full = busy >= R.slots;
      var dis = !o.available;
      return '<button type="button" class="bkt-route is-' + r + (draft.route === r ? " is-selected" : "") + (dis ? " is-disabled" : "") + '" ' + (dis ? "disabled" : "") + ' onclick="bktRoute(\'' + r + '\')"><i>' + ICON[r] + '</i><strong>' + esc(R.fa) + "</strong><small>" + esc(R.vehicle) + "</small>" +
        (dis ? '<em class="bkt-route-why">' + esc(o.reason) + "</em>" :
          '<dl><div><dt>زمان رسیدن</dt><dd>' + fmtHours(o.hours) + '</dd></div><div><dt>مسافت</dt><dd>' + num(o.distance_km) + ' کیلومتر</dd></div><div><dt>ظرفیت</dt><dd>' + num(R.capacity) + ' واحد بار</dd></div></dl>' + (full ? '<em class="bkt-route-why">همهٔ کاروان‌ها در مأموریت‌اند</em>' : "")) + "</button>";
    }).join("") + '</div><p class="bkt-hint">' + (draft.route ? esc(t.routes[draft.route].desc) : "مسیر را انتخاب کنید؛ هر مسیر سرعت، ظرفیت و کرایهٔ متفاوتی دارد.") + "</p></div>";
  }
  function modeStep(t) {
    if (!draft.partner || !draft.route) return "";
    var P = t.partners[draft.partner], bank = t.has_bank && P.has_bank;
    var why = !t.has_bank ? "شما بانک ملی ندارید" : (!P.has_bank ? "طرف مقابل بانک ملی ندارد" : "");
    var opts = [["barter", "کالا در برابر کالا", "منابع یا تجهیزات را مبادله کنید"], ["buy", "خرید با پول", "پول می‌پردازید و کالا می‌گیرید"], ["sell", "فروش در برابر پول", "کالا می‌فرستید و پول می‌گیرید"]];
    return '<div class="bkt-step"><div class="bkt-step-head"><em>۳</em><strong>نوع معامله</strong></div><div class="bkt-modes">' + opts.map(function (o) {
      var dis = o[0] !== "barter" && !bank;
      return '<button type="button" class="bkt-mode' + (draft.mode === o[0] ? " is-selected" : "") + '" ' + (dis ? "disabled" : "") + ' onclick="bktMode(\'' + o[0] + '\')"><strong>' + o[1] + "</strong><small>" + (dis ? why : o[2]) + "</small></button>";
    }).join("") + "</div></div>";
  }
  function goodsEditor(t, side) {
    var b = draft[side], rows = [];
    var mine = side === "give";
    var res = Object.keys(t.resources);
    var stock = function (k) { return k === "oil" || k === "food" ? Number(S.p[k]) || 0 : Number((S.p.materials || {})[k]) || 0; };
    res.forEach(function (k) {
      var have = mine ? stock(k) : null;
      if (mine && have <= 0 && !b.resources[k]) return;
      rows.push('<label class="bkt-row"><span><strong>' + esc(t.resources[k]) + "</strong><small>" + (mine ? "موجودی " + num(have) + " " + unit(k) : unit(k) + " · وزن " + num((t.resource_weight[k] || 1) * 100) + "٪") + '</small></span><input type="number" inputmode="numeric" min="0" ' + (mine ? 'max="' + have + '"' : "") + ' value="' + (b.resources[k] || "") + '" placeholder="۰" data-side="' + side + '" data-kind="resources" data-key="' + k + '" oninput="bktQty(this)"></label>');
    });
    var eq = mine ? (t.my_equipment || []) : (((t.partners || {})[draft.partner] || {}).equipment || []);
    var eqRows = eq.filter(function (it) { return draft.route === "sea" || it.kind !== "sea"; }).map(function (it) {
      return '<label class="bkt-row is-eq"><span><strong>' + esc(it.name) + "</strong><small>" + (mine ? "موجودی " + num(it.qty) + (it.foreign ? " · وارداتی" : "") : "موجود در انبار طرف مقابل") + '</small></span><input type="number" inputmode="numeric" min="0" ' + (mine ? 'max="' + it.qty + '"' : "") + ' value="' + (b.equipment[it.id] || "") + '" placeholder="۰" data-side="' + side + '" data-kind="equipment" data-key="' + esc(it.id) + '" oninput="bktQty(this)"></label>';
    });
    var money = (side === "give" && draft.mode === "buy") || (side === "take" && draft.mode === "sell");
    var goods = !money;
    var html = "";
    if (money) html += '<label class="bkt-row is-money"><span><strong>مبلغ معامله</strong><small>' + (mine ? "خزانه " + num(S.p.money) + " دلار · از بانک ملی پرداخت می‌شود" : "به خزانهٔ شما واریز می‌شود") + '</small></span><input type="number" inputmode="numeric" min="1000" step="1000" value="' + (b.money || "") + '" placeholder="۰" data-side="' + side + '" data-kind="money" data-key="money" oninput="bktQty(this)"></label>';
    if (goods) {
      html += rows.length ? '<div class="bkt-group-title">منابع</div>' + rows.join("") : (mine ? '<div class="bkt-empty-inline">منبعی در انبار ندارید.</div>' : "");
      html += eqRows.length ? '<div class="bkt-group-title">تجهیزات نظامی</div>' + eqRows.join("") : '<div class="bkt-empty-inline">' + (mine ? "تجهیزاتی در انبار ندارید." : "طرف مقابل تجهیزاتی در انبار ندارد.") + "</div>";
    }
    return html;
  }
  function cargoStep(t) {
    if (!draft.partner || !draft.route) return "";
    return '<div class="bkt-step"><div class="bkt-step-head"><em>۴</em><strong>محموله‌ها</strong></div><div class="bkt-sides">' +
      '<section class="bkt-side is-give"><header><img src="' + flag(String(S.p.c).toUpperCase()) + '" alt=""><span><small>شما می‌فرستید</small><strong>' + cname(String(S.p.c).toUpperCase()) + '</strong></span></header>' + goodsEditor(t, "give") + '<div class="bkt-load" id="bkt-load-give"></div></section>' +
      '<div class="bkt-swap">' + ICON.swap + "</div>" +
      '<section class="bkt-side is-take"><header><img src="' + flag(draft.partner) + '" alt=""><span><small>شما دریافت می‌کنید</small><strong>' + cname(draft.partner) + '</strong></span></header>' + goodsEditor(t, "take") + '<div class="bkt-load" id="bkt-load-take"></div></section>' +
      '</div><label class="bkt-note"><span>پیام همراه پیشنهاد (اختیاری)</span><input type="text" maxlength="140" value="' + esc(draft.note) + '" oninput="bktNote(this.value)" placeholder="مثلاً: پرداخت در ازای آهن برای کارخانه‌ها"></label><div id="bkt-summary"></div></div>';
  }
  function updateSummary() {
    var t = T(); if (!t || !draft.partner || !draft.route) return;
    var dossier = document.getElementById("player-command-dossier"); if (!dossier) return;
    var R = t.routes[draft.route], o = t.partners[draft.partner].routes[draft.route];
    ["give", "take"].forEach(function (side) {
      var el = dossier.querySelector("#bkt-load-" + side); if (!el) return;
      var w = weightOf(side), pct = Math.min(100, w / R.capacity * 100), over = w > R.capacity;
      var fee = hasGoods(draft[side]) ? Math.ceil(w * o.distance_km * R.fee_per_point_km) : 0;
      el.innerHTML = hasGoods(draft[side]) ? '<div class="bkt-load-bar' + (over ? " is-over" : "") + '"><i style="width:' + pct + '%"></i></div><small>' + num(w) + " از " + num(R.capacity) + " واحد بار · کرایه " + num(fee) + " دلار" + (side === "give" ? " (با شما)" : " (با طرف مقابل)") + "</small>" : "";
    });
    var el = dossier.querySelector("#bkt-summary"); if (!el) return;
    var myFee = hasGoods(draft.give) ? Math.ceil(weightOf("give") * o.distance_km * R.fee_per_point_km) : 0;
    var problems = [];
    if (!hasGoods(draft.give) && !hasGoods(draft.take)) problems.push("دست‌کم یک طرف باید کالا بفرستد.");
    if (draft.mode === "barter" && (!hasGoods(draft.give) || !hasGoods(draft.take))) problems.push("در معاملهٔ کالا به کالا هر دو طرف باید کالا بگذارند.");
    if (draft.mode === "buy" && (Number(draft.give.money) || 0) < 1000) problems.push("مبلغ پرداختی را وارد کنید (حداقل ۱٬۰۰۰ دلار).");
    if (draft.mode === "sell" && (Number(draft.take.money) || 0) < 1000) problems.push("مبلغ درخواستی را وارد کنید (حداقل ۱٬۰۰۰ دلار).");
    if (weightOf("give") > R.capacity || weightOf("take") > R.capacity) problems.push("حجم بار از ظرفیت یک کاروان بیشتر است؛ محموله را کوچک‌تر کنید یا مسیر دیگری بگیرید.");
    var eta = new Date(Date.now() + o.hours * 3600 * 1000);
    el.innerHTML = '<div class="bkt-summary"><div class="bkt-summary-grid"><div><small>زمان حمل پس از پذیرش</small><strong>' + fmtHours(o.hours) + '</strong></div><div><small>رسیدن تقریبی</small><strong>' + eta.toLocaleTimeString("fa-IR", { hour: "2-digit", minute: "2-digit" }) + '</strong></div><div><small>کرایهٔ شما</small><strong>' + num(myFee) + ' دلار</strong></div><div><small>بازگشت کاروان</small><strong>' + fmtHours(o.hours * 2) + "</strong></div></div>" +
      (problems.length ? '<ul class="bkt-problems">' + problems.map(function (p) { return "<li>" + p + "</li>"; }).join("") + "</ul>" : '<p class="bkt-hint">کالاها و پول هنگام پذیرش از انبار و خزانه برداشته و بارگیری می‌شوند و پس از رسیدن کاروان تحویل داده می‌شوند. پیشنهاد ۲۴ ساعت معتبر است.</p>') +
      '<button type="button" class="btn btn-gold bkt-submit" ' + (problems.length ? "disabled" : "") + ' onclick="bktSubmit()">ارسال پیشنهاد تجاری</button></div>';
  }
  function tradeCard(t, x, me) {
    var outgoing = x.from_code === me, other = outgoing ? x.to_code : x.from_code;
    var myGive = outgoing ? x.give : x.take, myTake = outgoing ? x.take : x.give, myFee = outgoing ? x.fee_from : x.fee_to;
    var R = t.routes[x.route] || {};
    var status = { pending: outgoing ? "در انتظار پاسخ" : "منتظر تصمیم شما", in_transit: "در راه", returning: "تحویل شد · کاروان در بازگشت", delivered: "تحویل شد", declined: "رد شد", cancelled: "لغو شد", expired: "منقضی شد" }[x.status] || x.status;
    var body = '<div class="bkt-deal"><div><small>شما می‌دهید</small>' + bundleChips(myGive, x.manifest) + '</div><div><small>شما می‌گیرید</small>' + bundleChips(myTake, x.manifest) + "</div></div>";
    var meta = '<div class="bkt-meta"><span>' + num(x.distance_km) + " کیلومتر</span><span>" + fmtHours(x.hours) + "</span><span>کرایهٔ شما " + num(myFee) + " دلار</span></div>";
    var foot = "";
    if (x.status === "pending") {
      foot = outgoing ? '<div class="bkt-actions"><span class="bkt-timer">انقضا <b data-bkt-until="' + x.expires_at + '">' + left(x.expires_at) + '</b></span><button type="button" class="btn btn-danger" onclick="bktDo(\'trade_cancel\',\'' + x.id + '\')">لغو پیشنهاد</button></div>'
        : '<div class="bkt-actions"><span class="bkt-timer">انقضا <b data-bkt-until="' + x.expires_at + '">' + left(x.expires_at) + '</b></span><button type="button" class="btn" onclick="bktDo(\'trade_decline\',\'' + x.id + '\')">رد</button><button type="button" class="btn btn-gold" onclick="bktDo(\'trade_accept\',\'' + x.id + '\')">پذیرش و بارگیری</button></div>';
    } else if (x.status === "in_transit" || x.status === "returning") {
      var a = Number(x.accepted_at), end = Number(x.status === "in_transit" ? x.arrive_at : x.return_at), start = x.status === "in_transit" ? a : Number(x.arrive_at);
      var pct = Math.max(0, Math.min(100, (Date.now() / 1000 - start) / Math.max(1, end - start) * 100));
      foot = '<div class="bkt-progress is-' + x.route + (x.status === "returning" ? " is-back" : "") + '"><div class="bkt-progress-track"><i style="width:' + pct + '%"></i><b style="right:' + pct + '%">' + ICON[x.route] + '</b></div><div class="bkt-progress-ends"><span>' + cname(x.from_code) + '</span><span>' + cname(x.to_code) + '</span></div><small>' + (x.status === "in_transit" ? "رسیدن محموله تا " : "بازگشت کاروان تا ") + '<b data-bkt-until="' + end + '">' + left(end) + "</b></small></div>";
    }
    return '<article class="bkt-card is-' + x.status + '"><header><img src="' + flag(other) + '" alt="" onerror="this.onerror=null;this.src=\'' + FLAG + '\'"><span><small>' + (outgoing ? "پیشنهاد شما به" : "پیشنهاد از") + "</small><strong>" + cname(other) + '</strong></span><em class="bkt-route-pill is-' + x.route + '">' + (ICON[x.route] || "") + esc(R.fa || x.route) + '</em></header><div class="bkt-status">' + status + "</div>" + body + (x.note ? '<p class="bkt-quote">«' + esc(x.note) + "»</p>" : "") + meta + foot + "</article>";
  }
  function listView(t, filter, empty) {
    var me = String((S.p || {}).c || "").toUpperCase();
    var items = t.trades.filter(filter);
    return items.length ? '<div class="bkt-list">' + items.map(function (x) { return tradeCard(t, x, me); }).join("") + "</div>" : '<div class="bkt-empty"><strong>' + empty[0] + "</strong><span>" + empty[1] + "</span></div>";
  }
  function pageHtml() {
    var t = T();
    if (!t) return '<div class="management-empty"><strong>اطلاعات تجارت هنوز دریافت نشده است.</strong></div>';
    var me = String((S.p || {}).c || "").toUpperCase(), body = "";
    if (tab === "new") body = partnerStep(t) + routeStep(t) + modeStep(t) + cargoStep(t);
    else if (tab === "inbox") body = '<div class="bkt-sub">دریافتی</div>' + listView(t, function (x) { return x.status === "pending" && x.to_code === me; }, ["پیشنهاد تازه‌ای ندارید", "پیشنهادهای تجاری کشورهای دیگر اینجا نمایش داده می‌شود."]) +
      '<div class="bkt-sub">ارسالی</div>' + listView(t, function (x) { return x.status === "pending" && x.from_code === me; }, ["پیشنهاد بازی ندارید", "از زبانهٔ «پیشنهاد جدید» معامله‌ای پیشنهاد دهید."]);
    else if (tab === "moving") body = listView(t, function (x) { return x.status === "in_transit" || x.status === "returning"; }, ["محموله‌ای در راه نیست", "پس از پذیرش هر معامله، کاروان‌ها اینجا با زمان رسیدن نمایش داده می‌شوند."]);
    else body = listView(t, function (x) { return ["delivered", "declined", "cancelled", "expired"].indexOf(x.status) >= 0; }, ["تاریخچه خالی است", "معامله‌های پایان‌یافته اینجا ثبت می‌شوند."]);
    return '<div class="bkt-root">' + summaryStrip(t) + tabs(t) + '<div class="bkt-body">' + body + "</div></div>";
  }
  function mount() { var d = document.getElementById("player-command-dossier"); return d ? d.querySelector("#bkt-mount") : null; }
  var wantPartner = "";
  function render() {
    var m = mount(); if (!m) return;
    var t = T();
    if (wantPartner && t && t.partners) { draft.partner = t.partners[wantPartner] ? wantPartner : ""; wantPartner = ""; }
    if (draft.partner && t && t.partners && !t.partners[draft.partner]) draft.partner = "";
    m.innerHTML = pageHtml(); updateSummary();
  }
  window.bktHero = HERO;
  window.bktRender = render;

  /* ---------- actions ---------- */
  function resetCargo() { draft.give = { money: 0, resources: {}, equipment: {} }; draft.take = { money: 0, resources: {}, equipment: {} }; }
  window.bktTab = function (x) { tab = x; render(); };
  window.bktQuery = function (v) { partnerQuery = v; var m = mount(); if (!m) return; var pos = v.length; render(); var i = m.querySelector(".bkt-search"); if (i) { i.focus(); try { i.setSelectionRange(pos, pos); } catch (e) {} } };
  window.bktPartner = function (c) { draft.partner = c; draft.route = ""; draft.mode = "barter"; resetCargo(); render(); };
  window.bktRoute = function (r) { draft.route = r; render(); };
  window.bktMode = function (m) { draft.mode = m; resetCargo(); render(); };
  window.bktNote = function (v) { draft.note = v; };
  window.bktQty = function (el) {
    var side = el.dataset.side, kind = el.dataset.kind, key = el.dataset.key, v = Math.max(0, Math.floor(Number(el.value) || 0));
    if (el.max && v > Number(el.max)) { v = Number(el.max); el.value = v; }
    if (kind === "money") draft[side].money = v; else { if (v) draft[side][kind][key] = v; else delete draft[side][kind][key]; }
    updateSummary();
  };
  window.bktSubmit = async function () {
    var payload = { target: draft.partner, route: draft.route, give: draft.give, take: draft.take, note: draft.note };
    var ok = await gameAction("trade_propose", payload);
    if (ok) { resetCargo(); draft.note = ""; tab = "inbox"; }
    render();
  };
  window.bktDo = async function (action, id) {
    if (action === "trade_accept" && !confirm("با پذیرش، کالاها و کرایهٔ حمل از انبار و خزانهٔ شما برداشته می‌شود و کاروان راه می‌افتد. ادامه می‌دهید؟")) return;
    if (action === "trade_cancel" && !confirm("این پیشنهاد لغو شود؟")) return;
    var ok = await gameAction(action, { trade_id: id });
    if (ok && action === "trade_accept") tab = "moving";
    render();
  };
  window.bktOpenWith = function (code) {
    wantPartner = String(code || "").toUpperCase(); draft.partner = "";
    draft.route = ""; draft.mode = "barter"; resetCargo(); tab = "new";
    if (typeof setLiveTab === "function") setLiveTab("manage");
    if (typeof setManagementSection === "function") setManagementSection("trade");
    setTimeout(function () { render(); var m = mount(); if (m) m.scrollIntoView({ behavior: "smooth", block: "start" }); }, 60);
  };
  setInterval(function () {
    document.querySelectorAll("[data-bkt-until]").forEach(function (el) { el.textContent = left(el.getAttribute("data-bkt-until")); });
  }, 1000);

  /* ---------- styles ---------- */
  var css = ".bkt-root input[type=number]{-moz-appearance:textfield}.bkt-root input[type=number]::-webkit-inner-spin-button,.bkt-root input[type=number]::-webkit-outer-spin-button{-webkit-appearance:none;margin:0}.bkt-root{display:flex;flex-direction:column;gap:12px;margin-top:12px}" +
    ".bkt-fleet{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}.bkt-fleet-item{display:flex;align-items:center;gap:8px;padding:10px;border-radius:12px;background:rgba(15,23,42,.72);border:1px solid rgba(148,163,184,.14)}.bkt-fleet-item i{display:grid;place-items:center;width:34px;height:34px;flex:0 0 34px;border-radius:10px;background:rgba(215,168,75,.12);color:#e8c77d}.bkt-fleet-item.is-sea i{background:rgba(56,189,248,.12);color:#7dd3fc}.bkt-fleet-item.is-air i{background:rgba(167,139,250,.14);color:#c4b5fd}.bkt-fleet-item span{display:flex;flex-direction:column;min-width:0}.bkt-fleet-item small{font-size:10px;color:#94a3b8;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.bkt-fleet-item strong{font-size:12px;color:#f1f5f9}.bkt-fleet-item.is-blocked{opacity:.55}" +
    "@media(max-width:480px){.bkt-fleet-item{flex-direction:column;text-align:center;padding:9px 6px}.bkt-fleet-item small{white-space:normal}}" +
    ".bkt-bank{font-size:11px;line-height:1.8;padding:8px 12px;border-radius:10px}.bkt-bank.is-ok{background:rgba(34,197,94,.08);color:#86efac;border:1px solid rgba(34,197,94,.2)}.bkt-bank.is-off{background:rgba(245,158,11,.08);color:#fcd34d;border:1px solid rgba(245,158,11,.22)}" +
    ".bkt-tabs{display:flex;gap:4px;padding:4px;border-radius:12px;background:#0a1220;box-shadow:0 6px 16px rgba(0,0,0,.35);border:1px solid rgba(148,163,184,.12);position:sticky;top:0;z-index:5}.bkt-tabs button{flex:1;appearance:none;border:0;background:transparent;color:#94a3b8;font:inherit;font-size:12px;padding:9px 4px;border-radius:9px;cursor:pointer;display:flex;align-items:center;justify-content:center;gap:5px}.bkt-tabs button.is-active{background:linear-gradient(180deg,rgba(215,168,75,.22),rgba(215,168,75,.1));color:#fde68a;box-shadow:inset 0 0 0 1px rgba(215,168,75,.35)}.bkt-tabs b{min-width:18px;height:18px;border-radius:9px;background:#d7a84b;color:#111827;font-size:10px;display:grid;place-items:center;padding:0 5px}" +
    ".bkt-body{display:flex;flex-direction:column;gap:12px}.bkt-step{padding:12px;border-radius:14px;background:linear-gradient(180deg,rgba(15,23,42,.85),rgba(15,23,42,.6));border:1px solid rgba(148,163,184,.13)}.bkt-step-head{display:flex;align-items:center;gap:8px;margin-bottom:10px}.bkt-step-head em{font-style:normal;width:22px;height:22px;border-radius:50%;display:grid;place-items:center;background:#d7a84b;color:#111827;font-size:11px;font-weight:700}.bkt-step-head strong{font-size:13px;color:#f8fafc;flex:1}.bkt-link{appearance:none;border:0;background:none;color:#e8c77d;font:inherit;font-size:11px;cursor:pointer;text-decoration:underline}" +
    ".bkt-search{width:100%;box-sizing:border-box;padding:10px 12px;border-radius:10px;border:1px solid rgba(148,163,184,.2);background:rgba(2,6,23,.6);color:#e2e8f0;font:inherit;font-size:12px;margin-bottom:8px}.bkt-partners{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px;max-height:320px;overflow:auto;overscroll-behavior:contain}.bkt-partner,.bkt-selected{appearance:none;display:flex;align-items:center;gap:8px;padding:8px;border-radius:10px;border:1px solid rgba(148,163,184,.14);background:rgba(2,6,23,.45);color:inherit;font:inherit;text-align:right;cursor:pointer;min-width:0}.bkt-partner:hover{border-color:rgba(215,168,75,.45)}.bkt-partner img,.bkt-selected img{width:34px;height:23px;object-fit:cover;border-radius:3px;flex:0 0 34px;box-shadow:0 0 0 1px rgba(255,255,255,.12)}.bkt-partner span,.bkt-selected span{display:flex;flex-direction:column;min-width:0}.bkt-partner strong,.bkt-selected strong{font-size:12px;color:#f1f5f9;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.bkt-partner small,.bkt-selected small{font-size:10px;color:#94a3b8;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.bkt-selected{cursor:default;background:rgba(215,168,75,.07);border-color:rgba(215,168,75,.3)}.bkt-selected img{width:44px;height:30px;flex-basis:44px}" +
    ".bkt-routes{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}.bkt-route{appearance:none;display:flex;flex-direction:column;align-items:center;gap:3px;padding:10px 6px;border-radius:12px;border:1px solid rgba(148,163,184,.16);background:rgba(2,6,23,.45);color:#e2e8f0;font:inherit;cursor:pointer;text-align:center}.bkt-route i{display:grid;place-items:center;width:38px;height:38px;border-radius:12px;background:rgba(215,168,75,.12);color:#e8c77d;margin-bottom:2px}.bkt-route.is-sea i{background:rgba(56,189,248,.12);color:#7dd3fc}.bkt-route.is-air i{background:rgba(167,139,250,.14);color:#c4b5fd}.bkt-route strong{font-size:12px}.bkt-route small{font-size:10px;color:#94a3b8}.bkt-route dl{margin:6px 0 0;display:flex;flex-direction:column;gap:3px;width:100%}.bkt-route dl div{display:flex;flex-direction:column;align-items:center;gap:0;font-size:9.5px;padding-top:3px;border-top:1px solid rgba(148,163,184,.08)}.bkt-route dt{color:#64748b}.bkt-route dd{margin:0;color:#cbd5e1}.bkt-route.is-selected{border-color:#d7a84b;background:rgba(215,168,75,.1);box-shadow:0 0 0 1px rgba(215,168,75,.35)}.bkt-route.is-disabled{opacity:.5;cursor:not-allowed}.bkt-route-why{font-style:normal;font-size:9.5px;line-height:1.6;color:#fca5a5;margin-top:4px}" +
    ".bkt-hint{margin:8px 0 0;font-size:10.5px;line-height:1.9;color:#94a3b8}.bkt-modes{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}.bkt-mode{appearance:none;padding:9px 6px;border-radius:10px;border:1px solid rgba(148,163,184,.16);background:rgba(2,6,23,.45);color:#e2e8f0;font:inherit;cursor:pointer;display:flex;flex-direction:column;gap:3px;text-align:center}.bkt-mode strong{font-size:11.5px}.bkt-mode small{font-size:9.5px;color:#94a3b8;line-height:1.6}.bkt-mode.is-selected{border-color:#d7a84b;background:rgba(215,168,75,.1)}.bkt-mode:disabled{opacity:.45;cursor:not-allowed}" +
    ".bkt-sides{display:grid;grid-template-columns:1fr;gap:8px}.bkt-swap{display:grid;place-items:center;color:#e8c77d;margin:-2px 0}.bkt-swap svg{transform:rotate(90deg)}.bkt-side{border-radius:12px;border:1px solid rgba(148,163,184,.14);background:rgba(2,6,23,.4);padding:10px}.bkt-side.is-give{border-color:rgba(248,113,113,.22)}.bkt-side.is-take{border-color:rgba(74,222,128,.22)}.bkt-side header{display:flex;align-items:center;gap:8px;margin-bottom:6px}.bkt-side header img{width:30px;height:20px;border-radius:3px;object-fit:cover}.bkt-side header span{display:flex;flex-direction:column}.bkt-side header small{font-size:10px;color:#94a3b8}.bkt-side header strong{font-size:12px;color:#f8fafc}.bkt-group-title{font-size:10px;color:#e8c77d;margin:8px 0 4px;letter-spacing:.2px}" +
    ".bkt-row{display:flex;align-items:center;gap:8px;padding:6px 0;border-top:1px solid rgba(148,163,184,.08)}.bkt-row span{flex:1;display:flex;flex-direction:column;min-width:0}.bkt-row strong{font-size:11.5px;color:#e2e8f0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.bkt-row small{font-size:9.5px;color:#64748b}.bkt-row input{width:92px;flex:0 0 92px;box-sizing:border-box;padding:7px 8px;border-radius:8px;border:1px solid rgba(148,163,184,.22);background:rgba(15,23,42,.9);color:#f8fafc;font:inherit;font-size:12px;text-align:center}.bkt-row input:focus{outline:none;border-color:#d7a84b}.bkt-row.is-money input{width:130px;flex-basis:130px}" +
    ".bkt-load{margin-top:6px}.bkt-load small{font-size:9.5px;color:#94a3b8}.bkt-load-bar{height:5px;border-radius:3px;background:rgba(148,163,184,.15);overflow:hidden;margin-bottom:4px}.bkt-load-bar i{display:block;height:100%;background:linear-gradient(90deg,#d7a84b,#fde68a)}.bkt-load-bar.is-over i{background:#ef4444}" +
    ".bkt-note{display:flex;flex-direction:column;gap:4px;margin-top:10px}.bkt-note span{font-size:10.5px;color:#94a3b8}.bkt-note input{padding:9px 10px;border-radius:9px;border:1px solid rgba(148,163,184,.2);background:rgba(2,6,23,.6);color:#e2e8f0;font:inherit;font-size:12px}" +
    ".bkt-summary{margin-top:10px;padding:10px;border-radius:12px;background:rgba(215,168,75,.06);border:1px solid rgba(215,168,75,.22)}.bkt-summary-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px}.bkt-summary-grid div{display:flex;flex-direction:column;gap:2px;padding:6px 8px;border-radius:8px;background:rgba(2,6,23,.4)}.bkt-summary-grid small{font-size:9.5px;color:#94a3b8}.bkt-summary-grid strong{font-size:12px;color:#fde68a}.bkt-problems{margin:8px 0 0;padding:0 16px 0 0;font-size:10.5px;line-height:1.9;color:#fca5a5}.bkt-submit{width:100%;margin-top:10px}.bkt-submit:disabled{opacity:.45}" +
    ".bkt-list{display:flex;flex-direction:column;gap:8px}.bkt-sub{font-size:11px;color:#e8c77d;margin:2px 2px -4px}.bkt-card{padding:12px;border-radius:14px;background:rgba(15,23,42,.8);border:1px solid rgba(148,163,184,.14)}.bkt-card.is-pending{border-color:rgba(215,168,75,.3)}.bkt-card header{display:flex;align-items:center;gap:8px}.bkt-card header img{width:38px;height:26px;border-radius:3px;object-fit:cover}.bkt-card header span{flex:1;display:flex;flex-direction:column;min-width:0}.bkt-card header small{font-size:10px;color:#94a3b8}.bkt-card header strong{font-size:13px;color:#f8fafc}.bkt-route-pill{font-style:normal;display:inline-flex;align-items:center;gap:4px;font-size:10px;padding:3px 8px;border-radius:999px;background:rgba(215,168,75,.12);color:#e8c77d}.bkt-route-pill svg{width:14px;height:14px}.bkt-route-pill.is-sea{background:rgba(56,189,248,.12);color:#7dd3fc}.bkt-route-pill.is-air{background:rgba(167,139,250,.14);color:#c4b5fd}.bkt-status{font-size:10.5px;color:#cbd5e1;margin:8px 0 6px}" +
    ".bkt-deal{display:grid;grid-template-columns:1fr 1fr;gap:8px}.bkt-deal>div{padding:8px;border-radius:10px;background:rgba(2,6,23,.45);display:flex;flex-wrap:wrap;gap:4px;align-content:flex-start}.bkt-deal small{width:100%;font-size:9.5px;color:#94a3b8}.bkt-chip{font-size:10.5px;padding:3px 7px;border-radius:6px;background:rgba(148,163,184,.12);color:#e2e8f0}.bkt-chip.is-money{background:rgba(34,197,94,.12);color:#86efac}.bkt-chip.is-eq{background:rgba(239,68,68,.1);color:#fca5a5}.bkt-chip.is-empty{color:#64748b}.bkt-quote{margin:8px 0 0;font-size:11px;color:#cbd5e1;line-height:1.8}.bkt-meta{display:flex;flex-wrap:wrap;gap:4px 10px;margin-top:8px;font-size:10px;color:#64748b}" +
    ".bkt-actions{display:flex;align-items:center;gap:6px;margin-top:10px}.bkt-actions .btn{padding:8px 12px;font-size:12px}.bkt-timer{flex:1;font-size:10px;color:#94a3b8}.bkt-timer b{color:#e2e8f0;font-weight:600}" +
    ".bkt-progress{margin-top:10px}.bkt-progress-track{position:relative;height:6px;border-radius:3px;background:rgba(148,163,184,.15);margin:14px 4px 6px}.bkt-progress-track i{position:absolute;inset-block:0;right:0;border-radius:3px;background:linear-gradient(270deg,#d7a84b,#fde68a)}.bkt-progress.is-sea .bkt-progress-track i{background:linear-gradient(270deg,#0ea5e9,#7dd3fc)}.bkt-progress.is-air .bkt-progress-track i{background:linear-gradient(270deg,#8b5cf6,#c4b5fd)}.bkt-progress.is-back .bkt-progress-track i{opacity:.45}.bkt-progress-track b{position:absolute;top:50%;transform:translate(50%,-50%) scaleX(-1);width:26px;height:26px;border-radius:50%;background:#0f172a;border:1px solid rgba(215,168,75,.5);display:grid;place-items:center;color:#fde68a}.bkt-progress-track b svg{width:15px;height:15px}.bkt-progress-ends{display:flex;justify-content:space-between;font-size:10px;color:#94a3b8}.bkt-progress small{display:block;margin-top:4px;font-size:10.5px;color:#cbd5e1}" +
    ".bkt-empty{padding:22px 14px;border-radius:14px;border:1px dashed rgba(148,163,184,.25);text-align:center;display:flex;flex-direction:column;gap:6px}.bkt-empty strong{font-size:12.5px;color:#e2e8f0}.bkt-empty span{font-size:11px;color:#94a3b8;line-height:1.8}.bkt-empty-inline{font-size:10.5px;color:#64748b;padding:6px 0}";
  var st = document.createElement("style"); st.id = "bk-trade-style"; st.textContent = css; document.head.appendChild(st);

  /* ---------- hook into the management view ---------- */
  function hook() {
    if (typeof window.showManagementView !== "function") return false;
    if (window.showManagementView.__bkt) return true;
    var orig = window.showManagementView;
    var wrapped = function () { var r = orig.apply(this, arguments); try { if (typeof managementSection !== "undefined" && managementSection === "trade") render(); } catch (e) { console.error("trade render", e); } return r; };
    wrapped.__bkt = true; Object.keys(orig).forEach(function (k) { wrapped[k] = orig[k]; });
    window.showManagementView = wrapped;
    try { showManagementView = wrapped; } catch (e) {}
    return true;
  }
  if (!hook()) document.addEventListener("DOMContentLoaded", hook);
})();

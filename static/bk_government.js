/* Burnt Kingdoms WW2 — دولت و حکومت: هیئت دولت، انتخابات، مجلس و سازوکار ویژهٔ هر نظام.
   صفحهٔ خانه فقط یک کارت خلاصه دارد؛ جزئیات در «مدیریت کشور › دولت و حکومت» است. */
(function () {
  "use strict";
  var openRole = null;
  var portraitCache = {};
  try { portraitCache = JSON.parse(localStorage.getItem("bkg_portraits") || "{}") || {}; } catch (e) { portraitCache = {}; }

  function esc(v) { return String(v == null ? "" : v).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function yr(n) { return new Intl.NumberFormat("fa-IR", { useGrouping: false }).format(Number(n) || 0); }
  function fa(n, d) { return new Intl.NumberFormat("fa-IR", { maximumFractionDigits: d == null ? 1 : d }).format(Number(n) || 0); }

  var EFFECT_UNITS = { income_pct: "٪", resource_pct: "٪", manpower_pct: "٪", research_pct: "٪", power_daily: "", satisfaction_daily: "" };
  var EFFECT_SHORT = { income_pct: "درآمد", resource_pct: "تولید معادن", power_daily: "قدرت سیاسی روزانه", satisfaction_daily: "رضایت روزانه", manpower_pct: "نیروی انسانی", research_pct: "سرعت پژوهش" };
  function effectChips(effects, cls) {
    var out = [];
    Object.keys(effects || {}).forEach(function (k) {
      var v = Number(effects[k]) || 0;
      if (!v || !EFFECT_SHORT[k]) return;
      out.push('<span class="bkg-chip ' + (v > 0 ? "is-good" : "is-bad") + " " + (cls || "") + '">' + (v > 0 ? "+" : "−") + fa(Math.abs(v)) + EFFECT_UNITS[k] + " " + EFFECT_SHORT[k] + "</span>");
    });
    return out.join("") || '<span class="bkg-chip">بدون اثر</span>';
  }

  function initials(name) {
    var parts = String(name || "").split(/\s+/).filter(Boolean);
    return (parts[0] || "?").charAt(0) + (parts[1] ? parts[1].charAt(0) : "");
  }
  function portrait(person, size) {
    var key = person.wiki || person.name_en || "";
    var cached = portraitCache[key];
    var inner = cached ? '<img src="' + esc(cached) + '" alt="" loading="lazy" onerror="this.remove()">' : "";
    var generic = person.historical === false;
    return '<span class="bkg-portrait' + (generic ? " is-generic" : "") + '" style="--s:' + (size || 54) + 'px" data-bkg-wiki="' + esc(generic ? "" : key) + '"><b>' + esc(initials(person.name_fa)) + "</b>" + (generic ? "" : inner) + "</span>";
  }
  var pending = {};
  function loadPortraits(root) {
    if (!root) return;
    root.querySelectorAll("[data-bkg-wiki]").forEach(function (el) {
      var key = el.getAttribute("data-bkg-wiki");
      if (!key || el.querySelector("img")) return;
      if (portraitCache[key] === "") return;
      if (portraitCache[key]) { el.insertAdjacentHTML("beforeend", '<img src="' + esc(portraitCache[key]) + '" alt="" onerror="this.remove()">'); return; }
      if (pending[key]) return;
      pending[key] = fetch("https://en.wikipedia.org/api/rest_v1/page/summary/" + encodeURIComponent(key.replace(/ /g, "_")))
        .then(function (r) { return r.ok ? r.json() : null; })
        .then(function (data) {
          var src = data && data.thumbnail && data.thumbnail.source || "";
          portraitCache[key] = src;
          try { localStorage.setItem("bkg_portraits", JSON.stringify(portraitCache)); } catch (e) {}
          if (src) document.querySelectorAll('[data-bkg-wiki="' + key.replace(/"/g, '\\"') + '"]').forEach(function (n) {
            if (!n.querySelector("img")) n.insertAdjacentHTML("beforeend", '<img src="' + esc(src) + '" alt="" onerror="this.remove()">');
          });
        })
        .catch(function () {});
    });
  }

  function cabinetHtml(gov) {
    var cab = gov.cabinet || {};
    var roles = cab.roles || [];
    var power = Number((S.p || {}).power) || 0;
    var now = Date.now() / 1000;
    var openRoleObj = null;
    var tiles = roles.map(function (role) {
      var current = (role.candidates || []).find(function (c) { return c.id === role.current; });
      var cooling = Number(role.ready_at || 0) > now;
      var isOpen = openRole === role.id;
      if (isOpen) openRoleObj = { role: role, current: current, cooling: cooling };
      var body = current
        ? portrait(current, 46) + '<div class="bkg-tile-text"><small>' + esc(role.fa) + "</small><strong>" + esc(current.name_fa) + '</strong><div class="bkg-chips">' + effectChips(current.effects) + "</div></div>"
        : '<span class="bkg-portrait is-empty" style="--s:46px"><b>+</b></span><div class="bkg-tile-text"><small>' + esc(role.fa) + "</small><strong>کرسی خالی</strong><em>" +
          (cooling ? "آماده از " + new Date(role.ready_at * 1000).toLocaleTimeString("fa-IR", { hour: "2-digit", minute: "2-digit" }) : esc(role.desc)) + "</em></div>";
      return '<button type="button" class="bkg-tile' + (current ? " is-filled" : "") + (isOpen ? " is-open" : "") + '" onclick="bkgToggleRole(\'' + role.id + '\')">' + body + "</button>";
    }).join("");
    var picker = "";
    if (openRoleObj) {
      var role = openRoleObj.role, current = openRoleObj.current, cooling = openRoleObj.cooling;
      picker = '<div class="bkg-picker"><div class="bkg-picker-head"><div><small>انتخاب برای کرسی</small><strong>' + esc(role.fa) + '</strong><em>' + esc(role.desc) + '</em></div><button type="button" class="bkg-x" onclick="bkgToggleRole(\'' + role.id + '\')">بستن</button></div>' +
        (role.candidates || []).map(function (c) {
          var active = c.id === role.current;
          var afford = power >= c.cost;
          return '<div class="bkg-cand' + (active ? " is-active" : "") + '">' + portrait(c, 42) +
            '<div class="bkg-cand-text"><strong>' + esc(c.name_fa) + (c.historical ? '<i class="bkg-hist">تاریخی</i>' : "") + "</strong><small>" + esc(c.title) + '</small><div class="bkg-chips">' + effectChips(c.effects) + "</div></div>" +
            (active ? '<span class="bkg-tag">در کابینه</span>' :
              '<button type="button" class="bkg-btn"' + (afford && !cooling ? "" : " disabled") + ' onclick="bkgAppoint(\'' + role.id + "','" + c.id + '\')">انتصاب<small>' + fa(c.cost, 0) + " قدرت</small></button>") + "</div>";
        }).join("") + (current ? '<button type="button" class="bkg-dismiss" onclick="bkgDismiss(\'' + role.id + '\')">برکناری ' + esc(current.name_fa) + " (کرسی ۶ ساعت قفل می‌شود)</button>" : "") + "</div>";
    }
    var filled = roles.filter(function (r) { return r.current; }).length;
    return '<section class="bkg-panel"><header class="bkg-head"><div><span class="bkg-kicker">' + fa(filled, 0) + " از " + fa(roles.length, 0) + ' کرسی پر است</span><h3>هیئت دولت</h3><p>روی هر کرسی بزنید و وزیر منصوب کنید؛ اثر وزیر هر روز اعمال می‌شود. با تغییر نظام حاکم کابینه منحل می‌شود.</p></div>' +
      '<div class="bkg-power"><small>قدرت سیاسی</small><strong>' + fa(power, 0) + "</strong></div></header>" +
      '<div class="bkg-tiles">' + tiles + "</div>" + picker + "</section>";
  }

  function regimeFa(t) { return { democracy: "دموکراسی", fascism: "فاشیسم", communism: "کمونیسم", monarchy: "پادشاهی" }[t] || "حکومت"; }

  function electionHtml(gov) {
    var el = gov.election || {};
    if (!el.enabled) return "";
    var rules = el.rules || {};
    var days = Math.max(0, Number(el.years_left || 0)) * 2;
    var daysToNext = S.game_year && S.game_year.days_to_next_year;
    var whenText = el.years_left <= 0 ? "رأی‌گیری در به‌روزرسانی بعدی" : "سال " + yr(el.next_year) + " · حدود " + fa(Math.max(1, days - 2 + (Number(daysToNext) || 2)), 0) + " روز دیگر";
    var now = Date.now() / 1000;
    var cooling = Number(el.campaign_ready_at || 0) > now;
    var power = Number((S.p || {}).power) || 0, money = Number((S.p || {}).money) || 0;
    var cands = (el.candidates || []).slice().sort(function (a, b) { return b.poll - a.poll; });
    var leader = cands[0] || {};
    var rows = cands.map(function (c) {
      var mine = el.endorsed === c.id;
      return '<div class="bkg-ballot' + (mine ? " is-mine" : "") + '">' + portrait(c, 52) +
        '<div class="bkg-ballot-text"><strong>' + esc(c.name_fa) + "</strong><small>" + esc(c.party_fa) + " · " + esc(c.platform_fa) + '</small><div class="bkg-poll"><i style="width:' + Math.max(2, Math.min(100, c.poll)) + '%"></i><b>' + fa(c.poll) + "٪</b></div>" +
        '<div class="bkg-programme">برنامه: ' + esc(c.programme) + '</div><div class="bkg-chips">' + effectChips(c.effects) + "</div>" + (c.campaign ? '<em class="bkg-camp">اثر کمپین: +' + fa(c.campaign) + "</em>" : "") + "</div>" +
        (mine ? '<span class="bkg-tag">مورد حمایت شما</span>' : '<button type="button" class="bkg-btn is-ghost" onclick="bkgEndorse(\'' + c.id + '\')">حمایت<small>' + (el.endorsed ? fa(rules.switch_power, 0) + " قدرت سیاسی" : "رایگان") + "</small></button>") + "</div>";
    }).join("");
    var m = el.mandate;
    var mandate = m ? '<div class="bkg-mandate"><span class="bkg-kicker">دولت منتخب از سال ' + yr(m.since_year) + "</span><div class=\"bkg-mandate-row\">" + portrait({ name_fa: m.name_fa, name_en: m.name_en, wiki: m.name_en, historical: m.historical !== false }, 48) + "<div><strong>" + esc(m.name_fa) + "</strong><small>" + esc(m.party_fa) + " · " + esc(m.programme) + '</small><div class="bkg-chips">' + effectChips(m.effects) + "</div></div></div></div>"
      : '<div class="bkg-mandate is-none">هنوز انتخاباتی برگزار نشده؛ برندهٔ اولین انتخابات برنامهٔ خود را تا انتخابات بعدی اجرا می‌کند.</div>';
    var last = el.last_result ? '<div class="bkg-last">نتیجهٔ انتخابات ' + yr(el.last_result.year) + ": پیروزی <b>" + esc(el.last_result.winner_fa) + "</b> (" + esc(el.last_result.party_fa) + ") با " + fa((el.last_result.votes || {})[el.last_result.winner_id]) + "٪ آرا" + (el.last_result.endorsed ? (el.last_result.endorsed_won ? " · نامزد شما پیروز شد (+۱۵ قدرت سیاسی، +۳ رضایت)" : " · نامزد شما شکست خورد (−۳ رضایت)") : "") + "</div>" : "";
    var campaignBtn = '<button type="button" class="bkg-btn is-wide"' + (el.endorsed && !cooling && power >= rules.campaign_power && money >= rules.campaign_money ? "" : " disabled") + ' onclick="bkgCampaign()">برگزاری کمپین انتخاباتی<small>' + fa(rules.campaign_power, 0) + " قدرت سیاسی + " + fa(rules.campaign_money, 0) + " دلار · +" + fa(rules.campaign_gain) + " امتیاز نظرسنجی" + "</small></button>";
    var campNote = !el.endorsed ? "برای کمپین ابتدا از یک نامزد حمایت کنید." : cooling ? "کمپین بعدی از ساعت " + new Date(el.campaign_ready_at * 1000).toLocaleTimeString("fa-IR", { hour: "2-digit", minute: "2-digit" }) + " آماده است." : "هر ۴ ساعت یک کمپین؛ سقف اثر کمپین برای هر نامزد " + fa(rules.campaign_cap, 0) + " امتیاز است.";
    return '<section class="bkg-panel bkg-election"><header class="bkg-head"><div><span class="bkg-kicker">انتخابات سراسری · هر ' + fa(rules.interval, 0) + " سال بازی</span><h3>انتخابات " + yr(el.next_year) + "</h3><p>نظرسنجی‌ها هر روز جابه‌جا می‌شوند و رضایت مردم روی شانس دولت فعلی اثر دارد. از نامزد دلخواه حمایت کنید و با کمپین شانس او را بالا ببرید؛ برنده برنامهٔ خود را تا انتخابات بعدی اجرا می‌کند.</p></div>" +
      '<div class="bkg-power"><small>زمان رأی‌گیری</small><strong class="bkg-when">' + esc(whenText) + "</strong></div></header>" + mandate +
      '<div class="bkg-poll-head"><span>آخرین نظرسنجی</span><span>پیشتاز: ' + esc(leader.name_fa || "-") + "</span></div>" + rows +
      '<div class="bkg-campaign">' + campaignBtn + "<small>" + esc(campNote) + "</small></div>" + last + "</section>";
  }


  // ---------------------------------------------------------------- congress
  var openBills = false;
  function arcPath(cx, cy, r0, r1, a0, a1) {
    function pt(r, a) { return [cx + r * Math.cos(a), cy - r * Math.sin(a)]; }
    var p0 = pt(r1, a0), p1 = pt(r1, a1), p2 = pt(r0, a1), p3 = pt(r0, a0), large = Math.abs(a1 - a0) > Math.PI ? 1 : 0;
    return "M" + p0.join(" ") + "A" + r1 + " " + r1 + " 0 " + large + " 0 " + p1.join(" ") + "L" + p2.join(" ") + "A" + r0 + " " + r0 + " 0 " + large + " 1 " + p3.join(" ") + "Z";
  }
  function hemicycle(c) {
    // Government benches on the right (HOI4 parliament view), opposition to the left.
    var order = c.factions.slice().sort(function (a, b) { return (b.ruling ? 1 : 0) - (a.ruling ? 1 : 0); });
    var a = 0, paths = "";
    order.forEach(function (f) {
      if (!f.seats) return;
      var span = Math.PI * f.seats / c.total;
      paths += '<path d="' + arcPath(110, 104, 52, 96, a, a + span) + '" fill="' + esc(f.color) + '" stroke="#0b1220" stroke-width="1.2"' + (f.ruling ? ' class="is-ruling"' : "") + '/>';
      a += span;
    });
    return '<svg class="bkc-hemi" viewBox="0 0 220 112" aria-hidden="true">' + paths +
      '<line x1="110" y1="2" x2="110" y2="58" stroke="#fde68a" stroke-width="1.6" stroke-dasharray="3 2"/>' +
      '<text x="110" y="92" text-anchor="middle" class="bkc-hemi-n">' + fa(c.total, 0) + '</text><text x="110" y="106" text-anchor="middle" class="bkc-hemi-s">کرسی</text></svg>';
  }
  function voteBar(yes, total, majority) {
    var pct = Math.max(0, Math.min(100, yes * 100 / total)), maj = majority * 100 / total;
    return '<div class="bkc-vote' + (yes >= majority ? " is-pass" : " is-fail") + '"><i style="width:' + pct.toFixed(1) + '%"></i><span style="right:' + maj.toFixed(1) + '%"></span>' +
      '<b>' + fa(yes, 0) + ' موافق از ' + fa(total, 0) + '</b></div>';
  }
  function chambersOf(c) {
    if (Array.isArray(c.chambers) && c.chambers.length) return c.chambers;
    return [{ id: "main", name_fa: c.name, total: c.total, majority: c.majority, factions: c.factions, ruling_seats: c.ruling_seats, power: "full" }];
  }
  function powerFa(p) { return p === "delay" ? "فقط حق تعویق" : "حق رد کامل"; }
  function congressHtml(gov) {
    var c = gov && gov.congress;
    if (!c || !c.enabled) return "";
    var now = Date.now() / 1000;
    var chambers = chambersOf(c);
    var two = chambers.length > 1;
    var chamberCards = chambers.map(function (ch) {
      return '<div class="bkc-ch"><div class="bkc-ch-head"><strong>' + esc(ch.name_fa) + '</strong><small>' + fa(ch.total, 0) + ' کرسی · نصاب ' + fa(ch.majority, 0) + (two ? " · " + powerFa(ch.power) : "") + '</small></div>' + hemicycle(ch) +
        '<div class="bkc-ch-foot"><span>کرسی دولت</span><b class="' + (ch.ruling_seats >= ch.majority ? "is-ok" : "is-low") + '">' + fa(ch.ruling_seats, 0) + "</b></div></div>";
    }).join("");
    var head = '<div class="bkc-fac-row bkc-fac-head"><span>فراکسیون</span>' + chambers.map(function (ch) { return "<b>" + esc(two ? ch.name_fa.replace(/^مجلس /, "") : "کرسی") + "</b>"; }).join("") + "</div>";
    var legend = head + chambers[0].factions.map(function (f) {
      var cols = chambers.map(function (ch) { var m = (ch.factions || []).filter(function (x) { return x.id === f.id; })[0]; return "<b>" + fa(m ? m.seats : 0, 0) + "</b>"; }).join("");
      return '<div class="bkc-fac-row' + (f.ruling ? " is-ruling" : "") + '"><span><i style="background:' + esc(f.color) + '"></i>' + esc(f.name_fa) + (f.ruling ? " <em>حاکم</em>" : "") + "</span>" + cols + "</div>";
    }).join("");
    // Blocs that only sit in an upper chamber.
    chambers.slice(1).forEach(function (ch) {
      (ch.factions || []).forEach(function (f) {
        if (chambers[0].factions.some(function (x) { return x.id === f.id; })) return;
        legend += '<div class="bkc-fac-row"><span><i style="background:' + esc(f.color) + '"></i>' + esc(f.name_fa) + "</span>" + chambers.map(function (x) { var m = (x.factions || []).filter(function (y) { return y.id === f.id; })[0]; return "<b>" + fa(m ? m.seats : 0, 0) + "</b>"; }).join("") + "</div>";
      });
    });
    var debate = "";
    if (c.debate) {
      var bill = c.bills.filter(function (b) { return b.id === c.debate.bill_id; })[0] || {};
      var lobbyLeft = c.rules.lobby_max - (c.debate.lobby || 0);
      var mins = Math.max(0, Math.round((c.debate.ends_at - now) / 60));
      var dch = (c.debate.chambers && c.debate.chambers.length) ? c.debate.chambers : [{ name_fa: c.name, total: c.debate.total, projected: c.debate.projected }];
      debate = '<div class="bkc-debate"><div class="bkc-debate-head"><span>' + (c.debate.delayed ? "بازگشت از " + esc(c.debate.delayed_by || "مجلس علیا") + " · رأی‌گیری دوم" : "در دست بررسی") + '</span><strong>' + esc(bill.name_fa || "") + '</strong><small>رأی‌گیری تا ' +
        (mins >= 60 ? fa(Math.floor(mins / 60), 0) + " ساعت و " : "") + fa(mins % 60, 0) + ' دقیقهٔ دیگر</small></div>' +
        dch.map(function (ch) { return '<div class="bkc-vrow"><small>' + esc(ch.name_fa) + "</small>" + voteBar(ch.projected, ch.total, Math.floor(ch.total / 2) + 1) + "</div>"; }).join("") +
        '<div class="bkc-row"><small>' + (two ? "لایحه باید در هر دو مجلس اکثریت بگیرد." : "") + ' نتیجهٔ واقعی ممکن است ±۳٪ جابه‌جا شود.</small>' +
        '<button class="bkg-btn" ' + (lobbyLeft > 0 ? "" : "disabled") + ' onclick="bkcLobby()">لابی<small>' + fa(c.rules.lobby_power, 0) + ' قدرت · +' + fa(c.rules.lobby_gain * 100, 0) + '٪ · ' + fa(Math.max(0, lobbyLeft), 0) + ' بار</small></button></div></div>';
    }
    var laws = (c.laws || []).length ? '<div class="bkc-laws">' + c.laws.map(function (l) {
      return '<div class="bkc-law"><div><strong>' + esc(l.name_fa) + '</strong><small>مصوب ' + yr(l.since_year) + " · معتبر تا " + yr(l.until_year) + '</small><div class="bkg-chips">' + effectChips(l.effects) + '</div></div>' +
        '<button class="bkg-btn is-ghost" onclick="bkcRepeal(\'' + esc(l.bill_id) + '\')">لغو</button></div>';
    }).join("") + "</div>" : '<div class="bkc-empty">هنوز قانونی در این دوره تصویب نشده است. حداکثر ' + fa(c.rules.max_laws, 0) + " قانون هم‌زمان فعال می‌ماند.</div>";
    var cooling = !c.debate && c.cooldown_until > now;
    var power = Number((S.p || {}).power || 0);
    var bills = c.bills.map(function (b) {
      var state = b.active ? '<span class="bkg-tag">فعال</span>' : b.locked ? '<span class="bkc-lock">از ' + yr(b.min_year) + "</span>" :
        '<button class="bkg-btn" ' + (c.debate || cooling || power < b.cost ? "disabled" : "") + ' onclick="bkcPropose(\'' + esc(b.id) + '\')">ارائه<small>' + fa(b.cost, 0) + " قدرت</small></button>";
      var bars = "";
      if (!b.locked && !b.active) {
        var per = (b.chambers && b.chambers.length) ? b.chambers : [{ name_fa: "", yes: b.projected_yes, total: c.total, majority: c.majority }];
        bars = per.map(function (ch) { return '<div class="bkc-vrow">' + (two ? "<small>" + esc(ch.name_fa) + "</small>" : "") + voteBar(ch.yes, ch.total, ch.majority) + "</div>"; }).join("");
      }
      return '<div class="bkc-bill' + (b.locked ? " is-locked" : "") + '"><div class="bkc-bill-top"><div class="bkc-bill-text"><strong>' + esc(b.name_fa) + '</strong><em class="bkc-en">' + esc(b.name_en) + '</em><small>' + esc(b.desc) + " · " + fa(b.years, 0) + ' سال بازی</small></div>' + state + "</div>" +
        '<div class="bkg-chips">' + effectChips(b.effects) + "</div>" + bars + "</div>";
    }).join("");
    var lr = c.last_result;
    var last = lr ? '<div class="bkg-last">آخرین رأی‌گیری: <b>' + esc(lr.name_fa) + "</b> " +
      ((lr.chambers && lr.chambers.length > 1) ? lr.chambers.map(function (v) { return esc(v.name_fa) + " " + fa(v.yes, 0) + "–" + fa(v.no, 0); }).join(" · ") : fa(lr.yes, 0) + " موافق و " + fa(lr.no, 0) + " مخالف") + " · " +
      (lr.passed ? '<b style="color:#86efac">تصویب شد</b>' : '<b style="color:#fca5a5">رد شد</b> (−' + fa(c.rules.fail_satisfaction, 0) + " رضایت)") + "</div>" : "";
    var coolNote = cooling ? '<div class="bkc-empty">لایحهٔ بعدی تا ' + fa(Math.ceil((c.cooldown_until - now) / 3600), 0) + " ساعت دیگر قابل ارائه است.</div>" : "";
    var intro = two
      ? "این پارلمان " + fa(chambers.length, 0) + " مجلس دارد. لایحه باید در هر مجلسی که «حق رد کامل» دارد اکثریت بگیرد؛ مجلسی با «حق تعویق» فقط یک بار لایحه را " + fa(c.rules.debate_hours, 0) + " ساعت عقب می‌اندازد. ترکیب مجلس علیا محافظه‌کارتر از مجلس نمایندگان است."
      : "کرسی‌ها از محبوبیت احزاب و نتیجهٔ آخرین انتخابات ساخته می‌شوند. لایحه پیشنهاد کنید، در " + fa(c.rules.debate_hours, 0) + " ساعت بحث با لابی رأی جمع کنید و با اکثریت قانون را تصویب کنید.";
    return '<section class="bkg-panel bkc-panel"><header class="bkg-head"><div><span class="bkg-kicker">' + (two ? "پارلمان دومجلسی" : "پارلمان تک‌مجلسی") + "</span><h3>" + esc(c.name) + "</h3><p>" + intro + "</p></div></header>" +
      '<div class="bkc-chs' + (two ? " is-two" : "") + '">' + chamberCards + "</div>" + '<div class="bkc-legend">' + legend + "</div>" + debate +
      '<div class="bkg-poll-head"><span>قوانین فعال</span><span>' + fa((c.laws || []).length, 0) + " از " + fa(c.rules.max_laws, 0) + "</span></div>" + laws + coolNote +
      '<button class="bkc-toggle" onclick="bkcToggleBills()">' + (openBills ? "بستن فهرست لوایح" : "فهرست لوایح قابل ارائه (" + fa(c.bills.length, 0) + ")") + "</button>" +
      (openBills ? '<div class="bkc-bills">' + bills + "</div>" : "") + last + "</section>";
  }
  window.bkcToggleBills = function () { openBills = !openBills; renderMount(); };
  window.bkcPropose = async function (id) { if (!confirm("این لایحه به پارلمان فرستاده شود؟ قدرت سیاسی آن کسر می‌شود و اگر رد شود رضایت عمومی کم می‌شود.")) return; await gameAction("congress_propose", { bill_id: id }); rerender(); };
  window.bkcLobby = async function () { await gameAction("congress_lobby", {}); rerender(); };
  window.bkcRepeal = async function (id) { if (!confirm("این قانون لغو شود؟")) return; await gameAction("congress_repeal", { bill_id: id }); rerender(); };

  // ---------------------------------------------------------------- regime mechanics
  function meter(value, label, tiers) {
    var v = Math.max(0, Math.min(100, Number(value) || 0));
    var marks = (tiers || []).map(function (t) { return '<span style="right:' + t + '%"></span>'; }).join("");
    var tone = v >= 70 ? "is-high" : v >= 40 ? "is-mid" : v >= 25 ? "is-low" : "is-crit";
    return '<div class="bkr-meter ' + tone + '"><div class="bkr-meter-top"><span>' + esc(label) + "</span><b>" + fa(v, 0) + ' <small>از ۱۰۰</small></b></div><div class="bkr-bar"><i style="width:' + v + '%"></i>' + marks + "</div></div>";
  }
  function cdLeft(rg, key) {
    var until = Number((rg.cooldowns || {})[key] || 0), now = Date.now() / 1000;
    if (until <= now) return "";
    var m = Math.ceil((until - now) / 60);
    return (m >= 60 ? fa(Math.floor(m / 60), 0) + " ساعت " : "") + fa(m % 60, 0) + " دقیقه";
  }
  function rulesList(rg) { return '<ul class="bkr-rules">' + (rg.rules || []).map(function (r) { return "<li>" + esc(r) + "</li>"; }).join("") + "</ul>"; }
  function actBtn(label, sub, onclick, disabled, cd) {
    return '<button type="button" class="bkr-act"' + (disabled || cd ? " disabled" : "") + ' onclick="' + onclick + '"><strong>' + esc(label) + "</strong><small>" + (cd ? "آماده تا " + cd : sub) + "</small></button>";
  }
  function fascismHtml(rg) {
    var power = Number((S.p || {}).power) || 0, money = Number((S.p || {}).money) || 0, now = Date.now() / 1000;
    var acts = (rg.actions || []).map(function (a) {
      var sub = fa(a.power, 0) + " قدرت" + (a.money ? " + " + fa(a.money, 0) + "$" : "") + " · +" + fa(a.authority, 0) + " اقتدار" + (a.satisfaction ? " · " + (a.satisfaction > 0 ? "+" : "−") + fa(Math.abs(a.satisfaction), 0) + " رضایت" : "");
      return '<div class="bkr-card"><div><strong>' + esc(a.fa) + "</strong><small>" + esc(a.desc) + "</small></div>" + actBtn("اجرا", sub, "bkrAct('act','" + a.id + "')", power < a.power || money < a.money, cdLeft(rg, a.id)) + "</div>";
    }).join("");
    var running = rg.campaign;
    var camps = (rg.campaigns || []).map(function (c) {
      var on = running && running.id === c.id;
      var left = on ? Math.max(0, Math.ceil((running.until - now) / 3600)) : 0;
      return '<div class="bkr-card' + (on ? " is-on" : "") + '"><div><strong>' + esc(c.fa) + "</strong><small>" + esc(c.desc) + '</small><div class="bkg-chips">' + effectChips(c.effects) + "</div></div>" +
        (on ? '<span class="bkg-tag">در جریان · ' + fa(left, 0) + " ساعت</span>" : actBtn("آغاز", fa(c.authority, 0) + " اقتدار", "bkrAct('campaign','" + c.id + "')", !!running || rg.authority < c.authority, "")) + "</div>";
    }).join("");
    return meter(rg.authority, "اقتدار پیشوا", [25, 40, 70]) + '<p class="bkr-note">کاهش روزانه: ' + fa(rg.decay, 0) + " واحد در هر تسویهٔ نیمه‌شب</p>" +
      '<h4 class="bkr-h">اقدامات حزب</h4><div class="bkr-grid">' + acts + "</div>" +
      '<h4 class="bkr-h">کارزارهای ملی <small>هر کارزار ' + fa(rg.campaign_days, 0) + " روز · یکی در هر زمان</small></h4><div class=\"bkr-grid\">" + camps + "</div>";
  }
  function communismHtml(rg) {
    var power = Number((S.p || {}).power) || 0;
    var plan = rg.plan, out = meter(rg.unity, "وحدت حزب", [30, 70]) + '<p class="bkr-note">کاهش روزانه: ' + fa(rg.decay, 1) + " واحد · برنامه‌های تکمیل‌شده: " + fa(rg.plans_done, 0) + "</p>";
    if (plan) {
      var meta = (rg.plans || []).filter(function (p) { return p.id === plan.id; })[0] || {};
      var amb = (rg.ambitions || []).filter(function (a) { return a.id === plan.ambition; })[0] || {};
      var pct = Math.max(0, Math.min(100, plan.target ? plan.progress * 100 / plan.target : 0));
      out += '<div class="bkr-plan"><div class="bkr-plan-head"><span>برنامهٔ در حال اجرا · ' + esc(amb.fa || "") + "</span><strong>" + esc(meta.fa || "") + "</strong><small>روز " + fa(plan.days, 0) + " از " + fa(rg.plan_days, 0) + '</small></div><div class="bkr-bar is-plan"><i style="width:' + pct.toFixed(1) + '%"></i></div>' +
        '<div class="bkr-plan-foot"><span>تولید: ' + fa(plan.progress, 0) + "</span><span>هدف: " + fa(plan.target, 0) + '</span></div><div class="bkg-chips">' + effectChips(meta.effects) + "</div></div>";
    } else {
      var sel = window.bkrAmbition || "standard";
      out += '<h4 class="bkr-h">انتخاب برنامهٔ پنج‌ساله <small>' + fa(rg.plan_power, 0) + " قدرت سیاسی · " + fa(rg.plan_days, 0) + " تسویهٔ روزانه</small></h4>" +
        '<div class="bkr-seg">' + (rg.ambitions || []).map(function (a) { return '<button type="button" class="' + (a.id === sel ? "is-on" : "") + '" onclick="bkrSetAmbition(\'' + a.id + '\')">' + esc(a.fa) + "<small>هدف " + fa(a.target_pct, 0) + "٪ · پاداش ×" + fa(a.reward_mult, 0) + "</small></button>"; }).join("") + "</div>" +
        '<div class="bkr-grid">' + (rg.plans || []).map(function (p) {
          return '<div class="bkr-card"><div><strong>' + esc(p.fa) + "</strong><small>" + esc(p.desc) + '</small><div class="bkg-chips">' + effectChips(p.effects) + '</div><em class="bkr-target">هدف: ' + fa((p.targets || {})[sel], 0) + " (تولید روزانهٔ فعلی " + fa(p.baseline, 0) + ")</em></div>" +
            actBtn("آغاز", fa(rg.plan_power, 0) + " قدرت", "bkrAct('plan','" + p.id + "')", power < rg.plan_power, "") + "</div>";
        }).join("") + "</div>";
    }
    if (rg.last_plan) {
      var lp = rg.last_plan;
      out += '<div class="bkg-last">آخرین برنامه: <b>' + esc(lp.fa) + "</b> · " + fa(lp.progress, 0) + " از " + fa(lp.target, 0) + " · " + (lp.success ? '<b style="color:#86efac">تحقق یافت</b>' : '<b style="color:#fca5a5">شکست خورد</b>') + "</div>";
    }
    out += '<h4 class="bkr-h">اقدامات حزب</h4><div class="bkr-grid">' + (rg.actions || []).map(function (a) {
      var sub = fa(a.power, 0) + " قدرت · +" + fa(a.unity, 0) + " وحدت" + (a.satisfaction ? " · −" + fa(Math.abs(a.satisfaction), 0) + " رضایت" : "");
      return '<div class="bkr-card"><div><strong>' + esc(a.fa) + "</strong><small>" + esc(a.desc) + "</small></div>" + actBtn("اجرا", sub, "bkrAct('act','" + a.id + "')", power < a.power, cdLeft(rg, a.id)) + "</div>";
    }).join("") + "</div>";
    return out;
  }
  function monarchyHtml(rg) {
    var power = Number((S.p || {}).power) || 0, money = Number((S.p || {}).money) || 0;
    var fv = rg.favour || {}, cel = rg.celebration || {};
    var estates = (rg.estates || []).map(function (e) {
      var tone = e.loyalty >= 65 ? "is-high" : e.loyalty >= 25 ? "is-mid" : "is-crit";
      var status = e.loyalty >= 65 ? '<div class="bkg-chips">' + effectChips(e.bonus) + "</div>" : e.loyalty < 25 ? '<div class="bkg-chips">' + effectChips(e.penalty) + "</div>" : '<div class="bkg-chips"><span class="bkg-chip">بی‌طرف · پاداش از ۶۵</span></div>';
      return '<div class="bkr-estate ' + tone + '"><div class="bkr-estate-top"><strong>' + esc(e.fa) + "</strong><b>" + fa(e.loyalty, 0) + '</b></div><div class="bkr-bar"><i style="width:' + Math.max(0, Math.min(100, e.loyalty)) + '%"></i><span style="right:25%"></span><span style="right:65%"></span></div>' + status +
        '<small class="bkr-rival">رقیب: ' + esc(e.rival_fa) + " (−" + fa(fv.rival_loss, 0) + ")</small>" +
        actBtn("اعطای امتیاز", fa(fv.power, 0) + " قدرت · +" + fa(fv.gain, 0) + " وفاداری", "bkrAct('favour','" + e.id + "')", power < fv.power, cdLeft(rg, "favour_" + e.id)) + "</div>";
    }).join("");
    return meter(rg.legitimacy, "مشروعیت سلطنت (میانگین وفاداری)", [70]) + '<p class="bkr-note">وفاداری هر طبقه روزانه ' + fa(rg.decay, 0) + " واحد کم می‌شود.</p>" +
      '<div class="bkr-estates">' + estates + "</div>" +
      '<div class="bkr-card is-wide"><div><strong>جشن سلطنتی</strong><small>سالگرد تاج‌گذاری با رژه، بخشش زندانیان و جشن عمومی. +' + fa(cel.gain, 0) + " وفاداری همهٔ طبقات و +" + fa(cel.satisfaction, 0) + " رضایت.</small></div>" +
      actBtn("برگزاری", fa(cel.power, 0) + " قدرت + " + fa(cel.money, 0) + "$", "bkrAct('celebration','')", power < cel.power || money < cel.money, cdLeft(rg, "celebration")) + "</div>";
  }
  function regimeHtml(gov) {
    var rg = gov && gov.regime;
    if (!rg || !rg.enabled) return "";
    var body = rg.type === "fascism" ? fascismHtml(rg) : rg.type === "communism" ? communismHtml(rg) : monarchyHtml(rg);
    return '<section class="bkg-panel bkr-panel bkr-' + esc(rg.type) + '"><header class="bkg-head"><div><span class="bkg-kicker">' + esc(rg.en || "") + " · ویژهٔ " + esc(regimeFa(rg.type)) + "</span><h3>" + esc(rg.title) + "</h3><p>" + esc(rg.summary) + "</p></div>" +
      '<div class="bkg-power"><small>قدرت سیاسی</small><strong>' + fa((S.p || {}).power, 0) + "</strong></div></header>" +
      '<div class="bkg-total"><span>اثر فعلی</span><div class="bkg-chips">' + effectChips(rg.effects) + "</div></div>" + body +
      '<details class="bkr-help"><summary>قواعد این سازوکار</summary>' + rulesList(rg) + "</details></section>";
  }
  window.bkrSetAmbition = function (a) { window.bkrAmbition = a; renderMount(); };
  window.bkrAct = async function (op, id) {
    var payload = { op: op, id: id };
    if (op === "plan") payload.ambition = window.bkrAmbition || "standard";
    if (op === "act" && id === "purge" && !confirm("پاکسازی رضایت عمومی را کاهش می‌دهد. ادامه می‌دهید؟")) return;
    await gameAction("regime_action", payload);
  };

  // ---------------------------------------------------------------- government page (management) + home summary
  var govTab = null;
  var REG_COLOR = { democracy: "#3b82f6", fascism: "#a855f7", communism: "#ef4444", monarchy: "#14b8a6" };
  var FEATURES = [
    { id: "cabinet", fa: "هیئت دولت", who: "all", desc: "انتصاب وزیران و مشاوران با اثر دائمی" },
    { id: "election", fa: "انتخابات سراسری", who: "democracy", desc: "نامزدها، نظرسنجی و کمپین انتخاباتی" },
    { id: "congress", fa: "مجلس و قانون‌گذاری", who: "democracy", desc: "فراکسیون‌ها، لوایح و رأی‌گیری" },
    { id: "regime", fa: "اقتدار پیشوا", who: "fascism", desc: "بسیج ملی، کارزارها و اقتدار" },
    { id: "regime", fa: "برنامهٔ پنج‌ساله", who: "communism", desc: "اهداف تولید و وحدت حزب" },
    { id: "regime", fa: "دربار سلطنتی", who: "monarchy", desc: "وفاداری طبقات و مشروعیت سلطنت" }
  ];
  function whoFa(w) { return w === "all" ? "همهٔ حکومت‌ها" : "فقط " + regimeFa(w); }
  function tabsFor(gov) {
    var t = [];
    if (gov.type === "democracy") {
      if (gov.election && gov.election.enabled) t.push(["election", "انتخابات", "دموکراسی"]);
      if (gov.congress && gov.congress.enabled) t.push(["congress", "مجلس", "دموکراسی"]);
    } else if (gov.regime && gov.regime.enabled) t.push(["regime", gov.regime.title, regimeFa(gov.type)]);
    t.push(["cabinet", "هیئت دولت", "همهٔ حکومت‌ها"]);
    return t;
  }
  function bannerHtml(gov) {
    var code = String((S.p || {}).c || "").toUpperCase();
    var C = (typeof COUNTRIES !== "undefined" && COUNTRIES[code]) || {};
    var color = REG_COLOR[gov.type] || "#60a5fa";
    var cab = gov.cabinet || {}, roles = cab.roles || [];
    var filled = roles.filter(function (r) { return r.current; }).length;
    var stats = [["قدرت سیاسی", fa((S.p || {}).power, 0)], ["رضایت عمومی", fa((S.p || {}).satisfaction, 0) + "٪"], ["کرسی‌های دولت", fa(filled, 0) + "/" + fa(roles.length, 0)]];
    if (gov.type === "democracy" && gov.election && gov.election.enabled) stats.push(["انتخابات بعدی", "سال " + yr(gov.election.next_year)]);
    var rg = gov.regime || {};
    if (gov.type === "fascism" && rg.enabled) stats.push(["اقتدار", fa(rg.authority, 0) + "/۱۰۰"]);
    if (gov.type === "communism" && rg.enabled) stats.push(["وحدت حزب", fa(rg.unity, 0) + "/۱۰۰"]);
    if (gov.type === "monarchy" && rg.enabled) stats.push(["مشروعیت", fa(rg.legitimacy, 0) + "/۱۰۰"]);
    var features = FEATURES.filter(function (f) { return f.who === "all" || f.who === gov.type; }).concat(FEATURES.filter(function (f) { return f.who !== "all" && f.who !== gov.type; }));
    var fmap = features.map(function (f) {
      var on = f.who === "all" || f.who === gov.type;
      return '<li class="' + (on ? "is-on" : "is-off") + '"><i style="--c:' + (REG_COLOR[f.who] || "#f59e0b") + '"></i><span><strong>' + esc(f.fa) + "</strong><small>" + esc(f.desc) + '</small></span><em>' + esc(whoFa(f.who)) + "</em></li>";
    }).join("");
    return '<section class="bkg-banner" style="--rc:' + color + '"><div class="bkg-banner-top"><img src="' + esc(C.flag_url || "") + '" alt="" onerror="this.style.visibility=\'hidden\'"><div><small>' + esc(regimeFa(gov.type)) + "</small><strong>" + esc(C.name_fa || code) + "</strong><span>" + esc(C.regime_fa || "") + '</span></div></div><div class="bkg-banner-stats">' +
      stats.map(function (x) { return "<div><small>" + esc(x[0]) + "</small><b>" + esc(x[1]) + "</b></div>"; }).join("") + '</div><div class="bkg-total is-banner"><span>اثر کل دولت</span><div class="bkg-chips">' + effectChips(cab.effects || {}) + "</div></div>" +
      '<details class="bkg-features"><summary>سازوکارهای حکومت و اینکه برای کدام نظام‌اند</summary><ul>' + fmap + '</ul><p>با انقلاب و تغییر نظام حاکم، سازوکارهای ویژهٔ نظام جدید جایگزین می‌شوند؛ هیئت دولت در همهٔ نظام‌ها باقی می‌ماند.</p></details></section>';
  }
  function pageHtml(gov) {
    var tabs = tabsFor(gov);
    if (!govTab || !tabs.some(function (t) { return t[0] === govTab; })) govTab = tabs[0][0];
    var bar = '<div class="bkg-tabs" role="tablist">' + tabs.map(function (t) { return '<button type="button" role="tab" class="' + (t[0] === govTab ? "is-on" : "") + '" onclick="bkgTab(\'' + t[0] + '\')"><span>' + esc(t[1]) + "</span><small>" + esc(t[2]) + "</small></button>"; }).join("") + "</div>";
    var body = govTab === "election" ? electionHtml(gov) : govTab === "congress" ? congressHtml(gov) : govTab === "regime" ? regimeHtml(gov) : cabinetHtml(gov);
    var only = govTab === "cabinet" ? "در همهٔ حکومت‌ها فعال است" : "فقط در حکومت " + regimeFa(gov.type === "democracy" ? "democracy" : gov.type) + " فعال است";
    return '<div class="bkg-root" style="--rc:' + (REG_COLOR[gov.type] || "#60a5fa") + '">' + bannerHtml(gov) + bar + '<div class="bkg-scope"><i></i>' + esc(only) + "</div>" + body + "</div>";
  }
  function summaryHtml(gov) {
    var cab = gov.cabinet || {}, roles = cab.roles || [];
    var filled = roles.filter(function (r) { return r.current; }).length;
    var stats = [["هیئت دولت", fa(filled, 0) + " از " + fa(roles.length, 0) + " کرسی"]];
    if (gov.type === "democracy") {
      var el = gov.election || {}, c = gov.congress || {};
      if (el.enabled) stats.push(["انتخابات بعدی", "سال " + yr(el.next_year)]);
      if (c.enabled) {
        var chs = chambersOf(c);
        stats.push(["کرسی دولت", chs.map(function (ch) { return fa(ch.ruling_seats, 0) + "/" + fa(ch.total, 0); }).join(" · ")]);
      }
    } else if (gov.regime && gov.regime.enabled) {
      var rg = gov.regime;
      if (rg.type === "fascism") stats.push(["اقتدار پیشوا", fa(rg.authority, 0) + " از ۱۰۰"]);
      if (rg.type === "communism") stats.push([rg.plan ? "برنامهٔ فعال" : "وحدت حزب", rg.plan ? fa(rg.plan.days, 0) + "/" + fa(rg.plan_days, 0) + " روز" : fa(rg.unity, 0) + " از ۱۰۰"]);
      if (rg.type === "monarchy") stats.push(["مشروعیت سلطنت", fa(rg.legitimacy, 0) + " از ۱۰۰"]);
    }
    var daily = ((S.economy_info || {}).daily) || {};
    if (daily.welfare_net != null) stats.push(["رضایت روزانهٔ خالص", (daily.welfare_net >= 0 ? "+" : "−") + fa(Math.abs(daily.welfare_net), 1)]);
    return '<section class="bkg-summary" style="--rc:' + (REG_COLOR[gov.type] || "#60a5fa") + '"><div class="bkg-summary-head"><div><small>دولت و حکومت · ' + esc(regimeFa(gov.type)) + "</small><strong>" + esc(gov.type === "democracy" ? "دولت، انتخابات و مجلس" : (gov.regime && gov.regime.title) || "دولت") + '</strong></div><button type="button" class="bkg-btn" onclick="bkgOpenGovernment()">مدیریت</button></div>' +
      '<div class="bkg-summary-grid">' + stats.map(function (st) { return "<div><small>" + esc(st[0]) + "</small><b>" + esc(st[1]) + "</b></div>"; }).join("") + "</div>" +
      '<div class="bkg-chips">' + effectChips(cab.effects || {}) + "</div></section>";
  }
  function ready() { return typeof S !== "undefined" && S && S.season === "live" && S.p && S.p.c && S.government; }
  function render() {
    try {
      if (!ready()) return;
      if (typeof liveTab !== "undefined" && liveTab !== "home" && liveTab !== "country") return;
      var dossier = document.getElementById("player-command-dossier");
      if (!dossier) return;
      var old = dossier.querySelector(".bkg-summary");
      if (old) old.remove();
      var html = summaryHtml(S.government);
      var anchor = dossier.querySelector(".dossier-header");
      if (anchor && anchor.nextElementSibling) anchor.nextElementSibling.insertAdjacentHTML("afterend", html);
      else dossier.insertAdjacentHTML("beforeend", html);
    } catch (err) { console.error("government summary failed", err); }
  }
  function renderMount() {
    try {
      var dossier = document.getElementById("player-command-dossier");
      var mount = (dossier && dossier.querySelector("#bkg-gov-mount")) || document.getElementById("bkg-gov-mount");
      if (!mount || !ready()) return;
      mount.innerHTML = pageHtml(S.government);
      loadPortraits(mount);
    } catch (err) { console.error("government page failed", err); }
  }
  function rerender() { if (typeof liveTab !== "undefined" && liveTab === "manage") renderMount(); else if (typeof window.showWaitingRoom === "function") window.showWaitingRoom(); }
  window.bkgTab = function (t) { govTab = t; renderMount(); };
  window.bkgOpenGovernment = function (tab) {
    if (tab) govTab = tab;
    if (typeof setLiveTab === "function") setLiveTab("manage");
    if (typeof setManagementSection === "function") setManagementSection("government");
  };
  window.bkgToggleRole = function (role) { openRole = openRole === role ? null : role; renderMount(); if (openRole) { var pk = document.querySelector("#bkg-gov-mount .bkg-picker"); if (pk) pk.scrollIntoView({ behavior: "smooth", block: "nearest" }); } };
  window.bkgAppoint = async function (role, id) { var ok = await gameAction("cabinet_appoint", { role: role, minister_id: id }); if (ok) openRole = null; rerender(); };
  window.bkgDismiss = async function (role) { if (!confirm("این وزیر برکنار شود؟ کرسی تا ۶ ساعت قابل انتصاب نیست.")) return; await gameAction("cabinet_dismiss", { role: role }); rerender(); };
  window.bkgEndorse = async function (id) { await gameAction("election_endorse", { candidate_id: id }); rerender(); };
  window.bkgCampaign = async function () { await gameAction("election_campaign", {}); rerender(); };

  var css = ".bkg-root{display:grid;gap:14px;margin:14px 0}" +
    ".bkg-panel{position:relative;border:1px solid color-mix(in srgb,var(--rc) 28%,transparent);border-radius:16px;background:linear-gradient(160deg,rgba(15,23,42,.96),rgba(12,17,28,.97));padding:14px;box-shadow:0 10px 30px rgba(0,0,0,.35),inset 0 1px 0 rgba(255,255,255,.04);overflow:hidden}" +
    ".bkg-panel:before{content:'';position:absolute;inset:0 0 auto 0;height:3px;background:color-mix(in srgb,var(--rc) 26%,#0f172a)}" +
    ".bkg-head{display:flex;justify-content:space-between;gap:12px;align-items:flex-start;margin-bottom:12px}" +
    ".bkg-head h3{margin:2px 0 4px;font-size:19px;color:color-mix(in srgb,var(--rc) 30%,#f8fafc);letter-spacing:.2px}.bkg-head p{margin:0;font-size:12px;line-height:1.8;color:#a8b3c7}" +
    ".bkg-kicker{font-size:11px;color:var(--rc);font-weight:700;letter-spacing:.4px}" +
    ".bkg-power{flex:0 0 auto;text-align:center;padding:8px 12px;border-radius:12px;background:color-mix(in srgb,var(--rc) 10%,transparent);border:1px solid color-mix(in srgb,var(--rc) 30%,transparent);min-width:84px}.bkg-power small{display:block;font-size:10px;color:#cbd5e1}.bkg-power strong{font-size:18px;color:var(--rc)}.bkg-power .bkg-when{font-size:12px;line-height:1.6;display:block;max-width:120px}" +
    ".bkg-total{display:flex;flex-wrap:wrap;align-items:center;gap:8px;padding:9px 11px;border-radius:12px;background:rgba(255,255,255,.035);border:1px dashed color-mix(in srgb,var(--rc) 25%,transparent);margin-bottom:12px}.bkg-total>span{font-size:12px;color:color-mix(in srgb,var(--rc) 30%,#f8fafc);font-weight:700}" +
    ".bkg-chips{display:flex;flex-wrap:wrap;gap:5px;margin-top:5px}.bkg-chip{font-size:10.5px;padding:2px 8px;border-radius:999px;background:rgba(148,163,184,.12);color:#cbd5e1;border:1px solid rgba(148,163,184,.2);white-space:nowrap}.bkg-chip.is-good{background:rgba(34,197,94,.12);color:#86efac;border-color:rgba(34,197,94,.3)}.bkg-chip.is-bad{background:rgba(239,68,68,.12);color:#fca5a5;border-color:rgba(239,68,68,.3)}" +
    ".bkg-seats{display:grid;gap:9px}.bkg-seat{border-radius:14px;border:1px solid rgba(148,163,184,.16);background:rgba(15,23,42,.6);overflow:hidden;transition:border-color .2s}.bkg-seat.is-filled{border-color:color-mix(in srgb,var(--rc) 35%,transparent)}.bkg-seat.is-open{border-color:var(--rc)}" +
    ".bkg-seat-head{all:unset;box-sizing:border-box;display:flex;gap:11px;align-items:center;width:100%;padding:10px 11px;cursor:pointer}.bkg-seat-text{flex:1;min-width:0}.bkg-seat-text small{display:block;font-size:10.5px;color:var(--rc);font-weight:700}.bkg-seat-text strong{display:block;font-size:14px;color:#f8fafc;margin:1px 0}.bkg-seat-text em{display:block;font-style:normal;font-size:11px;color:#94a3b8}" +
    ".bkg-caret{flex:0 0 auto;font-size:11px;color:#0b1220;background:var(--rc);border-radius:999px;padding:4px 10px;font-weight:700}" +
    ".bkg-portrait{position:relative;flex:0 0 auto;width:var(--s);height:calc(var(--s)*1.2);border-radius:10px;overflow:hidden;background:linear-gradient(160deg,#3b3424,#1e293b);border:2px solid color-mix(in srgb,var(--rc) 55%,transparent);box-shadow:0 4px 12px rgba(0,0,0,.4);display:grid;place-items:center}.bkg-portrait b{font-size:calc(var(--s)*.34);color:color-mix(in srgb,var(--rc) 30%,#f8fafc);font-weight:800}.bkg-portrait img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;filter:sepia(.35) contrast(1.05)}.bkg-portrait.is-generic{border-color:rgba(148,163,184,.5)}.bkg-portrait.is-empty{border-style:dashed;border-color:rgba(148,163,184,.45);background:rgba(15,23,42,.6)}" +
    ".bkg-picker{display:grid;gap:7px;padding:0 10px 11px}.bkg-cand,.bkg-ballot{display:flex;gap:10px;align-items:center;padding:9px;border-radius:12px;background:rgba(255,255,255,.03);border:1px solid rgba(148,163,184,.14)}.bkg-cand.is-active,.bkg-ballot.is-mine{border-color:rgba(34,197,94,.45);background:rgba(34,197,94,.06)}" +
    ".bkg-cand-text,.bkg-ballot-text{flex:1;min-width:0}.bkg-cand-text strong,.bkg-ballot-text strong{font-size:13px;color:#f1f5f9;display:flex;gap:6px;align-items:center;flex-wrap:wrap}.bkg-cand-text small,.bkg-ballot-text small{display:block;font-size:11px;color:#94a3b8;margin-top:1px}" +
    ".bkg-hist{font-style:normal;font-size:9.5px;color:var(--rc);border:1px solid color-mix(in srgb,var(--rc) 40%,transparent);border-radius:6px;padding:0 5px}" +
    ".bkg-btn{flex:0 0 auto;border:0;border-radius:10px;padding:7px 11px;background:color-mix(in srgb,var(--rc) 26%,#0f172a);color:#111827;font-weight:800;font-size:12px;cursor:pointer;font-family:inherit;line-height:1.4}.bkg-btn small{display:block;font-size:9.5px;font-weight:600;opacity:.8}.bkg-btn:disabled{opacity:.4;cursor:not-allowed}.bkg-btn.is-ghost{background:transparent;color:var(--rc);border:1px solid color-mix(in srgb,var(--rc) 50%,transparent)}.bkg-btn.is-wide{width:100%;padding:10px}" +
    ".bkg-tag{flex:0 0 auto;font-size:10.5px;color:#86efac;border:1px solid rgba(34,197,94,.4);border-radius:999px;padding:3px 8px}" +
    ".bkg-dismiss{border:1px solid rgba(239,68,68,.4);background:rgba(239,68,68,.08);color:#fca5a5;border-radius:10px;padding:8px;font-size:12px;cursor:pointer;font-family:inherit}" +
    ".bkg-mandate{padding:10px;border-radius:12px;background:rgba(59,130,246,.07);border:1px solid rgba(59,130,246,.28);margin-bottom:10px}.bkg-mandate.is-none{font-size:12px;color:#a8b3c7;line-height:1.8}.bkg-mandate-row{display:flex;gap:10px;align-items:center;margin-top:6px}.bkg-mandate-row strong{font-size:14px;color:#f8fafc}.bkg-mandate-row small{display:block;font-size:11px;color:#94a3b8}" +
    ".bkg-poll-head{display:flex;justify-content:space-between;font-size:11.5px;color:color-mix(in srgb,var(--rc) 30%,#f8fafc);margin:4px 2px 8px;font-weight:700}.bkg-election .bkg-ballot{margin-bottom:7px}" +
    ".bkg-poll{position:relative;height:16px;border-radius:999px;background:rgba(148,163,184,.14);margin-top:6px;overflow:hidden}.bkg-poll i{position:absolute;inset:0 0 0 auto;background:color-mix(in srgb,var(--rc) 26%,#0f172a);border-radius:999px}.bkg-poll b{position:relative;display:block;text-align:center;font-size:10.5px;line-height:16px;color:#fff;text-shadow:0 1px 2px #000}" +
    ".bkg-programme{font-size:11px;color:#cbd5e1;margin-top:5px}.bkg-camp{display:block;font-style:normal;font-size:10.5px;color:var(--rc);margin-top:3px}" +
    ".bkg-campaign{display:grid;gap:6px;margin-top:4px}.bkg-campaign>small{font-size:11px;color:#94a3b8;text-align:center}.bkg-last{margin-top:10px;font-size:11.5px;line-height:1.8;color:#cbd5e1;padding:8px 10px;border-radius:10px;background:rgba(255,255,255,.03)}";
  var style = document.createElement("style"); style.textContent = css; document.head.appendChild(style);


  var css2 = ".bkc-chamber{display:grid;grid-template-columns:minmax(0,200px) minmax(0,1fr);gap:12px;align-items:center;margin-bottom:12px}@media(max-width:420px){.bkc-chamber{grid-template-columns:1fr}}" +
    ".bkc-hemi{width:100%;max-width:220px;margin:auto;display:block}.bkc-hemi .is-ruling{filter:drop-shadow(0 0 4px rgba(253,230,138,.6))}.bkc-hemi-n{fill:color-mix(in srgb,var(--rc) 30%,#f8fafc);font-size:20px;font-weight:800}.bkc-hemi-s{fill:#94a3b8;font-size:10px}" +
    ".bkc-legend{display:grid;gap:5px}.bkc-fac{display:flex;align-items:center;gap:8px;padding:5px 8px;border-radius:9px;background:rgba(255,255,255,.03)}.bkc-fac.is-ruling{background:color-mix(in srgb,var(--rc) 10%,transparent);border:1px solid color-mix(in srgb,var(--rc) 30%,transparent)}.bkc-fac i{width:10px;height:10px;border-radius:3px;flex:0 0 auto}.bkc-fac span{flex:1;min-width:0;font-size:12px;color:#e2e8f0}.bkc-fac small{display:block;font-size:10px;color:#94a3b8}.bkc-fac em{font-style:normal;font-size:9.5px;color:var(--rc);border:1px solid color-mix(in srgb,var(--rc) 40%,transparent);border-radius:6px;padding:0 4px}.bkc-fac b{font-size:13px;color:color-mix(in srgb,var(--rc) 30%,#f8fafc)}" +
    ".bkc-debate{padding:11px;border-radius:12px;background:rgba(59,130,246,.08);border:1px solid rgba(59,130,246,.35);margin-bottom:12px;display:grid;gap:8px}.bkc-debate-head span{font-size:10.5px;color:#93c5fd;font-weight:800}.bkc-debate-head strong{display:block;color:#fff;font-size:15px}.bkc-debate-head small{font-size:11px;color:#a8b3c7}" +
    ".bkc-row{display:flex;gap:10px;align-items:center;justify-content:space-between}.bkc-row>small{font-size:10.5px;color:#94a3b8;line-height:1.7}" +
    ".bkc-vote{position:relative;height:18px;border-radius:999px;background:rgba(239,68,68,.18);overflow:hidden;margin-top:6px}.bkc-vote i{position:absolute;inset:0 0 0 auto;background:linear-gradient(90deg,#16a34a,#4ade80)}.bkc-vote.is-fail i{background:color-mix(in srgb,var(--rc) 26%,#0f172a)}.bkc-vote span{position:absolute;top:0;bottom:0;width:2px;background:color-mix(in srgb,var(--rc) 30%,#f8fafc);box-shadow:0 0 4px #000}.bkc-vote b{position:relative;display:block;text-align:center;font-size:10.5px;line-height:18px;color:#fff;text-shadow:0 1px 2px #000}" +
    ".bkc-laws{display:grid;gap:7px;margin-bottom:10px}.bkc-law{display:flex;gap:10px;align-items:center;padding:9px;border-radius:12px;background:rgba(34,197,94,.06);border:1px solid rgba(34,197,94,.3)}.bkc-law>div{flex:1;min-width:0}.bkc-law strong{color:#f1f5f9;font-size:13px}.bkc-law small{display:block;font-size:10.5px;color:#94a3b8}" +
    ".bkc-empty{font-size:11.5px;color:#a8b3c7;line-height:1.8;padding:8px 10px;border-radius:10px;background:rgba(255,255,255,.03);margin-bottom:10px}" +
    ".bkc-toggle{width:100%;border:1px dashed color-mix(in srgb,var(--rc) 45%,transparent);background:color-mix(in srgb,var(--rc) 6%,transparent);color:color-mix(in srgb,var(--rc) 30%,#f8fafc);border-radius:12px;padding:10px;font-family:inherit;font-size:12.5px;font-weight:800;cursor:pointer}" +
    ".bkc-bills{display:grid;gap:8px;margin-top:10px}.bkc-bill{display:flex;gap:10px;align-items:center;padding:10px;border-radius:12px;background:rgba(15,23,42,.6);border:1px solid rgba(148,163,184,.16)}.bkc-bill.is-locked{opacity:.55}.bkc-bill-text{flex:1;min-width:0}.bkc-bill-text strong{font-size:13px;color:#f1f5f9}.bkc-en{display:block;font-style:normal;font-size:10px;color:#64748b;direction:ltr;text-align:right}.bkc-bill-text>small{display:block;font-size:11px;color:#94a3b8;margin-top:2px}" +
    ".bkc-lock{flex:0 0 auto;font-size:10.5px;color:#94a3b8;border:1px solid rgba(148,163,184,.35);border-radius:999px;padding:3px 8px}";
  var style2 = document.createElement("style"); style2.textContent = css2; document.head.appendChild(style2);

  var css3 = ".bkg-summary{margin:14px 0;padding:12px;border-radius:16px;border:1px solid color-mix(in srgb,var(--rc) 30%,transparent);background:linear-gradient(160deg,rgba(15,23,42,.96),rgba(12,17,28,.97));display:grid;gap:10px}" +
    ".bkg-summary-head{display:flex;justify-content:space-between;align-items:center;gap:10px}.bkg-summary-head small{display:block;font-size:10.5px;color:var(--rc);font-weight:700}.bkg-summary-head strong{font-size:15px;color:color-mix(in srgb,var(--rc) 30%,#f8fafc)}" +
    ".bkg-summary-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(118px,1fr));gap:6px}.bkg-summary-grid>div{padding:8px 9px;border-radius:10px;background:rgba(255,255,255,.04);border:1px solid rgba(148,163,184,.14);min-width:0}.bkg-summary-grid small{display:block;font-size:10px;color:#94a3b8}.bkg-summary-grid b{display:block;font-size:12.5px;color:#f8fafc;margin-top:2px;overflow-wrap:anywhere}" +
    "#bkg-gov-mount .bkg-root{margin:4px 0 0}.bkg-total.is-top{margin:0}" +
    ".bkg-tabs{position:sticky;top:0;z-index:3;display:flex;gap:6px;padding:5px;border-radius:14px;background:rgba(11,18,32,.95);border:1px solid rgba(148,163,184,.18);overflow-x:auto;scrollbar-width:none}.bkg-tabs::-webkit-scrollbar{display:none}" +
    ".bkg-tabs button{flex:1 0 auto;min-height:40px;padding:8px 12px;border:0;border-radius:10px;background:transparent;color:#cbd5e1;font:inherit;font-size:12.5px;font-weight:700;cursor:pointer;white-space:nowrap}.bkg-tabs button.is-on{background:color-mix(in srgb,var(--rc) 26%,#0f172a);color:#111827}" +
    ".bkg-tiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px}" +
    ".bkg-tile{all:unset;box-sizing:border-box;display:flex;gap:9px;align-items:flex-start;padding:10px;border-radius:13px;border:1px solid rgba(148,163,184,.16);background:rgba(15,23,42,.6);cursor:pointer;min-width:0;min-height:76px}.bkg-tile.is-filled{border-color:color-mix(in srgb,var(--rc) 35%,transparent)}.bkg-tile.is-open{border-color:var(--rc);box-shadow:0 0 0 1px var(--rc) inset}" +
    ".bkg-tile-text{flex:1;min-width:0}.bkg-tile-text small{display:block;font-size:10px;color:var(--rc);font-weight:700}.bkg-tile-text strong{display:block;font-size:12.5px;color:#f8fafc;margin:1px 0;line-height:1.5;overflow-wrap:anywhere}.bkg-tile-text em{display:block;font-style:normal;font-size:10.5px;color:#94a3b8;line-height:1.6}" +
    ".bkg-picker{margin-top:10px;padding:10px;border-radius:14px;border:1px solid var(--rc);background:rgba(15,23,42,.75)}.bkg-picker-head{display:flex;justify-content:space-between;gap:8px;align-items:flex-start}.bkg-picker-head small{display:block;font-size:10px;color:#94a3b8}.bkg-picker-head strong{display:block;font-size:14px;color:color-mix(in srgb,var(--rc) 30%,#f8fafc)}.bkg-picker-head em{display:block;font-style:normal;font-size:11px;color:#94a3b8}" +
    ".bkg-x{border:1px solid rgba(148,163,184,.35);background:transparent;color:#cbd5e1;border-radius:9px;padding:6px 10px;font:inherit;font-size:11px;cursor:pointer}" +
    "@media(max-width:480px){.bkg-head{flex-direction:column}.bkg-power{align-self:stretch;display:flex;justify-content:space-between;align-items:center;text-align:right}.bkg-power .bkg-when{max-width:none}.bkg-cand,.bkg-ballot{flex-wrap:wrap}.bkg-cand .bkg-btn,.bkg-ballot .bkg-btn,.bkg-cand .bkg-tag,.bkg-ballot .bkg-tag{flex:1 1 100%;text-align:center}.bkg-tiles{grid-template-columns:1fr 1fr}.bkg-tile{flex-direction:column;align-items:center;text-align:center}.bkg-tile .bkg-chips{justify-content:center}}" +
    ".bkc-chs{display:grid;gap:8px;margin-bottom:10px}.bkc-chs.is-two{grid-template-columns:1fr 1fr}.bkc-ch{padding:9px;border-radius:12px;background:rgba(255,255,255,.03);border:1px solid rgba(148,163,184,.14);min-width:0}.bkc-ch-head strong{display:block;font-size:12.5px;color:color-mix(in srgb,var(--rc) 30%,#f8fafc)}.bkc-ch-head small{display:block;font-size:10px;color:#94a3b8;line-height:1.6}" +
    ".bkc-ch-foot{display:flex;justify-content:space-between;font-size:11px;color:#cbd5e1}.bkc-ch-foot b.is-ok{color:#86efac}.bkc-ch-foot b.is-low{color:#fca5a5}" +
    ".bkc-legend{display:grid;gap:4px;margin-bottom:12px}.bkc-fac-row{display:flex;align-items:center;gap:6px;padding:6px 8px;border-radius:9px;background:rgba(255,255,255,.03);font-size:11.5px;color:#e2e8f0}.bkc-fac-row span{flex:1;min-width:0;display:flex;align-items:center;gap:6px}.bkc-fac-row i{width:10px;height:10px;border-radius:3px;flex:0 0 auto}.bkc-fac-row b{flex:0 0 58px;text-align:center;color:color-mix(in srgb,var(--rc) 30%,#f8fafc)}.bkc-fac-row em{font-style:normal;font-size:9.5px;color:var(--rc);border:1px solid color-mix(in srgb,var(--rc) 40%,transparent);border-radius:6px;padding:0 4px}.bkc-fac-row.is-ruling{background:color-mix(in srgb,var(--rc) 10%,transparent)}.bkc-fac-head{background:none;color:#94a3b8;font-size:10px}.bkc-fac-head b{color:#94a3b8;font-weight:600}" +
    ".bkc-vrow small{display:block;font-size:10px;color:#94a3b8;margin-top:4px}.bkc-bill{display:grid;gap:6px}.bkc-bill-top{display:flex;gap:10px;align-items:flex-start}" +
    "@media(max-width:380px){.bkc-chs.is-two{grid-template-columns:1fr}}" +
    ".bkr-meter{padding:10px;border-radius:12px;background:rgba(255,255,255,.035);border:1px solid rgba(148,163,184,.16)}.bkr-meter-top{display:flex;justify-content:space-between;align-items:baseline;font-size:12px;color:#cbd5e1}.bkr-meter-top b{font-size:20px;color:color-mix(in srgb,var(--rc) 30%,#f8fafc)}.bkr-meter-top b small{font-size:10px;color:#94a3b8}" +
    ".bkr-bar{position:relative;height:10px;border-radius:999px;background:rgba(148,163,184,.16);margin-top:7px;overflow:hidden}.bkr-bar i{position:absolute;inset:0 0 0 auto;border-radius:999px;background:color-mix(in srgb,var(--rc) 26%,#0f172a)}.bkr-bar span{position:absolute;top:0;bottom:0;width:2px;background:rgba(15,23,42,.9)}" +
    ".is-high .bkr-bar i{background:linear-gradient(90deg,#15803d,#4ade80)}.is-crit .bkr-bar i{background:linear-gradient(90deg,#991b1b,#ef4444)}.bkr-bar.is-plan i{background:linear-gradient(90deg,#b91c1c,#f87171)}" +
    ".bkr-note{margin:6px 2px 10px;font-size:11px;color:#94a3b8}.bkr-h{margin:14px 2px 8px;font-size:13px;color:color-mix(in srgb,var(--rc) 30%,#f8fafc);display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap}.bkr-h small{font-size:10.5px;color:#94a3b8;font-weight:500}" +
    ".bkr-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:8px}.bkr-card{display:flex;flex-direction:column;justify-content:space-between;gap:9px;padding:11px;border-radius:12px;background:rgba(15,23,42,.6);border:1px solid rgba(148,163,184,.16)}.bkr-card.is-on{border-color:rgba(34,197,94,.45);background:rgba(34,197,94,.06)}.bkr-card.is-wide{margin-top:10px}.bkr-card strong{display:block;font-size:13px;color:#f1f5f9}.bkr-card small{display:block;font-size:11px;color:#94a3b8;line-height:1.7;margin-top:2px}" +
    ".bkr-act strong,.bkr-act small{display:block}.bkr-act{border:0;border-radius:10px;padding:8px 10px;background:color-mix(in srgb,var(--rc) 26%,#0f172a);color:#111827;font:inherit;cursor:pointer;text-align:center}.bkr-act strong{font-size:12px;color:#111827}.bkr-act small{font-size:9.5px;color:#3b2a06;margin:0}.bkr-act:disabled{opacity:.42;cursor:not-allowed}" +
    ".bkr-target{display:block;font-style:normal;font-size:10.5px;color:var(--rc);margin-top:5px}.bkr-seg{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-bottom:8px}.bkr-seg button{padding:8px;border-radius:10px;border:1px solid rgba(148,163,184,.25);background:rgba(15,23,42,.6);color:#e2e8f0;font:inherit;font-size:12px;cursor:pointer}.bkr-seg button small{display:block;font-size:10px;color:#94a3b8}.bkr-seg button.is-on{border-color:var(--rc);background:color-mix(in srgb,var(--rc) 12%,transparent)}" +
    ".bkr-plan{margin-top:10px;padding:11px;border-radius:12px;border:1px solid rgba(239,68,68,.35);background:rgba(127,29,29,.12)}.bkr-plan-head span{display:block;font-size:10.5px;color:#fca5a5;font-weight:700}.bkr-plan-head strong{display:block;font-size:15px;color:#fff}.bkr-plan-head small{font-size:11px;color:#cbd5e1}.bkr-plan-foot{display:flex;justify-content:space-between;font-size:11px;color:#cbd5e1;margin-top:6px}" +
    ".bkr-estates{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:8px}.bkr-estate{display:grid;gap:6px;padding:10px;border-radius:12px;background:rgba(15,23,42,.6);border:1px solid rgba(148,163,184,.16)}.bkr-estate.is-high{border-color:rgba(34,197,94,.4)}.bkr-estate.is-crit{border-color:rgba(239,68,68,.45)}.bkr-estate-top{display:flex;justify-content:space-between;align-items:baseline}.bkr-estate-top strong{font-size:12.5px;color:#f1f5f9}.bkr-estate-top b{font-size:17px;color:color-mix(in srgb,var(--rc) 30%,#f8fafc)}.bkr-rival{font-size:10px;color:#94a3b8}" +
    "@media(max-width:480px){.bkr-estates{grid-template-columns:1fr 1fr}.bkr-grid{grid-template-columns:1fr}}" +
    ".bkr-help{margin-top:12px;font-size:11.5px;color:#cbd5e1}.bkr-help summary{cursor:pointer;color:color-mix(in srgb,var(--rc) 30%,#f8fafc);font-weight:700}.bkr-rules{margin:8px 0 0;padding-right:18px;line-height:1.9}" +
    ".bkr-fascism:before{background:linear-gradient(90deg,transparent,#9ca3af,transparent)}.bkr-communism:before{background:linear-gradient(90deg,transparent,#ef4444,transparent)}.bkr-monarchy:before{background:linear-gradient(90deg,transparent,#a78bfa,transparent)}";
  var style3 = document.createElement("style"); style3.textContent = css3; document.head.appendChild(style3);

  var css4 = ".bkg-banner{position:relative;border-radius:18px;overflow:hidden;border:1px solid color-mix(in srgb,var(--rc) 45%,transparent);background:linear-gradient(165deg,color-mix(in srgb,var(--rc) 22%,#0b1220) 0%,#0b1220 62%);padding:14px;display:grid;gap:12px;box-shadow:0 12px 30px rgba(0,0,0,.35)}" +
    ".bkg-banner:before{content:'';position:absolute;inset:0 0 auto 0;height:3px;background:var(--rc)}" +
    ".bkg-banner-top{display:flex;align-items:center;gap:12px}.bkg-banner-top img{width:64px;height:43px;border-radius:5px;object-fit:cover;box-shadow:0 0 0 1px rgba(255,255,255,.18),0 6px 14px rgba(0,0,0,.4)}.bkg-banner-top small{display:inline-block;font-size:10.5px;font-weight:800;color:#fff;background:var(--rc);padding:2px 9px;border-radius:999px}.bkg-banner-top strong{display:block;font-size:18px;color:#f8fafc;margin-top:4px}.bkg-banner-top span{display:block;font-size:11.5px;color:#cbd5e1}" +
    ".bkg-banner-stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(88px,1fr));gap:6px}.bkg-banner-stats div{padding:8px;border-radius:11px;background:rgba(2,6,23,.45);border:1px solid rgba(148,163,184,.12);min-width:0}.bkg-banner-stats small{display:block;font-size:10px;color:#94a3b8}.bkg-banner-stats b{display:block;font-size:14px;color:#fde68a;margin-top:2px}" +
    ".bkg-total.is-banner{margin:0;background:rgba(2,6,23,.35)}" +
    ".bkg-features{border-radius:12px;background:rgba(2,6,23,.35);border:1px solid rgba(148,163,184,.12);padding:0 10px}.bkg-features summary{cursor:pointer;padding:10px 0;font-size:12px;font-weight:700;color:#fde68a;list-style:none}.bkg-features summary::-webkit-details-marker{display:none}.bkg-features summary:after{content:'+';float:left;color:#94a3b8}.bkg-features[open] summary:after{content:'−'}" +
    ".bkg-features ul{list-style:none;margin:0;padding:0 0 6px;display:grid;gap:5px}.bkg-features li{display:flex;align-items:center;gap:9px;padding:7px 8px;border-radius:9px;background:rgba(255,255,255,.03)}.bkg-features li i{width:8px;height:28px;border-radius:4px;background:var(--c);flex:0 0 8px}.bkg-features li span{flex:1;min-width:0}.bkg-features li strong{display:block;font-size:12px;color:#f1f5f9}.bkg-features li small{display:block;font-size:10px;color:#94a3b8}.bkg-features li em{font-style:normal;font-size:10px;padding:2px 8px;border-radius:999px;border:1px solid rgba(148,163,184,.3);color:#cbd5e1;white-space:nowrap}.bkg-features li.is-on em{border-color:rgba(34,197,94,.45);color:#86efac;background:rgba(34,197,94,.08)}.bkg-features li.is-off{opacity:.5}.bkg-features p{margin:4px 0 10px;font-size:10.5px;color:#94a3b8;line-height:1.8}" +
    ".bkg-tabs button{display:flex;flex-direction:column;align-items:center;gap:1px;line-height:1.3}.bkg-tabs button small{font-size:9.5px;font-weight:600;opacity:.75}" +
    ".bkg-scope{display:flex;align-items:center;gap:7px;font-size:11px;color:#94a3b8;margin:-4px 4px 0}.bkg-scope i{width:7px;height:7px;border-radius:50%;background:#22c55e;box-shadow:0 0 6px #22c55e}" +
    ".bkg-panel{border-radius:18px}.bkg-head h3{font-size:17px}" +
    "@media(max-width:480px){.bkg-banner{padding:12px}.bkg-banner-top strong{font-size:16px}.bkg-banner-stats{grid-template-columns:repeat(2,minmax(0,1fr))}.bkg-features li em{display:none}}";
  var style4 = document.createElement("style"); style4.textContent = css4; document.head.appendChild(style4);

  function install() {
    var done = true;
    if (typeof window.showWaitingRoom === "function" && !window.showWaitingRoom.__bkg) {
      var original = window.showWaitingRoom;
      var wrapped = function () { var r = original.apply(this, arguments); render(); return r; };
      wrapped.__bkg = true;
      window.showWaitingRoom = wrapped;
    } else if (typeof window.showWaitingRoom !== "function") done = false;
    if (typeof window.showManagementView === "function" && !window.showManagementView.__bkg) {
      var originalM = window.showManagementView;
      var wrappedM = function () { var r = originalM.apply(this, arguments); renderMount(); return r; };
      wrappedM.__bkg = true;
      window.showManagementView = wrappedM;
    } else if (typeof window.showManagementView !== "function") done = false;
    return done;
  }
  if (!install()) document.addEventListener("DOMContentLoaded", install);
})();

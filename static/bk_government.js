/* Burnt Kingdoms WW2 — هیئت دولت و انتخابات (صفحهٔ خانه) */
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
    var seats = roles.map(function (role) {
      var current = (role.candidates || []).find(function (c) { return c.id === role.current; });
      var cooling = Number(role.ready_at || 0) > now;
      var head = current
        ? portrait(current, 58) + '<div class="bkg-seat-text"><small>' + esc(role.fa) + "</small><strong>" + esc(current.name_fa) + "</strong><em>" + esc(current.title) + '</em><div class="bkg-chips">' + effectChips(current.effects) + "</div></div>"
        : '<span class="bkg-portrait is-empty" style="--s:58px"><b>+</b></span><div class="bkg-seat-text"><small>' + esc(role.fa) + "</small><strong>کرسی خالی</strong><em>" + esc(role.desc) + "</em>" + (cooling ? '<div class="bkg-chips"><span class="bkg-chip">آماده پس از ' + new Date(role.ready_at * 1000).toLocaleTimeString("fa-IR", { hour: "2-digit", minute: "2-digit" }) + "</span></div>" : "") + "</div>";
      var isOpen = openRole === role.id;
      var picker = "";
      if (isOpen) {
        picker = '<div class="bkg-picker">' + (role.candidates || []).map(function (c) {
          var active = c.id === role.current;
          var afford = power >= c.cost;
          return '<div class="bkg-cand' + (active ? " is-active" : "") + '">' + portrait(c, 46) +
            '<div class="bkg-cand-text"><strong>' + esc(c.name_fa) + (c.historical ? '<i class="bkg-hist">چهرهٔ تاریخی</i>' : "") + "</strong><small>" + esc(c.title) + '</small><div class="bkg-chips">' + effectChips(c.effects) + "</div></div>" +
            (active ? '<span class="bkg-tag">در کابینه</span>' :
              '<button type="button" class="bkg-btn"' + (afford && !cooling ? "" : " disabled") + ' onclick="bkgAppoint(\'' + role.id + "','" + c.id + '\')">انتصاب<small>' + fa(c.cost, 0) + " قدرت سیاسی</small></button>") + "</div>";
        }).join("") + (current ? '<button type="button" class="bkg-dismiss" onclick="bkgDismiss(\'' + role.id + '\')">برکناری ' + esc(current.name_fa) + " (کرسی ۶ ساعت قفل می‌شود)</button>" : "") + "</div>";
      }
      return '<article class="bkg-seat' + (current ? " is-filled" : "") + (isOpen ? " is-open" : "") + '"><button type="button" class="bkg-seat-head" onclick="bkgToggleRole(\'' + role.id + '\')">' + head + '<span class="bkg-caret">' + (isOpen ? "بستن" : current ? "تغییر" : "انتصاب") + "</span></button>" + picker + "</article>";
    }).join("");
    var total = cab.effects || {};
    return '<section class="bkg-panel"><header class="bkg-head"><div><span class="bkg-kicker">دولت · ' + esc(regimeFa(gov.type)) + "</span><h3>هیئت دولت</h3><p>برای هر کرسی یک وزیر منصوب کنید؛ اثر وزیر تا وقتی در کابینه باشد هر روز اعمال می‌شود. با تغییر نظام حاکم، کابینه منحل می‌شود.</p></div>" +
      '<div class="bkg-power"><small>قدرت سیاسی</small><strong>' + fa(power, 0) + "</strong></div></header>" +
      '<div class="bkg-total"><span>اثر کل دولت</span><div class="bkg-chips">' + effectChips(total) + "</div></div>" +
      '<div class="bkg-seats">' + seats + "</div></section>";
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
  function congressHtml(gov) {
    var c = gov && gov.congress;
    if (!c || !c.enabled) return "";
    var now = Date.now() / 1000;
    var legend = c.factions.map(function (f) {
      return '<div class="bkc-fac' + (f.ruling ? " is-ruling" : "") + '"><i style="background:' + esc(f.color) + '"></i><span>' + esc(f.name_fa) +
        (f.ruling ? ' <em>حزب حاکم</em>' : "") + (f.leader_fa ? "<small>" + esc(f.leader_fa) + "</small>" : "") + "</span><b>" + fa(f.seats, 0) + "</b></div>";
    }).join("");
    var debate = "";
    if (c.debate) {
      var bill = c.bills.filter(function (b) { return b.id === c.debate.bill_id; })[0] || {};
      var lobbyLeft = c.rules.lobby_max - (c.debate.lobby || 0);
      var mins = Math.max(0, Math.round((c.debate.ends_at - now) / 60));
      debate = '<div class="bkc-debate"><div class="bkc-debate-head"><span>در دست بررسی</span><strong>' + esc(bill.name_fa || "") + '</strong><small>رأی‌گیری تا ' +
        (mins >= 60 ? fa(Math.floor(mins / 60), 0) + " ساعت و " : "") + fa(mins % 60, 0) + ' دقیقهٔ دیگر</small></div>' +
        voteBar(c.debate.projected, c.debate.total, c.majority) + '<div class="bkc-row"><small>پیش‌بینی آرا · نصاب ' + fa(c.majority, 0) + ' رأی · نتیجهٔ واقعی ممکن است ±۳٪ جابه‌جا شود</small>' +
        '<button class="bkg-btn" ' + (lobbyLeft > 0 ? "" : "disabled") + ' onclick="bkcLobby()">لابی با نمایندگان<small>' + fa(c.rules.lobby_power, 0) + ' قدرت · +' + fa(c.rules.lobby_gain * 100, 0) + '٪ آرا · ' + fa(Math.max(0, lobbyLeft), 0) + ' بار مانده</small></button></div></div>';
    }
    var laws = (c.laws || []).length ? '<div class="bkc-laws">' + c.laws.map(function (l) {
      return '<div class="bkc-law"><div><strong>' + esc(l.name_fa) + '</strong><small>مصوب ' + yr(l.since_year) + " · معتبر تا " + yr(l.until_year) + '</small><div class="bkg-chips">' + effectChips(l.effects) + '</div></div>' +
        '<button class="bkg-btn is-ghost" onclick="bkcRepeal(\'' + esc(l.bill_id) + '\')">لغو</button></div>';
    }).join("") + "</div>" : '<div class="bkc-empty">هنوز قانونی در این دوره تصویب نشده است. حداکثر ' + fa(c.rules.max_laws, 0) + " قانون هم‌زمان فعال می‌ماند.</div>";
    var cooling = !c.debate && c.cooldown_until > now;
    var power = Number((S.p || {}).power || 0);
    var bills = c.bills.map(function (b) {
      var state = b.active ? '<span class="bkg-tag">فعال</span>' : b.locked ? '<span class="bkc-lock">از ' + yr(b.min_year) + "</span>" :
        '<button class="bkg-btn" ' + (c.debate || cooling || power < b.cost ? "disabled" : "") + ' onclick="bkcPropose(\'' + esc(b.id) + '\')">ارائه به کنگره<small>' + fa(b.cost, 0) + " قدرت سیاسی</small></button>";
      return '<div class="bkc-bill' + (b.locked ? " is-locked" : "") + '"><div class="bkc-bill-text"><strong>' + esc(b.name_fa) + '</strong><em class="bkc-en">' + esc(b.name_en) + '</em><small>' + esc(b.desc) + " · " + fa(b.years, 0) + ' سال بازی</small>' +
        '<div class="bkg-chips">' + effectChips(b.effects) + "</div>" + (b.locked || b.active ? "" : voteBar(b.projected_yes, c.total, c.majority)) + "</div>" + state + "</div>";
    }).join("");
    var last = c.last_result ? '<div class="bkg-last">آخرین رأی‌گیری: <b>' + esc(c.last_result.name_fa) + "</b> با " + fa(c.last_result.yes, 0) + " موافق و " + fa(c.last_result.no, 0) + " مخالف " +
      (c.last_result.passed ? "<b style=\"color:#86efac\">تصویب شد</b>" : "<b style=\"color:#fca5a5\">رد شد</b> (−" + fa(c.rules.fail_satisfaction, 0) + " رضایت)") + "</div>" : "";
    var coolNote = cooling ? '<div class="bkc-empty">لایحهٔ بعدی تا ' + fa(Math.ceil((c.cooldown_until - now) / 3600), 0) + " ساعت دیگر قابل ارائه است.</div>" : "";
    return '<section class="bkg-panel bkc-panel"><header class="bkg-head"><div><span class="bkg-kicker">LEGISLATURE</span><h3>' + esc(c.name) + "</h3>" +
      "<p>کرسی‌ها از محبوبیت احزاب و نتیجهٔ آخرین انتخابات ساخته می‌شوند. لایحه پیشنهاد کنید، در " + fa(c.rules.debate_hours, 0) + " ساعت بحث با لابی رأی جمع کنید و با اکثریت قانون را تصویب کنید.</p></div>" +
      '<div class="bkg-power"><small>کرسی حزب حاکم</small><strong>' + fa(c.ruling_seats, 0) + "</strong><small>نصاب " + fa(c.majority, 0) + "</small></div></header>" +
      '<div class="bkc-chamber">' + hemicycle(c) + '<div class="bkc-legend">' + legend + "</div></div>" + debate +
      '<div class="bkg-poll-head"><span>قوانین فعال</span><span>' + fa((c.laws || []).length, 0) + " از " + fa(c.rules.max_laws, 0) + "</span></div>" + laws + coolNote +
      '<button class="bkc-toggle" onclick="bkcToggleBills()">' + (openBills ? "بستن فهرست لوایح" : "فهرست لوایح قابل ارائه (" + fa(c.bills.length, 0) + ")") + "</button>" +
      (openBills ? '<div class="bkc-bills">' + bills + "</div>" : "") + last + "</section>";
  }
  window.bkcToggleBills = function () { openBills = !openBills; render(); };
  window.bkcPropose = async function (id) { if (!confirm("این لایحه به کنگره فرستاده شود؟ قدرت سیاسی آن کسر می‌شود و اگر رد شود رضایت عمومی کم می‌شود.")) return; await gameAction("congress_propose", { bill_id: id }); rerender(); };
  window.bkcLobby = async function () { await gameAction("congress_lobby", {}); rerender(); };
  window.bkcRepeal = async function (id) { if (!confirm("این قانون لغو شود؟")) return; await gameAction("congress_repeal", { bill_id: id }); rerender(); };

  function render() {
    try {
      if (typeof S === "undefined" || !S || S.season !== "live" || !S.p || !S.p.c || !S.government) return;
      if (typeof liveTab !== "undefined" && liveTab !== "home" && liveTab !== "country") return;
      var dossier = document.getElementById("player-command-dossier");
      if (!dossier) return;
      var old = dossier.querySelector(".bkg-root");
      if (old) old.remove();
      var html = '<div class="bkg-root">' + electionHtml(S.government) + congressHtml(S.government) + cabinetHtml(S.government) + "</div>";
      var anchor = dossier.querySelector(".dossier-header");
      if (anchor && anchor.nextElementSibling) anchor.nextElementSibling.insertAdjacentHTML("afterend", html);
      else dossier.insertAdjacentHTML("beforeend", html);
      loadPortraits(dossier.querySelector(".bkg-root"));
    } catch (err) { console.error("government panel failed", err); }
  }

  function rerender() { if (typeof window.showWaitingRoom === "function") window.showWaitingRoom(); }
  window.bkgToggleRole = function (role) { openRole = openRole === role ? null : role; render(); };
  window.bkgAppoint = async function (role, id) { var ok = await gameAction("cabinet_appoint", { role: role, minister_id: id }); if (ok) openRole = null; rerender(); };
  window.bkgDismiss = async function (role) { if (!confirm("این وزیر برکنار شود؟ کرسی تا ۶ ساعت قابل انتصاب نیست.")) return; await gameAction("cabinet_dismiss", { role: role }); rerender(); };
  window.bkgEndorse = async function (id) { await gameAction("election_endorse", { candidate_id: id }); rerender(); };
  window.bkgCampaign = async function () { await gameAction("election_campaign", {}); rerender(); };

  var css = ".bkg-root{display:grid;gap:14px;margin:14px 0}" +
    ".bkg-panel{position:relative;border:1px solid rgba(245,158,11,.28);border-radius:16px;background:linear-gradient(160deg,rgba(30,27,20,.96),rgba(12,17,28,.97));padding:14px;box-shadow:0 10px 30px rgba(0,0,0,.35),inset 0 1px 0 rgba(255,255,255,.04);overflow:hidden}" +
    ".bkg-panel:before{content:'';position:absolute;inset:0 0 auto 0;height:3px;background:linear-gradient(90deg,transparent,#f59e0b,transparent)}" +
    ".bkg-head{display:flex;justify-content:space-between;gap:12px;align-items:flex-start;margin-bottom:12px}" +
    ".bkg-head h3{margin:2px 0 4px;font-size:19px;color:#fde68a;letter-spacing:.2px}.bkg-head p{margin:0;font-size:12px;line-height:1.8;color:#a8b3c7}" +
    ".bkg-kicker{font-size:11px;color:#f59e0b;font-weight:700;letter-spacing:.4px}" +
    ".bkg-power{flex:0 0 auto;text-align:center;padding:8px 12px;border-radius:12px;background:rgba(245,158,11,.1);border:1px solid rgba(245,158,11,.3);min-width:84px}.bkg-power small{display:block;font-size:10px;color:#cbd5e1}.bkg-power strong{font-size:18px;color:#fbbf24}.bkg-power .bkg-when{font-size:12px;line-height:1.6;display:block;max-width:120px}" +
    ".bkg-total{display:flex;flex-wrap:wrap;align-items:center;gap:8px;padding:9px 11px;border-radius:12px;background:rgba(255,255,255,.035);border:1px dashed rgba(245,158,11,.25);margin-bottom:12px}.bkg-total>span{font-size:12px;color:#fde68a;font-weight:700}" +
    ".bkg-chips{display:flex;flex-wrap:wrap;gap:5px;margin-top:5px}.bkg-chip{font-size:10.5px;padding:2px 8px;border-radius:999px;background:rgba(148,163,184,.12);color:#cbd5e1;border:1px solid rgba(148,163,184,.2);white-space:nowrap}.bkg-chip.is-good{background:rgba(34,197,94,.12);color:#86efac;border-color:rgba(34,197,94,.3)}.bkg-chip.is-bad{background:rgba(239,68,68,.12);color:#fca5a5;border-color:rgba(239,68,68,.3)}" +
    ".bkg-seats{display:grid;gap:9px}.bkg-seat{border-radius:14px;border:1px solid rgba(148,163,184,.16);background:rgba(15,23,42,.6);overflow:hidden;transition:border-color .2s}.bkg-seat.is-filled{border-color:rgba(245,158,11,.35)}.bkg-seat.is-open{border-color:#f59e0b}" +
    ".bkg-seat-head{all:unset;box-sizing:border-box;display:flex;gap:11px;align-items:center;width:100%;padding:10px 11px;cursor:pointer}.bkg-seat-text{flex:1;min-width:0}.bkg-seat-text small{display:block;font-size:10.5px;color:#f59e0b;font-weight:700}.bkg-seat-text strong{display:block;font-size:14px;color:#f8fafc;margin:1px 0}.bkg-seat-text em{display:block;font-style:normal;font-size:11px;color:#94a3b8}" +
    ".bkg-caret{flex:0 0 auto;font-size:11px;color:#0b1220;background:#f59e0b;border-radius:999px;padding:4px 10px;font-weight:700}" +
    ".bkg-portrait{position:relative;flex:0 0 auto;width:var(--s);height:calc(var(--s)*1.2);border-radius:10px;overflow:hidden;background:linear-gradient(160deg,#3b3424,#1e293b);border:2px solid rgba(245,158,11,.55);box-shadow:0 4px 12px rgba(0,0,0,.4);display:grid;place-items:center}.bkg-portrait b{font-size:calc(var(--s)*.34);color:#fde68a;font-weight:800}.bkg-portrait img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;filter:sepia(.35) contrast(1.05)}.bkg-portrait.is-generic{border-color:rgba(148,163,184,.5)}.bkg-portrait.is-empty{border-style:dashed;border-color:rgba(148,163,184,.45);background:rgba(15,23,42,.6)}" +
    ".bkg-picker{display:grid;gap:7px;padding:0 10px 11px}.bkg-cand,.bkg-ballot{display:flex;gap:10px;align-items:center;padding:9px;border-radius:12px;background:rgba(255,255,255,.03);border:1px solid rgba(148,163,184,.14)}.bkg-cand.is-active,.bkg-ballot.is-mine{border-color:rgba(34,197,94,.45);background:rgba(34,197,94,.06)}" +
    ".bkg-cand-text,.bkg-ballot-text{flex:1;min-width:0}.bkg-cand-text strong,.bkg-ballot-text strong{font-size:13px;color:#f1f5f9;display:flex;gap:6px;align-items:center;flex-wrap:wrap}.bkg-cand-text small,.bkg-ballot-text small{display:block;font-size:11px;color:#94a3b8;margin-top:1px}" +
    ".bkg-hist{font-style:normal;font-size:9.5px;color:#fbbf24;border:1px solid rgba(251,191,36,.4);border-radius:6px;padding:0 5px}" +
    ".bkg-btn{flex:0 0 auto;border:0;border-radius:10px;padding:7px 11px;background:linear-gradient(180deg,#fbbf24,#d97706);color:#111827;font-weight:800;font-size:12px;cursor:pointer;font-family:inherit;line-height:1.4}.bkg-btn small{display:block;font-size:9.5px;font-weight:600;opacity:.8}.bkg-btn:disabled{opacity:.4;cursor:not-allowed}.bkg-btn.is-ghost{background:transparent;color:#fbbf24;border:1px solid rgba(251,191,36,.5)}.bkg-btn.is-wide{width:100%;padding:10px}" +
    ".bkg-tag{flex:0 0 auto;font-size:10.5px;color:#86efac;border:1px solid rgba(34,197,94,.4);border-radius:999px;padding:3px 8px}" +
    ".bkg-dismiss{border:1px solid rgba(239,68,68,.4);background:rgba(239,68,68,.08);color:#fca5a5;border-radius:10px;padding:8px;font-size:12px;cursor:pointer;font-family:inherit}" +
    ".bkg-mandate{padding:10px;border-radius:12px;background:rgba(59,130,246,.07);border:1px solid rgba(59,130,246,.28);margin-bottom:10px}.bkg-mandate.is-none{font-size:12px;color:#a8b3c7;line-height:1.8}.bkg-mandate-row{display:flex;gap:10px;align-items:center;margin-top:6px}.bkg-mandate-row strong{font-size:14px;color:#f8fafc}.bkg-mandate-row small{display:block;font-size:11px;color:#94a3b8}" +
    ".bkg-poll-head{display:flex;justify-content:space-between;font-size:11.5px;color:#fde68a;margin:4px 2px 8px;font-weight:700}.bkg-election .bkg-ballot{margin-bottom:7px}" +
    ".bkg-poll{position:relative;height:16px;border-radius:999px;background:rgba(148,163,184,.14);margin-top:6px;overflow:hidden}.bkg-poll i{position:absolute;inset:0 0 0 auto;background:linear-gradient(90deg,#d97706,#fbbf24);border-radius:999px}.bkg-poll b{position:relative;display:block;text-align:center;font-size:10.5px;line-height:16px;color:#fff;text-shadow:0 1px 2px #000}" +
    ".bkg-programme{font-size:11px;color:#cbd5e1;margin-top:5px}.bkg-camp{display:block;font-style:normal;font-size:10.5px;color:#fbbf24;margin-top:3px}" +
    ".bkg-campaign{display:grid;gap:6px;margin-top:4px}.bkg-campaign>small{font-size:11px;color:#94a3b8;text-align:center}.bkg-last{margin-top:10px;font-size:11.5px;line-height:1.8;color:#cbd5e1;padding:8px 10px;border-radius:10px;background:rgba(255,255,255,.03)}";
  var style = document.createElement("style"); style.textContent = css; document.head.appendChild(style);


  var css2 = ".bkc-chamber{display:grid;grid-template-columns:minmax(0,200px) minmax(0,1fr);gap:12px;align-items:center;margin-bottom:12px}@media(max-width:420px){.bkc-chamber{grid-template-columns:1fr}}" +
    ".bkc-hemi{width:100%;max-width:220px;margin:auto;display:block}.bkc-hemi .is-ruling{filter:drop-shadow(0 0 4px rgba(253,230,138,.6))}.bkc-hemi-n{fill:#fde68a;font-size:20px;font-weight:800}.bkc-hemi-s{fill:#94a3b8;font-size:10px}" +
    ".bkc-legend{display:grid;gap:5px}.bkc-fac{display:flex;align-items:center;gap:8px;padding:5px 8px;border-radius:9px;background:rgba(255,255,255,.03)}.bkc-fac.is-ruling{background:rgba(245,158,11,.1);border:1px solid rgba(245,158,11,.3)}.bkc-fac i{width:10px;height:10px;border-radius:3px;flex:0 0 auto}.bkc-fac span{flex:1;min-width:0;font-size:12px;color:#e2e8f0}.bkc-fac small{display:block;font-size:10px;color:#94a3b8}.bkc-fac em{font-style:normal;font-size:9.5px;color:#fbbf24;border:1px solid rgba(251,191,36,.4);border-radius:6px;padding:0 4px}.bkc-fac b{font-size:13px;color:#fde68a}" +
    ".bkc-debate{padding:11px;border-radius:12px;background:rgba(59,130,246,.08);border:1px solid rgba(59,130,246,.35);margin-bottom:12px;display:grid;gap:8px}.bkc-debate-head span{font-size:10.5px;color:#93c5fd;font-weight:800}.bkc-debate-head strong{display:block;color:#fff;font-size:15px}.bkc-debate-head small{font-size:11px;color:#a8b3c7}" +
    ".bkc-row{display:flex;gap:10px;align-items:center;justify-content:space-between}.bkc-row>small{font-size:10.5px;color:#94a3b8;line-height:1.7}" +
    ".bkc-vote{position:relative;height:18px;border-radius:999px;background:rgba(239,68,68,.18);overflow:hidden;margin-top:6px}.bkc-vote i{position:absolute;inset:0 0 0 auto;background:linear-gradient(90deg,#16a34a,#4ade80)}.bkc-vote.is-fail i{background:linear-gradient(90deg,#b45309,#f59e0b)}.bkc-vote span{position:absolute;top:0;bottom:0;width:2px;background:#fde68a;box-shadow:0 0 4px #000}.bkc-vote b{position:relative;display:block;text-align:center;font-size:10.5px;line-height:18px;color:#fff;text-shadow:0 1px 2px #000}" +
    ".bkc-laws{display:grid;gap:7px;margin-bottom:10px}.bkc-law{display:flex;gap:10px;align-items:center;padding:9px;border-radius:12px;background:rgba(34,197,94,.06);border:1px solid rgba(34,197,94,.3)}.bkc-law>div{flex:1;min-width:0}.bkc-law strong{color:#f1f5f9;font-size:13px}.bkc-law small{display:block;font-size:10.5px;color:#94a3b8}" +
    ".bkc-empty{font-size:11.5px;color:#a8b3c7;line-height:1.8;padding:8px 10px;border-radius:10px;background:rgba(255,255,255,.03);margin-bottom:10px}" +
    ".bkc-toggle{width:100%;border:1px dashed rgba(245,158,11,.45);background:rgba(245,158,11,.06);color:#fde68a;border-radius:12px;padding:10px;font-family:inherit;font-size:12.5px;font-weight:800;cursor:pointer}" +
    ".bkc-bills{display:grid;gap:8px;margin-top:10px}.bkc-bill{display:flex;gap:10px;align-items:center;padding:10px;border-radius:12px;background:rgba(15,23,42,.6);border:1px solid rgba(148,163,184,.16)}.bkc-bill.is-locked{opacity:.55}.bkc-bill-text{flex:1;min-width:0}.bkc-bill-text strong{font-size:13px;color:#f1f5f9}.bkc-en{display:block;font-style:normal;font-size:10px;color:#64748b;direction:ltr;text-align:right}.bkc-bill-text>small{display:block;font-size:11px;color:#94a3b8;margin-top:2px}" +
    ".bkc-lock{flex:0 0 auto;font-size:10.5px;color:#94a3b8;border:1px solid rgba(148,163,184,.35);border-radius:999px;padding:3px 8px}";
  var style2 = document.createElement("style"); style2.textContent = css2; document.head.appendChild(style2);

  function install() {
    if (typeof window.showWaitingRoom !== "function" || window.showWaitingRoom.__bkg) return false;
    var original = window.showWaitingRoom;
    var wrapped = function () { var r = original.apply(this, arguments); render(); return r; };
    wrapped.__bkg = true;
    window.showWaitingRoom = wrapped;
    return true;
  }
  if (!install()) document.addEventListener("DOMContentLoaded", install);
})();

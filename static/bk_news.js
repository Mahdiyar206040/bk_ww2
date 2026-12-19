/* Burnt Kingdoms WW2 — روزنامهٔ جهان: گزارش اتفاقات بازی (حکومت‌ها، انقلاب‌ها، انتخابات،
   جناح‌ها، بلایا، رویدادهای جهانی، تجارت، جاسوسی و بیانیه‌ها). داده از S.newspaper می‌آید. */
(function () {
  "use strict";
  var filter = "all", isOpen = false;
  function esc(v) { return String(v == null ? "" : v).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function yr(n) { return new Intl.NumberFormat("fa-IR", { useGrouping: false }).format(Number(n) || 0); }
  function paper() { return (typeof S !== "undefined" && S && S.newspaper) || { items: [], sections: {} }; }
  function items() { return Array.isArray(paper().items) ? paper().items : []; }
  function flag(code) { var c = (typeof COUNTRIES !== "undefined" && COUNTRIES[code]) || {}; return c.flag_url || ""; }
  function when(it) { return it.at ? new Date(Number(it.at) * 1000).toLocaleString("fa-IR", { month: "long", day: "numeric", hour: "2-digit", minute: "2-digit" }) : ""; }
  function flags(it) { return (it.codes || []).slice(0, 3).map(function (c) { var f = flag(c); return f ? '<img src="' + esc(f) + '" alt="" loading="lazy" onerror="this.remove()">' : ""; }).join(""); }
  function year() { return (typeof S !== "undefined" && S && S.game_year && S.game_year.year) || 1934; }

  function cardHtml() {
    var list = items();
    var lead = list[0];
    var rest = list.slice(1, 4);
    return '<section class="bkn-card" onclick="bkNewsOpen()" role="button" tabindex="0" aria-label="باز کردن روزنامهٔ جهان">' +
      '<header class="bkn-mast"><div><small>شمارهٔ سال ' + yr(year()) + '</small><strong>روزنامهٔ جهان</strong></div><span>' + yr(list.length) + " خبر</span></header>" +
      (lead ? '<article class="bkn-lead"><em style="--c:' + esc(lead.color) + '">' + esc(lead.section) + '</em><h4>' + esc(lead.headline) + "</h4>" + (lead.body ? "<p>" + esc(lead.body) + "</p>" : "") + '<small>' + esc(when(lead)) + "</small></article>" +
        (rest.length ? '<ul class="bkn-brief">' + rest.map(function (it) { return '<li><i style="background:' + esc(it.color) + '"></i><span>' + esc(it.headline) + "</span></li>"; }).join("") + "</ul>" : "")
        : '<p class="bkn-empty">هنوز خبری منتشر نشده است. با رخ دادن اتفاقات جهان، خبرنگاران گزارش می‌دهند.</p>') +
      '<div class="bkn-more">خواندن کامل روزنامه</div></section>';
  }

  function listHtml() {
    var list = items().filter(function (it) { return filter === "all" || it.kind === filter; });
    if (!list.length) return '<p class="bkn-empty">در این بخش هنوز خبری منتشر نشده است.</p>';
    var out = "", lastYear = null;
    list.forEach(function (it, i) {
      if (it.year && it.year !== lastYear) { lastYear = it.year; out += '<div class="bkn-year"><span>سال ' + yr(it.year) + "</span></div>"; }
      out += '<article class="bkn-story' + (i === 0 && filter === "all" ? " is-lead" : "") + '" style="--c:' + esc(it.color) + '"><div class="bkn-story-top"><em>' + esc(it.section) + '</em><span class="bkn-flags">' + flags(it) + "</span></div><h4>" + esc(it.headline) + "</h4>" + (it.body ? "<p>" + esc(it.body) + "</p>" : "") + "<small>" + esc(when(it)) + "</small></article>";
    });
    return out;
  }

  function overlayHtml() {
    var secs = paper().sections || {};
    var present = {}; items().forEach(function (it) { present[it.kind] = (present[it.kind] || 0) + 1; });
    var chips = [["all", "همه"]].concat(Object.keys(secs).filter(function (k) { return present[k]; }).map(function (k) { return [k, secs[k]]; }));
    return '<article class="bkn-paper" role="dialog" aria-modal="true" aria-label="روزنامهٔ جهان">' +
      '<header class="bkn-paper-head"><div><small>BURNT KINGDOMS · WORLD GAZETTE</small><strong>روزنامهٔ جهان</strong><span>گزارش رویدادهای جهان در سال ' + yr(year()) + '</span></div><button type="button" class="bkn-close" aria-label="بستن" onclick="bkNewsClose()">×</button></header>' +
      '<nav class="bkn-chips">' + chips.map(function (c) { return '<button type="button" class="' + (filter === c[0] ? "is-on" : "") + '" onclick="bkNewsFilter(\'' + c[0] + '\')">' + esc(c[1]) + "</button>"; }).join("") + "</nav>" +
      '<div class="bkn-list">' + listHtml() + "</div></article>";
  }

  function renderOverlay(keepScroll) {
    var ov = document.getElementById("bkn-overlay"); if (!ov) return;
    var list = ov.querySelector(".bkn-list"), top = list ? list.scrollTop : 0;
    var chipsBar = ov.querySelector(".bkn-chips"), left = chipsBar ? chipsBar.scrollLeft : 0;
    ov.innerHTML = overlayHtml();
    if (keepScroll) { var l2 = ov.querySelector(".bkn-list"); if (l2) l2.scrollTop = top; var c2 = ov.querySelector(".bkn-chips"); if (c2) c2.scrollLeft = left; }
  }
  window.bkNewsOpen = function () {
    var ov = document.getElementById("bkn-overlay");
    if (!ov) { ov = document.createElement("div"); ov.id = "bkn-overlay"; ov.addEventListener("click", function (e) { if (e.target === ov) window.bkNewsClose(); }); document.body.appendChild(ov); }
    isOpen = true; renderOverlay(false); document.body.classList.add("bkn-lock");
  };
  window.bkNewsClose = function () { isOpen = false; var ov = document.getElementById("bkn-overlay"); if (ov) ov.remove(); document.body.classList.remove("bkn-lock"); };
  window.bkNewsFilter = function (k) { filter = k; renderOverlay(false); };

  function renderCard() {
    try {
      if (typeof S === "undefined" || !S || S.season !== "live" || !S.p || !S.p.c) return;
      if (typeof liveTab !== "undefined" && liveTab !== "home" && liveTab !== "country") return;
      var dossier = document.getElementById("player-command-dossier"); if (!dossier) return;
      var old = dossier.querySelector(".bkn-card"); if (old) old.remove();
      var after = dossier.querySelector(".bkg-summary") || (dossier.querySelector(".dossier-header") || {}).nextElementSibling;
      if (after) after.insertAdjacentHTML("afterend", cardHtml()); else dossier.insertAdjacentHTML("beforeend", cardHtml());
    } catch (err) { console.error("newspaper card failed", err); }
    if (isOpen) renderOverlay(true);
  }

  var css = ".bkn-card{margin:14px 0;padding:14px;border-radius:16px;background:linear-gradient(170deg,#141b2a,#0b111d);border:1px solid rgba(148,163,184,.18);cursor:pointer;display:grid;gap:10px;box-shadow:0 10px 26px rgba(0,0,0,.3)}" +
    ".bkn-mast{display:flex;justify-content:space-between;align-items:flex-end;border-bottom:2px solid rgba(226,232,240,.75);padding-bottom:8px;position:relative}.bkn-mast:after{content:'';position:absolute;left:0;right:0;bottom:-6px;border-bottom:1px solid rgba(226,232,240,.35)}" +
    ".bkn-mast small{display:block;font-size:10px;color:#94a3b8;letter-spacing:.3px}.bkn-mast strong{font-size:20px;color:#f8fafc;font-weight:900;letter-spacing:-.2px}.bkn-mast span{font-size:11px;color:#94a3b8}" +
    ".bkn-lead{display:grid;gap:5px;padding-top:4px}.bkn-lead em,.bkn-story em{font-style:normal;font-size:10px;font-weight:800;color:var(--c);letter-spacing:.2px}.bkn-lead h4{margin:0;font-size:15.5px;line-height:1.7;color:#f1f5f9}.bkn-lead p{margin:0;font-size:12px;line-height:1.9;color:#cbd5e1;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}.bkn-lead small,.bkn-story small{font-size:10.5px;color:#64748b}" +
    ".bkn-brief{list-style:none;margin:0;padding:8px 0 0;border-top:1px solid rgba(148,163,184,.15);display:grid;gap:7px}.bkn-brief li{display:flex;gap:8px;align-items:flex-start;font-size:12px;color:#cbd5e1;line-height:1.7}.bkn-brief i{width:6px;height:6px;border-radius:50%;flex:none;margin-top:8px}" +
    ".bkn-more{text-align:center;font-size:12px;font-weight:700;color:#e2e8f0;padding:9px;border-radius:10px;background:rgba(148,163,184,.1);border:1px solid rgba(148,163,184,.18)}.bkn-empty{margin:0;font-size:12px;color:#94a3b8;line-height:1.9;text-align:center;padding:10px}" +
    "#bkn-overlay{position:fixed;inset:0;z-index:9000;background:rgba(2,6,15,.78);backdrop-filter:blur(4px);display:flex;align-items:flex-end;justify-content:center}body.bkn-lock{overflow:hidden}" +
    ".bkn-paper{width:min(640px,100%);max-height:92vh;display:flex;flex-direction:column;background:#0d1320;border:1px solid rgba(148,163,184,.2);border-bottom:0;border-radius:20px 20px 0 0;overflow:hidden;direction:rtl}" +
    ".bkn-paper-head{display:flex;justify-content:space-between;align-items:flex-start;gap:10px;padding:16px 16px 12px;border-bottom:3px double rgba(226,232,240,.5)}.bkn-paper-head small{display:block;font-size:9.5px;color:#64748b;letter-spacing:1px}.bkn-paper-head strong{display:block;font-size:24px;font-weight:900;color:#f8fafc}.bkn-paper-head span{font-size:11.5px;color:#94a3b8}" +
    ".bkn-close{width:36px;height:36px;border-radius:10px;border:1px solid rgba(148,163,184,.25);background:#111a2b;color:#e2e8f0;font-size:20px;cursor:pointer;flex:none}" +
    ".bkn-chips{display:flex;gap:6px;overflow-x:auto;padding:10px 14px;scrollbar-width:none;border-bottom:1px solid rgba(148,163,184,.12)}.bkn-chips::-webkit-scrollbar{display:none}.bkn-chips button{flex:none;font:inherit;font-size:12px;padding:7px 12px;border-radius:9px;border:1px solid rgba(148,163,184,.2);background:#111a2b;color:#cbd5e1;cursor:pointer}.bkn-chips button.is-on{background:#e2e8f0;color:#0f172a;border-color:#e2e8f0;font-weight:800}" +
    ".bkn-list{overflow-y:auto;overscroll-behavior:contain;padding:6px 14px calc(18px + env(safe-area-inset-bottom));display:grid;gap:0}" +
    ".bkn-year{display:flex;align-items:center;gap:10px;margin:12px 0 4px;color:#94a3b8;font-size:11px;font-weight:800}.bkn-year:before,.bkn-year:after{content:'';flex:1;border-top:1px solid rgba(148,163,184,.2)}" +
    ".bkn-story{padding:12px 0;border-bottom:1px solid rgba(148,163,184,.12);display:grid;gap:5px}.bkn-story.is-lead h4{font-size:18px}.bkn-story-top{display:flex;justify-content:space-between;align-items:center;gap:8px}.bkn-story h4{margin:0;font-size:14.5px;line-height:1.7;color:#f1f5f9}.bkn-story p{margin:0;font-size:12.5px;line-height:1.95;color:#cbd5e1}" +
    ".bkn-flags{display:flex;gap:4px}.bkn-flags img{width:24px;height:16px;object-fit:cover;border-radius:3px;box-shadow:0 0 0 1px rgba(255,255,255,.15)}";
  var style = document.createElement("style"); style.textContent = css; document.head.appendChild(style);

  var tries = 0;
  (function install() {
    if (typeof window.showWaitingRoom === "function" && !window.showWaitingRoom.__bkn) {
      var original = window.showWaitingRoom;
      var wrapped = function () { var r = original.apply(this, arguments); renderCard(); return r; };
      wrapped.__bkn = true; wrapped.__bkg = original.__bkg;
      window.showWaitingRoom = wrapped;
      renderCard();
      return;
    }
    if (++tries < 200) setTimeout(install, 200);
  })();
})();

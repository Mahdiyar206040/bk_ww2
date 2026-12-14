/* Burnt Kingdoms WW2 - روحیهٔ ملی (درخت راهبردهای ملی)
 * زیرمجموعهٔ «تصمیمات داخلی». تعریف فوکوس‌ها از S.focus_tree (national_focus.py) و وضعیت بازیکن
 * از S.p.national_focus می‌آید؛ شروع و لغو با gameAction انجام می‌شود. */
(function () {
  'use strict';

  var COVER = "https://commons.wikimedia.org/wiki/Special:FilePath/Palace_of_Westminster,_London_-_Feb_2007.jpg?width=1600";
  var COVER_FALLBACK = "https://commons.wikimedia.org/wiki/Special:FilePath/Palace_of_the_League_of_Nations,_Geneva.jpg?width=1600";
  var COL = 156, ROW = 172, PAD_X = 22, PAD_TOP = 66, NODE_W = 136;
  var openId = null, timer = null, refreshAsked = false, scrollMemo = null;

  var SVG = {
    check: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.2 4.2L19 7" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    lock: '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="10.5" width="14" height="10" rx="2.2" fill="currentColor"/><path d="M8 10.5V8a4 4 0 0 1 8 0v2.5" fill="none" stroke="currentColor" stroke-width="2.4"/></svg>',
    cross: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"/></svg>',
    clock: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8.5" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="M12 7.5V12l3 2" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>',
    cal: '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="5.5" width="16" height="14.5" rx="2" fill="none" stroke="currentColor" stroke-width="2"/><path d="M4 10h16M9 3.5v4M15 3.5v4" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
    close: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 7l10 10M17 7L7 17" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>',
    star: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3.5l2.6 5.5 6 .8-4.4 4.1 1.1 5.9L12 17l-5.3 2.8 1.1-5.9L3.4 9.8l6-.8z" fill="currentColor"/></svg>',
    excl: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h16M8 8l-4 4 4 4M16 8l4 4-4 4" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
  };
  var BRANCH_SVG = {
    politics: '<svg viewBox="0 0 24 24"><path d="M3 20h18M5 17h14M6 17V10m4 7v-7m4 7v-7m4 7v-7M3.5 9L12 4l8.5 5z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>',
    industry: '<svg viewBox="0 0 24 24"><path d="M3 20V11l5 3V11l5 3V7l3 0v6l5-2v9z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>',
    science: '<svg viewBox="0 0 24 24"><path d="M9.5 3.5h5M10.5 3.5v6L5 19a1.3 1.3 0 0 0 1.1 2h11.8A1.3 1.3 0 0 0 19 19l-5.5-9.5v-6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M7.5 15h9" stroke="currentColor" stroke-width="1.8"/></svg>',
    army: '<svg viewBox="0 0 24 24"><path d="M12 3l7 3v5c0 4.6-3 8.2-7 10-4-1.8-7-5.4-7-10V6z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M8.5 11.5l2.4 2.4 4.6-4.6" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>',
    airnavy: '<svg viewBox="0 0 24 24"><path d="M12 3v14M7 8h10M5 13c0 4 3.2 7 7 7s7-3 7-7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><circle cx="12" cy="4" r="1.6" fill="currentColor"/></svg>',
    society: '<svg viewBox="0 0 24 24"><circle cx="8" cy="8" r="3" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="16.5" cy="9" r="2.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M2.5 20c.6-3.6 2.8-5.5 5.5-5.5s4.9 1.9 5.5 5.5M13.5 15.2c.9-.5 1.9-.7 3-.7 2.3 0 4.2 1.7 4.7 5.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>'
  };

  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function fa(n) { try { return new Intl.NumberFormat("fa-IR").format(Number(n) || 0); } catch (e) { return String(n); } }
  function faYear(y) { return String(y).replace(/[0-9]/g, function (c) { return "۰۱۲۳۴۵۶۷۸۹"[c]; }); }
  function data() { return (typeof S !== "undefined" && S && S.focus_tree) || { branches: [], focuses: [] }; }
  function fmap() { var m = {}; (data().focuses || []).forEach(function (f) { m[f.id] = f; }); return m; }
  function bmap() { var m = {}; (data().branches || []).forEach(function (b) { m[b.id] = b; }); return m; }
  function nstate() {
    var nf = (S.p && S.p.national_focus) || {};
    return { done: Array.isArray(nf.completed) ? nf.completed : [], active: nf.active && nf.active.id ? nf.active : null };
  }
  function year() { return Number((S.game_year || {}).year) || 1934; }
  function finishAt(a, f) { return Number(a.finish_at) || (Number(a.started_at) + (f ? f.hours * 3600 : 0)); }
  function dur(sec) {
    sec = Math.max(0, Math.round(sec));
    var h = Math.floor(sec / 3600), m = Math.floor((sec % 3600) / 60), s = sec % 60;
    if (h >= 24) return fa(Math.floor(h / 24)) + " روز و " + fa(h % 24) + " ساعت";
    if (h) return fa(h) + " ساعت و " + fa(m) + " دقیقه";
    return fa(m) + ":" + (s < 10 ? "۰" : "") + fa(s);
  }
  function mono(f) {
    var words = String(f.title || "").split(/\s+/).filter(Boolean);
    return esc((words[0] || "").charAt(0) + (words[1] ? words[1].charAt(0) : ""));
  }

  function status(f, st) {
    if (st.done.indexOf(f.id) !== -1) return "done";
    if (st.active && st.active.id === f.id) return "active";
    var taken = st.done.concat(st.active ? [st.active.id] : []);
    for (var i = 0; i < f.exclusive.length; i++) if (taken.indexOf(f.exclusive[i]) !== -1) return "blocked";
    for (var j = 0; j < f.prereqs.length; j++) if (st.done.indexOf(f.prereqs[j]) === -1) return "locked";
    if (f.any_of.length && !f.any_of.some(function (p) { return st.done.indexOf(p) !== -1; })) return "locked";
    if (f.year && year() < f.year) return "year";
    return st.active ? "waiting" : "ready";
  }
  var STATUS_FA = { done: "تکمیل‌شده", active: "در حال اجرا", ready: "آمادهٔ انتخاب", waiting: "آماده · پس از فوکوس فعلی", locked: "نیازمند پیش‌نیاز", year: "قفل سال", blocked: "مسیر بسته‌شده" };

  /* ---- تصاویر ویکی‌پدیا با ذخیرهٔ محلی ---- */
  var memo = {};
  function wikiImg(title) {
    if (!title) return Promise.resolve("");
    if (memo[title]) return memo[title];
    var key = "bk_nf_img:" + title, c = "";
    try { c = localStorage.getItem(key) || ""; } catch (e) {}
    if (c) return (memo[title] = Promise.resolve(c));
    memo[title] = fetch("https://en.wikipedia.org/w/api.php?action=query&format=json&origin=*&redirects=1&prop=pageimages&piprop=thumbnail&pithumbsize=420&titles=" + encodeURIComponent(title))
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (j) {
        var u = "", pages = j && j.query && j.query.pages;
        if (pages) Object.keys(pages).forEach(function (k) { if (!u && pages[k].thumbnail) u = pages[k].thumbnail.source; });
        if (u) try { localStorage.setItem(key, u); } catch (e) {}
        return u;
      }).catch(function () { return ""; });
    return memo[title];
  }
  function hydrate(root) {
    Array.prototype.forEach.call((root || document).querySelectorAll("img[data-nf-wiki]:not([data-done])"), function (img) {
      img.setAttribute("data-done", "1");
      wikiImg(img.getAttribute("data-nf-wiki")).then(function (u) {
        if (!u) return;
        img.onload = function () { img.classList.add("ok"); };
        img.src = u;
      });
    });
  }

  /* ---- CSS ---- */
  function css() {
    if (document.getElementById("bk-nf-css")) return;
    var st = document.createElement("style");
    st.id = "bk-nf-css";
    st.textContent = [
      ".nf{--g:#e3bd6a;--g2:#f6dc9c;--line:#8b7445;--bg:#0b1320;position:relative}",
      ".nf svg{display:block;width:100%;height:100%}",
      ".nf-hero{position:relative;border-radius:18px;overflow:hidden;min-height:196px;border:1px solid rgba(227,189,106,.32);box-shadow:0 18px 40px rgba(0,0,0,.45)}",
      ".nf-hero img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;filter:grayscale(.35) sepia(.45) brightness(.58) contrast(1.05)}",
      ".nf-hero:after{content:'';position:absolute;inset:0;background:linear-gradient(180deg,rgba(8,12,20,.1),rgba(8,12,20,.6) 55%,rgba(8,12,20,.97)),radial-gradient(90% 70% at 100% 0,rgba(227,189,106,.2),transparent 60%)}",
      ".nf-hero-copy{position:relative;z-index:1;padding:84px 16px 16px}",
      ".nf-hero-copy small{display:inline-block;padding:3px 10px;border-radius:999px;background:var(--g);color:#1a1307;font-size:10px;font-weight:800}",
      ".nf-hero-copy h3{margin:8px 0 4px;font-size:23px;color:#fff4dc;text-shadow:0 2px 14px rgba(0,0,0,.7)}",
      ".nf-hero-copy p{margin:0;max-width:600px;font-size:11.5px;line-height:1.95;color:#d5dce7}",
      ".nf-current{position:relative;display:flex;gap:13px;align-items:center;margin:12px 0;padding:13px;border-radius:16px;background:linear-gradient(135deg,#16233a,#0c1525);border:1px solid rgba(227,189,106,.35);overflow:hidden}",
      ".nf-current:before{content:'';position:absolute;inset:0;background:repeating-linear-gradient(135deg,rgba(227,189,106,.04) 0 8px,transparent 8px 16px);pointer-events:none}",
      ".nf-current.empty{border-style:dashed;border-color:rgba(148,163,184,.35)}",
      ".nf-current .medal{flex:none;width:68px;height:68px}",
      ".nf-current .tx{flex:1;min-width:0;position:relative}.nf-current small{font-size:9.5px;color:#a7b3c6}.nf-current strong{display:block;font-size:14px;color:#fff1cf;margin:2px 0 6px}",
      ".nf-current .rw{display:flex;flex-wrap:wrap;gap:5px;margin-top:7px}.nf-current .rw span{font-size:9.5px;padding:2px 8px;border-radius:999px;background:rgba(74,222,128,.12);border:1px solid rgba(74,222,128,.3);color:#bbf7d0}",
      ".nf-bar{height:8px;border-radius:9px;background:rgba(2,6,23,.7);border:1px solid rgba(227,189,106,.25);overflow:hidden}.nf-bar b{display:block;height:100%;background:linear-gradient(90deg,#b7832b,#f6dc9c,#b7832b);background-size:200% 100%;animation:nfFlow 3s linear infinite}",
      "@keyframes nfFlow{to{background-position:-200% 0}}",
      ".nf-time{display:flex;justify-content:space-between;margin-top:5px;font-size:10px;color:#cbd5e1}.nf-time b{color:var(--g2);font-variant-numeric:tabular-nums}",
      ".nf-cancel{position:relative;flex:none;align-self:flex-start;padding:6px 10px;border-radius:10px;border:1px solid rgba(248,113,113,.45);background:transparent;color:#fca5a5;font:inherit;font-size:10px;cursor:pointer}",
      ".nf-stats{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:0 0 12px}",
      ".nf-stat{padding:10px;border-radius:14px;background:linear-gradient(160deg,#121e33,#0a1322);border:1px solid #1f2f4b}.nf-stat small{display:block;font-size:9.5px;color:#93a3bb}.nf-stat strong{display:block;margin-top:2px;font-size:19px;color:#fff1cf;font-variant-numeric:tabular-nums}",
      ".nf-stat .tiny{display:block;font-size:9px;color:#8796ae;margin-top:2px}",
      ".nf-bonus{display:flex;flex-wrap:wrap;gap:6px;margin:-4px 0 12px}.nf-bonus span{font-size:9.5px;padding:3px 9px;border-radius:999px;background:rgba(96,165,250,.1);border:1px solid rgba(96,165,250,.3);color:#bfdbfe}",
      ".nf-chips{display:flex;gap:7px;overflow-x:auto;padding:2px 2px 9px;scrollbar-width:none}.nf-chips::-webkit-scrollbar{display:none}",
      ".nf-chip{flex:none;display:flex;align-items:center;gap:7px;padding:7px 11px;border-radius:12px;border:1px solid #26385a;background:#0e192c;color:#cbd5e1;font:inherit;font-size:11px;cursor:pointer;transition:.2s}",
      ".nf-chip i{width:17px;height:17px;color:var(--g)}.nf-chip small{font-size:9px;color:#8191aa}",
      ".nf-chip:active{transform:scale(.97)}.nf-chip.on{border-color:rgba(227,189,106,.7);background:linear-gradient(135deg,rgba(227,189,106,.2),rgba(120,80,20,.2));color:#fff3d6}",
      ".nf-scroll{position:relative;overflow:auto;border-radius:18px;border:1px solid #23324d;background:#0a111d;max-height:74vh;-webkit-overflow-scrolling:touch;overscroll-behavior:contain;box-shadow:inset 0 0 60px rgba(0,0,0,.55)}",
      ".nf-canvas{position:relative;background:radial-gradient(60% 40% at 50% 0,rgba(227,189,106,.07),transparent 70%),repeating-linear-gradient(0deg,rgba(148,163,184,.045) 0 1px,transparent 1px 34px),repeating-linear-gradient(90deg,rgba(148,163,184,.045) 0 1px,transparent 1px 34px),linear-gradient(180deg,#0f1828,#0a111c)}",
      ".nf-band{position:absolute;top:0;bottom:0;border-left:1px solid rgba(227,189,106,.09);border-right:1px solid rgba(227,189,106,.09)}",
      ".nf-band:nth-child(even){background:rgba(255,255,255,.012)}",
      ".nf-band-h{position:sticky;top:0;z-index:3;display:flex;align-items:center;justify-content:center;gap:7px;height:40px;margin:0 6px;border-bottom:1px solid rgba(227,189,106,.3);background:linear-gradient(180deg,rgba(15,24,40,.98),rgba(15,24,40,.85));color:#f3d491;font-size:12px;font-weight:700;direction:rtl}",
      ".nf-band-h i{width:16px;height:16px}",
      ".nf-lines{position:absolute;inset:0;pointer-events:none;z-index:1}",
      ".nf-node{position:absolute;z-index:2;width:" + NODE_W + "px;display:flex;flex-direction:column;align-items:center;gap:0;padding:0;border:0;background:none;color:#e5e7eb;font:inherit;cursor:pointer;direction:rtl;-webkit-tap-highlight-color:transparent}",
      ".nf-node:active .medal{transform:scale(.95)}",
      ".medal{display:block;position:relative;width:76px;height:76px;padding:3px;clip-path:polygon(29% 0,71% 0,100% 29%,100% 71%,71% 100%,29% 100%,0 71%,0 29%);background:linear-gradient(145deg,#f6e2a8,#8a6a2f 45%,#e8c877 70%,#6b5326);transition:transform .15s,filter .2s}",
      ".medal .in{display:block;position:relative;width:100%;height:100%;clip-path:polygon(29% 0,71% 0,100% 29%,100% 71%,71% 100%,29% 100%,0 71%,0 29%);overflow:hidden;background:radial-gradient(circle at 35% 30%,#2a3b57,#0d1625);box-shadow:inset 0 0 0 2px rgba(0,0,0,.55)}",
      ".medal .in img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity .45s;filter:sepia(.35) saturate(.85) contrast(1.05)}.medal .in img.ok{opacity:1}",
      ".medal .mono{position:absolute;inset:0;display:grid;place-items:center;font-size:22px;font-weight:800;color:rgba(246,220,156,.55)}.medal .mono.bi svg{width:34px;height:34px}",
      ".medal .ring{position:absolute;inset:0;width:100%;height:100%;transform:rotate(-90deg)}",".medal-wrap{position:relative;display:block;width:76px;height:76px;filter:drop-shadow(0 6px 10px rgba(0,0,0,.55))}",
      ".medal-wrap .mk{position:absolute;z-index:2;bottom:-4px;left:-4px;width:24px;height:24px;border-radius:7px;padding:4px;box-shadow:0 2px 6px rgba(0,0,0,.6);border:1px solid rgba(0,0,0,.4)}",
      ".nf-plate{position:relative;margin-top:-6px;width:100%;height:62px;display:flex;flex-direction:column;justify-content:center;padding:10px 7px 5px;border-radius:9px;background:linear-gradient(180deg,#1b2a42,#101b2d);border:1px solid #344a6e;text-align:center;box-shadow:0 6px 14px rgba(0,0,0,.4)}",
      ".nf-plate strong{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;font-size:10px;line-height:1.45;color:#eef2f7}.nf-plate small{display:flex;align-items:center;justify-content:center;gap:3px;margin-top:2px;font-size:8.5px;color:#93a3bb}.nf-plate small i{width:10px;height:10px}",
      ".nf-node.done .nf-plate{background:linear-gradient(180deg,#5a4214,#2c200b);border-color:#d6aa52}.nf-node.done .nf-plate strong{color:#fff1cf}.nf-node.done .medal-wrap{filter:drop-shadow(0 0 10px rgba(227,189,106,.55))}",
      ".nf-node.done .mk{background:#e3bd6a;color:#1a1307}",
      ".nf-node.active .nf-plate{border-color:#60a5fa;background:linear-gradient(180deg,#1b3560,#0f1e38)}.nf-node.active .medal-wrap{animation:nfPulse 2s ease-in-out infinite}",
      "@keyframes nfPulse{0%,100%{filter:drop-shadow(0 0 4px rgba(96,165,250,.4))}50%{filter:drop-shadow(0 0 14px rgba(96,165,250,.9))}}",
      ".nf-node.ready .nf-plate{border-color:rgba(74,222,128,.7)}.nf-node.ready .medal-wrap{filter:drop-shadow(0 0 8px rgba(74,222,128,.55))}",
      ".nf-node.ready .nf-plate small{color:#86efac}",
      ".nf-node.waiting .nf-plate{border-color:rgba(74,222,128,.35)}",
      ".nf-node.locked .medal,.nf-node.year .medal{filter:grayscale(.85) brightness(.7)}.nf-node.locked .nf-plate,.nf-node.year .nf-plate{opacity:.72}",
      ".nf-node.locked .mk,.nf-node.year .mk{background:#334155;color:#cbd5e1}",
      ".nf-node.year .nf-plate small{color:#c4b5fd}",
      ".nf-node.blocked .medal{filter:grayscale(1) brightness(.5)}.nf-node.blocked .nf-plate{opacity:.55;border-color:rgba(248,113,113,.5)}.nf-node.blocked .mk{background:#b91c1c;color:#fff}",
      ".nf-node.focus-hl .nf-plate{outline:2px solid var(--g2);outline-offset:2px}",
      ".nf-legend{display:flex;flex-wrap:wrap;gap:6px 14px;margin:10px 2px 0;font-size:9.5px;color:#93a3bb}.nf-legend span{display:flex;align-items:center;gap:5px}.nf-legend b{width:10px;height:10px;border-radius:50%;background:var(--c)}",
      ".nf-legend .ln{width:22px;height:0;border-top:2px solid var(--c)}.nf-legend .ln.d{border-top-style:dashed}",
      ".nf-hint{font-size:10px;color:#8796ae;margin:8px 2px 0;line-height:1.8}",
      ".nf-sheet-bg{position:fixed;inset:0;z-index:9999;background:rgba(2,6,15,.74);backdrop-filter:blur(4px);display:flex;align-items:flex-end;justify-content:center;animation:nfFade .2s}",
      "@keyframes nfFade{from{opacity:0}}",
      ".nf-sheet{width:100%;max-width:560px;max-height:88vh;overflow:auto;border-radius:22px 22px 0 0;background:#0b1424;border:1px solid #2a3e62;border-bottom:0;box-shadow:0 -20px 50px rgba(0,0,0,.6);animation:nfUp .28s cubic-bezier(.2,.9,.3,1.1)}",
      "@keyframes nfUp{from{transform:translateY(40%)}}",
      ".nf-sheet-img{position:relative;height:176px;overflow:hidden;background:linear-gradient(135deg,#1b2940,#0a1320)}.nf-sheet-img img{width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity .4s;filter:sepia(.35) brightness(.78)}.nf-sheet-img img.ok{opacity:1}",
      ".nf-sheet-img:after{content:'';position:absolute;inset:0;background:linear-gradient(180deg,transparent 25%,#0b1424)}",
      ".nf-x{position:absolute;top:10px;left:10px;z-index:2;width:34px;height:34px;padding:8px;border-radius:50%;border:0;background:rgba(2,6,23,.7);color:#fff;cursor:pointer}",
      ".nf-sheet-body{position:relative;z-index:1;margin-top:-40px;padding:0 16px 20px}",
      ".nf-sheet-body h4{margin:0;font-size:19px;color:#fff3d6}",
      ".nf-tags{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0}.nf-tags span{display:flex;align-items:center;gap:4px;font-size:10px;padding:4px 9px;border-radius:999px;background:#13213a;border:1px solid #2a3f64;color:#cbd5e1}.nf-tags span i{width:11px;height:11px}",
      ".nf-tags .g{border-color:rgba(227,189,106,.55);color:#f6dc9c}.nf-tags .r{border-color:rgba(248,113,113,.5);color:#fecaca}.nf-tags .v{border-color:rgba(167,139,250,.55);color:#ddd6fe}",
      ".nf-sheet-body p{font-size:12px;line-height:2;color:#cfd8e6;margin:6px 0}",
      ".nf-box{margin-top:10px;padding:10px 12px;border-radius:13px;background:#0f1b30;border:1px solid #1f3254}.nf-box h5{margin:0 0 6px;font-size:11px;color:#f3d491}",
      ".nf-box ul{margin:0;padding:0;list-style:none}.nf-box li{display:flex;align-items:center;gap:7px;font-size:11px;line-height:2;color:#dbe4ef}.nf-box li i{flex:none;width:15px;height:15px;padding:2px;border-radius:50%}",
      ".nf-box li.ok i{background:rgba(74,222,128,.18);color:#86efac}.nf-box li.no i{background:rgba(248,113,113,.16);color:#fca5a5}.nf-box li.rw i{background:rgba(227,189,106,.18);color:#f6dc9c}",
      ".nf-box.reward{border-color:rgba(74,222,128,.3);background:linear-gradient(160deg,rgba(20,83,45,.25),#0f1b30)}",
      ".nf-box.excl{border-color:rgba(248,113,113,.3)}",
      ".nf-go{width:100%;margin-top:14px;padding:13px;border:0;border-radius:14px;font:inherit;font-size:13px;font-weight:800;cursor:pointer;color:#1a1307;background:linear-gradient(135deg,#f6dc9c,#e3bd6a 55%,#b7832b);box-shadow:0 10px 24px rgba(227,189,106,.25)}",
      ".nf-go:disabled{cursor:not-allowed;color:#94a3b8;background:#1a2740;box-shadow:none}.nf-go.cancel{background:transparent;color:#fca5a5;border:1px solid rgba(239,68,68,.45);box-shadow:none}",
      "@media (min-width:640px){.nf-sheet-bg{align-items:center}.nf-sheet{border-radius:22px;border-bottom:1px solid #2a3e62}}",
      "@media (max-width:420px){.nf-stats{gap:6px}.nf-stat strong{font-size:16px}.nf-current .medal{width:58px;height:58px}}"
    ].join("");
    document.head.appendChild(st);
  }

  /* ---- canvas geometry (RTL: first branch on the right) ---- */
  /* چیدمان متقارن: هر شاخه ستونی به پهنای پرجمعیت‌ترین ردیفش دارد و فوکوس‌های هر ردیف
   * دقیقاً وسط همان ستون چیده می‌شوند؛ ردیف‌ها فشرده می‌شوند تا فاصلهٔ خالی نامتقارن نماند. */
  var layoutMemo = null, layoutKey = "";
  function layout() {
    var fs = data().focuses || [], key = fs.length + ":" + fs.map(function (f) { return f.id + f.x + "," + f.y; }).join("|");
    if (layoutMemo && key === layoutKey) return layoutMemo;
    var branches = (data().branches || []).map(function (b) { return b.id; });
    fs.forEach(function (f) { if (branches.indexOf(f.branch) === -1) branches.push(f.branch); });
    var at = {}, bands = {}, start = 0, maxY = 0;
    var ys = []; fs.forEach(function (f) { if (ys.indexOf(f.y) === -1) ys.push(f.y); });
    ys.sort(function (a, b) { return a - b; });
    var rowOf = {}; ys.forEach(function (y, i) { rowOf[y] = i; });
    branches.forEach(function (bid) {
      var list = fs.filter(function (f) { return f.branch === bid; });
      if (!list.length) return;
      var rows = {};
      list.forEach(function (f) { var r = rowOf[f.y]; (rows[r] = rows[r] || []).push(f); });
      var width = 0;
      Object.keys(rows).forEach(function (r) { width = Math.max(width, rows[r].length); });
      width = Math.max(width, 2);
      Object.keys(rows).forEach(function (r) {
        var row = rows[r].sort(function (a, b) { return a.x - b.x; }), off = (width - row.length) / 2;
        row.forEach(function (f, i) { at[f.id] = { col: start + off + i, row: +r }; if (+r > maxY) maxY = +r; });
      });
      bands[bid] = { start: start, width: width };
      start += width;
    });
    layoutKey = key;
    return (layoutMemo = { at: at, bands: bands, cols: start, maxY: maxY });
  }
  function geo() {
    var L = layout();
    return { L: L, cols: L.cols, maxY: L.maxY, w: L.cols * COL + PAD_X * 2, h: PAD_TOP + (L.maxY + 1) * ROW + 10 };
  }
  function cell(f, g) { return g.L.at[f.id] || { col: 0, row: 0 }; }
  function pos(f, g) { var c = cell(f, g); return { left: Math.round(PAD_X + (g.cols - 1 - c.col) * COL + (COL - NODE_W) / 2), top: PAD_TOP + c.row * ROW }; }

  function medal(f, s, big) {
    var mk = s === "done" ? SVG.check : s === "blocked" ? SVG.cross : (s === "locked" || s === "year") ? SVG.lock : "";
    var ring = "";
    if (s === "active") {
      var st = nstate(), a = st.active, fin = finishAt(a, f), tot = Math.max(1, fin - a.started_at);
      var pct = Math.min(1, Math.max(0, (Date.now() / 1000 - a.started_at) / tot)), C = 2 * Math.PI * 46;
      ring = '<svg class="ring" viewBox="0 0 100 100"><circle cx="50" cy="50" r="46" fill="none" stroke="rgba(2,6,23,.7)" stroke-width="6"/><circle data-nf-ring="' + fin + '" data-nf-start="' + a.started_at + '" cx="50" cy="50" r="46" fill="none" stroke="#60a5fa" stroke-width="6" stroke-linecap="round" stroke-dasharray="' + C.toFixed(1) + '" stroke-dashoffset="' + (C * (1 - pct)).toFixed(1) + '"/></svg>';
    }
    var icon = BRANCH_SVG[f.branch] ? '<span class="mono bi">' + BRANCH_SVG[f.branch] + "</span>" : '<span class="mono">' + mono(f) + "</span>";
    var inner = '<span class="medal"' + (big ? ' style="width:100%;height:100%"' : "") + '><span class="in">' + icon + '<img data-nf-wiki="' + esc(f.wiki) + '" alt=""></span>' + ring + "</span>";
    if (big) return inner;
    return '<span class="medal-wrap">' + inner + (mk ? '<span class="mk">' + mk + "</span>" : "") + "</span>";
  }

  function nodeHtml(f, st, g) {
    var s = status(f, st), p = pos(f, g), sub;
    if (s === "done") sub = "تکمیل‌شده";
    else if (s === "active") sub = '<i>' + SVG.clock + '</i><span data-nf-left="' + finishAt(st.active, f) + '">' + dur(finishAt(st.active, f) - Date.now() / 1000) + "</span>";
    else if (s === "year") sub = '<i>' + SVG.cal + "</i>از سال " + faYear(f.year);
    else if (s === "blocked") sub = "مسیر بسته شد";
    else sub = '<i>' + SVG.clock + "</i>" + fa(f.hours) + " ساعت";
    return '<button type="button" class="nf-node ' + s + (openId === f.id ? " focus-hl" : "") + '" data-nf="' + esc(f.id) + '" style="left:' + p.left + "px;top:" + p.top + 'px" onclick="openFocusDetail(\'' + esc(f.id) + '\')">' +
      medal(f, s) + '<span class="nf-plate"><strong>' + esc(f.title) + "</strong><small>" + sub + "</small></span></button>";
  }

  function linesSvg(st, g) {
    var map = fmap(), out = "", drawn = {};
    function anchor(f, where) {
      var p = pos(f, g), cx = p.left + NODE_W / 2;
      if (where === "bottom") return { x: cx, y: p.top + 132 };
      if (where === "top") return { x: cx, y: p.top };
      return { x: cx, y: p.top + 38 };
    }
    (data().focuses || []).forEach(function (f) {
      var links = f.prereqs.map(function (id) { return { id: id, dash: false }; }).concat(f.any_of.map(function (id) { return { id: id, dash: true }; }));
      links.forEach(function (l) {
        var par = map[l.id];
        if (!par) return;
        var a = anchor(par, "bottom"), b = anchor(f, "top"), my = Math.round(b.y - 22);
        var done = st.done.indexOf(par.id) !== -1, col = done ? "#e3bd6a" : "#4a5f84";
        out += '<path d="M' + a.x + " " + a.y + " V " + my + " H " + b.x + " V " + b.y + '" fill="none" stroke="' + col + '" stroke-width="' + (done ? 2.6 : 2) + '"' + (l.dash ? ' stroke-dasharray="6 5"' : "") + ' stroke-linejoin="round" opacity="' + (done ? 1 : .8) + '"/>';
      });
      f.exclusive.forEach(function (oid) {
        var o = map[oid];
        if (!o || cell(o, g).row !== cell(f, g).row) return;
        var key = [f.id, oid].sort().join("|");
        if (drawn[key]) return;
        // only link direct neighbours in the row
        var cf = cell(f, g).col, co = cell(o, g).col;
        var between = f.exclusive.some(function (k) { var m = map[k]; if (!m || m.id === oid) return false; var cm = cell(m, g); return cm.row === cell(f, g).row && (cm.col - cf) * (cm.col - co) < 0; });
        drawn[key] = 1;
        if (between || Math.abs(cf - co) > 1.01) {
          var ta = anchor(f, "top"), tb = anchor(o, "top"), ax = (ta.x + tb.x) / 2, ay = ta.y - 26;
          out += '<path d="M' + ta.x + " " + (ta.y + 6) + " Q " + ax + " " + (ay - 22) + " " + tb.x + " " + (tb.y + 6) + '" fill="none" stroke="#dc2626" stroke-width="2.2" stroke-dasharray="5 4" opacity=".85"/>' +
            '<circle cx="' + ax + '" cy="' + (ay - 8) + '" r="9" fill="#1a0b0b" stroke="#dc2626" stroke-width="2"/>' +
            '<path d="M' + (ax - 3.5) + " " + (ay - 11.5) + " L " + (ax + 3.5) + " " + (ay - 4.5) + " M " + (ax + 3.5) + " " + (ay - 11.5) + " L " + (ax - 3.5) + " " + (ay - 4.5) + '" stroke="#fca5a5" stroke-width="2" stroke-linecap="round"/>';
          return;
        }
        var a = anchor(f, "mid"), b = anchor(o, "mid"), x1 = Math.min(a.x, b.x) + 42, x2 = Math.max(a.x, b.x) - 42, mx = (x1 + x2) / 2;
        out += '<path d="M' + x1 + " " + a.y + " H " + x2 + '" stroke="#dc2626" stroke-width="2.4" opacity=".85"/>' +
          '<circle cx="' + mx + '" cy="' + a.y + '" r="10" fill="#1a0b0b" stroke="#dc2626" stroke-width="2"/>' +
          '<path d="M' + (mx - 4) + " " + (a.y - 4) + " L " + (mx + 4) + " " + (a.y + 4) + " M " + (mx + 4) + " " + (a.y - 4) + " L " + (mx - 4) + " " + (a.y + 4) + '" stroke="#fca5a5" stroke-width="2" stroke-linecap="round"/>';
      });
    });
    return '<svg class="nf-lines" width="' + g.w + '" height="' + g.h + '" viewBox="0 0 ' + g.w + " " + g.h + '">' + out + "</svg>";
  }

  function bandsHtml(g) {
    var fs = data().focuses || [];
    return (data().branches || []).map(function (b) {
      var band = g.L.bands[b.id];
      if (!band) return "";
      var left = PAD_X + (g.cols - band.start - band.width) * COL, width = band.width * COL;
      return '<div class="nf-band" data-nf-band="' + b.id + '" style="left:' + left + "px;width:" + width + 'px"><div class="nf-band-h"><i>' + (BRANCH_SVG[b.id] || "") + "</i>" + esc(b.fa) + "</div></div>";
    }).join("");
  }

  function rewardChips(f) { return (f.reward_fa || []).map(function (r) { return "<span>" + esc(r) + "</span>"; }).join(""); }

  function viewHtml() {
    var st = nstate(), map = fmap(), fs = data().focuses || [], g = geo();
    var back = '<button type="button" class="management-back" onclick="setManagementSection(\'internal\')">بازگشت به تصمیمات داخلی</button>';
    var head = '<div class="management-section-title"><div><small>تصمیمات داخلی · راهبرد کشور</small><h3>روحیهٔ ملی</h3></div></div>';
    var hero = '<section class="nf-hero"><img src="' + COVER + '" alt="" onerror="if(!this.dataset.f){this.dataset.f=1;this.src=\'' + COVER_FALLBACK + '\'}else{this.remove()}"><div class="nf-hero-copy"><small>درخت فوکوس ملی</small><h3>مسیر کشور را انتخاب کنید</h3>' +
      "<p>هر فوکوس هدفی ملی است که مدتی طول می‌کشد و پس از تکمیل پاداش می‌دهد. در هر لحظه فقط یک فوکوس اجرا می‌شود. بعضی مسیرها با هم ناسازگارند: با انتخاب یکی، بقیه برای همیشه بسته می‌شوند.</p></div></section>";
    var cur;
    if (st.active && map[st.active.id]) {
      var af = map[st.active.id], fin = finishAt(st.active, af), tot = Math.max(1, fin - st.active.started_at), pct = Math.min(100, Math.max(0, (Date.now() / 1000 - st.active.started_at) / tot * 100));
      cur = '<section class="nf-current"><span class="medal" onclick="openFocusDetail(\'' + esc(af.id) + '\')">' + medal(af, "active", true) + '</span><div class="tx"><small>فوکوس در حال اجرا</small><strong>' + esc(af.title) + "</strong>" +
        '<div class="nf-bar"><b data-nf-bar="' + fin + '" data-nf-start="' + st.active.started_at + '" style="width:' + pct.toFixed(1) + '%"></b></div>' +
        '<div class="nf-time"><span>زمان باقی‌مانده</span><b data-nf-left="' + fin + '">' + dur(fin - Date.now() / 1000) + "</b></div>" +
        '<div class="rw">' + rewardChips(af) + '</div></div><button type="button" class="nf-cancel" onclick="cancelNationalFocus()">لغو</button></section>';
    } else {
      cur = '<section class="nf-current empty"><div class="tx"><small>فوکوس در حال اجرا</small><strong>هیچ فوکوسی در حال اجرا نیست</strong><small>یکی از فوکوس‌های سبز را از درخت انتخاب کنید تا کشور روی آن کار کند.</small></div></section>';
    }
    var done = st.done.filter(function (id) { return map[id]; }).length;
    var ready = fs.filter(function (f) { var s = status(f, st); return s === "ready" || s === "waiting"; }).length;
    var stats = '<div class="nf-stats"><div class="nf-stat"><small>فوکوس‌های تکمیل‌شده</small><strong>' + fa(done) + " / " + fa(fs.length) + '</strong><span class="tiny">' + fa(Math.round(done / Math.max(1, fs.length) * 100)) + "٪ از درخت</span></div>" +
      '<div class="nf-stat"><small>آمادهٔ انتخاب</small><strong>' + fa(ready) + '</strong><span class="tiny">فوکوس باز</span></div>' +
      '<div class="nf-stat"><small>سال بازی</small><strong>' + faYear(year()) + '</strong><span class="tiny">برخی فوکوس‌ها قفل سال دارند</span></div></div>';
    var rb = (typeof S !== "undefined" && S.research_bonus) || {}, tb = {};
    ((S.tech_tree || {}).branches || []).forEach(function (b) { tb[b.id] = b.fa; });
    var bonus = Object.keys(rb).filter(function (k) { return Number(rb[k]) > 0; }).map(function (k) { return "<span>پژوهش " + esc(tb[k] || k) + " " + fa(rb[k]) + "٪ سریع‌تر</span>"; }).join("");
    var bonusHtml = bonus ? '<div class="nf-bonus">' + bonus + "</div>" : "";
    var chips = '<div class="nf-chips">' + (data().branches || []).map(function (b) {
      var list = fs.filter(function (f) { return f.branch === b.id; }), d = list.filter(function (f) { return st.done.indexOf(f.id) !== -1; }).length;
      return '<button type="button" class="nf-chip" onclick="scrollFocusBranch(\'' + b.id + '\')"><i>' + (BRANCH_SVG[b.id] || "") + "</i><span>" + esc(b.fa) + " <small>" + fa(d) + "/" + fa(list.length) + "</small></span></button>";
    }).join("") + "</div>";
    var canvas = '<div class="nf-scroll" id="nf-scroll" dir="ltr"><div class="nf-canvas" style="width:' + g.w + "px;height:" + g.h + 'px">' + bandsHtml(g) + linesSvg(st, g) +
      fs.map(function (f) { return nodeHtml(f, st, g); }).join("") + "</div></div>";
    var legend = '<div class="nf-legend"><span><b style="--c:#e3bd6a"></b>تکمیل‌شده</span><span><b style="--c:#60a5fa"></b>در حال اجرا</span><span><b style="--c:#4ade80"></b>آمادهٔ انتخاب</span><span><b style="--c:#475569"></b>قفل</span><span><b style="--c:#dc2626"></b>مسیر بسته‌شده</span>' +
      '<span><em class="ln" style="--c:#e3bd6a"></em>پیش‌نیاز</span><span><em class="ln d" style="--c:#e3bd6a"></em>یکی از چند پیش‌نیاز</span></div>' +
      '<div class="nf-hint">درخت را با کشیدن انگشت به چپ و راست و بالا و پایین جابه‌جا کنید. دایرهٔ قرمز بین دو فوکوس یعنی فقط یکی از آن‌ها را می‌توان انتخاب کرد.</div>';
    return '<div class="nf">' + back + head + hero + cur + stats + bonusHtml + '<div class="tk-h" style="display:flex;justify-content:space-between;margin:14px 2px 8px"><strong style="font-size:13px;color:#f3d491">درخت فوکوس</strong><small style="font-size:10px;color:#8796ae">روی هر فوکوس بزنید</small></div>' + chips + canvas + legend + "</div>";
  }

  /* ---- detail sheet ---- */
  function li(cls, icon, text) { return '<li class="' + cls + '"><i>' + icon + "</i><span>" + text + "</span></li>"; }
  function sheetHtml(id) {
    var map = fmap(), f = map[id];
    if (!f) return "";
    var st = nstate(), s = status(f, st), b = bmap()[f.branch] || {};
    var pre = f.prereqs.map(function (p) { var ok = st.done.indexOf(p) !== -1; return li(ok ? "ok" : "no", ok ? SVG.check : SVG.cross, esc((map[p] || {}).title || p)); }).join("");
    var anyOf = f.any_of.length ? '<div class="nf-box"><h5>یکی از این فوکوس‌ها کافی است</h5><ul>' + f.any_of.map(function (p) { var ok = st.done.indexOf(p) !== -1; return li(ok ? "ok" : "no", ok ? SVG.check : SVG.cross, esc((map[p] || {}).title || p)); }).join("") + "</ul></div>" : "";
    var preBox = '<div class="nf-box"><h5>پیش‌نیازها</h5><ul>' + (pre || li("ok", SVG.check, "بدون پیش‌نیاز")) + "</ul></div>";
    var excl = f.exclusive.length ? '<div class="nf-box excl"><h5>ناسازگار با</h5><ul>' + f.exclusive.map(function (p) { return li("no", SVG.excl, esc((map[p] || {}).title || p)); }).join("") + "</ul></div>" : "";
    var reward = '<div class="nf-box reward"><h5>پاداش پس از تکمیل</h5><ul>' + (f.reward_fa || []).map(function (r) { return li("rw", SVG.star, esc(r)); }).join("") + "</ul></div>";
    var btn;
    if (s === "done") btn = '<button class="nf-go" disabled>این فوکوس تکمیل شده است</button>';
    else if (s === "active") btn = '<button class="nf-go cancel" onclick="cancelNationalFocus()">لغو فوکوس (پیشرفت از بین می‌رود)</button>';
    else if (s === "ready") btn = '<button class="nf-go" onclick="startNationalFocus2(\'' + esc(id) + '\')">آغاز فوکوس · ' + fa(f.hours) + " ساعت</button>";
    else {
      var reason = s === "waiting" ? "ابتدا فوکوس فعلی باید تمام شود" : s === "year" ? "زودتر از سال " + faYear(f.year) + " در دسترس نیست" : s === "blocked" ? "این مسیر با انتخاب قبلی شما بسته شده است" : "ابتدا پیش‌نیازها را تکمیل کنید";
      btn = '<button class="nf-go" disabled>' + reason + "</button>";
    }
    var tags = '<div class="nf-tags"><span class="g"><i>' + (BRANCH_SVG[f.branch] || "") + "</i>" + esc(b.fa || "") + "</span><span><i>" + SVG.clock + "</i>" + fa(f.hours) + " ساعت</span>" +
      (f.year ? '<span class="' + (year() < f.year ? "v" : "") + '"><i>' + SVG.cal + "</i>از سال " + faYear(f.year) + "</span>" : "") +
      '<span class="' + (s === "blocked" ? "r" : s === "done" ? "g" : "") + '">' + STATUS_FA[s] + "</span></div>";
    return '<div class="nf-sheet-bg" onclick="if(event.target===this)closeFocusDetail()"><div class="nf-sheet"><div class="nf-sheet-img"><button class="nf-x" onclick="closeFocusDetail()" aria-label="بستن">' + SVG.close + '</button><img data-nf-wiki="' + esc(f.wiki) + '" alt=""></div>' +
      '<div class="nf-sheet-body"><h4>' + esc(f.title) + "</h4>" + tags + "<p>" + esc(f.desc) + "</p>" + reward + preBox + anyOf + excl + btn + "</div></div></div>";
  }
  function renderSheet() {
    var old = document.getElementById("nf-sheet-host");
    if (old) old.remove();
    if (!openId) return;
    var host = document.createElement("div");
    host.id = "nf-sheet-host";
    host.innerHTML = sheetHtml(openId);
    document.body.appendChild(host);
    hydrate(host);
  }

  /* ---- live timers ---- */
  function tick() {
    var now = Date.now() / 1000, finished = false;
    Array.prototype.forEach.call(document.querySelectorAll("[data-nf-left]"), function (el) {
      var left = Number(el.getAttribute("data-nf-left")) - now;
      el.textContent = left > 0 ? dur(left) : "تکمیل شد";
      if (left <= 0) finished = true;
    });
    Array.prototype.forEach.call(document.querySelectorAll("[data-nf-bar]"), function (el) {
      var f = Number(el.getAttribute("data-nf-bar")), s = Number(el.getAttribute("data-nf-start"));
      el.style.width = Math.min(100, Math.max(0, (now - s) / Math.max(1, f - s) * 100)).toFixed(2) + "%";
    });
    Array.prototype.forEach.call(document.querySelectorAll("[data-nf-ring]"), function (el) {
      var f = Number(el.getAttribute("data-nf-ring")), s = Number(el.getAttribute("data-nf-start")), C = 2 * Math.PI * 46;
      el.setAttribute("stroke-dashoffset", (C * (1 - Math.min(1, Math.max(0, (now - s) / Math.max(1, f - s))))).toFixed(1));
    });
    if (finished && !refreshAsked && typeof fetchState === "function") {
      refreshAsked = true;
      Promise.resolve(fetchState()).then(function () { setTimeout(function () { refreshAsked = false; if (typeof window.showManagementView === "function") window.showManagementView(); }, 400); });
    }
    if (!document.querySelector("[data-nf-left]") && timer) { clearInterval(timer); timer = null; }
  }
  function startTimer() { if (!timer) timer = setInterval(tick, 1000); }

  function scrollToBranch(bid, smooth) {
    var sc = document.getElementById("nf-scroll"), band = sc && sc.querySelector('[data-nf-band="' + bid + '"]');
    if (!sc || !band) return;
    var target = band.offsetLeft + band.offsetWidth / 2 - sc.clientWidth / 2;
    if (sc.scrollTo) sc.scrollTo({ left: Math.max(0, target), top: 0, behavior: smooth ? "smooth" : "auto" });
    else sc.scrollLeft = Math.max(0, target);
  }

  /* ---- hook into management view ---- */
  function augment() {
    var dossier = document.getElementById("player-command-dossier");
    if (!dossier || typeof S === "undefined" || !S || !S.p || !S.p.c || S.p.alive === false) return;
    var sec = typeof managementSection !== "undefined" ? managementSection : "overview";
    if (sec !== "national_focus") { if (openId) { openId = null; renderSheet(); } return; }
    if (!S.focus_tree) return;
    css();
    var prev = document.getElementById("nf-scroll");
    if (prev && prev.scrollWidth) scrollMemo = { l: prev.scrollLeft, t: prev.scrollTop };
    dossier.innerHTML = '<div class="management-dashboard">' + viewHtml() + "</div>";
    var title = document.getElementById("season-screen-title");
    if (title) title.textContent = "روحیهٔ ملی";
    var sc = document.getElementById("nf-scroll");
    if (sc) {
      if (scrollMemo) { sc.scrollLeft = scrollMemo.l; sc.scrollTop = scrollMemo.t; }
      else sc.scrollLeft = sc.scrollWidth;
    }
    hydrate(dossier);
    if (openId) renderSheet();
    startTimer();
  }

  window.scrollFocusBranch = function (b) { scrollToBranch(b, true); };
  window.openFocusDetail = function (id) { css(); openId = id; renderSheet(); startTimer(); };
  window.closeFocusDetail = function () { openId = null; renderSheet(); };
  window.startNationalFocus2 = function (id) {
    if (typeof gameAction !== "function") return;
    Promise.resolve(gameAction("national_focus", { focus_id: id })).then(function (ok) { if (ok !== false) { openId = null; renderSheet(); } });
  };
  window.cancelNationalFocus = function () {
    if (!confirm("فوکوس فعلی لغو شود؟ پیشرفت آن از بین می‌رود.")) return;
    Promise.resolve(gameAction("national_focus_cancel", {})).then(function (ok) { if (ok !== false) { openId = null; renderSheet(); } });
  };

  var tries = 0;
  (function install() {
    if (window.__bkFocusInstalled) return;
    if (typeof window.showManagementView === "function") {
      var orig = window.showManagementView;
      window.showManagementView = function () {
        // The base renderer replaces the dossier before augment() runs, so the
        // tree's scroll offset must be remembered here or it snaps back right.
        var live = document.getElementById("nf-scroll");
        if (live) scrollMemo = { l: live.scrollLeft, t: live.scrollTop };
        var res = orig.apply(this, arguments);
        try { augment(); } catch (e) { if (window.console) console.error("[bk-focus]", e); }
        return res;
      };
      window.__bkFocusInstalled = true;
      return;
    }
    if (++tries < 200) setTimeout(install, 200);
  })();
})();

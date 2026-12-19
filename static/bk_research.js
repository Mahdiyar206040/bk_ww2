/* Burnt Kingdoms WW2 - پژوهش‌ها و فناوری‌ها (درخت فناوری به سبک HOI4)
 * زیرمجموعهٔ «تصمیمات داخلی». داده‌ها از S.tech_tree، وضعیت بازیکن از S.p.research
 * و سال بازی از S.game_year می‌آید؛ شروع/لغو پژوهش با gameAction انجام می‌شود. */
(function () {
  'use strict';

  var COVER = "https://commons.wikimedia.org/wiki/Special:FilePath/Stagg_Field_reactor.jpg?width=1600";
  var branch = null, openTech = null, timer = null, refreshAsked = false;

  /* آیکن‌های خطی SVG برای شاخه‌ها و نشانه‌ها (بدون ایموجی) */
  var ICO = {
    infantry: '<svg viewBox="0 0 24 24"><path d="M3 15l12-9 2 2-2 2 5 5-2 2-5-5-8 6z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M15 6l2-2 3 3-2 2" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>',
    artillery: '<svg viewBox="0 0 24 24"><circle cx="7" cy="17" r="3.2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M9.5 15.5L21 6M10 18h7M5 13l4-1" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
    armor: '<svg viewBox="0 0 24 24"><rect x="3" y="13" width="18" height="5.5" rx="2.7" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M6 13l2-4h7l2 4M13 10.5h8" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>',
    air: '<svg viewBox="0 0 24 24"><path d="M12 3c1 0 1.5 1 1.5 2.5V10l7 4v2l-7-2v4l2 1.5V21L12 20l-3.5 1v-1.5l2-1.5v-4l-7 2v-2l7-4V5.5C10.5 4 11 3 12 3z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>',
    naval: '<svg viewBox="0 0 24 24"><path d="M2.5 15h19l-2.5 4.5H5z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M7 15v-4h8v4M10 11V7h3v4M13 9h3" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>',
    electronics: '<svg viewBox="0 0 24 24"><path d="M5 19a9 9 0 0 1 0-14M8.5 15.5a4 4 0 0 1 0-7M19 19a9 9 0 0 0 0-14M15.5 15.5a4 4 0 0 0 0-7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><circle cx="12" cy="12" r="1.8" fill="currentColor"/></svg>',
    nuclear: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="1.8" fill="currentColor"/><ellipse cx="12" cy="12" rx="9" ry="3.6" fill="none" stroke="currentColor" stroke-width="1.6"/><ellipse cx="12" cy="12" rx="9" ry="3.6" transform="rotate(60 12 12)" fill="none" stroke="currentColor" stroke-width="1.6"/><ellipse cx="12" cy="12" rx="9" ry="3.6" transform="rotate(120 12 12)" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>',
    check: '<svg viewBox="0 0 24 24"><path d="M5 12.5l4.2 4.2L19 7" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    cross: '<svg viewBox="0 0 24 24"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"/></svg>',
    lock: '<svg viewBox="0 0 24 24"><rect x="5" y="10.5" width="14" height="10" rx="2.2" fill="currentColor"/><path d="M8 10.5V8a4 4 0 0 1 8 0v2.5" fill="none" stroke="currentColor" stroke-width="2.4"/></svg>',
    gear: '<svg viewBox="0 0 24 24"><path d="M4 18L15 7M13 5l6 6M9 19l-5 1 1-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    flask: '<svg viewBox="0 0 24 24"><path d="M9.5 3.5h5M10.5 3.5v6L5 19a1.3 1.3 0 0 0 1.1 2h11.8A1.3 1.3 0 0 0 19 19l-5.5-9.5v-6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M7.5 15h9" stroke="currentColor" stroke-width="1.8"/></svg>',
    close: '<svg viewBox="0 0 24 24"><path d="M7 7l10 10M17 7L7 17" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>',
    plus: '<svg viewBox="0 0 24 24"><path d="M12 5v14M5 12h14" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>'
  };
  function bico(id) { return ICO[id] || ICO.flask; }
  function mono(t) { var w = String(t.en || t.fa || "").replace(/[^A-Za-z0-9 ]/g, " ").split(/\s+/).filter(Boolean); return esc(((w[0] || "").charAt(0) + (w[1] || "").charAt(0)).toUpperCase()); }
  function thumb(t, cls) {
    return '<span class="' + (cls || "ic") + '"><em class="mono">' + mono(t) + '</em><img data-tk-thumb="' + esc(TECH_WIKI[t.id] || t.en) + '" alt=""></span>';
  }
  function bonusPct(t) { return Number(((typeof S !== "undefined" && S.research_bonus) || {})[t.branch]) || 0; }
  function hoursFor(t) { return Math.round(t.hours * (100 - bonusPct(t)) / 10) / 10; }
  function hydrateThumbs(root) {
    Array.prototype.forEach.call((root || document).querySelectorAll("img[data-tk-thumb]:not([data-done])"), function (img) {
      img.setAttribute("data-done", "1");
      wikiImg(img.getAttribute("data-tk-thumb")).then(function (u) { if (u) { img.onload = function () { img.classList.add("ok"); }; img.src = u; } });
    });
  }
  var TECH_WIKI = {
    inf_weapons_1: "MG 34", inf_weapons_2: "M1 Garand", inf_weapons_3: "StG 44", artillery_1: "10.5 cm leFH 18",
    artillery_2: "Ordnance QF 25-pounder", rocket_artillery: "Katyusha rocket launcher", motorization: "Opel Blitz",
    armor_light: "Panzer I", armor_medium: "T-34", armor_heavy: "KV-1", armor_modern: "Tiger I",
    fighter_1: "Polikarpov I-16", bomber_1: "Heinkel He 111", naval_bomber: "Fairey Swordfish", strat_bomber: "Boeing B-17 Flying Fortress",
    jet_engine: "Messerschmitt Me 262", destroyer_1: "Fletcher-class destroyer", submarine_1: "Type VII submarine",
    cruiser_1: "Admiral Hipper-class cruiser", battleship_1: "Bismarck-class battleship", carrier_1: "USS Enterprise (CV-6)",
    carrier_aviation: "Grumman F4F Wildcat", electronics_1: "Vacuum tube", radar: "Chain Home", computing: "Colossus computer",
    rocketry: "Robert H. Goddard", fighter_2: "Supermarine Spitfire", bomber_2: "Junkers Ju 88", submarine_2: "Type XXI submarine",
    battleship_2: "Yamato-class battleship", carrier_2: "Essex-class aircraft carrier", rocket_v2: "V-2 rocket", atomic_research: "Nuclear fission", nuclear_reactor: "Chicago Pile-1", nuclear_bomb: "Trinity (nuclear test)"
  };

  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function fa(n) { return new Intl.NumberFormat("fa-IR").format(Number(n) || 0); }
  function faYear(y) { return String(y).replace(/[0-9]/g, function (c) { return "۰۱۲۳۴۵۶۷۸۹"[c]; }); }
  function tree() { return (typeof S !== "undefined" && S && S.tech_tree) || { branches: [], techs: [] }; }
  function techMap() { var m = {}; (tree().techs || []).forEach(function (t) { m[t.id] = t; }); return m; }
  function rstate() { var r = (S.p && S.p.research) || {}; return { done: r.done || [], active: r.active || [] }; }
  function year() { return Number((S.game_year || {}).year) || 1934; }
  function slots() { return Number(S.research_slots) || Number(tree().base_slots) || 2; }
  function dur(sec) {
    sec = Math.max(0, Math.round(sec));
    var h = Math.floor(sec / 3600), m = Math.floor((sec % 3600) / 60), s = sec % 60;
    if (h >= 24) return fa(Math.floor(h / 24)) + " روز و " + fa(h % 24) + " ساعت";
    if (h) return fa(h) + " ساعت و " + fa(m) + " دقیقه";
    return fa(m) + ":" + (s < 10 ? "۰" : "") + fa(s);
  }

  function status(t, st) {
    if (st.done.indexOf(t.id) !== -1) return "done";
    for (var i = 0; i < st.active.length; i++) if (st.active[i].id === t.id) return "active";
    if (year() < t.year) return "year";
    for (var j = 0; j < t.prereqs.length; j++) if (st.done.indexOf(t.prereqs[j]) === -1) return "prereq";
    return "ready";
  }
  var STATUS_FA = { done: "پژوهش شده", active: "در حال پژوهش", year: "قفل سال", prereq: "نیازمند پیش‌نیاز", ready: "قابل پژوهش" };

  /* ---- Wikipedia images for the detail sheet ---- */
  var memo = {};
  function wikiImg(title) {
    if (!title) return Promise.resolve("");
    if (memo[title]) return memo[title];
    var key = "bk_tech_img:" + title, c = "";
    try { c = localStorage.getItem(key) || ""; } catch (e) {}
    if (c) return (memo[title] = Promise.resolve(c));
    memo[title] = fetch("https://en.wikipedia.org/w/api.php?action=query&format=json&origin=*&redirects=1&prop=pageimages&piprop=thumbnail&pithumbsize=640&titles=" + encodeURIComponent(title))
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (j) {
        var u = "", pages = j && j.query && j.query.pages;
        if (pages) Object.keys(pages).forEach(function (k) { if (!u && pages[k].thumbnail) u = pages[k].thumbnail.source; });
        if (u) try { localStorage.setItem(key, u); } catch (e) {}
        return u;
      }).catch(function () { return ""; });
    return memo[title];
  }

  /* ---- CSS ---- */
  function css() {
    if (document.getElementById("bk-tech-css")) return;
    var st = document.createElement("style");
    st.id = "bk-tech-css";
    st.textContent = [
      ".tk{--tk-gold:#f5c45e;--tk-blue:#60a5fa;--tk-teal:#2dd4bf;--tk-vio:#a78bfa;position:relative}",
      ".tk-hero{position:relative;border-radius:18px;overflow:hidden;min-height:190px;border:1px solid rgba(245,196,94,.25);box-shadow:0 18px 40px rgba(0,0,0,.45)}",
      ".tk-hero img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;filter:sepia(.35) saturate(.9) brightness(.62);transform:scale(1.04);animation:tkZoom 18s ease-in-out infinite alternate}",
      "@keyframes tkZoom{to{transform:scale(1.12)}}",
      ".tk-hero:after{content:'';position:absolute;inset:0;background:linear-gradient(180deg,rgba(7,11,18,.05) 0%,rgba(7,11,18,.55) 55%,rgba(7,11,18,.96) 100%),radial-gradient(120% 80% at 100% 0%,rgba(245,196,94,.18),transparent 60%)}",
      ".tk-hero-copy{position:relative;z-index:1;padding:78px 16px 16px}",
      ".tk-hero-copy small{display:inline-block;font-size:10px;letter-spacing:.3px;color:#0b1220;background:var(--tk-gold);padding:3px 9px;border-radius:999px;font-weight:700}",
      ".tk-hero-copy h3{margin:8px 0 4px;font-size:22px;color:#fff7e6;text-shadow:0 2px 12px rgba(0,0,0,.6)}",
      ".tk-hero-copy p{margin:0;font-size:11.5px;line-height:1.9;color:#d6deea;max-width:560px}",
      ".tk-stats{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:12px 0}",
      ".tk-stat{position:relative;padding:11px 10px;border-radius:14px;background:linear-gradient(160deg,#121f36,#0b1424);border:1px solid #1f2f4d;overflow:hidden}",
      ".tk-stat:before{content:'';position:absolute;inset:auto -30% -60% auto;width:90px;height:90px;border-radius:50%;background:radial-gradient(circle,rgba(245,196,94,.18),transparent 70%)}",
      ".tk-stat small{display:block;font-size:9.5px;color:var(--text-muted)}.tk-stat strong{display:block;font-size:20px;color:#fff3d6;margin-top:2px;font-variant-numeric:tabular-nums}.tk-stat em{display:block;font-style:normal;font-size:9px;color:#93a4bf;margin-top:2px}",
      ".tk-dots{display:flex;gap:4px;margin-top:6px}.tk-dots i{width:16px;height:6px;border-radius:9px;background:rgba(148,163,184,.2)}.tk-dots i.on{background:linear-gradient(90deg,#60a5fa,#a78bfa);box-shadow:0 0 8px rgba(96,165,250,.6)}",
      ".tk-bar{height:5px;border-radius:9px;background:rgba(148,163,184,.18);overflow:hidden;margin-top:6px}.tk-bar b{display:block;height:100%;background:linear-gradient(90deg,#f59e0b,#fde68a)}",
      ".tk-h{display:flex;align-items:center;justify-content:space-between;margin:16px 2px 8px}.tk-h strong{font-size:13px;color:#f5d58d}.tk-h small{font-size:10px;color:var(--text-muted)}",
      ".tk-slots{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:8px}",
      ".tk-slot{position:relative;display:flex;gap:10px;align-items:center;padding:10px;border-radius:14px;background:linear-gradient(135deg,rgba(37,99,235,.18),rgba(76,29,149,.18));border:1px solid rgba(96,165,250,.35);overflow:hidden;cursor:pointer}",
      ".tk-slot:after{content:'';position:absolute;inset:0;background:linear-gradient(110deg,transparent 30%,rgba(255,255,255,.07) 50%,transparent 70%);animation:tkShine 2.8s linear infinite}",
      "@keyframes tkShine{from{transform:translateX(100%)}to{transform:translateX(-100%)}}",
      ".tk-slot.empty i{display:block;width:14px;height:14px;margin-left:6px}.tk-slot.empty{background:transparent;border:1px dashed rgba(148,163,184,.3);cursor:default;justify-content:center;min-height:62px;color:var(--text-muted);font-size:11px}.tk-slot.empty:after{display:none}",
      ".tk-slot .ic{flex:none;width:40px;height:40px;border-radius:12px;display:grid;place-items:center;font-size:20px;background:rgba(15,23,42,.6);border:1px solid rgba(148,163,184,.2)}",
      ".tk-slot .tx{flex:1;min-width:0}.tk-slot .tx strong{display:block;font-size:12px;color:#e0ecff}.tk-slot .tx small{font-size:9.5px;color:#a5b4fc}",
      ".tk-prog{height:6px;border-radius:9px;background:rgba(15,23,42,.7);overflow:hidden;margin-top:6px}.tk-prog b{display:block;height:100%;border-radius:9px;background:linear-gradient(90deg,#38bdf8,#818cf8,#c084fc);background-size:200% 100%;animation:tkFlow 2s linear infinite;transition:width 1s linear}",
      "@keyframes tkFlow{to{background-position:-200% 0}}",
      ".tk-tabs{display:flex;gap:7px;overflow-x:auto;padding:2px 2px 8px;scrollbar-width:none}.tk-tabs::-webkit-scrollbar{display:none}",
      ".tk-tab{flex:none;display:flex;align-items:center;gap:7px;padding:8px 11px;border-radius:13px;border:1px solid #233658;background:#0e1a2e;color:#cbd5e1;font-family:inherit;font-size:11.5px;cursor:pointer;transition:.2s}",
      ".tk-tab i{display:block;width:18px;height:18px;color:#f5c45e}.tk-tab.nuke i{color:#a3e635}.tk-tab span{display:flex;flex-direction:column;align-items:flex-start;line-height:1.3}.tk-tab small{font-size:8.5px;color:var(--text-muted)}",
      ".tk-tab.on{color:#fff6dc;border-color:rgba(245,196,94,.6);background:linear-gradient(135deg,rgba(245,158,11,.22),rgba(120,53,15,.25));box-shadow:0 6px 18px rgba(245,158,11,.15)}",
      ".tk-tab.nuke.on{border-color:rgba(163,230,53,.6);background:linear-gradient(135deg,rgba(132,204,22,.22),rgba(20,83,45,.35));box-shadow:0 6px 22px rgba(132,204,22,.2)}",
      ".tk-board{position:relative;margin-top:4px;padding:14px 10px 14px 10px;border-radius:18px;border:1px solid #1d2c48;background:radial-gradient(130% 60% at 50% 0%,rgba(56,189,248,.06),transparent 70%),repeating-linear-gradient(0deg,rgba(148,163,184,.04) 0 1px,transparent 1px 28px),repeating-linear-gradient(90deg,rgba(148,163,184,.04) 0 1px,transparent 1px 28px),#08111f;overflow:hidden}",
      ".tk-board.nuke{background:radial-gradient(120% 60% at 50% 0%,rgba(132,204,22,.09),transparent 70%),repeating-linear-gradient(0deg,rgba(163,230,53,.04) 0 1px,transparent 1px 28px),repeating-linear-gradient(90deg,rgba(163,230,53,.04) 0 1px,transparent 1px 28px),#07120c}",
      ".tk-branch-desc{display:flex;align-items:center;gap:8px;margin:0 2px 12px;font-size:10.5px;color:#9fb0c9}.tk-branch-desc b{display:block;flex:none;width:22px;height:22px;color:#f5c45e}",
      ".tk-svg{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;z-index:0}",
      ".tk-row{position:relative;display:grid;grid-template-columns:46px 1fr;gap:8px;align-items:stretch;z-index:1}",
      ".tk-row+.tk-row{margin-top:14px}",
      ".tk-year{position:relative;display:flex;flex-direction:column;align-items:center;justify-content:flex-start;padding-top:10px}",
      ".tk-year b{font-size:11px;padding:3px 6px;border-radius:8px;background:#122039;border:1px solid #2a3f66;color:#cbd5e1;font-variant-numeric:tabular-nums}",
      ".tk-year.past b{background:rgba(245,158,11,.15);border-color:rgba(245,158,11,.45);color:#fde68a}",
      ".tk-year.future b{opacity:.55}",
      ".tk-year.now b{background:linear-gradient(135deg,#f59e0b,#d97706);color:#1a1205;border-color:#fbbf24;box-shadow:0 0 14px rgba(245,158,11,.55)}",
      ".tk-lanes{display:grid;gap:10px}",
      ".tk-node{position:relative;display:flex;gap:9px;align-items:center;padding:9px 10px;border-radius:14px;background:linear-gradient(160deg,#13213a,#0c1628);border:1px solid #243a60;color:#e2e8f0;font-family:inherit;text-align:right;cursor:pointer;min-height:62px;transition:transform .15s,box-shadow .2s,border-color .2s}",
      ".tk-node:active{transform:scale(.98)}",
      ".tk-node .ic{flex:none;width:38px;height:38px;border-radius:11px;display:grid;place-items:center;font-size:19px;background:rgba(2,6,23,.55);border:1px solid rgba(148,163,184,.18)}",
      ".tk-node .tx{flex:1;min-width:0;display:flex;flex-direction:column;gap:1px}.tk-node .tx strong{font-size:11.5px;line-height:1.5}.tk-node .tx small{font-size:8.5px;color:#7f90ad;direction:ltr;text-align:right}",
      ".tk-node .pill{align-self:flex-start;margin-top:3px;font-size:8.5px;padding:1px 7px;border-radius:999px;background:rgba(148,163,184,.12);color:#cbd5e1}",
      ".tk-node.done{border-color:rgba(245,196,94,.7);background:linear-gradient(160deg,rgba(120,80,10,.45),rgba(30,22,8,.7));box-shadow:0 0 0 1px rgba(245,196,94,.15),0 8px 22px rgba(245,158,11,.14)}",
      ".tk-node.done .ic{background:linear-gradient(135deg,#f59e0b,#b45309);border-color:#fcd34d}.tk-node.done .pill{background:rgba(245,196,94,.2);color:#fde68a}",
      ".tk-mk{position:absolute;top:-7px;left:-7px;width:21px;height:21px;padding:4px;border-radius:50%;background:#fbbf24;color:#1a1205;box-shadow:0 0 10px rgba(251,191,36,.7);z-index:2}.tk-mk svg,.tk i svg,.tk b svg,.tk-sheet svg{display:block;width:100%;height:100%}.tk-mk.lk{background:#334155;color:#cbd5e1;box-shadow:0 2px 6px rgba(0,0,0,.5)}",
      ".tk-node.active{border-color:rgba(96,165,250,.85);box-shadow:0 0 0 1px rgba(96,165,250,.25),0 0 22px rgba(96,165,250,.28);animation:tkPulse 2s ease-in-out infinite}",
      "@keyframes tkPulse{50%{box-shadow:0 0 0 1px rgba(96,165,250,.4),0 0 30px rgba(129,140,248,.45)}}",
      ".tk-node.active .pill{background:rgba(96,165,250,.2);color:#bfdbfe}",
      ".tk-node.ready{border-color:rgba(45,212,191,.6)}.tk-node.ready .pill{background:rgba(45,212,191,.16);color:#99f6e4}.tk-node.ready .ic{border-color:rgba(45,212,191,.5)}",
      ".tk-node.year,.tk-node.prereq{opacity:.62;filter:saturate(.55)}.tk-node.year .pill{background:rgba(167,139,250,.16);color:#ddd6fe}",
      ".tk-node .ic,.tk-slot .ic{position:relative;overflow:hidden;padding:0}.tk-node .ic img,.tk-slot .ic img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity .4s;filter:sepia(.3) saturate(.85) contrast(1.05)}.tk-node .ic img.ok,.tk-slot .ic img.ok{opacity:1}.ic .mono{position:absolute;inset:0;display:grid;place-items:center;font-style:normal;font-size:12px;font-weight:800;letter-spacing:.5px;color:rgba(245,213,141,.6)}.tk-node .ic:after{content:'';position:absolute;inset:0;border-radius:inherit;box-shadow:inset 0 0 0 1px rgba(255,255,255,.08),inset 0 -14px 18px rgba(0,0,0,.45)}",
      "@media (max-width:540px){.tk-lanes.dense .tk-node{flex-direction:column;align-items:center;text-align:center;padding:9px 5px 10px;gap:5px}.tk-lanes.dense .tk-node .tx{align-items:center}.tk-lanes.dense .tk-node .tx small{display:none}.tk-lanes.dense .tk-node .tx strong{font-size:10.5px}.tk-lanes.dense .tk-node .pill{align-self:center;font-size:8px}}",
      ".tk-node .mini{position:absolute;bottom:0;right:10px;left:10px;height:3px;border-radius:9px;background:rgba(15,23,42,.8);overflow:hidden}.tk-node .mini b{display:block;height:100%;background:linear-gradient(90deg,#38bdf8,#a78bfa)}",
      ".tk-node.nuke-bomb{border-color:rgba(163,230,53,.5)}.tk-node.nuke-bomb.ready,.tk-node.nuke-bomb.done{box-shadow:0 0 26px rgba(132,204,22,.3)}",
      ".tk-legend{display:flex;flex-wrap:wrap;gap:6px 12px;margin:12px 2px 0;font-size:9.5px;color:var(--text-muted)}.tk-legend span:before{content:'';display:inline-block;width:8px;height:8px;border-radius:3px;margin-left:5px;vertical-align:middle;background:var(--c)}",
      ".tk-sheet-bg{position:fixed;inset:0;z-index:9999;background:rgba(2,6,15,.72);backdrop-filter:blur(4px);display:flex;align-items:flex-end;justify-content:center;animation:tkFade .2s ease}",
      "@keyframes tkFade{from{opacity:0}}",
      ".tk-sheet{width:100%;max-width:560px;max-height:88vh;overflow:auto;border-radius:22px 22px 0 0;background:#0b1424;border:1px solid #24395e;border-bottom:0;box-shadow:0 -20px 50px rgba(0,0,0,.6);animation:tkUp .28s cubic-bezier(.2,.9,.3,1.1)}",
      "@keyframes tkUp{from{transform:translateY(40%)}}",
      ".tk-sheet-img{position:relative;height:170px;background:linear-gradient(135deg,#17283e,#0a1320);overflow:hidden}.tk-sheet-img img{width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity .4s;filter:sepia(.25) brightness(.8)}.tk-sheet-img img.ok{opacity:1}",
      ".tk-sheet-img:after{content:'';position:absolute;inset:0;background:linear-gradient(180deg,transparent 30%,#0b1424)}",
      ".tk-sheet-img .big{position:absolute;inset:0;display:grid;place-items:center;font-size:44px;font-weight:800;letter-spacing:2px;color:rgba(245,213,141,.25)}",
      ".tk-sheet-grab{position:absolute;top:8px;left:50%;transform:translateX(-50%);width:44px;height:5px;border-radius:9px;background:rgba(255,255,255,.4);z-index:2}",
      ".tk-sheet-close{position:absolute;top:10px;left:10px;z-index:2;width:34px;height:34px;padding:8px;border-radius:50%;border:0;background:rgba(2,6,23,.7);color:#fff;cursor:pointer}",
      ".tk-sheet-body{padding:0 16px 20px;margin-top:-34px;position:relative;z-index:1}",
      ".tk-sheet-body h4{margin:0;font-size:19px;color:#fff6dc}.tk-sheet-body .en{font-size:10.5px;color:#8ea0bd;direction:ltr;text-align:right}",
      ".tk-chips{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0}.tk-chips span{font-size:10px;padding:4px 9px;border-radius:999px;background:#13213a;border:1px solid #243a60;color:#cbd5e1}.tk-chips span.g{border-color:rgba(245,196,94,.5);color:#fde68a}.tk-chips span.v{border-color:rgba(167,139,250,.5);color:#ddd6fe}",
      ".tk-sheet-body p{font-size:12px;line-height:2;color:#cfd8e6;margin:6px 0}",
      ".tk-box{margin-top:10px;padding:10px 12px;border-radius:13px;background:#0f1b30;border:1px solid #1f3254}.tk-box h5{margin:0 0 6px;font-size:11px;color:#f5d58d}",
      ".tk-box li{font-size:11px;color:#dbe4ef;line-height:1.9;list-style:none}.tk-box ul{margin:0;padding:0}.tk-box li{display:flex;align-items:center;gap:7px}.tk-box li i{flex:none;width:15px;height:15px;padding:2px;border-radius:50%}.tk-box li.ok i{background:rgba(74,222,128,.18);color:#86efac}.tk-box li.no i{background:rgba(248,113,113,.16);color:#fca5a5}.tk-box li.it i{background:rgba(245,196,94,.18);color:#fde68a}",
      ".tk-cost{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:10px}.tk-cost div{padding:10px;border-radius:12px;background:#0f1b30;border:1px solid #1f3254}.tk-cost small{display:block;font-size:9.5px;color:var(--text-muted)}.tk-cost strong{font-size:14px;color:#fff3d6}",
      ".tk-go{width:100%;margin-top:14px;padding:13px;border:0;border-radius:14px;font-family:inherit;font-size:13px;font-weight:700;cursor:pointer;color:#1a1205;background:linear-gradient(135deg,#fde68a,#f59e0b 55%,#d97706);box-shadow:0 10px 24px rgba(245,158,11,.3)}",
      ".tk-go:disabled{cursor:not-allowed;color:#94a3b8;background:#1a2740;box-shadow:none}",
      ".tk-go.cancel{background:transparent;color:#fca5a5;border:1px solid rgba(239,68,68,.45);box-shadow:none}",
      "@media (min-width:640px){.tk-sheet-bg{align-items:center}.tk-sheet{border-radius:22px;border-bottom:1px solid #24395e}}"
    ].join("");
    document.head.appendChild(st);
  }

  /* ---- layout: rows by year, lanes by chain ---- */
  function layout(techs) {
    var byId = {}, lanes = {}, laneCount = 0, tier = {};
    techs.forEach(function (t) { byId[t.id] = t; });
    function depth(t, seen) {
      if (tier[t.id] !== undefined) return tier[t.id];
      seen = seen || {}; if (seen[t.id]) return 0; seen[t.id] = 1;
      var d = 0;
      t.prereqs.forEach(function (p) { if (byId[p]) d = Math.max(d, depth(byId[p], seen) + 1); });
      return (tier[t.id] = d);
    }
    techs.forEach(function (t) { depth(t); });
    var sorted = techs.slice().sort(function (a, b) { return tier[a.id] - tier[b.id] || a.year - b.year; });
    var usedFromParent = {};
    sorted.forEach(function (t) {
      var parent = null;
      for (var i = 0; i < t.prereqs.length; i++) if (byId[t.prereqs[i]]) { parent = t.prereqs[i]; break; }
      if (parent && lanes[parent] !== undefined && !usedFromParent[parent]) { lanes[t.id] = lanes[parent]; usedFromParent[parent] = true; }
      else lanes[t.id] = laneCount++;
    });
    /* one row per tier, so a technology and its follow-up in the same year never share a cell */
    var rows = {};
    sorted.forEach(function (t) { (rows[tier[t.id]] = rows[tier[t.id]] || []).push(t); });
    var keys = Object.keys(rows).map(Number).sort(function (a, b) { return a - b; });
    return { lanes: lanes, laneCount: laneCount, years: keys, byYear: rows,
      rowYear: function (k) { return Math.min.apply(null, rows[k].map(function (t) { return t.year; })); } };
  }

  function nodeHtml(t, st, s) {
    var act = null;
    st.active.forEach(function (a) { if (a.id === t.id) act = a; });
    var pill = STATUS_FA[s];
    if (s === "year") pill = "از سال " + faYear(t.year);
    if (s === "ready") pill = fa(t.cost) + " دلار · " + fa(hoursFor(t)) + " ساعت";
    var mini = "";
    if (act) {
      var tot = Math.max(1, act.finish_at - act.started_at), pct = Math.min(100, Math.max(0, (Date.now() / 1000 - act.started_at) / tot * 100));
      mini = '<span class="mini"><b data-tk-bar="' + act.finish_at + '" data-tk-start="' + act.started_at + '" style="width:' + pct.toFixed(1) + '%"></b></span>';
      pill = '<span data-tk-left="' + act.finish_at + '">' + dur(act.finish_at - Date.now() / 1000) + "</span>";
    }
    return '<button type="button" class="tk-node ' + s + (t.id === "nuclear_bomb" ? " nuke-bomb" : "") + '" data-tk-node="' + esc(t.id) + '" onclick="openTechDetail(\'' + esc(t.id) + '\')">' +
      thumb(t) + (s === "done" ? '<span class="tk-mk">' + ICO.check + "</span>" : s === "year" || s === "prereq" ? '<span class="tk-mk lk">' + ICO.lock + "</span>" : "") + '<span class="tx"><strong>' + esc(t.fa) + '</strong><small>' + esc(t.en) + '</small><span class="pill">' + pill + "</span></span>" + mini + "</button>";
  }

  function boardHtml(bid) {
    var all = tree().techs || [], st = rstate(), techs = all.filter(function (t) { return t.branch === bid; });
    var L = layout(techs), cols = Math.max(1, L.laneCount), y = year();
    var rows = L.years.map(function (yr) {
      var cells = [];
      for (var c = 0; c < cols; c++) cells.push('<div class="tk-cell"></div>');
      L.byYear[yr].forEach(function (t) { cells[L.lanes[t.id]] = '<div class="tk-cell">' + nodeHtml(t, st, status(t, st)) + "</div>"; });
      var ry = L.rowYear(yr), cls = ry < y ? "past" : ry === y ? "now" : "future";
      return '<div class="tk-row"><div class="tk-year ' + cls + '"><b>' + faYear(ry) + '</b></div><div class="tk-lanes' + (cols >= 3 ? " dense" : "") + '" style="grid-template-columns:repeat(' + cols + ',minmax(0,1fr))">' + cells.join("") + "</div></div>";
    }).join("");
    var b = (tree().branches || []).filter(function (x) { return x.id === bid; })[0] || {};
    return '<div class="tk-board' + (bid === "nuclear" ? " nuke" : "") + '" id="tk-board"><svg class="tk-svg" id="tk-svg"></svg>' +
      '<div class="tk-branch-desc"><b>' + bico(b.id) + "</b><span>" + esc(b.desc || "") + "</span></div>" + rows +
      '<div class="tk-legend"><span style="--c:#fbbf24">پژوهش شده</span><span style="--c:#60a5fa">در حال پژوهش</span><span style="--c:#2dd4bf">قابل پژوهش</span><span style="--c:#a78bfa">قفل سال</span><span style="--c:#475569">نیازمند پیش‌نیاز</span></div></div>';
  }

  function drawLinks() {
    var board = document.getElementById("tk-board"), svg = document.getElementById("tk-svg");
    if (!board || !svg) return;
    var map = techMap(), st = rstate(), br = board.getBoundingClientRect(), out = "";
    svg.setAttribute("viewBox", "0 0 " + br.width + " " + br.height);
    Array.prototype.forEach.call(board.querySelectorAll("[data-tk-node]"), function (el) {
      var t = map[el.getAttribute("data-tk-node")];
      if (!t) return;
      t.prereqs.forEach(function (pid) {
        var pe = board.querySelector('[data-tk-node="' + pid + '"]');
        if (!pe) return;
        var a = pe.getBoundingClientRect(), b = el.getBoundingClientRect();
        var x1 = a.left + a.width / 2 - br.left, y1 = a.bottom - br.top, x2 = b.left + b.width / 2 - br.left, y2 = b.top - br.top;
        if (Math.abs(a.top - b.top) < 4) { y1 = a.top + a.height / 2 - br.top; y2 = b.top + b.height / 2 - br.top; x1 = (a.left > b.left ? a.left : a.right) - br.left; x2 = (a.left > b.left ? b.right : b.left) - br.left; }
        var my = (y1 + y2) / 2, done = st.done.indexOf(pid) !== -1;
        var col = done ? "#f5c45e" : "#3b5583";
        out += '<path d="M' + x1 + " " + y1 + " C " + x1 + " " + my + ", " + x2 + " " + my + ", " + x2 + " " + y2 + '" fill="none" stroke="' + col + '" stroke-width="' + (done ? 2.2 : 1.6) + '" stroke-dasharray="' + (done ? "0" : "5 5") + '" opacity="' + (done ? 0.95 : 0.75) + '"/>' +
          '<circle cx="' + x2 + '" cy="' + y2 + '" r="3" fill="' + col + '"/>';
      });
    });
    svg.innerHTML = out;
  }

  function viewHtml() {
    var tr = tree(), st = rstate(), branches = tr.branches || [], techs = tr.techs || [];
    if (!branch || !branches.some(function (b) { return b.id === branch; })) branch = (branches[0] || {}).id;
    var gy = S.game_year || {}, y = year(), sl = slots();
    var back = '<button type="button" class="management-back" onclick="setManagementSection(\'internal\')">بازگشت به تصمیمات داخلی</button>';
    var head = '<div class="management-section-title"><div><small>تصمیمات داخلی · علم و فناوری</small><h3>پژوهش‌ها و فناوری‌ها</h3></div></div>';
    var hero = '<section class="tk-hero"><img src="' + COVER + '" alt="نخستین راکتور هسته‌ای جهان، شیکاگو ۱۹۴۲" onerror="this.remove()"><div class="tk-hero-copy"><small>درخت فناوری ملی</small><h3>آیندهٔ جنگ در آزمایشگاه ساخته می‌شود</h3>' +
      '<p>دانشمندان کشور را روی فناوری‌های زمینی، هوایی، دریایی، موشکی و هسته‌ای به کار بگیرید. بسیاری از سلاح‌ها تا پژوهش فناوری‌شان قابل تولید نیستند و هر فناوری زودتر از سال تاریخی خود باز نمی‌شود.</p></div></section>';
    var doneN = st.done.length, totalN = techs.length;
    var dots = ""; for (var i = 0; i < sl; i++) dots += '<i class="' + (i < st.active.length ? "on" : "") + '"></i>';
    var stats = '<div class="tk-stats">' +
      '<div class="tk-stat"><small>سال بازی</small><strong>' + faYear(y) + '</strong><em>' + (gy.days_to_next_year ? fa(gy.days_to_next_year) + " روز تا " + faYear(y + 1) : (gy.running ? "پایان تقویم" : "تقویم پس از آغاز سیزن")) + "</em></div>" +
      '<div class="tk-stat"><small>ظرفیت پژوهش</small><strong>' + fa(st.active.length) + " / " + fa(sl) + '</strong><div class="tk-dots">' + dots + "</div></div>" +
      '<div class="tk-stat"><small>فناوری‌های کشف‌شده</small><strong>' + fa(doneN) + " / " + fa(totalN) + '</strong><div class="tk-bar"><b style="width:' + (totalN ? doneN / totalN * 100 : 0) + '%"></b></div></div></div>';
    var map = techMap(), slotCards = st.active.map(function (a) {
      var t = map[a.id] || { fa: a.id, en: "" }, tot = Math.max(1, a.finish_at - a.started_at), pct = Math.min(100, Math.max(0, (Date.now() / 1000 - a.started_at) / tot * 100));
      return '<div class="tk-slot" onclick="openTechDetail(\'' + esc(a.id) + '\')">' + thumb(t) + '<span class="tx"><strong>' + esc(t.fa) + '</strong><small>باقی‌مانده: <span data-tk-left="' + a.finish_at + '">' + dur(a.finish_at - Date.now() / 1000) + '</span></small><div class="tk-prog"><b data-tk-bar="' + a.finish_at + '" data-tk-start="' + a.started_at + '" style="width:' + pct.toFixed(1) + '%"></b></div></span></div>';
    });
    for (var k = st.active.length; k < sl; k++) slotCards.push('<div class="tk-slot empty"><i>' + ICO.plus + '</i>ظرفیت آزاد · یک فناوری را از درخت انتخاب کنید</div>');
    var slotsHtml = '<div class="tk-h"><strong>پژوهش‌های جاری</strong><small>هر ظرفیت هم‌زمان یک فناوری</small></div><div class="tk-slots">' + slotCards.join("") + "</div>";
    var tabs = '<div class="tk-h"><strong>درخت فناوری</strong><small>روی هر فناوری بزنید</small></div><div class="tk-tabs">' + branches.map(function (b) {
      var list = techs.filter(function (t) { return t.branch === b.id; }), d = list.filter(function (t) { return st.done.indexOf(t.id) !== -1; }).length;
      return '<button type="button" class="tk-tab' + (b.id === branch ? " on" : "") + (b.id === "nuclear" ? " nuke" : "") + '" onclick="setTechBranch(\'' + b.id + '\')"><i>' + bico(b.id) + "</i><span>" + esc(b.fa) + "<small>" + fa(d) + " از " + fa(list.length) + "</small></span></button>";
    }).join("") + "</div>";
    return '<div class="tk">' + back + head + hero + stats + slotsHtml + tabs + boardHtml(branch) + "</div>";
  }

  /* ---- detail sheet ---- */
  function sheetHtml(id) {
    var map = techMap(), t = map[id];
    if (!t) return "";
    var st = rstate(), s = status(t, st), b = (tree().branches || []).filter(function (x) { return x.id === t.branch; })[0] || {};
    var pre = t.prereqs.length ? "<ul>" + t.prereqs.map(function (p) {
      var pt = map[p] || { fa: p, branch: "" }, pb = (tree().branches || []).filter(function (x) { return x.id === pt.branch; })[0] || {};
      var okp = st.done.indexOf(p) !== -1;
      return '<li class="' + (okp ? "ok" : "no") + '"><i>' + (okp ? ICO.check : ICO.cross) + "</i><span>" + esc(pt.fa) + (pt.branch !== t.branch ? " <small>(" + esc(pb.fa || "") + ")</small>" : "") + "</span></li>";
    }).join("") + "</ul>" : '<ul><li class="ok"><i>' + ICO.check + '</i><span>بدون پیش‌نیاز</span></li></ul>';
    var cat = (S && S.military_catalog) || {}, items = Object.keys(cat).filter(function (k) { return cat[k] && cat[k].requires_tech === id; }).map(function (k) { return cat[k].name; });
    var extra = id === "atomic_research" ? ["معدن اورانیوم (اقتصاد › معادن)"] : [];
    var unl = items.concat(extra);
    var unlocks = '<div class="tk-box"><h5>آنچه باز می‌شود</h5>' + (unl.length ? "<ul>" + unl.map(function (n) { return '<li class="it"><i>' + ICO.gear + "</i><span>" + esc(n) + "</span></li>"; }).join("") + "</ul>" : '<ul><li>پایهٔ فناوری‌های بعدی این شاخه</li></ul>') + (t.bonus ? '<ul><li class="ok"><i>' + ICO.check + "</i><span>" + esc(t.bonus) + "</span></li></ul>" : "") + "</div>";
    var act = null; st.active.forEach(function (a) { if (a.id === id) act = a; });
    var btn;
    if (s === "done") btn = '<button class="tk-go" disabled>این فناوری پژوهش شده است</button>';
    else if (s === "active") btn = '<div class="tk-cost"><div><small>زمان باقی‌مانده</small><strong data-tk-left="' + act.finish_at + '">' + dur(act.finish_at - Date.now() / 1000) + '</strong></div><div><small>بازگشت هزینه در صورت لغو</small><strong>' + fa(Math.floor(t.cost / 2)) + ' دلار</strong></div></div><button class="tk-go cancel" onclick="cancelResearch(\'' + esc(id) + '\')">لغو پژوهش</button>';
    else {
      var reason = s === "year" ? "زودتر از سال " + faYear(t.year) + " قابل پژوهش نیست" : s === "prereq" ? "ابتدا پیش‌نیازها را پژوهش کنید" : st.active.length >= slots() ? "همهٔ ظرفیت‌های پژوهش پر است" : Number(S.p.money) < t.cost ? "موجودی خزانه کافی نیست" : "";
      btn = '<button class="tk-go" ' + (reason ? "disabled" : "") + ' onclick="startResearch(\'' + esc(id) + '\')">' + (reason || "آغاز پژوهش · " + fa(hoursFor(t)) + " ساعت") + "</button>";
    }
    return '<div class="tk-sheet-bg" onclick="if(event.target===this)closeTechDetail()"><div class="tk-sheet"><div class="tk-sheet-img"><span class="tk-sheet-grab"></span><button class="tk-sheet-close" onclick="closeTechDetail()" aria-label="بستن">' + ICO.close + '</button><span class="big">' + mono(t) + '</span><img data-tk-wiki="' + esc(TECH_WIKI[id] || t.en) + '" alt=""></div>' +
      '<div class="tk-sheet-body"><h4>' + esc(t.fa) + '</h4><div class="en">' + esc(t.en) + "</div>" +
      '<div class="tk-chips"><span>' + esc(b.fa || "") + '</span><span class="' + (year() < t.year ? "v" : "g") + '">سال لازم: ' + faYear(t.year) + "</span><span>" + STATUS_FA[s] + "</span></div>" +
      "<p>" + esc(t.desc) + "</p>" +
      '<div class="tk-cost"><div><small>هزینهٔ پژوهش</small><strong>' + fa(t.cost) + ' دلار</strong></div><div><small>مدت پژوهش' + (bonusPct(t) ? " (با پاداش روحیهٔ ملی −" + fa(bonusPct(t)) + "٪)" : "") + '</small><strong>' + fa(hoursFor(t)) + " ساعت</strong></div></div>" +
      '<div class="tk-box"><h5>پیش‌نیازها</h5>' + pre + "</div>" + unlocks + btn + "</div></div></div>";
  }
  function renderSheet() {
    var old = document.getElementById("tk-sheet-host");
    if (old) old.remove();
    if (!openTech) return;
    var host = document.createElement("div");
    host.id = "tk-sheet-host";
    host.innerHTML = sheetHtml(openTech);
    document.body.appendChild(host);
    var img = host.querySelector("img[data-tk-wiki]");
    if (img) wikiImg(img.getAttribute("data-tk-wiki")).then(function (u) { if (u) { img.onload = function () { img.classList.add("ok"); }; img.src = u; } });
  }

  /* ---- live timers ---- */
  function tick() {
    var now = Date.now() / 1000, finished = false;
    Array.prototype.forEach.call(document.querySelectorAll("[data-tk-left]"), function (el) {
      var f = Number(el.getAttribute("data-tk-left")), left = f - now;
      el.textContent = left > 0 ? dur(left) : "تکمیل شد";
      if (left <= 0) finished = true;
    });
    Array.prototype.forEach.call(document.querySelectorAll("[data-tk-bar]"), function (el) {
      var f = Number(el.getAttribute("data-tk-bar")), s = Number(el.getAttribute("data-tk-start"));
      el.style.width = Math.min(100, Math.max(0, (now - s) / Math.max(1, f - s) * 100)).toFixed(2) + "%";
    });
    if (finished && !refreshAsked && typeof fetchState === "function") {
      refreshAsked = true;
      Promise.resolve(fetchState()).then(function () { setTimeout(function () { refreshAsked = false; if (typeof window.showManagementView === "function") window.showManagementView(); }, 400); });
    }
    if (!document.querySelector("[data-tk-left]") && timer) { clearInterval(timer); timer = null; }
  }
  function startTimer() { if (!timer) timer = setInterval(tick, 1000); }

  /* ---- hook into management view ---- */
  function augment() {
    var dossier = document.getElementById("player-command-dossier");
    if (!dossier || typeof S === "undefined" || !S || !S.p || !S.p.c || S.p.alive === false || S.season !== "live") return;
    var sec = typeof managementSection !== "undefined" ? managementSection : "overview";
    if (sec !== "research") { if (openTech) { openTech = null; renderSheet(); } return; }
    css();
    dossier.innerHTML = '<div class="management-dashboard">' + viewHtml() + "</div>";
    var title = document.getElementById("season-screen-title");
    if (title) title.textContent = "پژوهش‌ها و فناوری‌ها";
    hydrateThumbs(dossier);
    requestAnimationFrame(function () { drawLinks(); setTimeout(drawLinks, 350); });
    if (openTech) renderSheet();
    startTimer();
  }
  window.addEventListener("resize", function () { if (document.getElementById("tk-board")) drawLinks(); });

  window.setTechBranch = function (b) { branch = b; augment(); };
  window.openTechDetail = function (id) { css(); openTech = id; renderSheet(); startTimer(); };
  window.closeTechDetail = function () { openTech = null; renderSheet(); };
  window.startResearch = function (id) {
    if (typeof gameAction !== "function") return;
    Promise.resolve(gameAction("research_start", { tech_id: id })).then(function (ok) { if (ok) { openTech = null; renderSheet(); } });
  };
  window.cancelResearch = function (id) {
    if (!confirm("پژوهش لغو شود؟ نیمی از هزینه به خزانه برمی‌گردد و پیشرفت از بین می‌رود.")) return;
    Promise.resolve(gameAction("research_cancel", { tech_id: id })).then(function (ok) { if (ok) { openTech = null; renderSheet(); } });
  };

  var tries = 0;
  (function install() {
    if (window.__bkTechInstalled) return;
    if (typeof window.showManagementView === "function") {
      var orig = window.showManagementView;
      window.showManagementView = function () {
        var res = orig.apply(this, arguments);
        try { augment(); } catch (e) { if (window.console) console.error("[bk-research]", e); }
        return res;
      };
      window.__bkTechInstalled = true;
      return;
    }
    if (++tries < 200) setTimeout(install, 200);
  })();
})();

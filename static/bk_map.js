/* BK live world map: pan / pinch-zoom SVG map of 1934 with owners, factions and governments. */
(function () {
  "use strict";
  var fa = new Intl.NumberFormat("fa-IR");
  function esc(v) { return (typeof escapeHtml === "function") ? escapeHtml(v) : String(v == null ? "" : v).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  var FLAG = (typeof FALLBACK_FLAG !== "undefined") ? FALLBACK_FLAG : "/static/flags/default.svg";
  var NS = "http://www.w3.org/2000/svg";
  var GOV = { democracy: ["دموکراسی", "#3b82f6"], fascism: ["فاشیسم", "#a16207"], communism: ["کمونیسم", "#dc2626"], monarchy: ["پادشاهی", "#8b5cf6"] };
  var FAC = { axis: "#78716c", allies: "#2563eb", comintern: "#dc2626", neutral: "#475569" };
  var data = null, loading = null, root = null, svg = null, world = null, labels = null, paths = {}, mode = "faction", selected = "", query = "";
  var view = { x: 0, y: 0, k: 1 }, minK = 1, maxK = 14;

  function S_() { return (typeof S !== "undefined" && S) || {}; }
  function active() { var m = {}; (S_().active_countries || []).forEach(function (c) { m[c.code] = c; }); return m; }
  function country(code) { return (typeof COUNTRIES !== "undefined" && COUNTRIES[code]) || {}; }
  function myCode() { return String(((S_().p) || {}).c || "").toUpperCase(); }
  function factionGroups() { var f = S_().factions; return (f && f.groups) || []; }
  function FX() { return (typeof FACTIONS !== "undefined" && FACTIONS) || {}; }
  /* faction and government come from the same tags the rest of the app shows for the country */
  function factionOf(code, act) { var a = act[code] || {}, c = country(code); return String(c.faction || a.faction || "neutral"); }
  function factionInfo(id) {
    var f = FX()[id]; if (f) return { name: f.fa, color: f.color, badge: f.badge_url };
    var g = factionGroups().find(function (x) { return x.id === id; });
    var h = 0; String(id).split("").forEach(function (ch) { h = (h * 31 + ch.charCodeAt(0)) % 360; });
    return { name: g ? g.name : id, color: (g && g.color) || "hsl(" + h + ",55%,48%)", badge: (FX().neutral || {}).badge_url || "" };
  }
  function factionColor(id) { return factionInfo(id).color; }
  function factionName(id) { return factionInfo(id).name; }
  function regimeOf(code, act) {
    var info = Object.assign({ code: code }, country(code), act[code] || {});
    if (typeof getRegimeCategory === "function") { var r = getRegimeCategory(info); return { key: r.key, name: r.label, color: r.color, badge: r.badge_url }; }
    var k = String(info.government_type || "democracy").toLowerCase(), G = GOV[k] || ["—", "#64748b"];
    return { key: k, name: G[0], color: G[1], badge: "" };
  }
  function govOf(code, act) { return regimeOf(code, act).key; }

  function ensureRoot() {
    if (root) return root;
    root = document.createElement("section");
    root.id = "bk-live-map"; root.setAttribute("aria-label", "نقشهٔ جهان");
    root.innerHTML =
      '<div class="bkm-top"><div class="bkm-title"><small>نقشهٔ جهان</small><strong>سال <b id="bkm-year">۱۹۳۴</b></strong></div>' +
      '<div class="bkm-search"><input id="bkm-q" type="search" placeholder="جست‌وجوی کشور" autocomplete="off"><div id="bkm-results"></div></div></div>' +
      '<div class="bkm-modes" role="tablist"><button type="button" data-mode="faction" class="is-active">جناح‌ها</button><button type="button" data-mode="government">حکومت‌ها</button><button type="button" data-mode="owners">فرمانروایان</button></div>' +
      '<div class="bkm-stage" id="bkm-stage"><div class="bkm-loading">در حال بارگذاری نقشه…</div></div>' +
      '<div class="bkm-zoom"><button type="button" data-z="in" aria-label="بزرگ‌نمایی">+</button><button type="button" data-z="out" aria-label="کوچک‌نمایی">−</button><button type="button" data-z="me" aria-label="کشور من"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/><circle cx="12" cy="12" r="8"/></svg></button><button type="button" data-z="reset" aria-label="نمای کامل"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg></button></div>' +
      '<div class="bkm-legend" id="bkm-legend"></div><div class="bkm-sheet" id="bkm-sheet" aria-live="polite"></div>';
    document.body.appendChild(root);
    root.querySelectorAll(".bkm-modes button").forEach(function (b) { b.addEventListener("click", function () { mode = b.dataset.mode; root.querySelectorAll(".bkm-modes button").forEach(function (x) { x.classList.toggle("is-active", x === b); }); paint(); }); });
    root.querySelectorAll(".bkm-zoom button").forEach(function (b) { b.addEventListener("click", function () { var z = b.dataset.z; if (z === "in") zoomAt(1.6); else if (z === "out") zoomAt(1 / 1.6); else if (z === "reset") fit(); else focus(myCode(), true); }); });
    var q = root.querySelector("#bkm-q");
    q.addEventListener("input", function () { query = q.value; results(); });
    q.addEventListener("blur", function () { setTimeout(function () { root.querySelector("#bkm-results").innerHTML = ""; }, 200); });
    return root;
  }
  function results() {
    var box = root.querySelector("#bkm-results"), q = query.trim().toLowerCase();
    if (!q || !data) { box.innerHTML = ""; return; }
    var hits = Object.keys(paths).filter(function (c) { var C = country(c); return ((C.name_fa || "") + " " + (C.name_en || "") + " " + c).toLowerCase().indexOf(q) >= 0; }).slice(0, 6);
    box.innerHTML = hits.map(function (c) { return '<button type="button" data-c="' + c + '"><img src="' + esc(country(c).flag_url || FLAG) + '" alt="">' + esc(country(c).name_fa || c) + "</button>"; }).join("") || '<div class="bkm-noresult">پیدا نشد</div>';
    box.querySelectorAll("button").forEach(function (b) { b.addEventListener("mousedown", function (e) { e.preventDefault(); }); b.addEventListener("click", function () { select(b.dataset.c); focus(b.dataset.c, true); root.querySelector("#bkm-q").value = ""; query = ""; box.innerHTML = ""; root.querySelector("#bkm-q").blur(); }); });
  }
  function load() {
    if (data || loading) return loading;
    loading = fetch("/static/map/world_1934.json?v=20261218m1").then(function (r) { return r.json(); }).then(function (d) { data = d; build(); }).catch(function (e) {
      console.error("map load", e); loading = null;
      var st = root && root.querySelector("#bkm-stage"); if (st) st.innerHTML = '<div class="bkm-loading">بارگذاری نقشه انجام نشد. <button type="button" onclick="bkMapShow()">تلاش دوباره</button></div>';
    });
    return loading;
  }
  function build() {
    var stage = root.querySelector("#bkm-stage"); stage.innerHTML = "";
    svg = document.createElementNS(NS, "svg");
    svg.setAttribute("viewBox", "0 0 " + data.w + " " + data.h); svg.setAttribute("preserveAspectRatio", "xMidYMid meet"); svg.classList.add("bkm-svg");
    var defs = document.createElementNS(NS, "defs");
    defs.innerHTML = '<pattern id="bkm-hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="#1e293b"/><line x1="0" y1="0" x2="0" y2="6" stroke="#334155" stroke-width="2"/></pattern><radialGradient id="bkm-sea" cx="50%" cy="45%" r="75%"><stop offset="0" stop-color="#10284a"/><stop offset="1" stop-color="#071426"/></radialGradient>';
    svg.appendChild(defs);
    var sea = document.createElementNS(NS, "rect"); sea.setAttribute("x", -data.w); sea.setAttribute("y", -data.h); sea.setAttribute("width", data.w * 3); sea.setAttribute("height", data.h * 3); sea.setAttribute("fill", "url(#bkm-sea)"); svg.appendChild(sea);
    world = document.createElementNS(NS, "g"); svg.appendChild(world);
    var grid = document.createElementNS(NS, "g"); grid.setAttribute("class", "bkm-grid");
    for (var gx = 0; gx <= data.w; gx += data.w / 12) { var l = document.createElementNS(NS, "line"); l.setAttribute("x1", gx); l.setAttribute("x2", gx); l.setAttribute("y1", 0); l.setAttribute("y2", data.h); grid.appendChild(l); }
    for (var gy = 0; gy <= data.h; gy += data.h / 6) { var l2 = document.createElementNS(NS, "line"); l2.setAttribute("y1", gy); l2.setAttribute("y2", gy); l2.setAttribute("x1", 0); l2.setAttribute("x2", data.w); grid.appendChild(l2); }
    world.appendChild(grid);
    paths = {};
    data.features.forEach(function (f) {
      var p = document.createElementNS(NS, "path"); p.setAttribute("d", f.d);
      if (f.c) { p.dataset.c = f.c; paths[f.c] = { el: p, f: f }; p.setAttribute("class", "bkm-land"); }
      else p.setAttribute("class", "bkm-land is-none");
      world.appendChild(p);
    });
    labels = document.createElementNS(NS, "g"); labels.setAttribute("class", "bkm-labels"); world.appendChild(labels);
    stage.appendChild(svg);
    bindGestures(stage);
    fit(); paint();
  }

  /* ---------- painting ---------- */
  function paint() {
    if (!data || !root) return;
    var act = active(), me = myCode(), legend = {};
    Object.keys(paths).forEach(function (c) {
      var el = paths[c].el, owned = !!act[c], fill;
      if (mode === "faction") { var fid = factionOf(c, act), FI = factionInfo(fid); fill = FI.color; legend[fid] = [FI.name, FI.color]; }
      else if (mode === "government") { var R = regimeOf(c, act); fill = R.color; legend[R.key] = [R.name, R.color]; }
      else { fill = owned ? (c === me ? "#d7a84b" : "#2f7d5b") : "url(#bkm-hatch)"; }
      el.setAttribute("fill", fill);
      el.classList.toggle("is-free", !owned && mode === "owners");
      el.classList.toggle("is-dim", !owned && mode !== "owners");
      el.classList.toggle("is-me", c === me);
      el.classList.toggle("is-selected", c === selected);
    });
    if (mode === "owners") legend = { me: ["کشور شما", "#d7a84b"], owned: ["دارای فرمانروا", "#2f7d5b"], free: ["بدون فرمانروا", "#334155"] };
    var lg = root.querySelector("#bkm-legend");
    lg.innerHTML = Object.keys(legend).map(function (k) { return '<span><i style="background:' + legend[k][1] + '"></i>' + esc(legend[k][0]) + "</span>"; }).join("");
    var year = (S_().game_year || {}).year; var y = root.querySelector("#bkm-year"); if (y && year) y.textContent = fa.format(year).replace(/٬/g, "");
    drawLabels(act);
    if (selected) sheet(selected);
  }
  function drawLabels(act) {
    if (!labels || !data) return;
    labels.innerHTML = "";
    var px = view.k * baseScale(), me = myCode(), placed = []; // screen pixels per map unit
    var order = Object.keys(paths).sort(function (a, b) {
      var pa = (a === selected ? 4 : 0) + (a === me ? 3 : 0) + (act[a] ? 2 : 0), pb = (b === selected ? 4 : 0) + (b === me ? 3 : 0) + (act[b] ? 2 : 0);
      return pb - pa || (paths[b].f.a || 0) - (paths[a].f.a || 0);
    });
    order.forEach(function (c) {
      var f = paths[c].f; if (!f.l) return;
      var owned = !!act[c], screenArea = (f.a || 0) * px * px;
      if (screenArea < (owned ? 900 : 4200) && c !== selected && !(c === me && screenArea > 120)) return;
      var size = Math.max(9, Math.min(owned ? 15 : 12, Math.sqrt(screenArea) / 7));
      var nm = country(c).name_fa ? String(country(c).name_fa).replace(/\s*\(.*\)$/, "") : c;
      var bw = nm.length * size * 0.52 + 6, bh = size * (owned && screenArea > 5000 ? 2.3 : 1.3), cx = f.l[0] * px, cy = f.l[1] * px;
      var box = [cx - bw / 2, cy - size, cx + bw / 2, cy - size + bh];
      if (placed.some(function (q) { return box[0] < q[2] && box[2] > q[0] && box[1] < q[3] && box[3] > q[1]; })) return;
      placed.push(box);
      var t = document.createElementNS(NS, "text");
      t.setAttribute("x", f.l[0]); t.setAttribute("y", f.l[1]);
      t.setAttribute("font-size", (size / px).toFixed(3)); t.setAttribute("stroke-width", (3 / px).toFixed(3));
      t.setAttribute("class", "bkm-label" + (owned ? " is-owned" : "") + (c === me ? " is-me" : ""));
      t.textContent = nm;
      labels.appendChild(t);
      if (owned && screenArea > 5000) {
        var r = document.createElementNS(NS, "text"); r.setAttribute("x", f.l[0]); r.setAttribute("y", f.l[1] + (size + 3) / px);
        r.setAttribute("font-size", (Math.max(8.5, size - 3) / px).toFixed(3)); r.setAttribute("stroke-width", (2.6 / px).toFixed(3)); r.setAttribute("class", "bkm-label is-ruler");
        r.textContent = act[c].ruler || ""; labels.appendChild(r);
      }
    });
  }
  function sheet(code) {
    var el = root.querySelector("#bkm-sheet"), act = active(), a = act[code], C = country(code), me = myCode();
    root.classList.toggle("has-sheet", !!code);
    if (!code) { el.classList.remove("is-open"); el.innerHTML = ""; return; }
    var fid = factionOf(code, act), FI = factionInfo(fid), R = regimeOf(code, act);
    function tag(x) { return (x.badge ? '<img class="bkm-tag" src="' + esc(x.badge) + '" alt="" onerror="this.remove()">' : '<i style="background:' + x.color + '"></i>') + '<span style="color:' + x.color + '">' + esc(x.name) + "</span>"; }
    var owner = a ? (a.ruler || "فرمانروا") + (a.username ? ' <small dir="ltr">@' + esc(a.username) + "</small>" : "") : "بدون فرمانروا";
    var canTrade = a && code !== me && me && typeof window.bktOpenWith === "function" && S_().season === "live";
    el.innerHTML = '<button type="button" class="bkm-sheet-close" aria-label="بستن">×</button><div class="bkm-sheet-head"><img src="' + esc(a && a.flag_url || C.flag_url || FLAG) + '" alt="" onerror="this.onerror=null;this.src=\'' + FLAG + '\'"><div><strong>' + esc(C.name_fa || code) + "</strong><small>" + esc(C.name_en || "") + "</small></div></div>" +
      '<div class="bkm-facts"><div><small>فرمانروا</small><strong>' + (code === me ? "شما" : owner) + '</strong></div><div><small>جناح</small><strong>' + tag(FI) + '</strong></div><div><small>حکومت</small><strong>' + tag(R) + "</strong></div></div>" +
      (canTrade ? '<button type="button" class="btn btn-gold bkm-trade" data-c="' + code + '">پیشنهاد تجارت به این کشور</button>' : (code === me ? '<p class="bkm-note">این کشور شماست.</p>' : (!a ? '<p class="bkm-note">این کشور هنوز فرمانروا ندارد و نمی‌توان با آن تجارت کرد.</p>' : "")));
    el.classList.add("is-open");
    el.querySelector(".bkm-sheet-close").addEventListener("click", function () { select(""); });
    var tb = el.querySelector(".bkm-trade"); if (tb) tb.addEventListener("click", function () { window.bktOpenWith(tb.dataset.c); });
  }
  function select(code) { selected = code || ""; paint(); if (!selected) sheet(""); }

  /* ---------- view transform ---------- */
  function stageSize() { var st = root.querySelector("#bkm-stage"); return { w: st.clientWidth || 1, h: st.clientHeight || 1 }; }
  function baseScale() { var s = stageSize(); return Math.min(s.w / data.w, s.h / data.h); }
  function apply() {
    if (!world) return;
    clamp();
    world.setAttribute("transform", "translate(" + view.x.toFixed(2) + " " + view.y.toFixed(2) + ") scale(" + view.k.toFixed(4) + ")");
    clearTimeout(apply._t); apply._t = setTimeout(function () { drawLabels(active()); }, 60);
  }
  function clamp() {
    view.k = Math.max(minK, Math.min(maxK, view.k));
    var s = stageSize(), b = baseScale(), vw = s.w / b, vh = s.h / b; // viewBox units visible
    var offX = (vw - data.w) / 2, offY = (vh - data.h) / 2;           // letterbox margins (meet)
    var mw = data.w * view.k, mh = data.h * view.k;
    var minX = Math.min(-offX, data.w - mw + offX) , maxX = Math.max(-offX, data.w - mw + offX);
    var minY = Math.min(-offY, data.h - mh + offY), maxY = Math.max(-offY, data.h - mh + offY);
    if (mw <= vw) view.x = (data.w - mw) / 2; else view.x = Math.max(data.w - mw - offX, Math.min(offX, view.x));
    if (mh <= vh) view.y = (data.h - mh) / 2; else view.y = Math.max(data.h - mh - offY, Math.min(offY, view.y));
    void minX; void maxX; void minY; void maxY;
  }
  function toSvg(clientX, clientY) {
    var r = svg.getBoundingClientRect(), b = Math.min(r.width / data.w, r.height / data.h);
    var ox = (r.width - data.w * b) / 2, oy = (r.height - data.h * b) / 2;
    return { x: (clientX - r.left - ox) / b, y: (clientY - r.top - oy) / b };
  }
  function zoomAround(px, py, factor) {
    var k2 = Math.max(minK, Math.min(maxK, view.k * factor)), f = k2 / view.k;
    view.x = px - (px - view.x) * f; view.y = py - (py - view.y) * f; view.k = k2; apply();
  }
  function zoomAt(factor) { animateTo(null, factor); }
  function animateTo(target, factor) {
    var from = { x: view.x, y: view.y, k: view.k }, to;
    if (target) to = target; else { var cx = data.w / 2, cy = data.h / 2, k2 = Math.max(minK, Math.min(maxK, view.k * factor)), f = k2 / view.k; to = { x: cx - (cx - view.x) * f, y: cy - (cy - view.y) * f, k: k2 }; }
    var t0 = performance.now();
    function step(t) { var p = Math.min(1, (t - t0) / 260), e = 1 - Math.pow(1 - p, 3); view.x = from.x + (to.x - from.x) * e; view.y = from.y + (to.y - from.y) * e; view.k = from.k + (to.k - from.k) * e; apply(); if (p < 1) requestAnimationFrame(step); }
    requestAnimationFrame(step);
  }
  function coverK() { var s = stageSize(), b = baseScale(); return Math.max(1, (s.h / data.h) / b * 0.92); }
  function fit() { minK = 1; var k = coverK(), me = paths[myCode()]; var cx = me && me.f.l ? me.f.l[0] : data.w * 0.53; view = { k: k, x: data.w / 2 - cx * k, y: (data.h - data.h * k) / 2 }; apply(); }
  function focus(code, animate) {
    var p = paths[code]; if (!p || !p.f.l) return;
    var k = Math.max(3, Math.min(8, 60 / Math.sqrt(p.f.a || 400)));
    var to = { k: k, x: data.w / 2 - p.f.l[0] * k, y: data.h / 2 - p.f.l[1] * k };
    if (animate) animateTo(to); else { view = to; apply(); }
  }
  function bindGestures(stage) {
    var pts = new Map(), start = null, moved = 0, pinch = null, lastTap = 0;
    stage.addEventListener("pointerdown", function (e) {
      stage.setPointerCapture(e.pointerId); pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (pts.size === 1) { start = { x: e.clientX, y: e.clientY, vx: view.x, vy: view.y }; moved = 0; }
      if (pts.size === 2) { var a = Array.from(pts.values()); pinch = { d: Math.hypot(a[0].x - a[1].x, a[0].y - a[1].y), k: view.k, vx: view.x, vy: view.y, c: toSvg((a[0].x + a[1].x) / 2, (a[0].y + a[1].y) / 2) }; moved = 99; }
    });
    stage.addEventListener("pointermove", function (e) {
      if (!pts.has(e.pointerId)) return; pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
      var b = baseScale();
      if (pts.size >= 2 && pinch) {
        var a = Array.from(pts.values()), d = Math.hypot(a[0].x - a[1].x, a[0].y - a[1].y), c = toSvg((a[0].x + a[1].x) / 2, (a[0].y + a[1].y) / 2);
        var k2 = Math.max(minK, Math.min(maxK, pinch.k * d / Math.max(1, pinch.d))), f = k2 / pinch.k;
        view.k = k2; view.x = c.x - (pinch.c.x - pinch.vx) * f; view.y = c.y - (pinch.c.y - pinch.vy) * f; apply();
      } else if (start) {
        var dx = e.clientX - start.x, dy = e.clientY - start.y; moved = Math.max(moved, Math.hypot(dx, dy));
        view.x = start.vx + dx / b; view.y = start.vy + dy / b; apply();
      }
    });
    function end(e) {
      var wasTap = pts.size === 1 && moved < 7;
      pts.delete(e.pointerId);
      if (pts.size < 2) pinch = null;
      if (pts.size === 1) { var only = Array.from(pts.values())[0]; start = { x: only.x, y: only.y, vx: view.x, vy: view.y }; }
      if (!pts.size) start = null;
      if (wasTap && e.type === "pointerup") {
        var now = Date.now();
        if (now - lastTap < 300) { var p = toSvg(e.clientX, e.clientY); zoomAround(p.x, p.y, 2); lastTap = 0; return; }
        lastTap = now;
        var hit = document.elementFromPoint(e.clientX, e.clientY);
        var code = hit && hit.dataset && hit.dataset.c;
        select(code && code !== selected ? code : "");
      }
    }
    stage.addEventListener("pointerup", end); stage.addEventListener("pointercancel", end);
    stage.addEventListener("wheel", function (e) { e.preventDefault(); var p = toSvg(e.clientX, e.clientY); zoomAround(p.x, p.y, Math.exp(-e.deltaY * 0.0025)); }, { passive: false });
    window.addEventListener("resize", function () { if (root && root.classList.contains("is-open")) apply(); });
  }

  window.bkMapShow = function () {
    ensureRoot(); root.classList.add("is-open"); document.body.classList.add("bkm-active");
    if (!data) load(); else { apply(); paint(); }
  };
  window.bkMapHide = function () { if (root) root.classList.remove("is-open"); document.body.classList.remove("bkm-active"); };
  window.bkMapFocus = function (code) { window.bkMapShow(); var go = function () { select(code); focus(code, true); }; if (data) go(); else load().then(go); };

  var css = "#bk-live-map{position:fixed;inset:0 0 calc(64px + env(safe-area-inset-bottom)) 0;z-index:900;display:none;background:#06101f;color:#e2e8f0;overflow:hidden;font-family:inherit}#bk-live-map.is-open{display:block}body.bkm-active{overflow:hidden}" +
    ".bkm-stage{position:absolute;inset:0;touch-action:none;cursor:grab;user-select:none;-webkit-user-select:none}.bkm-stage:active{cursor:grabbing}.bkm-svg{width:100%;height:100%;display:block}.bkm-loading{position:absolute;inset:0;display:grid;place-items:center;color:#94a3b8;font-size:13px}" +
    ".bkm-grid line{stroke:rgba(148,163,184,.07);stroke-width:1;vector-effect:non-scaling-stroke}.bkm-land{stroke:#0b1220;stroke-width:.7;vector-effect:non-scaling-stroke;stroke-linejoin:round;transition:fill .25s,opacity .25s;cursor:pointer}.bkm-land.is-none{fill:#1b2536;cursor:default}.bkm-land.is-free{opacity:.92}.bkm-land:hover{filter:brightness(1.18)}.bkm-land.is-me{stroke:#fde68a;stroke-width:1.6}.bkm-land.is-selected{stroke:#fff;stroke-width:2.2;filter:brightness(1.25)}" +
    ".bkm-label{fill:#f8fafc;paint-order:stroke;stroke:rgba(2,6,23,.85);text-anchor:middle;dominant-baseline:middle;pointer-events:none;font-weight:600;opacity:.6}.bkm-label.is-owned{opacity:1}.bkm-label.is-me{fill:#fde68a}.bkm-label.is-ruler{fill:#cbd5e1;font-weight:400;opacity:.9}" +
    ".bkm-top{position:absolute;z-index:3;top:calc(10px + env(safe-area-inset-top));inset-inline:10px;display:flex;gap:8px;align-items:flex-start}.bkm-title{padding:8px 12px;border-radius:12px;background:rgba(7,13,24,.86);border:1px solid rgba(215,168,75,.3);backdrop-filter:blur(10px);display:flex;flex-direction:column;flex:0 0 auto}.bkm-title small{font-size:10px;color:#94a3b8}.bkm-title strong{font-size:13px;color:#fde68a}.bkm-title b{font-weight:700}" +
    ".bkm-search{position:relative;flex:1;min-width:0}.bkm-search input{width:100%;box-sizing:border-box;height:44px;padding:0 12px;border-radius:12px;border:1px solid rgba(148,163,184,.22);background:rgba(7,13,24,.86);color:#e2e8f0;font:inherit;font-size:13px;backdrop-filter:blur(10px)}.bkm-search input:focus{outline:none;border-color:#d7a84b}#bkm-results{position:absolute;top:48px;inset-inline:0;display:flex;flex-direction:column;border-radius:12px;overflow:hidden;background:rgba(7,13,24,.97);box-shadow:0 10px 30px rgba(0,0,0,.4)}#bkm-results button{appearance:none;border:0;background:transparent;color:#e2e8f0;font:inherit;font-size:12.5px;display:flex;align-items:center;gap:8px;padding:10px 12px;text-align:right;cursor:pointer;border-bottom:1px solid rgba(148,163,184,.08)}#bkm-results img{width:26px;height:17px;object-fit:cover;border-radius:2px}.bkm-noresult{padding:10px 12px;font-size:12px;color:#94a3b8}" +
    ".bkm-modes{position:absolute;z-index:2;top:calc(62px + env(safe-area-inset-top));inset-inline:10px;display:flex;gap:4px;padding:4px;border-radius:12px;background:rgba(7,13,24,.86);border:1px solid rgba(148,163,184,.14);width:max-content;max-width:calc(100% - 20px);backdrop-filter:blur(10px)}.bkm-modes button{appearance:none;border:0;background:transparent;color:#94a3b8;font:inherit;font-size:12px;padding:7px 12px;border-radius:9px;cursor:pointer}.bkm-modes button.is-active{background:rgba(215,168,75,.18);color:#fde68a}" +
    ".bkm-zoom{position:absolute;z-index:2;inset-inline-end:10px;top:50%;transform:translateY(-50%);display:flex;flex-direction:column;gap:6px}.bkm-zoom button{appearance:none;width:42px;height:42px;border-radius:12px;border:1px solid rgba(148,163,184,.2);background:rgba(7,13,24,.88);color:#e2e8f0;font-size:20px;display:grid;place-items:center;cursor:pointer;backdrop-filter:blur(10px)}" +
    ".bkm-legend{position:absolute;z-index:2;bottom:10px;inset-inline-start:10px;display:flex;flex-wrap:wrap;gap:4px 10px;max-width:calc(100% - 20px);padding:7px 10px;border-radius:10px;background:rgba(7,13,24,.82);font-size:10.5px;color:#cbd5e1;backdrop-filter:blur(8px)}.bkm-legend span{display:flex;align-items:center;gap:5px}.bkm-legend i{width:10px;height:10px;border-radius:3px;display:inline-block}" +
    ".bkm-sheet{position:absolute;z-index:4;inset-inline:8px;bottom:8px;padding:14px;border-radius:16px;background:linear-gradient(180deg,rgba(15,23,42,.98),rgba(7,13,24,.98));border:1px solid rgba(215,168,75,.3);box-shadow:0 -10px 40px rgba(0,0,0,.45);transform:translateY(120%);transition:transform .28s cubic-bezier(.2,.8,.2,1)}.bkm-sheet.is-open{transform:none}.bkm-sheet-close{position:absolute;top:8px;inset-inline-end:10px;appearance:none;border:0;background:rgba(148,163,184,.12);color:#e2e8f0;width:30px;height:30px;border-radius:50%;font-size:18px;cursor:pointer}" +
    ".bkm-sheet-head{display:flex;align-items:center;gap:10px;margin-bottom:10px}.bkm-sheet-head img{width:54px;height:36px;object-fit:cover;border-radius:4px;box-shadow:0 0 0 1px rgba(255,255,255,.14)}.bkm-sheet-head strong{display:block;font-size:15px;color:#f8fafc}.bkm-sheet-head small{font-size:11px;color:#94a3b8}" +
    ".bkm-facts{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}.bkm-facts div{padding:8px;border-radius:10px;background:rgba(2,6,23,.5);display:flex;flex-direction:column;gap:3px;min-width:0}.bkm-facts small{font-size:10px;color:#94a3b8}.bkm-tag{width:16px;height:16px;object-fit:contain;flex:none;margin-top:2px}#bk-live-map path.is-dim{opacity:.55}.bkm-facts strong{font-size:11.5px;color:#e2e8f0;display:flex;align-items:flex-start;gap:5px;line-height:1.6;overflow-wrap:anywhere}.bkm-facts i{margin-top:5px}.bkm-facts strong small{color:#64748b}.bkm-facts i{width:9px;height:9px;border-radius:2px;flex:0 0 9px}.bkm-trade{width:100%;margin-top:10px}.bkm-note{margin:10px 0 0;font-size:11px;color:#94a3b8}" +
    "#bk-live-map.has-sheet .bkm-legend{display:none}";
  var st = document.createElement("style"); st.id = "bk-map-style"; st.textContent = css; document.head.appendChild(st);
})();

/* Burnt Kingdoms WW2 — بلایا و بحران‌های تاریخی (صفحهٔ رویدادهای جهانی) */
(function () {
  'use strict';
  const fa = (v, d) => new Intl.NumberFormat('fa-IR', { maximumFractionDigits: d == null ? 1 : d }).format(Number(v) || 0);
  const yr = v => new Intl.NumberFormat('fa-IR', { useGrouping: false }).format(Number(v) || 0);
  const esc = v => String(v == null ? '' : v).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const cName = code => ((typeof COUNTRIES !== 'undefined' && COUNTRIES[code]) || {}).name_fa || code || '';
  const cFlag = code => { const c = (typeof COUNTRIES !== 'undefined' && COUNTRIES[code]) || {}; return c.flag_url || c.flag || '/static/flags/default.svg'; };
  const EFFECT = { income_pct: ['درآمد', '٪'], resource_pct: ['تولید معادن', '٪'], manpower_pct: ['نیروی انسانی', '٪'], research_pct: ['پژوهش', '٪'], power_daily: ['قدرت سیاسی روزانه', ''], satisfaction_daily: ['رضایت روزانه', ''] };
  const chips = m => Object.keys(m || {}).filter(k => Number(m[k]) && EFFECT[k]).map(k => {
    const v = Number(m[k]); return '<span class="cr-chip ' + (v > 0 ? 'is-good' : 'is-bad') + '">' + (v > 0 ? '+' : '−') + fa(Math.abs(v)) + EFFECT[k][1] + ' ' + EFFECT[k][0] + '</span>';
  }).join('') || '<span class="cr-chip">بدون اثر</span>';
  const left = ts => {
    const s = Math.max(0, Number(ts || 0) - Date.now() / 1000);
    if (!s) return 'پایان یافته';
    const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60);
    return h ? fa(h, 0) + ' ساعت و ' + fa(m, 0) + ' دقیقه' : fa(m, 0) + ' دقیقه';
  };

  // Drawn emblem per kind (used when no archive photo exists).
  const GLYPH = {
    earthquake: '<path d="M8 70h22l8-24 10 40 10-52 9 36h25" fill="none" stroke="#fde68a" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>',
    flood: '<path d="M10 52c10-8 20 8 30 0s20 8 30 0 20 8 30 0M10 70c10-8 20 8 30 0s20 8 30 0 20 8 30 0" fill="none" stroke="#bae6fd" stroke-width="5" stroke-linecap="round"/><path d="M60 18c8 12 12 18 12 24a12 12 0 0 1-24 0c0-6 4-12 12-24z" fill="#bae6fd"/>',
    famine: '<path d="M60 16v70M60 30c-10-2-16 4-16 12 10 0 16-4 16-12zm0 0c10-2 16 4 16 12-10 0-16-4-16-12zm0 18c-10-2-16 4-16 12 10 0 16-4 16-12zm0 0c10-2 16 4 16 12-10 0-16-4-16-12z" fill="none" stroke="#fde68a" stroke-width="4"/><path d="M30 88l60-64" stroke="#fca5a5" stroke-width="5" stroke-linecap="round"/>',
    epidemic: '<circle cx="60" cy="50" r="18" fill="none" stroke="#bbf7d0" stroke-width="5"/><g stroke="#bbf7d0" stroke-width="5" stroke-linecap="round"><path d="M60 22v-8M60 86v-8M32 50h-8M96 50h-8M40 30l-6-6M86 76l-6-6M80 30l6-6M34 76l6-6"/></g><circle cx="60" cy="50" r="5" fill="#bbf7d0"/>',
    pandemic: '<circle cx="60" cy="50" r="30" fill="none" stroke="#e9d5ff" stroke-width="4"/><path d="M30 50h60M60 20c-14 16-14 44 0 60M60 20c14 16 14 44 0 60" fill="none" stroke="#e9d5ff" stroke-width="3"/><circle cx="78" cy="30" r="9" fill="#f0abfc"/>',
    storm: '<path d="M18 40h52a10 10 0 1 0-10-10M14 54h70a12 12 0 1 1-12 12M24 68h30" fill="none" stroke="#99f6e4" stroke-width="5" stroke-linecap="round"/><path d="M70 22a22 22 0 0 1 30 18" fill="none" stroke="#99f6e4" stroke-width="3" stroke-dasharray="4 4"/>',
    disaster: '<path d="M60 16l8 22 22-8-12 20 20 12-24 2 4 24-18-16-18 16 4-24-24-2 20-12-12-20 22 8z" fill="#fca5a5"/>',
    volcano: '<path d="M20 86l26-40h28l26 40z" fill="#fdba74"/><path d="M50 40c-6-10 4-14 0-24M60 38c0-10 8-12 6-22M70 40c6-8 0-14 6-20" fill="none" stroke="#fed7aa" stroke-width="4" stroke-linecap="round"/>',
    drought: '<circle cx="60" cy="38" r="14" fill="#fde68a"/><g stroke="#fde68a" stroke-width="4" stroke-linecap="round"><path d="M60 14v-6M60 68v-6M36 38h-6M90 38h-6M43 21l-4-4M81 59l-4-4M77 21l4-4M39 59l4-4"/></g><path d="M18 84h84M30 84l10-10 8 6 12-12 10 8 10-6 10 14" fill="none" stroke="#d6a76b" stroke-width="4"/>'
  };
  function emblem(c) {
    const svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 100"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="' + c.color + '"/><stop offset="1" stop-color="#0b1220"/></linearGradient></defs><rect width="240" height="100" fill="url(#g)"/><g transform="translate(78 14) scale(.72)" opacity=".95">' + (GLYPH[c.kind] || GLYPH.disaster) + '</g></svg>';
    return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
  }
  const media = c => {
    const fb = emblem(c);
    return '<div class="cr-media"><img src="' + esc(c.image || fb) + '" alt="' + esc(c.title_fa) + '" decoding="async" onerror="this.onerror=null;this.src=\'' + fb + '\'">' +
      '<span class="cr-kind" style="--k:' + esc(c.color) + '">' + esc(c.kind_fa) + '</span><span class="cr-year">' + yr(c.year) + '</span></div>';
  };
  const where = c => (c.countries || []).includes('ALL') ? '<span class="cr-where">سراسر جهان</span>'
    : '<span class="cr-where">' + (c.countries || []).map(code => '<img src="' + esc(cFlag(code)) + '" alt="" onerror="this.style.display=\'none\'">' + esc(cName(code))).join('، ') + ' · ' + esc(c.place_fa) + '</span>';

  function mineCard(c) {
    const answered = !!c.response;
    const open = !answered && !c.ignored && Number(c.deadline || 0) > Date.now() / 1000;
    const loss = c.losses || {};
    const losses = '<div class="cr-losses"><div><small>خسارت خزانه</small><b>' + fa(loss.money || 0, 0) + '$</b></div><div><small>رضایت عمومی</small><b>' + (loss.satisfaction ? '−' + fa(loss.satisfaction) : '—') + '</b></div><div><small>نیروی انسانی</small><b>' + (loss.manpower ? '−' + fa(loss.manpower, 0) : '—') + '</b></div></div>';
    const lingering = c.active ? '<div class="cr-linger"><span>اثر ادامه‌دار تا ' + left(c.until) + '</span><div>' + chips(c.current_modifier) + '</div></div>' : '<div class="cr-linger is-over">اثر این بحران پایان یافته است.</div>';
    let action = '';
    if (open) {
      action = '<div class="cr-deadline">مهلت تصمیم دولت: <b>' + left(c.deadline) + '</b> · بی‌پاسخ ماندن رضایت را بیشتر کم می‌کند</div><div class="cr-options">' +
        (c.options || []).map(o => '<button type="button" class="cr-opt cr-opt-' + esc(o.id) + '" onclick="bkCrisisRespond(\'' + esc(c.id) + '\',\'' + esc(o.id) + '\')"><strong>' + esc(o.fa) + '</strong><small>' + esc(o.desc) + '</small><em>' +
          '<span>' + (o.money ? fa(o.money, 0) + ' دلار' : 'بدون بودجه') + '</span><span>' + fa(o.power, 0) + ' قدرت سیاسی</span></em></button>').join('') + '</div>';
    } else if (answered) {
      const opt = (c.options || []).find(o => o.id === c.response) || {};
      action = '<div class="cr-answered">پاسخ دولت: <b>' + esc(opt.fa || c.response) + '</b>' + (c.response === 'aid' ? ' · کمک دریافتی: ' + fa(c.aid_total || 0, 0) + '$ از ' + fa(c.aid_count || 0, 0) + ' کشور' : '') + '</div>';
    } else {
      action = '<div class="cr-answered is-bad">دولت به این بحران پاسخ نداد و رضایت عمومی کاهش یافت.</div>';
    }
    return '<article class="cr-card is-mine' + (open ? ' is-urgent' : '') + '">' + media(c) + '<div class="cr-body"><h4>' + esc(c.title_fa) + '</h4>' + where(c) +
      '<p>' + esc(c.desc) + '</p>' + losses + lingering + action + '</div></article>';
  }

  function requestCard(r, amount, reward) {
    return '<div class="cr-request"><img class="cr-req-flag" src="' + esc(cFlag(r.code)) + '" alt="" onerror="this.style.display=\'none\'"><div><strong>' + esc(cName(r.code)) + ' · ' + esc(r.title_fa) + '</strong>' +
      '<small>' + esc(r.kind_fa) + ' · کمک جمع‌شده: ' + fa(r.aid_total || 0, 0) + '$ · تا ' + left(r.open_until) + '</small></div>' +
      (r.donated ? '<span class="cr-sent">ارسال شد</span>' : '<button type="button" class="cr-donate" onclick="bkCrisisDonate(\'' + esc(r.id) + '\',\'' + esc(r.uid) + '\')">ارسال ' + fa(amount, 0) + '$<small>+' + fa(reward.power, 0) + ' قدرت · +' + fa(reward.prestige, 0) + ' اعتبار</small></button>') + '</div>';
  }

  window.renderCrisesSection = function () {
    const d = (typeof S !== 'undefined' && S && S.crises) || null;
    if (!d) return '';
    const mine = d.mine || [], reqs = d.requests || [], archive = d.archive || [];
    const myIds = new Set(mine.map(c => c.id));
    const head = (en, title, note) => '<div class="we-section-head"><div><small>' + en + '</small><h4>' + title + '</h4></div><span>' + note + '</span></div>';
    let html = '<section class="cr-wrap">';
    html += head('NATIONAL EMERGENCIES', 'بحران‌های کشور شما', 'بلایای واقعی تاریخ در همان سالی که رخ داده‌اند');
    html += mine.length ? '<div class="cr-grid">' + mine.map(mineCard).join('') + '</div>'
      : '<div class="we-empty">کشور شما فعلاً با بحرانی روبه‌رو نیست. ' + (d.upcoming_count ? fa(d.upcoming_count, 0) + ' رویداد تاریخی دیگر در سال‌های پیش رو در تقویم جهان ثبت شده است.' : '') + '</div>';
    if (reqs.length) {
      html += head('INTERNATIONAL RELIEF', 'درخواست‌های کمک بین‌المللی', 'کمک به کشورهای آسیب‌دیده اعتبار و قدرت سیاسی می‌آورد');
      html += '<div class="cr-requests">' + reqs.map(r => requestCard(r, d.aid_amount, d.aid_reward || {})).join('') + '</div>';
    }
    const others = archive.filter(c => !myIds.has(c.id));
    if (others.length) {
      html += head('WORLD CHRONICLE', 'رویدادهای تاریخی جهان', 'بلایایی که تا سال ' + yr(d.year) + ' در جهان رخ داده است');
      html += '<div class="cr-chronicle">' + others.map(c => '<article class="cr-mini">' + media(c) + '<div><strong>' + esc(c.title_fa) + '</strong>' + where(c) + '<p>' + esc(c.desc) + '</p></div></article>').join('') + '</div>';
    }
    return html + '</section>';
  };

  window.bkCrisisRespond = function (id, response) {
    if (typeof gameAction !== 'function') return;
    if (!confirm('این تصمیم قطعی است و هزینه‌اش از خزانه کسر می‌شود. ادامه می‌دهید؟')) return;
    gameAction('crisis_respond', { crisis_id: id, response: response });
  };
  window.bkCrisisDonate = function (id, uid) {
    if (typeof gameAction !== 'function') return;
    if (!confirm('کمک مالی از خزانهٔ شما به این کشور فرستاده می‌شود. ادامه می‌دهید؟')) return;
    gameAction('crisis_donate', { crisis_id: id, target_uid: uid });
  };

  const css = '.cr-wrap{display:flex;flex-direction:column;gap:14px}' +
    '.cr-grid{display:grid;gap:14px}.cr-card{display:grid;grid-template-columns:minmax(0,220px) minmax(0,1fr);border-radius:16px;overflow:hidden;border:1px solid rgba(239,68,68,.28);background:linear-gradient(150deg,#1d1416,#0d1420)}' +
    '.cr-card.is-urgent{border-color:rgba(239,68,68,.7);box-shadow:0 0 0 1px rgba(239,68,68,.25),0 12px 28px rgba(127,29,29,.25)}' +
    '@media(max-width:640px){.cr-card{grid-template-columns:1fr}}' +
    '.cr-media{position:relative;min-height:150px;background:#0b1220}.cr-media img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;filter:sepia(.25) contrast(1.05)}' +
    '.cr-kind{position:absolute;top:10px;right:10px;padding:3px 10px;border-radius:999px;background:var(--k);color:#fff;font-size:11px;font-weight:800;box-shadow:0 2px 8px rgba(0,0,0,.4)}' +
    '.cr-year{position:absolute;bottom:10px;left:10px;padding:2px 9px;border-radius:8px;background:rgba(0,0,0,.65);color:#fde68a;font-size:12px;font-weight:800}' +
    '.cr-body{padding:14px;display:flex;flex-direction:column;gap:9px;min-width:0}.cr-body h4{margin:0;color:#fff;font-size:17px}.cr-body p,.cr-mini p{margin:0;color:#aab8ca;font-size:12px;line-height:1.9}' +
    '.cr-where{display:flex;flex-wrap:wrap;align-items:center;gap:5px;color:#fca5a5;font-size:11.5px;font-weight:700}.cr-where img{width:18px;height:12px;object-fit:cover;border-radius:2px}' +
    '.cr-losses{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px}.cr-losses>div{padding:7px 9px;border-radius:10px;background:rgba(239,68,68,.08);border:1px solid rgba(239,68,68,.2)}.cr-losses small{display:block;font-size:9.5px;color:#94a3b8}.cr-losses b{color:#fca5a5;font-size:13px}' +
    '.cr-linger{display:flex;flex-direction:column;gap:6px;padding:8px 10px;border-radius:10px;background:rgba(255,255,255,.03);border:1px dashed rgba(148,163,184,.25)}.cr-linger>span{font-size:11px;color:#fde68a;font-weight:700}.cr-linger>div{display:flex;flex-wrap:wrap;gap:5px}.cr-linger.is-over{font-size:11.5px;color:#86efac}' +
    '.cr-chip{font-size:10.5px;padding:2px 8px;border-radius:999px;background:rgba(148,163,184,.12);color:#cbd5e1;border:1px solid rgba(148,163,184,.2)}.cr-chip.is-good{background:rgba(34,197,94,.12);color:#86efac;border-color:rgba(34,197,94,.3)}.cr-chip.is-bad{background:rgba(239,68,68,.12);color:#fca5a5;border-color:rgba(239,68,68,.3)}' +
    '.cr-deadline{font-size:11.5px;color:#fecaca}.cr-deadline b{color:#fff}.cr-options{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:8px}' +
    '.cr-opt{all:unset;box-sizing:border-box;cursor:pointer;display:flex;flex-direction:column;gap:4px;padding:10px;border-radius:12px;border:1px solid rgba(212,166,75,.35);background:rgba(212,166,75,.07);transition:transform .15s,border-color .15s}.cr-opt:active{transform:scale(.98)}.cr-opt strong{color:#fde68a;font-size:13px}.cr-opt small{color:#a8b3c7;font-size:10.5px;line-height:1.7}.cr-opt em{display:flex;flex-wrap:wrap;gap:4px 10px;font-style:normal;color:#fbbf24;font-size:11px;font-weight:800;margin-top:auto}' +
    '.cr-opt-full{border-color:rgba(34,197,94,.45);background:rgba(34,197,94,.07)}.cr-opt-full strong{color:#86efac}.cr-opt-aid{border-color:rgba(59,130,246,.45);background:rgba(59,130,246,.07)}.cr-opt-aid strong{color:#93c5fd}.cr-opt-quarantine{border-color:rgba(168,85,247,.45);background:rgba(168,85,247,.07)}.cr-opt-quarantine strong{color:#d8b4fe}' +
    '.cr-answered{font-size:12px;color:#cbd5e1;padding:8px 10px;border-radius:10px;background:rgba(34,197,94,.07);border:1px solid rgba(34,197,94,.25)}.cr-answered b{color:#86efac}.cr-answered.is-bad{background:rgba(239,68,68,.07);border-color:rgba(239,68,68,.3);color:#fca5a5}' +
    '.cr-requests{display:grid;gap:8px}.cr-request{display:flex;align-items:center;gap:10px;padding:10px;border-radius:12px;background:rgba(59,130,246,.06);border:1px solid rgba(59,130,246,.25)}.cr-request>div{flex:1;min-width:0}.cr-request strong{display:block;color:#f1f5f9;font-size:13px}.cr-request small{color:#94a3b8;font-size:11px}' +
    '.cr-req-flag{width:34px;height:23px;object-fit:cover;border-radius:4px;flex:0 0 auto}.cr-donate{flex:0 0 auto;border:0;border-radius:10px;padding:7px 11px;background:linear-gradient(180deg,#60a5fa,#2563eb);color:#fff;font-weight:800;font-size:12px;font-family:inherit;cursor:pointer;line-height:1.4}.cr-donate small{display:block;font-size:9.5px;font-weight:600;opacity:.85}.cr-sent{font-size:11px;color:#86efac;border:1px solid rgba(34,197,94,.4);border-radius:999px;padding:3px 9px}' +
    '.cr-chronicle{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:10px}.cr-mini{display:flex;flex-direction:column;border-radius:14px;overflow:hidden;border:1px solid rgba(148,163,184,.16);background:rgba(15,23,42,.6)}.cr-mini .cr-media{min-height:120px;height:120px}.cr-mini>div:last-child{padding:10px;display:flex;flex-direction:column;gap:5px}.cr-mini strong{color:#f8fafc;font-size:13.5px}';
  const style = document.createElement('style'); style.textContent = css; document.head.appendChild(style);
})();

(function () {
  'use strict';

  const SOURCES = {
    nobel: {
      image: 'https://commons.wikimedia.org/wiki/Special:FilePath/Medal_Nobel_Peace_Prize_%28cropped%29.jpg?width=900',
      alt: 'عکس واقعی مدال جایزه صلح نوبل',
      credit: 'عکس: ProtoplasmaKid · Wikimedia Commons · CC BY-SA 4.0',
      source: 'https://commons.wikimedia.org/wiki/File:Medal_Nobel_Peace_Prize_(cropped).jpg'
    },
    olympics: {
      image: 'https://commons.wikimedia.org/wiki/Special:FilePath/1896_Olympic_medal.jpg?width=900',
      alt: 'عکس واقعی مدال تاریخی بازی‌های المپیک',
      credit: 'Wikimedia Commons · Public Domain',
      source: 'https://commons.wikimedia.org/wiki/File:1896_Olympic_medal.jpg'
    },
    worldcup: {
      image: 'https://commons.wikimedia.org/wiki/Special:FilePath/Jules_Rimet_rauljude_1930.jpg?width=1000',
      alt: 'ژول ریمه هنگام اهدای جام جهانی فوتبال در سال ۱۹۳۰',
      credit: 'Wikimedia Commons · Public Domain',
      source: 'https://commons.wikimedia.org/wiki/File:Jules_Rimet_rauljude_1930.jpg'
    },
    expo: {
      image: 'https://commons.wikimedia.org/wiki/Special:FilePath/Paris_World_Expo_1937.jpg?width=1000',
      alt: 'عکس رنگی واقعی از نمایشگاه جهانی پاریس در سال ۱۹۳۷',
      credit: 'Wilhelm Bofinger · CC0 1.0',
      source: 'https://commons.wikimedia.org/wiki/File:Paris_World_Expo_1937.jpg'
    },
    winter: {
      image: 'https://commons.wikimedia.org/wiki/Special:FilePath/1936_Winter_Olympics_opening_ceremony.jpg?width=900',
      alt: 'مراسم افتتاحیه المپیک زمستانی ۱۹۳۶ گارمیش-پارتنکیرشن',
      credit: 'Wikimedia Commons · Public Domain'
    },
    grandprix: {
      image: 'https://commons.wikimedia.org/wiki/Special:FilePath/Manfred_von_Brauchitsch_Mercedes-Benz_W25_1934.jpg?width=900',
      alt: 'خودروی مسابقه مرسدس W25 در گرندپری ۱۹۳۴',
      credit: 'Wikimedia Commons · Public Domain'
    },
    airrace: {
      image: 'https://commons.wikimedia.org/wiki/Special:FilePath/KLM_Douglas_DC-2_%22Uiver%22_at_Darwin_during_MacRobertson_Air_Race%2C_1934.jpg?width=900',
      alt: 'هواپیمای DC-2 در مسابقهٔ هوایی مک‌رابرتسون ۱۹۳۴',
      credit: 'Wikimedia Commons · Public Domain'
    },
    chess: {
      image: 'https://commons.wikimedia.org/wiki/Special:FilePath/Alehin_i_Chess.jpg?width=900',
      alt: 'الکساندر آلخین، قهرمان شطرنج جهان',
      credit: 'Wikimedia Commons · Public Domain'
    },
    cinema: {
      image: 'https://commons.wikimedia.org/wiki/Special:FilePath/Palazzo_del_Cinema_%28Lido_di_Venezia%29_01.jpg?width=900',
      alt: 'کاخ سینما در لیدوی ونیز، محل جشنوارهٔ فیلم ونیز',
      credit: 'Wikimedia Commons'
    },
    conference: {
      image: 'https://commons.wikimedia.org/wiki/Special:FilePath/League_of_Nations_Session_Manchurian_Crisis_1932.jpeg?width=900',
      alt: 'نشست جامعهٔ ملل در ژنو، دههٔ ۱۹۳۰',
      credit: 'Wikimedia Commons · Public Domain'
    },
    congress: {
      image: 'https://commons.wikimedia.org/wiki/Special:FilePath/Solvay_conference_1927.jpg?width=900',
      alt: 'کنفرانس علمی سولوی، گردهمایی دانشمندان جهان',
      credit: 'Benjamin Couprie · Wikimedia Commons · Public Domain'
    }
  };

  const numberFa = value => new Intl.NumberFormat('fa-IR').format(Number(value) || 0);
  const esc = value => String(value == null ? '' : value).replace(/[&<>"']/g, ch => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  }[ch]));
  const yearFa = value => numberFa(value);

  const cName = code => {
    const c = (typeof COUNTRIES !== 'undefined' && COUNTRIES[code]) || {};
    return c.name_fa || code || '';
  };
  const cFlag = code => {
    const c = (typeof COUNTRIES !== 'undefined' && COUNTRIES[code]) || {};
    return c.flag_url || c.flag || '/static/flags/default.svg';
  };
  const flagImg = code => '<img class="we-flag" src="' + esc(cFlag(code)) + '" alt="" onerror="this.onerror=null;this.src=\'/static/flags/default.svg\'">';
  const rewardText = r => {
    if (!r) return '';
    const parts = [];
    if (r.money) parts.push(numberFa(r.money) + '$');
    if (r.power) parts.push('+' + numberFa(r.power) + ' قدرت سیاسی');
    if (r.satisfaction) parts.push('+' + numberFa(r.satisfaction) + ' رضایت');
    if (r.prestige) parts.push('+' + numberFa(r.prestige) + ' اعتبار');
    return parts.join('، ');
  };
  window.weTier = window.weTier || {};
  window.weStance = window.weStance || {};
  window.weFamily = window.weFamily || 'all';
  const FAMILIES = [['all', 'همه'], ['sports', 'ورزشی'], ['science', 'علمی'], ['culture', 'فرهنگی'], ['industry', 'صنعتی'], ['peace', 'صلح']];
  const isMedal = e => e.medal_table || e.type === 'olympics' || e.type === 'winter';

  function rewardsBlock(event) {
    const rw = event.rewards;
    let rows = '';
    if (isMedal(event) && rw && rw.per_medal) {
      rows += '<div><span>هر مدال طلا / نقره / برنز</span><b>' + numberFa(rw.per_medal.gold.money) + ' / ' + numberFa(rw.per_medal.silver.money) + ' / ' + numberFa(rw.per_medal.bronze.money) + '$</b></div>';
      (rw.table || []).forEach((r, i) => { rows += '<div><span>رتبه ' + numberFa(i + 1) + ' جدول مدال</span><b>' + rewardText(r) + '</b></div>'; });
    } else if (Array.isArray(rw)) {
      const labels = event.type === 'conference' ? ['رئیس کنفرانس', 'ائتلاف پیروز – رتبه ۲', 'ائتلاف پیروز – رتبه ۳'] : event.type === 'worldcup' ? ['قهرمان', 'نایب‌قهرمان', 'نیمه‌نهایی'] : event.type === 'nobel' ? ['برندهٔ جایزه'] : event.type === 'cinema' ? ['شیر طلایی', 'شیر نقره‌ای', 'تقدیرنامه'] : ['رتبه نخست', 'رتبه دوم', 'رتبه سوم'];
      rw.slice(0, labels.length).forEach((r, i) => { rows += '<div><span>' + labels[i] + '</span><b>' + rewardText(r) + '</b></div>'; });
    }
    return rows ? '<div class="we-rewards"><small>جوایز</small>' + rows + '</div>' : '';
  }

  function resultBlock(event) {
    const res = event.result;
    if (!res) return '';
    if (res.status === 'no_entries') return '<div class="we-result"><small>نتیجه</small><strong>بدون شرکت‌کننده</strong></div>';
    const myCode = (typeof S !== 'undefined' && S.p && S.p.c) || '';
    const st = Array.isArray(res.standings) ? res.standings : [];
    const mine = st.find(r => r.code === myCode);
    let html = '';
    if (isMedal(event)) {
      html = '<div class="we-table"><div class="we-table-head"><span>کشور</span><b>طلا</b><b>نقره</b><b>برنز</b></div>' +
        st.slice(0, 8).map(r => '<div class="' + (r.code === myCode ? 'is-mine' : '') + '"><span>' + numberFa(r.rank) + '. ' + flagImg(r.code) + esc(cName(r.code)) + '</span><b class="g">' + numberFa(r.gold) + '</b><b class="s">' + numberFa(r.silver) + '</b><b class="b">' + numberFa(r.bronze) + '</b></div>').join('') + '</div>';
    } else if (event.type === 'conference') {
      const stanceFa = id => ((event.stances || []).find(s => s.id === id) || {}).fa || id;
      html = '<div class="we-votes">' + (res.votes || []).map(v => '<div class="' + (v.id === res.adopted ? 'is-adopted' : '') + '"><span>' + esc(v.fa) + '<small>' + numberFa(v.countries) + ' کشور</small></span><i style="width:' + Math.max(3, Math.min(100, Number(v.share) || 0)) + '%"></i><b>' + numberFa(v.share) + '٪</b></div>').join('') + '</div>' +
        '<div class="we-podium">' + st.slice(0, 6).map(r => '<div class="' + (r.code === myCode ? 'is-mine' : '') + '"><span>' + numberFa(r.rank) + '. ' + flagImg(r.code) + esc(cName(r.code)) + '</span><b>' + esc(stanceFa(r.stance)) + '</b></div>').join('') + '</div>';
    } else if (event.type === 'worldcup') {
      html = '<div class="we-bracket">' + (res.rounds || []).map(round => '<div class="we-round"><small>' + esc(round.stage) + '</small>' +
        (round.matches || []).map(m => m.bye
          ? '<div class="we-match"><span class="is-win">' + flagImg(m.home) + esc(cName(m.home)) + '</span><em>صعود مستقیم</em></div>'
          : '<div class="we-match"><span class="' + (m.winner === m.home ? 'is-win' : '') + '">' + flagImg(m.home) + esc(cName(m.home)) + '</span><em>' + esc(m.score || '') + '</em><span class="' + (m.winner === m.away ? 'is-win' : '') + '">' + flagImg(m.away) + esc(cName(m.away)) + '</span></div>').join('') + '</div>').join('') + '</div>';
    } else {
      html = '<div class="we-podium">' + st.slice(0, event.type === 'nobel' ? 3 : 5).map(r => '<div class="' + (r.code === myCode ? 'is-mine' : '') + '"><span>' + numberFa(r.rank) + '. ' + flagImg(r.code) + esc(cName(r.code)) + '</span><b>' + esc(r.label || '') + '</b></div>').join('') + '</div>';
    }
    const top = event.type === 'conference'
      ? '<div class="we-result"><small>قطعنامهٔ تصویب‌شده</small><strong>' + esc(res.adopted_fa || '') + '</strong><span>رئیس: ' + esc(cName(res.winner_code)) + '</span></div>'
      : '<div class="we-result"><small>' + (event.type === 'worldcup' ? 'قهرمان' : isMedal(event) ? 'صدر جدول مدال' : 'برنده') + '</small><strong>' + flagImg(res.winner_code) + esc(cName(res.winner_code)) + '</strong><span>' + numberFa(res.participants || st.length) + ' کشور</span></div>';
    const me = mine ? '<div class="we-mine"><strong>نتیجهٔ کشور شما: رتبه ' + numberFa(mine.rank) + '، ' + esc(mine.label || '') + '</strong>' + (rewardText(mine.reward) ? '<small>پاداش: ' + rewardText(mine.reward) + '</small>' : '') + '</div>' : '';
    return top + me + html;
  }

  window.renderWorldEventsPanel = function () {
    const data = (typeof S !== 'undefined' && S && S.world_events) ? S.world_events : {};
    const currentYearNow = Number(data.year || S?.game_year?.year || 1934);
    const events = (Array.isArray(data.events) ? data.events : []).filter(e => Number(e.year) >= currentYearNow && e.status !== 'completed');
    const achievements = Array.isArray(data.achievements) ? data.achievements : [];
    const history = Array.isArray(data.history) ? data.history : [];
    const currentYear = Number(data.year || S?.game_year?.year || 1934);

    const fam = window.weFamily || 'all';
    const counts = {};
    events.forEach(e => { counts[e.family] = (counts[e.family] || 0) + 1; });
    const famTabs = '<div class="we-tabs">' + FAMILIES.filter(([k]) => k === 'all' || counts[k]).map(([k, label]) =>
      '<button type="button" class="' + (fam === k ? 'is-on' : '') + '" onclick="selectWorldEventFamily(\'' + k + '\')">' + label + '<small>' + numberFa(k === 'all' ? events.length : counts[k]) + '</small></button>').join('') + '</div>';
    const statusOrder = e => e.registered && e.status !== 'completed' ? 0 : e.can_register ? 1 : e.status === 'upcoming' ? 2 : 3;
    const shown = events.filter(e => fam === 'all' || e.family === fam).slice().sort((a, b) => statusOrder(a) - statusOrder(b) || a.year - b.year);
    const openCount = events.filter(e => e.can_register).length;
    const cards = shown.map(event => {
      const media = SOURCES[event.type] || SOURCES.nobel;
      const status = event.status === 'completed'
        ? '<span class="we-status is-done">نتایج نهایی</span>'
        : event.registered ? '<span class="we-status is-registered">ثبت‌نام شده</span>'
        : event.can_register ? '<span class="we-status is-open">ثبت‌نام باز است</span>'
        : '<span class="we-status is-upcoming">در تقویم آینده</span>';
      const tiers = Array.isArray(event.tiers) ? event.tiers : [];
      const sel = window.weTier[event.id] || 'basic';
      const selTier = tiers.find(t => t.key === sel) || tiers[0] || { fee: event.fee, fa: '' };
      const tierPicker = event.can_register && tiers.length
        ? '<div class="we-tiers">' + tiers.map(t => '<button type="button" class="' + (t.key === sel ? 'is-selected' : '') + '" onclick="selectWorldEventTier(\'' + esc(event.id) + '\',\'' + esc(t.key) + '\')"><strong>' + esc(t.fa) + '</strong><small>' + numberFa(t.fee) + '$' + (t.bonus_percent ? ' ، +' + numberFa(t.bonus_percent) + '٪ امتیاز' : '') + '</small></button>').join('') + '</div>' : '';
      const stances = Array.isArray(event.stances) ? event.stances : [];
      const selStance = window.weStance[event.id] || '';
      const stancePicker = event.can_register && stances.length
        ? '<div class="we-stances"><small>موضع هیئت شما</small>' + stances.map(s => '<button type="button" class="' + (s.id === selStance ? 'is-selected' : '') + '" onclick="selectWorldEventStance(\'' + esc(event.id) + '\',\'' + esc(s.id) + '\')"><strong>' + esc(s.fa) + '</strong><small>' + esc(s.bonus_fa) + (event.stance_counts && event.stance_counts[s.id] ? ' · ' + numberFa(event.stance_counts[s.id]) + ' کشور' : '') + '</small></button>').join('') + '</div>' : '';
      const myStance = event.my_stance ? ((stances.find(s => s.id === event.my_stance) || {}).fa || '') : '';
      const myTier = event.registered ? (tiers.find(t => t.key === event.my_tier) || {}).fa : '';
      const action = event.can_register
        ? stancePicker + tierPicker + '<button type="button" class="we-join" onclick="joinWorldEvent(\'' + esc(event.id) + '\')">ثبت‌نام با ' + esc(selTier.fa) + ' – ' + numberFa(selTier.fee) + '$ <span>←</span></button>'
        : event.registered && event.status !== 'completed'
          ? '<div class="we-registered-note">کشور شما با ' + esc(myTier || 'هیئت پایه') + ' ثبت‌نام کرده است' + (myStance ? ' و از «' + esc(myStance) + '» حمایت می‌کند' : '') + '. نتیجه پایان سال ' + yearFa(event.year) + ' اعلام می‌شود.</div>'
          : event.status !== 'completed' ? '<div class="we-eligibility">' + esc(event.eligibility_note || 'ثبت‌نام در زمان مقرر فعال می‌شود.') + '</div>' : '';
      const entrants = (event.participant_codes || []).length && event.status !== 'completed'
        ? '<div class="we-entrants">' + event.participant_codes.slice(0, 14).map(c => flagImg(c)).join('') + '</div>' : '';
      return '<article class="we-card we-' + esc(event.type) + '">' +
        '<div class="we-image"><img src="' + esc(media.image) + '" alt="' + esc(media.alt) + '" loading="lazy" decoding="async" onerror="this.onerror=null;this.src=\'/static/diplomacy/economy.svg\'">' +
        '<span class="we-year">' + yearFa(event.year) + '</span></div>' +
        '<div class="we-card-body"><div class="we-card-top"><span>' + esc(event.category_fa || 'رویداد جهانی') + '</span>' + status + '</div>' +
        '<h4>' + esc(event.title) + '</h4><p>' + esc(event.description || '') + '</p>' +
        '<div class="we-facts"><div><small>شرکت‌کنندگان</small><strong>' + numberFa(event.participants) + ' کشور</strong></div>' +
        '<div><small>هزینه پایه</small><strong>' + numberFa(event.fee) + ' دلار</strong></div>' +
        '<div><small>امتیاز کشور شما</small><strong>' + numberFa(event.my_strength || 0) + '</strong></div></div>' +
        (event.status !== 'completed' && event.participants ? '<div class="we-forecast"><span>پیش‌بینی جایگاه شما در میان ثبت‌نام‌شده‌ها</span><b>' + numberFa(event.projected_rank || 1) + ' از ' + numberFa(event.field_size || 1) + '</b></div>' : '') +
        entrants + (event.status !== 'completed' ? rewardsBlock(event) : '') + resultBlock(event) + action +
        '<span class="we-credit">' + esc(media.credit) + '</span>' +
        '</div></article>';
    }).join('');

    const awardRows = achievements.map(item =>
      '<div class="we-award-row"><span class="we-award-mark">' + numberFa(item.rank || 1) + '</span><div><strong>' + esc(item.title || 'دستاورد ملی') +
      '</strong><small>' + yearFa(item.year) + '، ' + esc(item.award || 'افتخار ملی') + (item.power ? '، +' + numberFa(item.power) + ' قدرت سیاسی' : '') + (item.prestige ? '، +' + numberFa(item.prestige) + ' اعتبار' : '') + '</small></div><b>+' + numberFa(item.reward) + '$</b></div>'
    ).join('');

    const historyRows = history.map(item => {
      const result = item.result || {};
      const mine = item.mine ? '، کشور شما: رتبه ' + numberFa(item.mine.rank) : '';
      return '<div class="we-history-row"><div><strong>' + esc(item.title) + '</strong><small>' + yearFa(item.year) + mine + '</small></div>' +
        '<span>' + (result.status === 'completed' ? 'برنده: ' + esc(cName(result.winner_code)) : 'بدون شرکت‌کننده') + '</span></div>';
    }).join('');

    return '<section class="we-page">' +
      '<div class="we-hero"><div class="we-hero-copy"><span>تقویم بین‌المللی – ' + yearFa(currentYear) + '</span>' +
      '<h3>رویدادهای جهانی و افتخارات ملی</h3><p>کشور خود را وارد رقابت‌های علمی، ورزشی و صنعتی کنید. امتیاز هر کشور از وضعیت واقعی‌اش (نیروی انسانی، رضایت، ورزشگاه و تفریحات، فناوری و صنعت) و بودجهٔ هیئت می‌آید، با کمی شانس. هر امتیاز اعتبار ملی روزانه ۰٫۰۲ قدرت سیاسی اضافه می‌دهد (حداکثر ۲).</p>' +
      '<div class="we-hero-stats"><div><small>اعتبار ملی</small><strong>' + numberFa(data.prestige || 0) + '</strong></div>' +
      '<div><small>قدرت سیاسی روزانه از اعتبار</small><strong>+' + numberFa(data.prestige_power_bonus || 0) + '</strong></div>' +
      '<div><small>افتخارات ثبت‌شده</small><strong>' + numberFa(achievements.length) + '</strong></div>' +
      '<div><small>ثبت‌نام باز</small><strong>' + numberFa(openCount) + ' رویداد</strong></div></div></div>' +
      '<img src="' + esc(SOURCES.worldcup.image) + '" alt="تصویر تاریخی جام جهانی فوتبال" onerror="this.onerror=null;this.src=\'/static/diplomacy/economy.svg\'"></div>' +
      (typeof window.renderCrisesSection === 'function' ? window.renderCrisesSection() : '') +
      '<div class="we-section-head"><div><small>CALENDAR</small><h4>تقویم رویدادها</h4></div><span>ثبت‌نام از دو سال پیش از رویداد تا پایان سال رویداد</span></div>' +
      famTabs + '<div class="we-grid">' + (cards || '<div class="we-empty">رویدادی برای نمایش وجود ندارد.</div>') + '</div>' +
      '<div class="we-section-head"><div><small>NATIONAL HONOURS</small><h4>آرشیو دستاوردهای کشور</h4></div><span>افتخارات فرمانروایی شما</span></div>' +
      '<div class="we-archive">' + (awardRows || '<div class="we-empty">هنوز افتخاری ثبت نشده است. با شرکت در رویدادها، نخستین دستاورد کشور خود را به دست آورید.</div>') + '</div>' +
      '<div class="we-section-head"><div><small>WORLD RECORD</small><h4>نتایج جهانی</h4></div><span>برندگان دوره‌های گذشته</span></div>' +
      '<div class="we-archive">' + (historyRows || '<div class="we-empty">هنوز رویدادی به پایان نرسیده است.</div>') + '</div>' +
      '<p class="we-footnote">تصاویر آرشیوی واقعی هستند.  نتیجه‌ها پس از پایان سال رویداد اعلام، در کانال منتشر و جوایز به‌صورت خودکار پرداخت می‌شوند.</p>' +
      '</section>';
  };

  window.selectWorldEventFamily = function (family) {
    window.weFamily = family;
    if (typeof showManagementView === 'function') showManagementView();
  };

  window.selectWorldEventTier = function (eventId, tier) {
    window.weTier[eventId] = tier;
    if (typeof showManagementView === 'function') showManagementView();
  };

  window.selectWorldEventStance = function (eventId, stance) {
    window.weStance[eventId] = stance;
    if (typeof showManagementView === 'function') showManagementView();
  };

  window.joinWorldEvent = function (eventId) {
    if (!/^[a-z0-9-]+$/.test(String(eventId || ''))) return;
    if (typeof gameAction !== 'function') return;
    const tier = window.weTier[eventId] || 'basic';
    const isConference = /^conference-/.test(eventId);
    const stance = window.weStance[eventId] || '';
    if (isConference && !stance) { if (typeof showToast === 'function') showToast('ابتدا موضع هیئت خود را انتخاب کنید.'); return; }
    if (!confirm('هزینه ثبت‌نام از خزانه کشور کسر می‌شود. در این رویداد ثبت‌نام می‌کنید؟')) return;
    gameAction('world_event_join', isConference ? { event_id: eventId, tier: tier, stance: stance } : { event_id: eventId, tier: tier });
  };
})();
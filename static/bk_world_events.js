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
      image: 'https://commons.wikimedia.org/wiki/Special:FilePath/Paris_expo_1937.jpg?width=1000',
      alt: 'عکس رنگی واقعی از نمایشگاه جهانی پاریس در سال ۱۹۳۷',
      credit: 'Narodowe Archiwum Cyfrowe · Public Domain',
      source: 'https://commons.wikimedia.org/wiki/File:Paris_expo_1937.jpg'
    }
  };

  const numberFa = value => new Intl.NumberFormat('fa-IR').format(Number(value) || 0);
  const esc = value => String(value == null ? '' : value).replace(/[&<>"']/g, ch => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  }[ch]));
  const yearFa = value => numberFa(value);

  window.renderWorldEventsPanel = function () {
    const data = (typeof S !== 'undefined' && S && S.world_events) ? S.world_events : {};
    const events = Array.isArray(data.events) ? data.events : [];
    const achievements = Array.isArray(data.achievements) ? data.achievements : [];
    const history = Array.isArray(data.history) ? data.history : [];
    const currentYear = Number(data.year || S?.game_year?.year || 1934);

    const cards = events.map(event => {
      const media = SOURCES[event.type] || SOURCES.nobel;
      const status = event.status === 'completed'
        ? '<span class="we-status is-done">نتایج نهایی</span>'
        : event.registered
          ? '<span class="we-status is-registered">ثبت‌نام شده</span>'
          : event.can_register
            ? '<span class="we-status is-open">ثبت‌نام باز است</span>'
            : '<span class="we-status is-upcoming">در تقویم آینده</span>';
      const result = event.result && event.result.status === 'completed'
        ? '<div class="we-result"><small>برنده رویداد</small><strong>' + esc(event.result.winner_name || event.result.winner_code) + '</strong><span>' + esc(event.result.winner_code || '') + '</span></div>'
        : event.result && event.result.status === 'no_entries'
          ? '<div class="we-result"><small>نتیجه</small><strong>بدون شرکت‌کننده</strong></div>' : '';
      const action = event.can_register
        ? '<button type="button" class="we-join" onclick="joinWorldEvent(\'' + esc(event.id) + '\')">ثبت‌نام کشور <span>←</span></button>'
        : event.registered
          ? '<div class="we-registered-note">کشور شما در فهرست شرکت‌کنندگان قرار گرفت.</div>'
          : '<div class="we-eligibility">' + esc(event.eligibility_note || 'ثبت‌نام در زمان مقرر فعال می‌شود.') + '</div>';
      return '<article class="we-card we-' + esc(event.type) + '">' +
        '<div class="we-image"><img src="' + esc(media.image) + '" alt="' + esc(media.alt) + '" loading="lazy" decoding="async" onerror="this.onerror=null;this.src=\'/static/diplomacy/economy.svg\'">' +
        '<span class="we-year">' + yearFa(event.year) + '</span></div>' +
        '<div class="we-card-body"><div class="we-card-top"><span>' + esc(event.category_fa || 'رویداد جهانی') + '</span>' + status + '</div>' +
        '<h4>' + esc(event.title) + '</h4><p>' + esc(event.description || '') + '</p>' +
        '<div class="we-facts"><div><small>شرکت‌کنندگان</small><strong>' + numberFa(event.participants) + ' کشور</strong></div>' +
        '<div><small>هزینه ثبت‌نام</small><strong>' + numberFa(event.fee) + ' دلار</strong></div>' +
        '<div><small>پاداش قهرمانی</small><strong>' + numberFa(event.reward) + ' دلار</strong></div></div>' +
        result + action +
        '<a class="we-credit" href="' + esc(media.source) + '" target="_blank" rel="noopener">' + esc(media.credit) + ' · مشاهده منبع</a>' +
        '</div></article>';
    }).join('');

    const awardRows = achievements.map(item =>
      '<div class="we-award-row"><span class="we-award-mark">★</span><div><strong>' + esc(item.title || 'دستاورد ملی') +
      '</strong><small>' + yearFa(item.year) + ' · ' + esc(item.award || 'افتخار ملی') + '</small></div><b>+' + numberFa(item.reward) + '$</b></div>'
    ).join('');

    const historyRows = history.map(item => {
      const result = item.result || {};
      return '<div class="we-history-row"><div><strong>' + esc(item.title) + '</strong><small>' + yearFa(item.year) + '</small></div>' +
        '<span>' + (result.status === 'completed' ? 'برنده: ' + esc(result.winner_name || result.winner_code) : 'بدون شرکت‌کننده') + '</span></div>';
    }).join('');

    return '<section class="we-page">' +
      '<div class="we-hero"><div class="we-hero-copy"><span>تقویم بین‌المللی · ' + yearFa(currentYear) + '</span>' +
      '<h3>رویدادهای جهانی و افتخارات ملی</h3><p>کشور خود را وارد رقابت‌های علمی، ورزشی و صنعتی کنید؛ نتیجه‌ها میان تمام کشورهای فعال مشترک است و افتخارات در پرونده ملی شما ثبت می‌شوند.</p>' +
      '<div class="we-hero-stats"><div><small>اعتبار ملی</small><strong>' + numberFa(data.prestige || 0) + '</strong></div>' +
      '<div><small>رویدادهای پیش‌رو</small><strong>' + numberFa(events.filter(e => e.status !== 'completed').length) + '</strong></div>' +
      '<div><small>افتخارات ثبت‌شده</small><strong>' + numberFa(achievements.length) + '</strong></div></div></div>' +
      '<img src="' + esc(SOURCES.worldcup.image) + '" alt="تصویر تاریخی جام جهانی فوتبال" onerror="this.onerror=null;this.src=\'/static/diplomacy/economy.svg\'"></div>' +
      '<div class="we-section-head"><div><small>CALENDAR</small><h4>تقویم رویدادها</h4></div><span>ثبت‌نام حداکثر دو سال پیش از رویداد</span></div>' +
      '<div class="we-grid">' + (cards || '<div class="we-empty">رویدادی برای نمایش وجود ندارد.</div>') + '</div>' +
      '<div class="we-section-head"><div><small>NATIONAL HONOURS</small><h4>آرشیو دستاوردهای کشور</h4></div><span>افتخارات فرمانروایی شما</span></div>' +
      '<div class="we-archive">' + (awardRows || '<div class="we-empty">هنوز افتخاری ثبت نشده است. با شرکت در رویدادها، نخستین دستاورد کشور خود را به دست آورید.</div>') + '</div>' +
      '<div class="we-section-head"><div><small>WORLD RECORD</small><h4>نتایج جهانی</h4></div><span>برندگان دوره‌های گذشته</span></div>' +
      '<div class="we-archive">' + (historyRows || '<div class="we-empty">هنوز رویدادی به پایان نرسیده است.</div>') + '</div>' +
      '<p class="we-footnote">تصاویر آرشیوی واقعی هستند؛ منبع و وضعیت مجوز هر تصویر زیر کارت مربوط به آن درج شده است. جوایز در پایان سال بازی و پس از بسته‌شدن رویداد به برنده تعلق می‌گیرند.</p>' +
      '</section>';
  };

  window.joinWorldEvent = function (eventId) {
    if (!/^[a-z0-9-]+$/.test(String(eventId || ''))) return;
    if (typeof gameAction !== 'function') return;
    if (!confirm('هزینه ثبت‌نام از خزانه کشور کسر می‌شود. در این رویداد ثبت‌نام می‌کنید؟')) return;
    gameAction('world_event_join', { event_id: eventId });
  };
})();
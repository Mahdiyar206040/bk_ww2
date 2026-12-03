/* Burnt Kingdoms WW2 - Telegram initData recovery */
(function () {
  'use strict';

  var KEY = 'bk_tg_init';

  function fromHash() {
    try {
      var raw = String(location.hash || '').replace(/^#/, '');
      return new URLSearchParams(raw).get('tgWebAppData') || '';
    } catch (e) { return ''; }
  }

  function fromSearch() {
    try {
      return new URLSearchParams(location.search).get('tgWebAppData') || '';
    } catch (e) { return ''; }
  }

  function stored() {
    try { return sessionStorage.getItem(KEY) || ''; } catch (e) { return ''; }
  }

  function save(value) {
    try { if (value) sessionStorage.setItem(KEY, value); } catch (e) {}
  }

  function getInitData() {
    var value = '';
    try {
      value = (window.Telegram && window.Telegram.WebApp && window.Telegram.WebApp.initData) || '';
    } catch (e) {}

    if (!value) value = fromHash();
    if (!value) value = fromSearch();

    if (value) {
      save(value);
      return value;
    }
    return stored();
  }

  window.__bkInitData = getInitData;
  getInitData();

  /*
   * Install a fallback only after the page and its scripts have loaded.
   * This avoids replacing Telegram's real WebApp object while its script
   * is still initializing.
   */
  function installStub() {
    try {
      if (window.Telegram && window.Telegram.WebApp) return;

      var data = getInitData();
      if (!data) return;

      var noop = function () {};
      window.Telegram = window.Telegram || {};
      window.Telegram.WebApp = {
        initData: data,
        initDataUnsafe: {},
        version: '0.0',
        platform: 'unknown',
        ready: noop,
        expand: noop,
        close: noop,
        enableClosingConfirmation: noop,
        disableClosingConfirmation: noop,
        setHeaderColor: noop,
        setBackgroundColor: noop,
        onEvent: noop,
        offEvent: noop,
        sendData: noop,
        isVersionAtLeast: function () { return false; },
        openLink: function (url) {
          try { window.open(url, '_blank'); } catch (e) {}
        },
        openTelegramLink: function (url) {
          try { window.open(url, '_blank'); } catch (e) {}
        },
        showAlert: function (message, callback) {
          try { window.alert(message); } catch (e) {}
          if (typeof callback === 'function') callback();
        },
        showConfirm: function (message, callback) {
          var confirmed = false;
          try { confirmed = window.confirm(message); } catch (e) {}
          if (typeof callback === 'function') callback(confirmed);
        },
        HapticFeedback: {
          impactOccurred: noop,
          notificationOccurred: noop,
          selectionChanged: noop
        }
      };
      window.Telegram.__bkStub = true;
    } catch (e) {}
  }

  window.addEventListener('load', function () {
    window.setTimeout(installStub, 1200);
  });

  var problemBox = null;

  function showProblem() {
    if (problemBox || !document.body) return;

    problemBox = document.createElement('div');
    problemBox.setAttribute('dir', 'rtl');
    problemBox.style.cssText =
      'position:fixed;inset:0;z-index:99999;background:rgba(0,0,0,.88);color:#fff;' +
      'display:flex;align-items:center;justify-content:center;padding:24px;text-align:center;' +
      'font:16px/1.9 sans-serif';

    problemBox.innerHTML =
      '<div style="max-width:420px">' +
      '<div style="font-size:20px;margin-bottom:10px">ورود تلگرام تأیید نشد</div>' +
      '<div style="opacity:.9">لطفاً بازی را دوباره از داخل ربات و با دکمهٔ «ورود به کارزار جهانی دوم» باز کنید. اگر مشکل ادامه داشت، تلگرام را به‌روزرسانی کنید.</div>' +
      '<button id="bk-retry" style="margin-top:16px;padding:10px 22px;border:0;border-radius:8px;font-size:15px">تلاش دوباره</button>' +
      '</div>';

    document.body.appendChild(problemBox);

    var retryButton = document.getElementById('bk-retry');
    if (retryButton) {
      retryButton.onclick = function () { window.location.reload(); };
    }
  }

  function hideProblem() {
    if (problemBox && problemBox.parentNode) {
      problemBox.parentNode.removeChild(problemBox);
    }
    problemBox = null;
  }

  function isGameApi(url) {
    return /\/api\//.test(url) && !/\/api\/catalog(?:[/?#]|$)/.test(url);
  }

  function addInitToJson(bodyText) {
    var body;
    try {
      body = bodyText ? JSON.parse(bodyText) : {};
    } catch (e) {
      return null;
    }

    if (!body || typeof body !== 'object' || Array.isArray(body)) return null;
    if (!body.init) body.init = getInitData();

    try { return JSON.stringify(body); } catch (e) { return null; }
  }

  function watchResponse(promise, gameApi) {
    if (!gameApi) return promise;

    return promise.then(function (response) {
      try {
        if (response.status === 401) {
          if (document.body) {
            showProblem();
          } else {
            document.addEventListener('DOMContentLoaded', showProblem, { once: true });
          }
        } else if (response.ok) {
          hideProblem();
        }
      } catch (e) {}
      return response;
    });
  }

  var originalFetch = window.fetch;

  window.fetch = function (input, init) {
    var url = '';
    try {
      url = typeof input === 'string' ? input : ((input && input.url) || String(input || ''));
    } catch (e) {}

    var gameApi = isGameApi(url);
    if (!gameApi) {
      return originalFetch.call(this, input, init);
    }

    // Standard fetch(url, { body: JSON.stringify(...) }) path.
    if (init && typeof init.body === 'string') {
      var updatedBody = addInitToJson(init.body);
      if (updatedBody !== null) {
        var nextInit = Object.assign({}, init, { body: updatedBody });
        return watchResponse(originalFetch.call(this, input, nextInit), true);
      }
    }

    // Also support fetch(new Request(...)) where the body is stored on Request.
    if (typeof Request !== 'undefined' && input instanceof Request) {
      return input.clone().text().then(function (requestBody) {
        var updatedRequestBody = addInitToJson(requestBody);
        if (updatedRequestBody === null || !requestBody) {
          return watchResponse(originalFetch.call(window, input, init), true);
        }

        try {
          var requestOptions = Object.assign({}, init || {}, { body: updatedRequestBody });
          var nextRequest = new Request(input, requestOptions);
          return watchResponse(originalFetch.call(window, nextRequest), true);
        } catch (e) {
          return watchResponse(originalFetch.call(window, input, init), true);
        }
      }).catch(function () {
        return watchResponse(originalFetch.call(window, input, init), true);
      });
    }

    return watchResponse(originalFetch.call(this, input, init), true);
  };
})();

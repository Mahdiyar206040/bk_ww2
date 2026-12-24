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
      try {
        if (sessionStorage.getItem('bk_auth_session')) sessionStorage.removeItem(KEY);
        else save(value);
      } catch (e) { save(value); }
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

  var SESSION_KEY = 'bk_auth_session';
  var memorySession = null;
  var pendingSession = null;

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

  function removeInitFromJson(bodyText) {
    var body;
    try {
      body = bodyText ? JSON.parse(bodyText) : {};
    } catch (e) {
      return null;
    }
    if (!body || typeof body !== 'object' || Array.isArray(body)) return null;
    delete body.init;
    try { return JSON.stringify(body); } catch (e) { return null; }
  }

  function clearStoredSession() {
    memorySession = null;
    try { sessionStorage.removeItem(SESSION_KEY); } catch (e) {}
  }

  function readStoredSession() {
    var raw = '';
    try { raw = sessionStorage.getItem(SESSION_KEY) || ''; } catch (e) {}
    if (!raw && memorySession) return memorySession;
    if (!raw) return null;
    try {
      var saved = JSON.parse(raw);
      var expiry = Number(saved && saved.expires_at);
      if (saved && typeof saved.token === 'string' && saved.token && expiry > Math.floor(Date.now() / 1000) + 2) {
        memorySession = { token: saved.token, expires_at: expiry };
        return memorySession;
      }
      clearStoredSession();
      return { expired: true };
    } catch (e) {
      clearStoredSession();
      return { expired: true };
    }
  }

  function saveSession(token, expiresAt) {
    memorySession = { token: token, expires_at: Number(expiresAt) };
    try {
      sessionStorage.setItem(SESSION_KEY, JSON.stringify(memorySession));
      sessionStorage.removeItem(KEY);
    } catch (e) {}
  }

  function authFailureResponse(status, message) {
    try {
      return new Response(JSON.stringify({ err: message || 'نشست ورود معتبر نیست.' }), {
        status: status || 401,
        headers: { 'Content-Type': 'application/json' }
      });
    } catch (e) { return null; }
  }

  function ensureSession() {
    var saved = readStoredSession();
    if (saved && saved.token) {
      return Promise.resolve({ mode: 'secure', token: saved.token });
    }
    if (saved && saved.expired) {
      showProblem();
      return Promise.resolve({ mode: 'error', response: authFailureResponse(401, 'نشست بازی منقضی شده است؛ بازی را دوباره از ربات باز کنید.') });
    }
    if (pendingSession) return pendingSession;

    var initData = getInitData();
    if (!initData) return Promise.resolve({ mode: 'legacy' });

    pendingSession = originalFetch.call(window, '/api/session', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ init: initData })
    }).then(function (response) {
      if (response.status === 404) return { mode: 'legacy' };
      return response.clone().json().then(function (payload) {
        if (!response.ok || !payload || typeof payload.session_token !== 'string' || !payload.session_token || !payload.expires_at) {
          showProblem();
          return { mode: 'error', response: response };
        }
        saveSession(payload.session_token, payload.expires_at);
        return { mode: 'secure', token: payload.session_token };
      }).catch(function () {
        showProblem();
        return { mode: 'error', response: response };
      });
    }).catch(function () {
      showProblem();
      return { mode: 'error', response: authFailureResponse(503, 'ارتباط امن با سرور برقرار نشد؛ دوباره تلاش کنید.') };
    }).then(function (result) {
      pendingSession = null;
      return result;
    }, function (error) {
      pendingSession = null;
      throw error;
    });

    return pendingSession;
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

  function dispatchGameRequest(input, init, bodyText, session, fetchContext) {
    if (session.mode === 'error') {
      return watchResponse(Promise.resolve(session.response || authFailureResponse(401)), true);
    }

    var updatedBody = null;
    if (bodyText !== null) {
      updatedBody = session.mode === 'secure'
        ? removeInitFromJson(bodyText)
        : addInitToJson(bodyText);
      if (session.mode === 'secure' && updatedBody === null) {
        showProblem();
        return watchResponse(Promise.resolve(authFailureResponse(400, 'بدنهٔ درخواست بازی قابل پردازش نیست.')), true);
      }
    }

    var nextInit = Object.assign({}, init || {});
    var headers;
    try {
      var baseHeaders = (init && init.headers) || (typeof Request !== 'undefined' && input instanceof Request ? input.headers : undefined);
      headers = new Headers(baseHeaders);
      if (session.mode === 'secure') headers.set('Authorization', 'Bearer ' + session.token);
    } catch (e) {
      if (session.mode === 'secure') {
        showProblem();
        return watchResponse(Promise.resolve(authFailureResponse(401)), true);
      }
      return watchResponse(originalFetch.call(fetchContext, input, init), true);
    }

    nextInit.headers = headers;
    if (updatedBody !== null) nextInit.body = updatedBody;

    if (typeof Request !== 'undefined' && input instanceof Request) {
      try {
        var nextRequest = new Request(input, nextInit);
        return watchResponse(originalFetch.call(window, nextRequest), true);
      } catch (e) {
        if (session.mode === 'secure') {
          showProblem();
          return watchResponse(Promise.resolve(authFailureResponse(401)), true);
        }
        return watchResponse(originalFetch.call(window, input, init), true);
      }
    }
    return watchResponse(originalFetch.call(fetchContext, input, nextInit), true);
  }

  window.fetch = function (input, init) {
    var url = '';
    try {
      url = typeof input === 'string' ? input : ((input && input.url) || String(input || ''));
    } catch (e) {}

    var gameApi = isGameApi(url);
    if (!gameApi) {
      return originalFetch.call(this, input, init);
    }

    var fetchContext = this;
    if (init && typeof init.body === 'string') {
      return ensureSession().then(function (session) {
        return dispatchGameRequest(input, init, init.body, session, fetchContext);
      });
    }

    if (typeof Request !== 'undefined' && input instanceof Request) {
      return input.clone().text().catch(function () { return null; }).then(function (requestBody) {
        return ensureSession().then(function (session) {
          return dispatchGameRequest(input, init, requestBody ? requestBody : null, session, fetchContext);
        });
      });
    }

    return ensureSession().then(function (session) {
      return dispatchGameRequest(input, init, null, session, fetchContext);
    });
  };
})();

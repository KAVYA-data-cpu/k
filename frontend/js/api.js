/* ==========================================================================
   api.js — Single Fetch API layer for the existing FastAPI backend.
   No endpoints are invented here: every method maps 1:1 to a documented route.
   ========================================================================== */

/**
 * Base URL of the FastAPI backend.
 * Order of precedence:
 *   1. localStorage key "saa.apiBase" (editable from the navbar settings button)
 *   2. window.API_BASE_URL injected before this script
 *   3. Auto-detected from window.location.origin when served by FastAPI in production
 *      (i.e. NOT localhost, NOT a file:// URL, NOT a localtunnel URL)
 *   4. http://localhost:8000 (FastAPI dev default)
 */
function _detectDefaultBase() {
  const origin = window.location.origin;
  const host   = window.location.hostname;
  const port   = window.location.port;
  const staticDevPorts = new Set(['5500', '5501', '5502', '3000', '5173', '4173', '8081']);
  // If we're being served FROM the FastAPI server itself (same origin),
  // use window.location.origin directly so any port (8000, 8001, 7860, cloud) works automatically.
  if (
    origin !== 'null' &&                       // not file://
    !staticDevPorts.has(port) &&               // not a separate static dev server
    !host.endsWith('.loca.lt') &&              // not a localtunnel dev URL
    !host.endsWith('.ngrok.io') &&             // not ngrok
    !host.endsWith('.ngrok-free.app')
  ) {
    return origin;   // ← same server serves API + frontend
  }
  return 'http://localhost:8000';              // ← local static dev default
}
const DEFAULT_API_BASE = _detectDefaultBase();

const API = (() => {
  const STORE_KEY = 'saa.apiBase';

  function getBase() {
    const saved = localStorage.getItem(STORE_KEY);
    return (saved || window.API_BASE_URL || DEFAULT_API_BASE).replace(/\/+$/, '');
  }

  function setBase(url) {
    localStorage.setItem(STORE_KEY, String(url || '').trim().replace(/\/+$/, ''));
  }

  /** Build a full URL, optionally with query params. */
  function url(path, params) {
    const full = getBase() + (path.startsWith('/') ? path : '/' + path);
    if (!params) return full;
    const qs = new URLSearchParams(
      Object.entries(params).filter(([, v]) => v !== undefined && v !== null && v !== '')
    ).toString();
    return qs ? `${full}?${qs}` : full;
  }

  /** Normalised error so every page can show a friendly message. */
  class ApiError extends Error {
    constructor(message, status, payload) {
      super(message);
      this.name = 'ApiError';
      this.status = status;
      this.payload = payload;
    }
  }

  async function parse(res) {
    const type = res.headers.get('content-type') || '';
    if (type.includes('application/json')) return res.json();
    if (type.startsWith('audio/') || type.includes('octet-stream')) return res.blob();
    return res.text();
  }

  const AUTH_TOKEN_KEY = 'saa.authToken';
  const AUTH_USER_KEY  = 'saa.authUser';

  function getAuthToken() {
    return localStorage.getItem(AUTH_TOKEN_KEY) || '';
  }

  function getCachedUser() {
    try {
      const raw = localStorage.getItem(AUTH_USER_KEY);
      return raw ? JSON.parse(raw) : null;
    } catch {
      return null;
    }
  }

  function setAuthSession(token, user) {
    if (token) localStorage.setItem(AUTH_TOKEN_KEY, token);
    if (user) localStorage.setItem(AUTH_USER_KEY, JSON.stringify(user));
  }

  function clearAuthSession() {
    localStorage.removeItem(AUTH_TOKEN_KEY);
    localStorage.removeItem(AUTH_USER_KEY);
  }

  /** Core request helper — all traffic goes through here. */
  async function request(path, { method = 'GET', body, params, headers = {}, signal, timeout = 60000 } = {}) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeout);
    if (signal) signal.addEventListener('abort', () => controller.abort());

    const authHeaders = {};
    const token = getAuthToken();
    if (token) authHeaders.Authorization = `Bearer ${token}`;

    const opts = { method, headers: { Accept: 'application/json', ...authHeaders, ...headers }, signal: controller.signal };

    if (body instanceof FormData) {
      opts.body = body; // browser sets the multipart boundary
    } else if (body !== undefined) {
      opts.headers['Content-Type'] = 'application/json';
      opts.body = JSON.stringify(body);
    }

    let res;
    try {
      res = await fetch(url(path, params), opts);
    } catch (err) {
      clearTimeout(timer);
      if (err.name === 'AbortError') throw new ApiError('The request timed out. Please try again.', 0);
      throw new ApiError(
        `Cannot reach the backend at ${getBase()}. Check that FastAPI is running and CORS is enabled.`, 0
      );
    }
    clearTimeout(timer);

    const data = await parse(res).catch(() => null);
    if (!res.ok) {
      const detail = data && (data.detail || data.message || data.error);
      throw new ApiError(
        typeof detail === 'string' ? detail : `Request failed (${res.status} ${res.statusText})`,
        res.status,
        data
      );
    }
    return data;
  }

  return {
    ApiError, getBase, setBase, url, request,
    getAuthToken, getCachedUser, setAuthSession, clearAuthSession,

    /* ---------------- Auth & Farmer Profile ---------------- */
    register: (payload) => request('/auth/register', { method: 'POST', body: payload }),
    login: (payload) => request('/auth/login', { method: 'POST', body: payload }),
    me: () => request('/auth/me'),
    updateProfile: (payload) => request('/auth/profile', { method: 'PUT', body: payload }),
    logout: () => request('/auth/logout', { method: 'POST' }),

    /* ---------------- Crop recommendation ---------------- */
    predictCrop: (payload) => request('/predict', { method: 'POST', body: payload }),
    history: (params) => request('/history', { params }),

    /* ---------------- Fertilizer ---------------- */
    predictFertilizer: (payload) => request('/fertilizer/predict', { method: 'POST', body: payload }),
    fertilizerHistory: (params) => request('/fertilizer/history', { params }),

    /* ---------------- Soil health ---------------- */
    uploadSoilReport: (file) => {
      const fd = new FormData();
      fd.append('file', file);
      return request('/soil/upload', { method: 'POST', body: fd, timeout: 120000 });
    },

    /* ---------------- Plant disease ---------------- */
    detectDisease: (file, lang) => {
      const activeLang = lang || localStorage.getItem('saa.lang') || 'en';
      const fd = new FormData();
      fd.append('file', file);
      return request('/disease/detect', { method: 'POST', body: fd, params: { lang: activeLang }, timeout: 120000 });
    },

    /* ---------------- Market intelligence ---------------- */
    marketPrice: (body) =>
      request('/market/price', { method: 'POST', body }),

    nearbyMarkets: (body) =>
      request('/market/nearby', { method: 'POST', body }),

    marketHistory: (body) =>
      request('/market/history', { method: 'POST', body }),

    marketTrend: (body) =>
      request('/market/trend', { method: 'POST', body }),

    marketDemand: (body) =>
      request('/market/demand', { method: 'POST', body }),

    marketRecommendation: (body) =>
      request('/market/recommendation', { method: 'POST', body }),

    marketPredict: (body) =>
      request('/market/predict', { method: 'POST', body }),

    marketFullReport: (body) =>
      request('/market/full-report', { method: 'POST', body }),

    /* ---------------- News ---------------- */
    newsLatest: () => request('/news/latest'),
    newsCategory: (category) => request(`/news/category/${encodeURIComponent(category)}`),
    newsDashboard: () => request('/news/dashboard'),

    /* ---------------- Chatbot ---------------- */
    askChatbot: (payload) => {
      const activeLang = localStorage.getItem('saa.lang') || 'en';
      const body = typeof payload === 'object' && payload !== null
        ? { lang: activeLang, ...payload }
        : { message: String(payload || ''), lang: activeLang };
      return request('/chatbot/ask', { method: 'POST', body });
    },
    chatSessions: () => request('/chatbot/sessions'),
    chatSession: (id) => request(`/chatbot/sessions/${encodeURIComponent(id)}`),

    /* ---------------- Voice ---------------- */
    transcribe: (blob, filename = 'recording.webm', lang) => {
      const activeLang = lang || localStorage.getItem('saa.speechLocale') || localStorage.getItem('saa.lang') || 'en';
      const fd = new FormData();
      fd.append('file', blob, filename);
      fd.append('lang', activeLang);
      return request('/voice/transcribe', { method: 'POST', body: fd, timeout: 120000 });
    },
    speak: (text, extra = {}) => {
      const activeLang = localStorage.getItem('saa.lang') || 'en';
      return request('/voice/speak', { method: 'POST', body: { text, lang: activeLang, ...extra } });
    },
    voiceIntent: (payload) => request('/voice/intent', { method: 'POST', body: payload }),

    /* ---------------- Translation & Config ---------------- */
    languages: () => request('/translate/languages'),
    translate: (payload) => request('/translate', { method: 'POST', body: payload }),
    configStatus: () => request('/api/config-status'),
  };
})();

window.API = API;
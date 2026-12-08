/* ==========================================================================
   i18n_voice.js — Universal Multi-Language Engine (130+ Languages)
                   + Global Hands-Free Voiceover & Automated Action Runner
   Works seamlessly across every page without modifying existing modules.
   ========================================================================== */
(function () {
  const ROOT = document.body?.dataset.root || (location.pathname.includes('/pages/') ? '../' : './');

  const ROUTE_MAP = {
    home: 'index.html',
    crop: 'pages/crop.html',
    fertilizer: 'pages/fertilizer.html',
    soil: 'pages/soil.html',
    disease: 'pages/disease.html',
    market: 'pages/market.html',
    news: 'pages/news.html',
    history: 'pages/history.html',
    chatbot: 'pages/chatbot.html',
    voice: 'pages/voice.html',
    login: 'pages/login.html',
    demo: 'demo.html',
    presentation: 'presentation.html',
  };

  // Rich catalog of languages with native labels & BCP-47 speech codes
  // Augmented dynamically from GET /translate/languages (133 languages)
  const CORE_LANGUAGES = [
    { code: 'en', name: 'English', native: 'English', speech: 'en-US' },
    { code: 'hi', name: 'Hindi', native: 'हिन्दी', speech: 'hi-IN' },
    { code: 'te', name: 'Telugu', native: 'తెలుగు', speech: 'te-IN' },
    { code: 'ta', name: 'Tamil', native: 'தமிழ்', speech: 'ta-IN' },
    { code: 'kn', name: 'Kannada', native: 'ಕನ್ನಡ', speech: 'kn-IN' },
    { code: 'ml', name: 'Malayalam', native: 'മലയാളം', speech: 'ml-IN' },
    { code: 'mr', name: 'Marathi', native: 'मराठी', speech: 'mr-IN' },
    { code: 'bn', name: 'Bengali', native: 'বাংলা', speech: 'bn-IN' },
    { code: 'gu', name: 'Gujarati', native: 'ગુજરાતી', speech: 'gu-IN' },
    { code: 'pa', name: 'Punjabi', native: 'ਪੰਜਾਬੀ', speech: 'pa-IN' },
    { code: 'or', name: 'Odia', native: 'ଓଡ଼ିଆ', speech: 'or-IN' },
    { code: 'as', name: 'Assamese', native: 'অসমীয়া', speech: 'as-IN' },
    { code: 'ur', name: 'Urdu', native: 'اردو', speech: 'ur-PK' },
    { code: 'ne', name: 'Nepali', native: 'नेपाली', speech: 'ne-NP' },
    { code: 'sa', name: 'Sanskrit', native: 'संस्कृतम्', speech: 'sa-IN' },
    { code: 'es', name: 'Spanish', native: 'Español', speech: 'es-ES' },
    { code: 'fr', name: 'French', native: 'Français', speech: 'fr-FR' },
    { code: 'de', name: 'German', native: 'Deutsch', speech: 'de-DE' },
    { code: 'pt', name: 'Portuguese', native: 'Português', speech: 'pt-BR' },
    { code: 'it', name: 'Italian', native: 'Italiano', speech: 'it-IT' },
    { code: 'nl', name: 'Dutch', native: 'Nederlands', speech: 'nl-NL' },
    { code: 'ru', name: 'Russian', native: 'Русский', speech: 'ru-RU' },
    { code: 'ar', name: 'Arabic', native: 'العربية', speech: 'ar-SA' },
    { code: 'fa', name: 'Persian', native: 'فارسی', speech: 'fa-IR' },
    { code: 'tr', name: 'Turkish', native: 'Türkçe', speech: 'tr-TR' },
    { code: 'zh-CN', name: 'Chinese (Simplified)', native: '简体中文', speech: 'zh-CN' },
    { code: 'zh-TW', name: 'Chinese (Traditional)', native: '繁體中文', speech: 'zh-TW' },
    { code: 'ja', name: 'Japanese', native: '日本語', speech: 'ja-JP' },
    { code: 'ko', name: 'Korean', native: '한국어', speech: 'ko-KR' },
    { code: 'vi', name: 'Vietnamese', native: 'Tiếng Việt', speech: 'vi-VN' },
    { code: 'th', name: 'Thai', native: 'ไทย', speech: 'th-TH' },
    { code: 'id', name: 'Indonesian', native: 'Bahasa Indonesia', speech: 'id-ID' },
    { code: 'ms', name: 'Malay', native: 'Bahasa Melayu', speech: 'ms-MY' },
    { code: 'tl', name: 'Filipino', native: 'Filipino', speech: 'fil-PH' },
    { code: 'sw', name: 'Swahili', native: 'Kiswahili', speech: 'sw-KE' },
    { code: 'pl', name: 'Polish', native: 'Polski', speech: 'pl-PL' },
    { code: 'uk', name: 'Ukrainian', native: 'Українська', speech: 'uk-UA' },
    { code: 'el', name: 'Greek', native: 'Ελληνικά', speech: 'el-GR' },
    { code: 'iw', name: 'Hebrew', native: 'עברית', speech: 'he-IL' },
    { code: 'sv', name: 'Swedish', native: 'Svenska', speech: 'sv-SE' },
    { code: 'no', name: 'Norwegian', native: 'Norsk', speech: 'nb-NO' },
    { code: 'da', name: 'Danish', native: 'Dansk', speech: 'da-DK' },
    { code: 'fi', name: 'Finnish', native: 'Suomi', speech: 'fi-FI' },
    { code: 'ro', name: 'Romanian', native: 'Română', speech: 'ro-RO' },
    { code: 'hu', name: 'Hungarian', native: 'Magyar', speech: 'hu-HU' },
    { code: 'cs', name: 'Czech', native: 'Čeština', speech: 'cs-CZ' },
    { code: 'af', name: 'Afrikaans', native: 'Afrikaans', speech: 'af-ZA' },
    { code: 'am', name: 'Amharic', native: 'አማርኛ', speech: 'am-ET' },
    { code: 'si', name: 'Sinhala', native: 'සිංහල', speech: 'si-LK' },
    { code: 'my', name: 'Myanmar (Burmese)', native: 'မြန်မာ', speech: 'my-MM' },
  ];

  const RTL_LANGS = new Set(['ar', 'ur', 'fa', 'iw', 'he', 'sd', 'ps', 'ug', 'yi']);

  // Instant built-in offline dictionary for core shell phrases
  const QUICK_DICT = {
    hi: {
      'Home Dashboard': 'होम डैशबोर्ड',
      'Crop Recommendation': 'फसल सिफारिश',
      'Fertilizer': 'उर्वरक',
      'Soil Health': 'मिट्टी का स्वास्थ्य',
      'Disease Detection': 'रोग पहचान',
      'Market Intelligence': 'बाजार जानकारी',
      'Agriculture News': 'कृषि समाचार',
      'Prediction History': 'भविष्यवाणी इतिहास',
      'AI Chatbot': 'एआई चैटबॉट',
      'Voice Assistant': 'वॉयस असिस्टेंट',
      '3D Presentation': '3D प्रेजेंटेशन',
      '3-Min Demo Video': '3-मिनट डेमो वीडियो',
      'New prediction': 'नई भविष्यवाणी',
      'Voiceover': 'वॉयसओवर',
    },
    te: {
      'Home Dashboard': 'హోమ్ డ్యాష్‌బోర్డ్',
      'Crop Recommendation': 'పంట సిఫార్సు',
      'Fertilizer': 'ఎరువులు',
      'Soil Health': 'నేల ఆరోగ్యం',
      'Disease Detection': 'వ్యాధి నిర్ధారణ',
      'Market Intelligence': 'మార్కెట్ సమాచారం',
      'Agriculture News': 'వ్యవసాయ వార్తలు',
      'Prediction History': 'అంచనా చరిత్ర',
      'AI Chatbot': 'ఏఐ చాట్‌బాట్',
      'Voice Assistant': 'వాయిస్ అసిస్టెంట్',
      '3D Presentation': '3D ప్రజెంటేషన్',
      '3-Min Demo Video': '3-నిమిషాల డెమో వీడియో',
      'New prediction': 'కొత్త అంచనా',
      'Voiceover': 'వాయిస్ ఓవర్',
    },
    ta: {
      'Home Dashboard': 'முகப்பு டாஷ்போர்டு',
      'Crop Recommendation': 'பயிர் பரிந்துரை',
      'Fertilizer': 'உரம்',
      'Soil Health': 'மண் ஆரோக்கியம்',
      'Disease Detection': 'நோய் கண்டறிதல்',
      'Market Intelligence': 'சந்தை தகவல்',
      'Agriculture News': 'வேளாண் செய்திகள்',
      'Prediction History': 'கணிப்பு வரலாறு',
      'AI Chatbot': 'AI உரையாடல்',
      'Voice Assistant': 'குரல் உதவியாளர்',
      '3D Presentation': '3D விளக்கக்காட்சி',
      'New prediction': 'புதிய கணிப்பு',
      'Voiceover': 'குரல் வழிகாட்டி',
    },
  };

  /* ========================================================================
     1. SaaI18n — Multi-Language Translation Engine
     ======================================================================== */
  const SaaI18n = {
    STORAGE_KEY: 'saa.lang',
    SPEECH_KEY: 'saa.speechLocale',
    allLanguages: [...CORE_LANGUAGES],
    textOrigins: new WeakMap(),
    translating: false,
    observer: null,
    debounceTimer: null,

    getLang() {
      return localStorage.getItem(this.STORAGE_KEY) || 'en';
    },

    getSpeechLocale(code) {
      const target = code || this.getLang();
      const found = this.allLanguages.find((l) => l.code.toLowerCase() === target.toLowerCase());
      if (found && found.speech) return found.speech;
      if (target.includes('-')) return target;
      return target === 'en' ? 'en-US' : `${target}-IN`;
    },

    getLangLabel(code) {
      const target = code || this.getLang();
      const found = this.allLanguages.find((l) => l.code.toLowerCase() === target.toLowerCase());
      return found ? (found.native && found.native !== found.name ? `${found.native} (${found.name})` : found.name) : target.toUpperCase();
    },

    getCache(lang) {
      try {
        return JSON.parse(localStorage.getItem(`saa.i18n.cache.${lang}`) || '{}');
      } catch {
        return {};
      }
    },

    saveCache(lang, cache) {
      try {
        const entries = Object.entries(cache);
        const trimmed = entries.length > 600 ? Object.fromEntries(entries.slice(-600)) : cache;
        localStorage.setItem(`saa.i18n.cache.${lang}`, JSON.stringify(trimmed));
      } catch {
        // Ignore quota errors
      }
    },

    async loadServerLanguages() {
      if (!window.API?.languages) return;
      try {
        const data = await API.languages();
        const serverList = data?.languages || [];
        if (!serverList.length) return;
        const map = new Map(this.allLanguages.map((l) => [l.code.toLowerCase(), l]));
        serverList.forEach((item) => {
          const key = String(item.code || '').toLowerCase();
          if (!key) return;
          if (!map.has(key)) {
            map.set(key, {
              code: item.code,
              name: item.name,
              native: item.name,
              speech: item.code.includes('-') ? item.code : item.code,
            });
          }
        });
        this.allLanguages = Array.from(map.values());
        this.renderPickerList();
      } catch {
        // Core 50 languages already loaded offline
      }
    },

    async setLang(code, { speakConfirm = false } = {}) {
      const clean = String(code || 'en').trim() || 'en';
      localStorage.setItem(this.STORAGE_KEY, clean);
      localStorage.setItem(this.SPEECH_KEY, this.getSpeechLocale(clean));
      document.documentElement.lang = clean;
      document.documentElement.dir = RTL_LANGS.has(clean.split('-')[0].toLowerCase()) ? 'rtl' : 'ltr';

      this.updatePickerButton();
      await this.translatePage(clean);

      if (speakConfirm && window.SaaVoiceAgent) {
        const msg = await this.translateSingle(`Language changed to ${this.getLangLabel(clean)}`, clean);
        SaaVoiceAgent.speak(msg, clean);
      }
    },

    async translateSingle(text, targetLang) {
      const lang = targetLang || this.getLang();
      if (!text || lang === 'en') return text;
      const cache = this.getCache(lang);
      if (cache[text]) return cache[text];
      if (QUICK_DICT[lang]?.[text]) return QUICK_DICT[lang][text];
      try {
        const res = await API.translate({ text, target_lang: lang, source_lang: 'en' });
        const out = res?.translated_text || text;
        cache[text] = out;
        this.saveCache(lang, cache);
        return out;
      } catch {
        return text;
      }
    },

    _shouldSkipNode(node) {
      const parent = node.parentElement;
      if (!parent) return true;
      if (parent.closest('script, style, noscript, code, pre, svg, textarea, option, [data-no-i18n], .mi, .material-symbols-rounded, .lang-dropdown')) {
        return true;
      }
      const txt = node.nodeValue;
      if (!txt || !txt.trim()) return true;
      // Skip pure numbers, symbols, punctuation, URLs, or single characters
      const clean = txt.trim();
      if (/^[\d\s.,:%+\-–—/\\₹$€£()\[\]•·|°*!?#@&_=<>]+$/.test(clean)) return true;
      if (/^https?:\/\//i.test(clean)) return true;
      return false;
    },

    collectTranslatables(root = document.body) {
      const textNodes = [];
      const attrTargets = [];
      if (!root) return { textNodes, attrTargets };

      const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
      let node;
      while ((node = walker.nextNode())) {
        if (this._shouldSkipNode(node)) continue;
        if (!this.textOrigins.has(node)) {
          this.textOrigins.set(node, node.nodeValue);
        }
        textNodes.push(node);
      }

      const els = root.querySelectorAll ? root.querySelectorAll('[placeholder], [title], [aria-label]') : [];
      els.forEach((el) => {
        if (el.closest('[data-no-i18n], .lang-dropdown')) return;
        ['placeholder', 'title', 'aria-label'].forEach((attr) => {
          const val = el.getAttribute(attr);
          if (!val || !val.trim()) return;
          const origKey = `i18nOrig_${attr.replace(/[^a-z]/g, '')}`;
          if (!el.dataset[origKey]) {
            el.dataset[origKey] = val;
          }
          attrTargets.push({ el, attr, orig: el.dataset[origKey] });
        });
      });

      return { textNodes, attrTargets };
    },

    async translatePage(targetLang) {
      const lang = targetLang || this.getLang();
      if (this.translating) return;
      this.translating = true;

      try {
        const { textNodes, attrTargets } = this.collectTranslatables(document.body);

        if (lang === 'en') {
          textNodes.forEach((n) => {
            const orig = this.textOrigins.get(n);
            if (orig !== undefined && n.nodeValue !== orig) n.nodeValue = orig;
          });
          attrTargets.forEach(({ el, attr, orig }) => {
            if (el.getAttribute(attr) !== orig) el.setAttribute(attr, orig);
          });
          return;
        }

        const cache = this.getCache(lang);
        const quick = QUICK_DICT[lang] || {};
        const neededMap = new Map();

        const getCore = (raw) => {
          const m = raw.match(/^(\s*)(.*?)(\s*)$/s);
          return m ? { lead: m[1], core: m[2], trail: m[3] } : { lead: '', core: raw, trail: '' };
        };

        // Gather uncached unique strings
        textNodes.forEach((n) => {
          const orig = this.textOrigins.get(n) || n.nodeValue;
          const { core } = getCore(orig);
          if (core && !cache[core] && !quick[core]) neededMap.set(core, true);
        });
        attrTargets.forEach(({ orig }) => {
          const { core } = getCore(orig);
          if (core && !cache[core] && !quick[core]) neededMap.set(core, true);
        });

        const needed = Array.from(neededMap.keys());
        if (needed.length && window.API?.translate) {
          // Batch translate in chunks of 45
          for (let i = 0; i < needed.length; i += 45) {
            const slice = needed.slice(i, i + 45);
            try {
              const res = await API.translate({ texts: slice, target_lang: lang, source_lang: 'en' });
              const out = res?.translations || [];
              slice.forEach((src, idx) => {
                if (out[idx]) cache[src] = out[idx];
              });
            } catch {
              // Keep original on offline error
            }
          }
          this.saveCache(lang, cache);
        }

        const lookup = (core) => quick[core] || cache[core] || core;

        textNodes.forEach((n) => {
          const orig = this.textOrigins.get(n) || n.nodeValue;
          const { lead, core, trail } = getCore(orig);
          const translated = `${lead}${lookup(core)}${trail}`;
          if (n.nodeValue !== translated) n.nodeValue = translated;
        });

        attrTargets.forEach(({ el, attr, orig }) => {
          const { lead, core, trail } = getCore(orig);
          const translated = `${lead}${lookup(core)}${trail}`;
          if (el.getAttribute(attr) !== translated) el.setAttribute(attr, translated);
        });
      } finally {
        this.translating = false;
      }
    },

    observeDynamicChanges() {
      if (this.observer) return;
      this.observer = new MutationObserver((mutations) => {
        if (this.translating || this.getLang() === 'en') return;
        const hasAdditions = mutations.some((m) => m.addedNodes && m.addedNodes.length > 0);
        if (!hasAdditions) return;
        clearTimeout(this.debounceTimer);
        this.debounceTimer = setTimeout(() => {
          this.translatePage(this.getLang());
        }, 180);
      });
      this.observer.observe(document.body, { childList: true, subtree: true });
    },

    /* ---------------- Navbar Language Switcher ---------------- */
    injectNavbarPicker() {
      const actions = document.querySelector('.navbar__actions');
      if (!actions || document.getElementById('langPickerWrap')) return;

      const wrap = document.createElement('div');
      wrap.className = 'lang-picker';
      wrap.id = 'langPickerWrap';
      wrap.setAttribute('data-no-i18n', 'true');
      wrap.innerHTML = `
        <button class="lang-btn" id="langPickerBtn" type="button" aria-haspopup="listbox" aria-expanded="false" title="Change Language (130+ languages)">
          <span class="mi" aria-hidden="true">translate</span>
          <span class="lang-btn__code" id="langCodeLabel">${this.getLang().toUpperCase()}</span>
          <span class="mi lang-btn__chev" aria-hidden="true">expand_more</span>
        </button>
        <div class="lang-dropdown hidden" id="langDropdown" role="listbox" aria-label="Select language">
          <div class="lang-dropdown__search">
            <span class="mi" aria-hidden="true">search</span>
            <input type="search" id="langSearchInput" placeholder="Search 130+ languages..." autocomplete="off" />
          </div>
          <div class="lang-dropdown__list" id="langList"></div>
        </div>
      `;

      const apiBtn = document.getElementById('apiSettings');
      actions.insertBefore(wrap, apiBtn || actions.firstChild);

      const btn = document.getElementById('langPickerBtn');
      const dd = document.getElementById('langDropdown');
      const search = document.getElementById('langSearchInput');

      btn.addEventListener('click', (e) => {
        e.stopPropagation();
        const open = dd.classList.contains('hidden');
        dd.classList.toggle('hidden', !open);
        btn.setAttribute('aria-expanded', String(open));
        if (open) {
          this.renderPickerList(search.value);
          setTimeout(() => search.focus(), 50);
        }
      });

      search.addEventListener('input', () => this.renderPickerList(search.value));
      search.addEventListener('click', (e) => e.stopPropagation());
      dd.addEventListener('click', (e) => e.stopPropagation());
      document.addEventListener('click', () => {
        dd.classList.add('hidden');
        btn.setAttribute('aria-expanded', 'false');
      });

      this.updatePickerButton();
      this.renderPickerList();
    },

    updatePickerButton() {
      const lbl = document.getElementById('langCodeLabel');
      if (lbl) lbl.textContent = this.getLang().toUpperCase();
    },

    renderPickerList(filter = '') {
      const list = document.getElementById('langList');
      if (!list) return;
      const q = String(filter || '').trim().toLowerCase();
      const current = this.getLang().toLowerCase();
      const filtered = this.allLanguages.filter((l) =>
        !q || l.name.toLowerCase().includes(q) || l.native.toLowerCase().includes(q) || l.code.toLowerCase().includes(q)
      );

      if (!filtered.length) {
        list.innerHTML = `<div class="lang-empty">No languages match "${filter}"</div>`;
        return;
      }

      list.innerHTML = filtered.slice(0, 140).map((l) => {
        const active = l.code.toLowerCase() === current;
        const label = l.native && l.native !== l.name ? `${l.native} · ${l.name}` : l.name;
        return `<button type="button" class="lang-item${active ? ' is-active' : ''}" data-lang="${l.code}">
          <span class="lang-item__name">${label}</span>
          <span class="lang-item__code">${l.code}</span>
        </button>`;
      }).join('');

      list.querySelectorAll('.lang-item').forEach((item) => {
        item.addEventListener('click', async () => {
          const code = item.dataset.lang;
          document.getElementById('langDropdown')?.classList.add('hidden');
          document.getElementById('langPickerBtn')?.setAttribute('aria-expanded', 'false');
          await this.setLang(code, { speakConfirm: true });
          window.Toast?.success(`Language set to ${this.getLangLabel(code)}`, 'Multi-Language');
        });
      });
    },
  };

  /* ========================================================================
     2. SaaVoiceAgent — Global Hands-Free Voiceover & Automated Action Runner
     ======================================================================== */
  const SaaVoiceAgent = {
    PENDING_KEY: 'saa.voice.pending',
    AUTOREAD_KEY: 'saa.voice.autoRead',
    SILENCE_GAP_MS: 1300,
    INITIAL_WAIT_MS: 12000,
    listening: false,
    recognition: null,
    mediaRecorder: null,
    currentAudio: null,
    _silenceTimer: null,
    _initialTimer: null,
    _gapInterval: null,
    _vadInterval: null,
    _vadCtx: null,
    _manualStop: false,
    _hasSpoken: false,
    _committedText: '',
    _latestSessionText: '',

    getCurrentPageKey() {
      const p = location.pathname.toLowerCase();
      for (const [k, v] of Object.entries(ROUTE_MAP)) {
        const file = v.split('/').pop();
        if (p.endsWith('/' + file) || p.endsWith(file)) return k;
      }
      return 'home';
    },

    isAutoReadEnabled() {
      return localStorage.getItem(this.AUTOREAD_KEY) !== 'false';
    },

    setAutoRead(val) {
      localStorage.setItem(this.AUTOREAD_KEY, val ? 'true' : 'false');
      const chk = document.getElementById('voiceAutoReadToggle');
      if (chk) chk.checked = !!val;
    },

    stopSpeaking() {
      try {
        if ('speechSynthesis' in window) window.speechSynthesis.cancel();
      } catch {}
      try {
        if (this.currentAudio) {
          this.currentAudio.pause();
          this.currentAudio = null;
        }
      } catch {}
      this.setHudStatus('Idle', false);
    },

    async speak(text, langCode) {
      const clean = String(text || '').replace(/<[^>]+>/g, '').replace(/[*#_`]/g, '').replace(/\s+/g, ' ').trim();
      if (!clean) return;
      const lang = langCode || SaaI18n.getLang();
      const shortLang = lang.split('-')[0].toLowerCase();

      this.stopSpeaking();
      this.setHudStatus('Speaking voiceover…', false, true);

      // Prefer native browser voice ONLY if the browser actually has a voice matching the selected language
      if ('speechSynthesis' in window) {
        const voices = window.speechSynthesis.getVoices() || [];
        const match = voices.find((v) => v.lang.toLowerCase().startsWith(shortLang));
        if (match || shortLang === 'en') {
          return await new Promise((resolve) => {
            let settled = false;
            const done = () => {
              if (settled) return;
              settled = true;
              clearTimeout(guard);
              this.setHudStatus('Ready — tap mic to speak a command', false, false);
              resolve();
            };
            const guard = setTimeout(done, Math.min(20000, Math.max(3000, clean.length * 95)));
            try {
              const utt = new SpeechSynthesisUtterance(clean.slice(0, 900));
              utt.lang = SaaI18n.getSpeechLocale(lang);
              if (match) utt.voice = match;
              utt.rate = 1.0;
              utt.onend = done;
              utt.onerror = async () => {
                clearTimeout(guard);
                if (!settled) {
                  settled = true;
                  await this._speakViaBackend(clean, lang);
                  resolve();
                }
              };
              window.speechSynthesis.speak(utt);
            } catch {
              clearTimeout(guard);
              if (!settled) {
                settled = true;
                this._speakViaBackend(clean, lang).then(resolve);
              }
            }
          });
        }
      }

      await this._speakViaBackend(clean, lang);
    },

    async _speakViaBackend(clean, lang) {
      if (!window.API?.speak) return;
      try {
        const blob = await API.speak(clean.slice(0, 1000), { lang });
        if (blob instanceof Blob) {
          await new Promise((resolve) => {
            const url = URL.createObjectURL(blob);
            const audio = new Audio(url);
            this.currentAudio = audio;
            const done = () => {
              URL.revokeObjectURL(url);
              this.setHudStatus('Ready — tap mic to speak a command', false, false);
              resolve();
            };
            audio.onended = done;
            audio.onerror = done;
            audio.play().catch(done);
          });
        }
      } catch {
        this.setHudStatus('Ready — tap mic to speak a command', false, false);
      }
    },

    injectUI() {
      // 1. Navbar button
      const actions = document.querySelector('.navbar__actions');
      if (actions && !document.getElementById('voiceAgentNavBtn')) {
        const navBtn = document.createElement('button');
        navBtn.id = 'voiceAgentNavBtn';
        navBtn.type = 'button';
        navBtn.className = 'btn btn--voice btn--sm';
        navBtn.setAttribute('aria-label', 'Open Voiceover Command Assistant');
        navBtn.innerHTML = `<span class="mi" aria-hidden="true">record_voice_over</span><span class="label-text">Voiceover</span>`;
        navBtn.onclick = () => this.toggleHudAndListen();
        const themeBtn = document.getElementById('themeToggle');
        actions.insertBefore(navBtn, themeBtn || actions.lastElementChild);
      }

      // 2. Floating Voiceover FAB + HUD
      if (!document.getElementById('voiceFab')) {
        const fab = document.createElement('button');
        fab.id = 'voiceFab';
        fab.type = 'button';
        fab.className = 'voice-fab';
        fab.setAttribute('aria-label', 'Voiceover Assistant — Speak to control');
        fab.setAttribute('title', 'Click and speak a command in any language');
        fab.innerHTML = `<span class="mi" aria-hidden="true">mic</span>`;
        fab.onclick = () => this.toggleHudAndListen();
        document.body.appendChild(fab);
      }

      if (!document.getElementById('voiceHud')) {
        const hud = document.createElement('section');
        hud.id = 'voiceHud';
        hud.className = 'voice-hud';
        hud.setAttribute('role', 'dialog');
        hud.setAttribute('aria-label', 'Voiceover Control Center');
        hud.innerHTML = `
          <div class="voice-hud__head">
            <div class="voice-hud__title">
              <span class="voice-pulse-dot" id="voicePulseDot"></span>
              <div>
                <strong>Voiceover Automation</strong>
                <div class="smaller muted" id="voiceHudLang">${SaaI18n.getLangLabel()}</div>
              </div>
            </div>
            <div class="row" style="gap:6px">
              <button type="button" class="icon-btn" id="voiceStopSpeakBtn" title="Stop voiceover audio" style="width:32px;height:32px">
                <span class="mi" style="font-size:18px">volume_off</span>
              </button>
              <button type="button" class="icon-btn" id="voiceReadPageBtn" title="Read this page aloud" style="width:32px;height:32px">
                <span class="mi" style="font-size:18px">volume_up</span>
              </button>
              <button type="button" class="icon-btn" id="voiceHudClose" title="Close" style="width:32px;height:32px">
                <span class="mi" style="font-size:18px">close</span>
              </button>
            </div>
          </div>
          <div class="voice-hud__body">
            <div class="voice-wave-bar hidden" id="voiceHudWave" aria-hidden="true">
              <i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i>
            </div>
            <div class="voice-status-text" id="voiceHudStatus">Click the mic and tell me all details — waits until you finish speaking.</div>
            <div class="voice-gap-wrap hidden" id="voiceGapWrap">
              <div class="voice-gap-meta">
                <span>Pause detection</span>
                <span id="voiceGapSeconds">1.3s</span>
              </div>
              <div class="voice-gap-track"><div class="voice-gap-fill" id="voiceGapFill"></div></div>
            </div>
            <div class="voice-transcript-box hidden" id="voiceHudTranscript"></div>
            <div class="voice-manual-row">
              <input class="input" id="voiceManualInput" type="text" placeholder="Or type a command in any language..." />
              <button class="btn btn--ghost btn--sm hidden" id="voiceRunNowBtn" type="button" title="Execute captured speech now">
                <span class="mi">play_arrow</span>Run
              </button>
              <button class="btn btn--primary btn--sm" id="voiceMicTrigger" type="button" title="Start / Stop Listening">
                <span class="mi" id="voiceMicIcon">mic</span>
              </button>
            </div>
            <label class="voice-autoread-row">
              <input type="checkbox" id="voiceAutoReadToggle" ${this.isAutoReadEnabled() ? 'checked' : ''} />
              <span>Auto-read results aloud (Voiceover)</span>
            </label>
            <div class="voice-chips">
              <button type="button" class="voice-chip" data-cmd="Open crop recommendation, fill sample and predict">🌱 Crop Sample</button>
              <button type="button" class="voice-chip" data-cmd="Check wheat market price in Pune">📈 Wheat Price</button>
              <button type="button" class="voice-chip" data-cmd="Open fertilizer recommendation">🧪 Fertilizer</button>
              <button type="button" class="voice-chip" data-cmd="Open 3D presentation">📽️ 3D PPT</button>
              <button type="button" class="voice-chip" data-cmd="Read results aloud">🔊 Read Page</button>
            </div>
          </div>
        `;
        document.body.appendChild(hud);

        document.getElementById('voiceHudClose').onclick = () => this.closeHud();
        document.getElementById('voiceStopSpeakBtn').onclick = () => this.stopSpeaking();
        document.getElementById('voiceReadPageBtn').onclick = () => this.readCurrentPage();
        document.getElementById('voiceMicTrigger').onclick = () => (this.listening ? this.stopListening(true) : this.startListening());
        document.getElementById('voiceRunNowBtn').onclick = () => this._finishListeningAndExecute();
        document.getElementById('voiceAutoReadToggle').onchange = (e) => this.setAutoRead(e.target.checked);

        const manual = document.getElementById('voiceManualInput');
        manual.addEventListener('keydown', (e) => {
          if (e.key === 'Enter') {
            e.preventDefault();
            const val = manual.value.trim();
            if (val) {
              manual.value = '';
              this.handleCommand(val);
            }
          }
        });

        hud.querySelectorAll('.voice-chip').forEach((chip) => {
          chip.onclick = () => this.handleCommand(chip.dataset.cmd);
        });
      }
    },

    openHud() {
      const hud = document.getElementById('voiceHud');
      if (hud) {
        hud.classList.add('is-open');
        const lbl = document.getElementById('voiceHudLang');
        if (lbl) lbl.textContent = SaaI18n.getLangLabel();
      }
    },

    closeHud() {
      document.getElementById('voiceHud')?.classList.remove('is-open');
      this.stopListening();
    },

    toggleHudAndListen() {
      const hud = document.getElementById('voiceHud');
      if (!hud) return;
      if (!hud.classList.contains('is-open')) {
        this.openHud();
        this.startListening();
      } else if (this.listening) {
        this.stopListening();
      } else {
        this.startListening();
      }
    },

    setHudStatus(text, isListening = false, isSpeaking = false) {
      const st = document.getElementById('voiceHudStatus');
      const wave = document.getElementById('voiceHudWave');
      const dot = document.getElementById('voicePulseDot');
      const fab = document.getElementById('voiceFab');
      const navBtn = document.getElementById('voiceAgentNavBtn');
      const micIcon = document.getElementById('voiceMicIcon');

      if (st) st.textContent = text;
      if (wave) wave.classList.toggle('hidden', !isListening && !isSpeaking);
      if (dot) {
        dot.classList.toggle('is-listening', isListening);
        dot.classList.toggle('is-speaking', isSpeaking);
      }
      if (fab) {
        fab.classList.toggle('is-listening', isListening);
        fab.querySelector('.mi').textContent = isListening ? 'stop' : 'mic';
      }
      if (navBtn) navBtn.classList.toggle('is-listening', isListening);
      if (micIcon) micIcon.textContent = isListening ? 'stop' : 'mic';
    },

    showTranscript(text) {
      const box = document.getElementById('voiceHudTranscript');
      if (!box) return;
      box.textContent = `"${text}"`;
      box.classList.remove('hidden');
    },

    _clearTimers() {
      clearTimeout(this._silenceTimer);
      clearTimeout(this._initialTimer);
      clearInterval(this._gapInterval);
      clearInterval(this._vadInterval);
      this._silenceTimer = null;
      this._initialTimer = null;
      this._gapInterval = null;
      this._vadInterval = null;
      if (this._vadCtx) {
        try { this._vadCtx.close(); } catch {}
        this._vadCtx = null;
      }
      document.getElementById('voiceGapWrap')?.classList.add('hidden');
      document.getElementById('voiceRunNowBtn')?.classList.add('hidden');
    },

    _resetSilenceGapTimer(onGapReached) {
      clearTimeout(this._silenceTimer);
      clearInterval(this._gapInterval);

      const gapWrap = document.getElementById('voiceGapWrap');
      const gapFill = document.getElementById('voiceGapFill');
      const gapSec = document.getElementById('voiceGapSeconds');
      const runBtn = document.getElementById('voiceRunNowBtn');
      if (gapWrap) gapWrap.classList.remove('hidden');
      if (runBtn && this._hasSpoken) runBtn.classList.remove('hidden');

      const startAt = Date.now();
      this._gapInterval = setInterval(() => {
        const elapsed = Date.now() - startAt;
        const left = Math.max(0, this.SILENCE_GAP_MS - elapsed);
        const pct = Math.max(0, Math.min(100, (left / this.SILENCE_GAP_MS) * 100));
        if (gapFill) gapFill.style.width = `${pct}%`;
        if (gapSec) gapSec.textContent = `${(left / 1000).toFixed(1)}s`;
      }, 60);

      this._silenceTimer = setTimeout(() => {
        clearInterval(this._gapInterval);
        onGapReached();
      }, this.SILENCE_GAP_MS);
    },

    _finishListeningAndExecute() {
      if (this._executed) return;
      if (!this.listening && !this._committedText && !this._latestSessionText) return;
      this._executed = true;
      this._manualStop = true;
      this.listening = false;
      this._clearTimers();

      const cmd = `${this._committedText} ${this._latestSessionText}`.replace(/\s+/g, ' ').trim();
      this._committedText = '';
      this._latestSessionText = '';

      try { this.recognition?.stop(); } catch {}
      try {
        if (this.mediaRecorder && this.mediaRecorder.state === 'recording') {
          this.mediaRecorder.stop();
          return; // MediaRecorder onstop handles transcription + execution
        }
      } catch {}

      if (cmd) {
        this.showTranscript(cmd);
        this.setHudStatus('Finished speaking — executing command & generating output…', false);
        this.handleCommand(cmd);
      } else {
        this.setHudStatus('No speech captured. Tap mic and speak your full request.', false);
      }
    },

    startListening() {
      if (this.listening) return;
      this.stopSpeaking();
      this.openHud();
      this._clearTimers();
      this._executed = false;
      this._manualStop = false;
      this._hasSpoken = false;
      this._committedText = '';
      this._latestSessionText = '';

      const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
      if (SpeechRec) {
        const launchRecognizer = () => {
          if (this._manualStop || this._executed) return;
          try {
            const rec = new SpeechRec();
            this.recognition = rec;
            rec.continuous = true;
            rec.interimResults = true;
            rec.lang = SaaI18n.getSpeechLocale();

            let sessionFinal = '';
            let sessionInterim = '';
            let switchedFallback = false;

            rec.onstart = () => {
              this.listening = true;
              this.setHudStatus(
                this._hasSpoken
                  ? `Listening (${SaaI18n.getLangLabel()})… continue speaking, auto-runs after 1.3s pause.`
                  : `Listening (${SaaI18n.getLangLabel()})… speak all your details now!`,
                true
              );
            };

            rec.onresult = (e) => {
              if (this._executed || this._manualStop) return;
              sessionFinal = '';
              sessionInterim = '';
              for (let i = 0; i < e.results.length; i++) {
                const t = e.results[i][0].transcript || '';
                if (e.results[i].isFinal) sessionFinal += t + ' ';
                else sessionInterim += t + ' ';
              }
              this._latestSessionText = `${sessionFinal} ${sessionInterim}`.replace(/\s+/g, ' ').trim();
              const combined = `${this._committedText} ${this._latestSessionText}`.replace(/\s+/g, ' ').trim();
              if (combined) {
                this._hasSpoken = true;
                clearTimeout(this._initialTimer);
                this.showTranscript(combined);
                this.setHudStatus('Capturing details… keep talking, auto-runs after 1.3s pause.', true);
                this._resetSilenceGapTimer(() => this._finishListeningAndExecute());
              }
            };

            rec.onerror = (ev) => {
              const errCode = ev?.error || '';
              if (errCode === 'no-speech' && this.listening && !this._manualStop) {
                return;
              }
              if ((errCode === 'not-allowed' || errCode === 'service-not-allowed' || errCode === 'network' || errCode === 'audio-capture') && !this._hasSpoken && !switchedFallback) {
                switchedFallback = true;
                this._manualStop = true;
                this.listening = false;
                this._clearTimers();
                try { rec.abort(); } catch {}
                this._startAudioFallback();
                return;
              }
              if (errCode === 'aborted' && !this._manualStop) {
                return;
              }
            };

            rec.onend = () => {
              if (switchedFallback || this._executed) return;
              if (sessionFinal.trim()) {
                this._committedText = `${this._committedText} ${sessionFinal}`.replace(/\s+/g, ' ').trim();
                this._latestSessionText = sessionInterim.trim();
              }
              // Keep listening seamlessly across browser auto-stops until silence gap or manual stop!
              if (this.listening && !this._manualStop) {
                setTimeout(launchRecognizer, 140);
              }
            };

            rec.start();
          } catch {
            this._clearTimers();
            this._startAudioFallback();
          }
        };

        this.listening = true;
        this._initialTimer = setTimeout(() => {
          if (this.listening && !this._hasSpoken) {
            this.stopListening(false);
            this.setHudStatus('Timed out waiting for speech. Tap mic to try again.', false);
          }
        }, this.INITIAL_WAIT_MS);
        launchRecognizer();
        return;
      }
      this._startAudioFallback();
    },

    async _startAudioFallback() {
      if (!navigator.mediaDevices?.getUserMedia) {
        this.setHudStatus('Microphone unavailable in this browser. Type a command below.', false);
        return;
      }
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        const mr = new MediaRecorder(stream);
        this.mediaRecorder = mr;
        this._hasSpoken = false;
        this._manualStop = false;
        const chunks = [];
        mr.ondataavailable = (e) => { if (e.data.size) chunks.push(e.data); };
        mr.onstop = async () => {
          this._clearTimers();
          stream.getTracks().forEach((t) => t.stop());
          this.listening = false;
          if (!chunks.length) {
            this.setHudStatus('No audio recorded. Tap mic to try again.', false);
            return;
          }
          this.setHudStatus('Transcribing full command & executing…', false);
          try {
            const blob = new Blob(chunks, { type: mr.mimeType || 'audio/webm' });
            const res = await API.transcribe(blob, 'command.webm', SaaI18n.getSpeechLocale());
            if (res?.text) {
              this.showTranscript(res.text);
              await this.handleCommand(res.text);
            }
          } catch (err) {
            this.setHudStatus(err.message || 'Transcription failed.', false);
          }
        };
        mr.start(250);
        this.listening = true;
        this.setHudStatus(`Recording (${SaaI18n.getLangLabel()})… speak all details, auto-runs after pause.`, true);

        // Web Audio API VAD: wait for user to start speaking, then auto-stop after 1.3s silence gap
        try {
          const AudioCtx = window.AudioContext || window.webkitAudioContext;
          const ctx = new AudioCtx();
          this._vadCtx = ctx;
          const src = ctx.createMediaStreamSource(stream);
          const analyser = ctx.createAnalyser();
          analyser.fftSize = 512;
          src.connect(analyser);
          const data = new Uint8Array(analyser.fftSize);
          let silenceStart = null;

          this._vadInterval = setInterval(() => {
            if (!this.listening || mr.state !== 'recording') return;
            analyser.getByteTimeDomainData(data);
            let sum = 0;
            for (let i = 0; i < data.length; i++) {
              const v = (data[i] - 128) / 128;
              sum += v * v;
            }
            const rms = Math.sqrt(sum / data.length);
            if (rms > 0.018) {
              this._hasSpoken = true;
              silenceStart = null;
              this._resetSilenceGapTimer(() => {
                if (mr.state === 'recording') mr.stop();
              });
            } else if (this._hasSpoken && silenceStart === null) {
              silenceStart = Date.now();
            }
          }, 110);
        } catch {}
      } catch {
        this.setHudStatus('Microphone permission denied. Type a command below.', false);
      }
    },

    stopListening(executeCaptured = false) {
      if (executeCaptured && (this._committedText || this._latestSessionText || this._hasSpoken)) {
        this._finishListeningAndExecute();
        return;
      }
      this._manualStop = true;
      this.listening = false;
      this._clearTimers();
      try { this.recognition?.stop(); } catch {}
      try {
        if (this.mediaRecorder && this.mediaRecorder.state === 'recording') {
          this.mediaRecorder.stop();
        }
      } catch {}
      this.setHudStatus('Ready — tap mic to speak a command.', false);
    },

    /** Reusable continuous + silence-gap speech capture for page mic buttons (chatbot / voice page). */
    captureSpeechWithGap({ lang, gapMs = 1300, onStart, onPartial, onFinal, onError, onEnd } = {}) {
      const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
      if (!SpeechRec) return null;

      let stopped = false;
      let hasSpoken = false;
      let committed = '';
      let latest = '';
      let gapTimer = null;
      let activeRec = null;

      const finish = () => {
        if (stopped) return;
        stopped = true;
        clearTimeout(gapTimer);
        try { activeRec?.stop(); } catch {}
        const full = `${committed} ${latest}`.replace(/\s+/g, ' ').trim();
        if (full && onFinal) onFinal(full);
        if (onEnd) onEnd(full);
      };

      const spawn = () => {
        if (stopped) return;
        const rec = new SpeechRec();
        activeRec = rec;
        rec.continuous = true;
        rec.interimResults = true;
        rec.lang = lang || SaaI18n.getSpeechLocale();

        let sessFinal = '';
        let sessInterim = '';
        rec.onstart = () => { if (!hasSpoken && onStart) onStart(); };
        rec.onresult = (e) => {
          sessFinal = '';
          sessInterim = '';
          for (let i = 0; i < e.results.length; i++) {
            const t = e.results[i][0].transcript || '';
            if (e.results[i].isFinal) sessFinal += t + ' ';
            else sessInterim += t + ' ';
          }
          latest = `${sessFinal} ${sessInterim}`.replace(/\s+/g, ' ').trim();
          const full = `${committed} ${latest}`.replace(/\s+/g, ' ').trim();
          if (full) {
            hasSpoken = true;
            if (onPartial) onPartial(full);
            clearTimeout(gapTimer);
            gapTimer = setTimeout(finish, gapMs);
          }
        };
        rec.onerror = (ev) => {
          if (ev?.error === 'no-speech' && !stopped) return;
          if (!hasSpoken && onError) {
            stopped = true;
            clearTimeout(gapTimer);
            onError(ev);
          }
        };
        rec.onend = () => {
          if (sessFinal.trim()) {
            committed = `${committed} ${sessFinal}`.replace(/\s+/g, ' ').trim();
            latest = sessInterim.trim();
          }
          if (!stopped) setTimeout(spawn, 120);
        };
        rec.start();
      };

      spawn();
      return { stop: finish };
    },

    _clientFallbackIntent(cmd, currentPage) {
      const low = cmd.toLowerCase();
      if (/login|sign in|register|account|profile/.test(low)) return { action: 'navigate', target_page: 'login', params: {}, auto_submit: false, spoken_response: 'Opening Farmer Account.' };
      if (/crop|sample/.test(low)) return { action: 'fill_and_submit', target_page: 'crop', params: { use_sample: /sample/.test(low) }, auto_submit: /predict|submit|sample/.test(low), spoken_response: 'Opening Crop Recommendation.' };
      if (/fertilizer|urea/.test(low)) return { action: 'navigate', target_page: 'fertilizer', params: {}, auto_submit: false, spoken_response: 'Opening Fertilizer Advisor.' };
      if (/soil/.test(low)) return { action: 'navigate', target_page: 'soil', params: {}, auto_submit: false, spoken_response: 'Opening Soil Health.' };
      if (/disease|leaf/.test(low)) return { action: 'navigate', target_page: 'disease', params: {}, auto_submit: false, spoken_response: 'Opening Plant Disease Detection.' };
      if (/market|mandi|price/.test(low)) return { action: 'navigate', target_page: 'market', params: {}, auto_submit: false, spoken_response: 'Opening Market Intelligence.' };
      if (/news|msp/.test(low)) return { action: 'navigate', target_page: 'news', params: {}, auto_submit: false, spoken_response: 'Opening Agriculture News.' };
      if (/history|record/.test(low)) return { action: 'navigate', target_page: 'history', params: {}, auto_submit: false, spoken_response: 'Opening Prediction History.' };
      if (/3d|presentation|ppt|slides/.test(low)) return { action: 'navigate', target_page: 'presentation', params: {}, auto_submit: false, spoken_response: 'Opening 3D Presentation.' };
      if (/demo|video/.test(low)) return { action: 'navigate', target_page: 'demo', params: {}, auto_submit: false, spoken_response: 'Opening 3-Minute Demo.' };
      if (/read/.test(low)) return { action: 'read_page', target_page: null, params: {}, auto_submit: false, spoken_response: '' };
      if (/home|dashboard/.test(low)) return { action: 'navigate', target_page: 'home', params: {}, auto_submit: false, spoken_response: 'Opening Home Dashboard.' };
      return { action: 'chatbot', target_page: null, params: { question: cmd }, auto_submit: true, spoken_response: '' };
    },

    async handleCommand(commandText) {
      this.showTranscript(commandText);
      this.setHudStatus('Understanding your command…', false);
      const currentPage = this.getCurrentPageKey();
      const activeLang = SaaI18n.getLang();

      let intent;
      try {
        intent = await API.voiceIntent({ command: commandText, lang: activeLang, current_page: currentPage });
      } catch {
        intent = this._clientFallbackIntent(commandText, currentPage);
      }

      await this.executeIntent(intent);
    },

    async executeIntent(intent) {
      if (!intent) return;
      const { action, target_page, params = {}, auto_submit = false, spoken_response = '' } = intent;
      const currentPage = this.getCurrentPageKey();

      if (action === 'stop_speaking') {
        this.stopSpeaking();
        return;
      }

      if (action === 'language' && params.target_lang) {
        this.setHudStatus(`Switching language to ${params.language_name || params.target_lang}…`);
        await SaaI18n.setLang(params.target_lang, { speakConfirm: true });
        return;
      }

      if (action === 'theme' && params.mode) {
        if (window.Theme) {
          localStorage.setItem(Theme.key, params.mode);
          Theme.apply(params.mode);
        }
        if (spoken_response) await this.speak(spoken_response);
        this.setHudStatus(spoken_response || 'Theme updated.');
        return;
      }

      if (action === 'read_page') {
        await this.readCurrentPage();
        return;
      }

      if (action === 'slide_next') {
        if (window.ppt3D?.next) window.ppt3D.next();
        else if (window.demoApp?.nextChapter) window.demoApp.nextChapter();
        return;
      }

      if (action === 'slide_prev') {
        if (window.ppt3D?.prev) window.ppt3D.prev();
        else if (window.demoApp?.prevChapter) window.demoApp.prevChapter();
        return;
      }

      if (action === 'chatbot') {
        await this.runChatbotVoiceQuery(params.question || '');
        return;
      }

      if (action === 'export') {
        const expBtn = document.getElementById('histExport') || document.getElementById('fertExport') || document.getElementById('reportExport');
        if (expBtn) expBtn.click();
        if (spoken_response) await this.speak(spoken_response);
        return;
      }

      if (action === 'print') {
        if (spoken_response) await this.speak(spoken_response);
        setTimeout(() => window.print(), 400);
        return;
      }

      // If command targets a different page -> queue pending automation & navigate
      if (target_page && target_page !== currentPage && ROUTE_MAP[target_page]) {
        sessionStorage.setItem(this.PENDING_KEY, JSON.stringify({ action, target_page, params, auto_submit, spoken_response, ts: Date.now() }));
        this.setHudStatus(spoken_response || `Navigating to ${target_page}…`);
        if (!auto_submit && spoken_response && this.isAutoReadEnabled()) {
          await this.speak(spoken_response);
        }
        location.href = ROOT + ROUTE_MAP[target_page];
        return;
      }

      // Execute directly on the current page
      await this.performInPageAutomation({ action, target_page: target_page || currentPage, params, auto_submit, spoken_response });
    },

    async performInPageAutomation({ action, target_page, params = {}, auto_submit = false, spoken_response = '' }) {
      const page = target_page || this.getCurrentPageKey();

      if (action === 'upload_trigger') {
        const fileInput = document.getElementById('diseaseFile') || document.getElementById('soilFile');
        if (fileInput) fileInput.click();
        if (spoken_response && this.isAutoReadEnabled()) await this.speak(spoken_response);
        return;
      }

      if (page === 'crop') {
        const form = document.getElementById('cropForm');
        if (form) {
          const farmer = window.API?.getCachedUser?.();
          const baseDefaults = { N: 90, P: 42, K: 43, temperature: 24.5, humidity: 82, ph: 6.5, rainfall: 202, city: farmer?.farm_city || 'Pune' };
          if (params.use_sample) {
            document.getElementById('cropSample')?.click();
          }
          const fieldMap = { N: 'N', P: 'P', K: 'K', temperature: 'temperature', humidity: 'humidity', ph: 'ph', rainfall: 'rainfall', city: 'city' };
          Object.entries(fieldMap).forEach(([k, id]) => {
            if (params[k] !== undefined && form.elements[id]) form.elements[id].value = params[k];
          });
          if (auto_submit) {
            Object.entries(baseDefaults).forEach(([k, defVal]) => {
              if (form.elements[k] && !String(form.elements[k].value || '').trim()) {
                form.elements[k].value = defVal;
              }
            });
            this.setHudStatus('Running crop recommendation…');
            this._watchResultAndSpeak('#cropResult');
            form.requestSubmit();
            return;
          }
        }
      }

      if (page === 'fertilizer') {
        const form = document.getElementById('fertForm');
        if (form) {
          const farmer = window.API?.getCachedUser?.();
          const defaults = {
            nitrogen: 37, phosphorous: 0, potassium: 0, moisture: 38,
            city: farmer?.farm_city || 'Hyderabad',
            soil_type: farmer?.soil_type || 'Sandy',
            crop_type: farmer?.preferred_crop || 'Maize',
          };
          const source = params.use_sample ? { ...defaults, ...params } : params;
          Object.entries(source).forEach(([k, v]) => {
            if (v !== undefined && form.elements[k]) form.elements[k].value = v;
          });
          if (auto_submit) {
            Object.entries(defaults).forEach(([k, defVal]) => {
              if (form.elements[k] && !String(form.elements[k].value || '').trim()) {
                form.elements[k].value = defVal;
              }
            });
            this.setHudStatus('Running fertilizer recommendation…');
            this._watchResultAndSpeak('#fertResult');
            form.requestSubmit();
            return;
          }
        }
      }

      if (page === 'market') {
        const form = document.getElementById('marketForm');
        if (form) {
          if (params.commodity) form.elements.commodity.value = params.commodity;
          else if (params.use_sample && !form.elements.commodity.value) form.elements.commodity.value = 'Wheat';
          if (params.state) form.elements.state.value = params.state;
          if (params.district || params.city) form.elements.district.value = params.district || params.city;
          else if (params.use_sample && !form.elements.district.value) form.elements.district.value = 'Pune';

          if (auto_submit && form.elements.commodity.value && form.elements.district.value) {
            this.setHudStatus('Analyzing live mandi market…');
            this._watchResultAndSpeak('#marketKpis, #reportPanel');
            form.requestSubmit();
            return;
          }
        }
      }

      if (page === 'news') {
        if (params.category) {
          const chip = document.querySelector(`#newsChips .chip[data-cat="${params.category}"]`);
          chip?.click();
        }
        if (params.query) {
          const inp = document.getElementById('newsSearch');
          if (inp) {
            inp.value = params.query;
            inp.dispatchEvent(new Event('input', { bubbles: true }));
          }
        }
        setTimeout(() => { if (this.isAutoReadEnabled()) this.readCurrentPage(); }, 500);
        return;
      }

      if (spoken_response && this.isAutoReadEnabled()) {
        this.setHudStatus(spoken_response);
        await this.speak(spoken_response);
      }
    },

    _watchResultAndSpeak(selector) {
      const target = document.querySelector(selector.split(',')[0].trim());
      if (!target) return;
      let spokenDone = false;
      const checkReady = () => {
        if (spokenDone) return;
        if (target.querySelector('.loader')) return;
        const hasResultNode = target.querySelector('.result-hero, .stat, .table-wrap, .alert, .card');
        const txt = target.innerText?.trim() || '';
        if (hasResultNode || (txt.length > 15 && !/will appear here|analysing|loading|fetching|running/i.test(txt))) {
          spokenDone = true;
          obs.disconnect();
          setTimeout(async () => {
            if (SaaI18n.getLang() !== 'en') {
              await SaaI18n.translatePage(SaaI18n.getLang());
            }
            if (this.isAutoReadEnabled()) {
              const summary = target.innerText.replace(/\s+/g, ' ').trim().slice(0, 480);
              this.setHudStatus('Reading result aloud…');
              await this.speak(summary);
            }
          }, 300);
        }
      };
      const obs = new MutationObserver(checkReady);
      obs.observe(target, { childList: true, subtree: true, attributes: true });
      setTimeout(() => obs.disconnect(), 30000);
    },

    async runChatbotVoiceQuery(question) {
      if (!question) return;
      this.setHudStatus('Asking AgriBot…');
      try {
        const res = await API.askChatbot({ message: question, question, lang: SaaI18n.getLang() });
        const reply = res?.reply || res?.answer || res?.response || 'Done.';
        // Display in floating chat panel or page chat if present
        const pageInput = document.getElementById('pageChatText');
        const widgetPanel = document.getElementById('chatPanel');
        const widgetFab = document.getElementById('chatFab');
        if (pageInput && document.getElementById('pageLog')) {
          // Append directly via existing UI if on chatbot page
          const log = document.getElementById('pageLog');
          const u = document.createElement('div');
          u.className = 'msg user';
          u.textContent = question;
          const b = document.createElement('div');
          b.className = 'msg bot';
          b.textContent = reply;
          log.append(u, b);
          log.scrollTop = log.scrollHeight;
        } else if (widgetPanel && widgetFab) {
          if (!widgetPanel.classList.contains('is-open')) widgetFab.click();
          const log = document.getElementById('chatLog');
          if (log) {
            const u = document.createElement('div');
            u.className = 'msg user';
            u.textContent = question;
            const b = document.createElement('div');
            b.className = 'msg bot';
            b.textContent = reply;
            log.append(u, b);
            log.scrollTop = log.scrollHeight;
          }
        }
        this.setHudStatus('Speaking AgriBot reply…');
        await this.speak(reply);
      } catch (err) {
        this.setHudStatus(err.message || 'Could not reach AgriBot.');
      }
    },

    async readCurrentPage() {
      const main = document.getElementById('main') || document.body;
      const resultBox = main.querySelector('.result-hero, #cropResult, #fertResult, #diseaseResult, #soilResult, #reportPanel, #marketKpis, #newsGrid');
      let text = '';
      if (resultBox && resultBox.innerText.trim().length > 20 && !/will appear here/i.test(resultBox.innerText)) {
        text = resultBox.innerText;
      } else {
        const heading = main.querySelector('h1')?.innerText || document.title;
        const sub = main.querySelector('.page-head p, .hero p')?.innerText || '';
        text = `${heading}. ${sub}`;
      }
      const clean = text.replace(/\s+/g, ' ').trim().slice(0, 650);
      if (clean) {
        this.setHudStatus('Reading page aloud…');
        await this.speak(clean);
      }
    },

    consumePendingAction() {
      const raw = sessionStorage.getItem(this.PENDING_KEY);
      if (!raw) return;
      sessionStorage.removeItem(this.PENDING_KEY);
      try {
        const pending = JSON.parse(raw);
        if (Date.now() - (pending.ts || 0) > 20000) return;
        this.openHud();
        setTimeout(() => {
          this.performInPageAutomation(pending);
        }, 350);
      } catch {}
    },
  };

  window.SaaI18n = SaaI18n;
  window.SaaVoiceAgent = SaaVoiceAgent;

  document.addEventListener('DOMContentLoaded', () => {
    // Allow script.js DOMContentLoaded listeners to build navbar first
    setTimeout(async () => {
      SaaI18n.injectNavbarPicker();
      SaaVoiceAgent.injectUI();
      SaaI18n.observeDynamicChanges();
      await SaaI18n.loadServerLanguages();
      const savedLang = SaaI18n.getLang();
      if (savedLang && savedLang !== 'en') {
        await SaaI18n.setLang(savedLang, { speakConfirm: false });
      }
      SaaVoiceAgent.consumePendingAction();
    }, 60);
  });
})();

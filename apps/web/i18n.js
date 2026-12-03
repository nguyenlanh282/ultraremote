// Lightweight VI / EN localization helper for Ultra Remote Web Client.
(function () {
  const STORAGE_KEY = "ultraremote.lang";
  const listeners = new Set();

  function loadLang() {
    try {
      const saved = window.localStorage?.getItem(STORAGE_KEY);
      if (saved === "en" || saved === "vi") return saved;
    } catch (_) {}
    return "vi";
  }

  let currentLang = loadLang();

  function t(vi, en) {
    return currentLang === "en" ? en : vi;
  }

  function apply(root = document) {
    if (!root || typeof root.querySelectorAll !== "function") return;
    if (document.documentElement) {
      document.documentElement.lang = currentLang;
    }
    if (document.title !== undefined) {
      document.title = t(
        "Ultra Remote Web Client - Điều khiển máy tính từ xa trên trình duyệt",
        "Ultra Remote Web Client - Browser Remote Desktop Control"
      );
    }
    root.querySelectorAll("[data-i18n-vi]").forEach((el) => {
      const value = currentLang === "en" ? el.dataset.i18nEn : el.dataset.i18nVi;
      if (value !== undefined) el.textContent = value;
    });
    root.querySelectorAll("[data-i18n-placeholder-vi]").forEach((el) => {
      const value = currentLang === "en" ? el.dataset.i18nPlaceholderEn : el.dataset.i18nPlaceholderVi;
      if (value !== undefined) el.setAttribute("placeholder", value);
    });
    root.querySelectorAll("[data-i18n-aria-vi]").forEach((el) => {
      const value = currentLang === "en" ? el.dataset.i18nAriaEn : el.dataset.i18nAriaVi;
      if (value !== undefined) el.setAttribute("aria-label", value);
    });
    root.querySelectorAll("[data-i18n-title-vi]").forEach((el) => {
      const value = currentLang === "en" ? el.dataset.i18nTitleEn : el.dataset.i18nTitleVi;
      if (value !== undefined) el.setAttribute("title", value);
    });
    document.querySelectorAll("[data-lang-choice]").forEach((btn) => {
      const active = btn.dataset.langChoice === currentLang;
      btn.setAttribute("aria-pressed", String(active));
      btn.classList.toggle("is-active", active);
    });
  }

  function setLang(lang) {
    if (lang !== "vi" && lang !== "en") return;
    currentLang = lang;
    try {
      window.localStorage?.setItem(STORAGE_KEY, lang);
    } catch (_) {}
    apply(document);
    for (const fn of listeners) {
      try { fn(currentLang); } catch (_) {}
    }
  }

  function onChange(fn) {
    if (typeof fn === "function") listeners.add(fn);
    return () => listeners.delete(fn);
  }

  function bindSwitchers() {
    document.querySelectorAll("[data-lang-choice]").forEach((btn) => {
      if (btn.dataset.langBound) return;
      btn.dataset.langBound = "1";
      btn.addEventListener("click", () => setLang(btn.dataset.langChoice));
    });
    apply(document);
  }

  if (typeof document !== "undefined") {
    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", bindSwitchers);
    } else {
      bindSwitchers();
    }
  }

  window.UltraRemoteI18n = {
    getLang: () => currentLang,
    setLang,
    t,
    apply,
    onChange,
    bindSwitchers,
  };
})();

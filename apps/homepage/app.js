(() => {
  // 1. Mobile navigation toggle
  const menuBtn = document.getElementById("menu-toggle");
  const mobileNav = document.getElementById("mobile-nav");
  if (menuBtn && mobileNav) {
    menuBtn.addEventListener("click", () => {
      const open = mobileNav.hidden;
      mobileNav.hidden = !open;
      menuBtn.setAttribute("aria-expanded", String(open));
    });
    mobileNav.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", () => {
        mobileNav.hidden = true;
        menuBtn.setAttribute("aria-expanded", "false");
      });
    });
  }

  // 2. Quick-Connect Form -> redirects into Web Client with prefilled ?id=
  const quickForm = document.getElementById("quick-connect-form");
  const idInput = document.getElementById("quick-device-id");
  const hint = document.getElementById("quick-connect-hint");
  if (quickForm && idInput && hint) {
    idInput.addEventListener("input", () => {
      const digits = idInput.value.replace(/\D/g, "").slice(0, 9);
      idInput.value = digits.replace(/(\d{3})(?=\d)/g, "$1 ").trim();
      hint.classList.remove("is-error");
    });

    quickForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const digits = idInput.value.replace(/\D/g, "");
      if (digits.length !== 9) {
        hint.textContent = "Vui lòng nhập đủ 9 chữ số ID thiết bị từ xa (VD: 842 910 375).";
        hint.classList.add("is-error");
        idInput.focus();
        return;
      }
      window.location.href = `../web/index.html?id=${encodeURIComponent(digits)}`;
    });
  }

  // 3. Intro Video sound toggle & interactive chapter sync
  const video = document.getElementById("intro-video");
  const muteBtn = document.getElementById("video-mute-btn");
  const chapterBtns = Array.from(document.querySelectorAll(".chapter-btn"));

  if (video && muteBtn) {
    const syncMuteLabel = () => {
      muteBtn.textContent = video.muted ? "Bật tiếng" : "Tắt tiếng";
      muteBtn.setAttribute("aria-pressed", String(video.muted));
    };
    muteBtn.addEventListener("click", () => {
      video.muted = !video.muted;
      if (!video.muted && video.paused) {
        video.play().catch(() => {});
      }
      syncMuteLabel();
    });
    video.addEventListener("volumechange", syncMuteLabel);
    syncMuteLabel();
  }

  if (video && chapterBtns.length) {
    chapterBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        const sec = Number(btn.dataset.seek || 0);
        video.currentTime = sec;
        video.play().catch(() => {});
      });
    });

    video.addEventListener("timeupdate", () => {
      const t = video.currentTime;
      let activeIdx = 0;
      chapterBtns.forEach((btn, idx) => {
        if (t >= Number(btn.dataset.seek || 0) - 0.15) activeIdx = idx;
      });
      chapterBtns.forEach((btn, idx) => {
        btn.classList.toggle("is-active", idx === activeIdx);
      });
    });
  }

  // 4. Feature Architecture Tabs
  const tabBtns = Array.from(document.querySelectorAll(".tab-btn"));
  const tabPanels = Array.from(document.querySelectorAll(".tab-panel"));
  tabBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = btn.dataset.tab;
      tabBtns.forEach((b) => {
        const active = b.dataset.tab === target;
        b.classList.toggle("is-active", active);
        b.setAttribute("aria-selected", String(active));
      });
      tabPanels.forEach((panel) => {
        const active = panel.dataset.panel === target;
        panel.hidden = !active;
        panel.classList.toggle("is-active", active);
      });
    });
  });

  // 5. Copy-to-clipboard buttons
  document.querySelectorAll(".copy-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const text = btn.getAttribute("data-copy") || "";
      const original = btn.textContent;
      try {
        await navigator.clipboard.writeText(text);
        btn.textContent = "Đã sao chép!";
      } catch {
        btn.textContent = "Không thể sao chép";
      }
      setTimeout(() => {
        btn.textContent = original;
      }, 1800);
    });
  });
})();

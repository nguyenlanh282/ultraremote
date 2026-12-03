// Floating controls follow the shared Android/iOS session interaction.
(function () {
  const control = window.CrossDeskControl;
  const session = window.CrossDeskSession;
  const byId = (id) => document.getElementById(id);
  const orb = byId("panel-collapsed-bar");
  const panel = byId("connected-panel");
  const mouse = byId("virtual-mouse");
  const grip = byId("virtual-mouse-grip");
  const keyboard = byId("virtual-keyboard");
  const shield = byId("session-menu-shield");
  if (!orb || !panel || !shield || !control || !session) return;
  const clamp = (n, min, max) => Math.max(min, Math.min(n, Math.max(min, max)));
  const t = (vi, en) => window.UltraRemoteI18n ? window.UltraRemoteI18n.t(vi, en) : vi;
  const getPageTitle = (page) => ({
    main: t("Điều khiển từ xa", "Remote Control"),
    video: t("Cài đặt hình ảnh", "Video Settings"),
    network: t("Trạng thái mạng", "Network Status"),
    display: t("Màn hình & Khung hình", "Display & Frame"),
    files: t("Truyền tệp", "File Transfer"),
    clipboard: t("Bảng nhớ tạm", "Clipboard"),
    disconnect: t("Ngắt kết nối", "Disconnect"),
  }[page]);

  class SessionControls {
    constructor() {
      this.active = false;
      this.connected = false;
      this.videoReady = false;
      this.page = "main";
      this.orbPosition = null;
      this.keyboardPosition = null;
      this.mouseVisible = false;
      this.drag = null;
      this.suppressClick = false;
      this.fileRows = new Map();
      this.autoMatchedDisplayKey = null;
      this.bindEvents();
      this.renderDisplayControls();
      this.renderSettings(null);
      this.renderResolutions(null);
      this.setConnected(false);
      this.renderFiles(window.CrossDeskFiles);
      this.renderClipboard(window.CrossDeskClipboard);
      window.UltraRemoteI18n?.onChange(() => this.refreshLocalizedUI());
    }

    refreshLocalizedUI() {
      if (!panel.hidden) {
        const title = getPageTitle(this.page);
        if (title) byId("session-menu-title").textContent = title;
      }
      this.updateMouse();
      this.renderDisplayControls();
      this.renderSettings(window.CrossDeskVideoSettings);
      this.renderResolutions(window.CrossDeskDisplayResolutions);
      this.renderNetwork(window.CrossDeskStats);
      this.renderFiles(window.CrossDeskFiles);
      this.renderClipboard(window.CrossDeskClipboard);
    }

    // Fixed overlays use the visual viewport so browser chrome, zoom and safe
    // areas cannot leave their close buttons outside the usable screen.
    bounds() {
      const viewport = window.visualViewport;
      const style = getComputedStyle(byId("connected-overlay"));
      const inset = (side) => parseFloat(style.getPropertyValue(`--safe-${side}`)) || 0;
      const left = (viewport?.offsetLeft || 0) + inset("left") + 8;
      const top = (viewport?.offsetTop || 0) + inset("top") + 8;
      return { left, top,
        right: (viewport?.offsetLeft || 0) + (viewport?.width || innerWidth) - inset("right") - 8,
        bottom: (viewport?.offsetTop || 0) + (viewport?.height || innerHeight) - inset("bottom") - 8 };
    }

    place(element, x, y, bounds = this.bounds()) {
      const position = { x: clamp(x, bounds.left, bounds.right - element.offsetWidth),
        y: clamp(y, bounds.top, bounds.bottom - element.offsetHeight) };
      Object.assign(element.style, { left: `${position.x}px`, top: `${position.y}px`,
        right: "auto", bottom: "auto", transform: "none" });
      return position;
    }

    layout() {
      if (!this.active) return;
      const b = this.bounds(), width = b.right - b.left, height = b.bottom - b.top;
      const pos = this.orbPosition || { x: b.right - 58, y: b.top + 9 };
      this.orbPosition = this.place(orb, pos.x, pos.y, b);
      const rect = orb.getBoundingClientRect();
      const landscape = height < 400 && width >= 400;
      panel.classList.toggle("session-landscape", landscape);
      panel.style.width = `${Math.min(width, landscape ? 380 : Math.max(296, Math.min(352, width - 120)))}px`;
      panel.style.maxHeight = `${height}px`;
      if (!panel.hidden) {
        const leftSide = rect.left + rect.width / 2 > (b.left + b.right) / 2;
        this.place(panel, leftSide ? rect.left - panel.offsetWidth - 12 : rect.right + 12,
          rect.top + rect.height / 2 - panel.offsetHeight / 2, b);
      }
      keyboard.style.width = `${Math.min(800, width)}px`;
      keyboard.style.maxHeight = `${height}px`;
      keyboard.style.setProperty("--keyboard-height", `${height}px`);
      if (keyboard.style.display !== "none") {
        const kp = this.keyboardPosition || { x: b.left + (width - keyboard.offsetWidth) / 2,
          y: b.bottom - keyboard.offsetHeight };
        this.keyboardPosition = this.place(keyboard, kp.x, kp.y, b);
      }
      control.virtualMouse.layout(mouse.style.display === "none" ? null : b);
      control.applyDisplayLayout();
      control.constrainViewport();
    }

    start() {
      this.active = true;
      this.videoReady = false;
      // Only auto-show floating virtual mouse on touch/mobile devices so desktop
      // users enjoy unobstructed direct mouse movement and clicking.
      this.mouseVisible = !!control.state.isMobile;
      this.autoMatchedDisplayKey = null;
      control.virtualMouse.target = null;
      this.orbPosition = null;
      this.keyboardPosition = null;
      control.hideVirtualKeyboard();
      control.applyDisplayLayout();
      this.renderDisplayControls();
      this.close();
    }

    stop() {
      this.filePickerSession = null;
      this.autoMatchedDisplayKey = null;
      window.CrossDeskFileManager?.hide();
      this.endDrag(null, true);
      this.close();
      this.active = false;
      this.videoReady = false;
      this.mouseVisible = false;
      this.setConnected(false);
      control.hideVirtualKeyboard();
      control.cancelLocalInput();
      this.updateMouse();
    }

    setConnected(connected) {
      this.connected = connected;
      panel.querySelectorAll("[data-needs-connection]").forEach(button => button.disabled = !connected);
      if (!connected) {
        control.cancelLocalInput();
        control.hideVirtualKeyboard();
      }
      this.updateMouse();
      this.renderDisplayControls();
      this.renderResolutions(window.CrossDeskDisplayResolutions);
    }

    setVideoReady() {
      if (!this.active) return;
      this.videoReady = true;
      control.applyDisplayLayout();
      this.updateMouse();
    }

    isFullscreen() {
      return !!(document.fullscreenElement || document.webkitFullscreenElement);
    }

    async toggleFullscreen() {
      try {
        if (this.isFullscreen()) {
          await (document.exitFullscreen?.() || document.webkitExitFullscreen?.());
        } else {
          const el = document.documentElement;
          await (el.requestFullscreen?.() || el.webkitRequestFullscreen?.());
        }
      } catch (err) {
        control.showPointerLockToast(
          t("Trình duyệt không cho phép chuyển toàn màn hình", "Browser blocked fullscreen mode"),
          2200
        );
      }
      this.renderDisplayControls();
      setTimeout(() => {
        control.applyDisplayLayout();
        this.layout();
      }, 120);
    }

    triggerAutoFitResolution(force = false) {
      const resolutions = window.CrossDeskDisplayResolutions;
      const raw = byId("display-id")?.value;
      if (!resolutions?.ready || resolutions.pending || raw === "" || raw == null) return false;
      const display = resolutions.display(Number(raw));
      if (!display?.modes?.length) return false;
      const best = control.findBestMatchingMode(display.modes);
      if (!best) return false;
      if (!force && best.width === display.width && best.height === display.height) return false;
      this.autoMatchedDisplayKey = `${display.display_id}:${display.display_key}`;
      return session.requestDisplayResolution(resolutions, display.display_id, display.display_key, best);
    }

    renderDisplayControls() {
      const mode = control.state.displayFitMode || "auto-fit";
      const pct = Math.round((control.state.frameScale || 1) * 100);
      panel.querySelectorAll("[data-display-fit]").forEach((btn) => {
        btn.setAttribute("aria-pressed", String(btn.dataset.displayFit === mode));
      });
      const slider = byId("display-frame-scale");
      if (slider && Number(slider.value) !== pct) slider.value = String(pct);
      const scaleLabel = byId("display-frame-scale-value");
      if (scaleLabel) scaleLabel.textContent = `${pct}%`;
      const autoMatchBtn = byId("display-auto-match");
      if (autoMatchBtn) {
        autoMatchBtn.setAttribute("aria-checked", String(!!control.state.autoMatchResolution));
      }
      const fs = this.isFullscreen();
      const fsLabel = byId("session-fullscreen-label");
      if (fsLabel) fsLabel.textContent = fs ? t("Thoát toàn màn", "Exit Fullscreen") : t("Toàn màn hình", "Fullscreen");
      const fsTile = byId("session-fullscreen");
      if (fsTile) fsTile.setAttribute("aria-pressed", String(fs));
      const fsBtn = byId("display-fullscreen-btn");
      if (fsBtn) fsBtn.textContent = fs ? t("Thoát toàn màn hình", "Exit Fullscreen") : t("Toàn màn hình", "Fullscreen");
    }

    showPage(page) {
      const title = getPageTitle(page);
      if (!title) return;
      // Match the desktop capability fallback: absent/false means the original
      // file picker and file channels, without opening directory RPC access.
      if (page === "files" && window.CrossDeskFiles?.browser?.supported === true) {
        this.close();
        window.CrossDeskFileManager?.open(window.CrossDeskFiles);
        return;
      }
      control.cancelLocalInput();
      control.lockedPanel.closeMenu();
      this.page = page;
      panel.dataset.page = page;
      panel.hidden = false;
      shield.hidden = false;
      orb.setAttribute("aria-expanded", "true");
      byId("session-menu-title").textContent = title;
      byId("session-menu-back").hidden = page === "main" || page === "disconnect";
      byId("disconnect-connected").hidden = page === "disconnect" || page === "clipboard";
      panel.querySelectorAll("[data-session-page]").forEach(el => el.hidden = el.dataset.sessionPage !== page);
      if (page === "disconnect") control.hideVirtualKeyboard();
      if (page === "files" || page === "clipboard") {
        // Native pickers and editable text need the browser's regular pointer.
        if (document.pointerLockElement) document.exitPointerLock?.();
      }
      this.updateMouse();
      this.renderDisplayControls();
      this.renderSettings(window.CrossDeskVideoSettings);
      this.renderResolutions(window.CrossDeskDisplayResolutions);
      this.renderNetwork(window.CrossDeskStats);
      this.renderFiles(window.CrossDeskFiles);
      this.renderClipboard(window.CrossDeskClipboard);
      (page === "disconnect" ? byId("session-disconnect-cancel") : byId("session-menu-close")).focus({ preventScroll: true });
    }

    close() {
      control.lockedPanel.closeMenu();
      panel.hidden = true;
      shield.hidden = true;
      orb.setAttribute("aria-expanded", "false");
      this.page = "main";
      panel.dataset.page = "main";
      this.fileRows.clear();
      byId("file-transfer-list").replaceChildren();
      this.updateMouse();
      if (panel.contains(document.activeElement)) orb.focus({ preventScroll: true });
    }

    updateMouse() {
      const visible = this.active && this.connected && this.videoReady && this.mouseVisible;
      if (!visible && this.drag?.target === mouse) this.endDrag(null, true);
      mouse.style.display = visible ? "flex" : "none";
      if (!this.active) control.virtualMouse.layout(null);
      byId("session-mouse-label").textContent = this.mouseVisible
        ? t("Ẩn chuột ảo", "Hide Virtual")
        : t("Chuột ảo", "Virtual Mouse");
      byId("session-mouse").setAttribute("aria-pressed", String(this.mouseVisible));
      byId("session-mouse-mode-label").textContent = control.state.mobileControlMode === "relative"
        ? t("Khóa chuột", "Pointer Lock")
        : t("Chuột trực tiếp", "Direct Mouse");
      this.layout();
    }

    renderClipboard(clipboard) {
      const ready = clipboard?.ready;
      const state = byId("clipboard-state");
      state.hidden = !!ready;
      state.textContent = ready ? "" : clipboard?.state === "unsupported"
        ? t("Máy từ xa không hỗ trợ đồng bộ bảng nhớ tạm, vẫn có thể điều khiển bình thường", "Remote device does not support clipboard sync; remote control still works normally.")
        : clipboard?.closed ? t("Kết nối đã ngắt", "Disconnected") : t("Đang kết nối…", "Connecting…");
      byId("clipboard-automatic").disabled = !ready;
      byId("clipboard-automatic").setAttribute("aria-checked", String(!!ready && !!clipboard?.automatic));
      byId("clipboard-permissions").hidden = !ready;
      byId("clipboard-permissions").textContent = !ready ? "" : clipboard?.automatic
        ? (!clipboard.readGranted || !clipboard.writeGranted)
          ? t("Quyền bị hạn chế, có thể gửi hoặc sao chép thủ công", "Browser permission limited; use manual send or copy below.")
          : t("Tự động đồng bộ văn bản sao chép trên trang này", "Automatically syncing copied text on this page")
        : t("Khi bật, văn bản sao chép sẽ tự đồng bộ trên trang này", "When enabled, copied text syncs automatically on this page");
      byId("clipboard-send-local").disabled = !ready || !!clipboard.pending;
      byId("clipboard-send-text").disabled = !ready || !!clipboard.pending;
      byId("clipboard-copy-remote").disabled = !ready || !clipboard.remoteText;
      const remote = byId("clipboard-remote"), text = clipboard?.remoteText || "";
      if (remote.value !== text) remote.value = text;
      if (clipboard?.closed || this.clipboardSession !== clipboard) {
        byId("clipboard-local").value = "";
        byId("clipboard-manual").open = false;
      }
      this.clipboardSession = clipboard;
      byId("clipboard-feedback").textContent = clipboard?.status || "";
      if (this.page === "clipboard") this.layout();
    }

    showClipboardManual(field) {
      byId("clipboard-manual").open = true;
      this.layout();
      if (this.page === "clipboard" && !panel.hidden)
        byId(field === "receive" ? "clipboard-remote" : "clipboard-local").focus();
    }

    renderSettings(state) {
      const selection = state?.selection || session.defaultVideoSettings;
      const frameRates = state?.frameRates || [30, 60];
      panel.querySelectorAll("[data-setting]").forEach(button => {
        const value = Number(button.dataset.value);
        button.hidden = button.dataset.setting === "frame_rate" && !frameRates.includes(value);
        button.disabled = button.hidden || !state?.supported;
        button.setAttribute("aria-pressed", String(selection[button.dataset.setting] === value));
      });
      const failed = ["failed", "rejected", "timeout"].includes(state?.status);
      byId("video-settings-feedback").textContent = !state?.supported
        ? t("Có thể điều chỉnh sau khi kết nối (cần máy từ xa hỗ trợ).", "Available after connecting (requires host support).")
        : failed ? t("Điều chỉnh thất bại, vui lòng thử lại.", "Failed to apply settings, please retry.")
        : state.status === "pending" ? t("Đang áp dụng…", "Applying…") : "";
      byId("video-settings-retry").hidden = !failed || !state?.supported;
      this.layout();
    }

    renderResolutions(resolutions) {
      const select = byId("display-resolution"), raw = byId("display-id").value;
      const display = raw === "" ? null : resolutions?.display(Number(raw));
      const lang = window.UltraRemoteI18n?.getLang() || "vi";
      const signature = JSON.stringify([display || null, !!resolutions?.ready, !!resolutions?.pending, lang]);
      if (this.resolutionContext?.owner !== resolutions || this.resolutionSignature !== signature) {
        // Invalidate pointer-lock menus whose display/mode snapshot has changed.
        if (control.lockedPanel.menu?.select === select) control.lockedPanel.closeMenu();
        this.resolutionSignature = signature;
        this.resolutionContext = { owner: resolutions, displayId: display?.display_id, displayKey: display?.display_key };
        select.replaceChildren();
        const label = mode => `${mode.width} × ${mode.height}`;
        if (display) {
          const modes = display.modes.filter((mode, index, all) => all.findIndex(other =>
            mode.width === other.width && mode.height === other.height) === index);
          if (!modes.some(mode => mode.width === display.width && mode.height === display.height)) modes.unshift(display);
          for (const mode of modes) {
            const option = document.createElement("option");
            option.value = `${mode.width}x${mode.height}`;
            option.textContent = label(mode) + (mode.width === display.width && mode.height === display.height ? t(" (Hiện tại)", " (Current)") : "");
            option.disabled = !display.modes.some(value => value.width === mode.width && value.height === mode.height);
            select.appendChild(option);
          }
          select.value = `${display.width}x${display.height}`;
        } else {
          const option = document.createElement("option");
          option.textContent = resolutions?.state.status === "waiting" || !resolutions
            ? t("Đang chờ thông tin máy từ xa…", "Waiting for remote info…")
            : t("Thiết bị không hỗ trợ", "Not supported by remote device");
          option.value = ""; select.appendChild(option);
        }
      }
      if (display) {
        select.value = `${display.width}x${display.height}`;
        const key = `${display.display_id}:${display.display_key}`;
        if (this.connected && resolutions?.ready && !resolutions.pending &&
            control.state.displayFitMode === "auto-fit" && control.state.autoMatchResolution &&
            this.autoMatchedDisplayKey !== key) {
          this.autoMatchedDisplayKey = key;
          this.triggerAutoFitResolution(false);
        }
      }
      select.disabled = !this.connected || !resolutions?.ready || !display?.modes.length || resolutions.pending;
      select.setAttribute("aria-busy", String(!!resolutions?.pending));
      const status = resolutions?.state.status;
      byId("display-resolution-feedback").textContent = !resolutions?.ready ? t("Có thể điều chỉnh sau khi kết nối.", "Available after connecting.")
        : resolutions.pending ? t("Đang chờ máy tính xác nhận…", "Waiting for remote confirmation…")
        : ["failed", "timeout"].includes(status) ? t("Điều chỉnh thất bại, vui lòng chọn lại độ phân giải và thử lại.", "Failed to change resolution, please select again and retry.")
        : !display || !display.modes.length ? t("Máy từ xa không cung cấp độ phân giải khả dụng cho màn hình này.", "No switchable resolutions reported for this display.")
        : resolutions.state.storageFailed ? t("Đã áp dụng độ phân giải, nhưng trình duyệt không thể lưu cài đặt này.", "Resolution applied, but browser storage is unavailable.") : "";
      this.layout();
    }

    renderNetwork(stats) {
      if (panel.hidden || this.page !== "network") return;
      const finite = (value, suffix) => Number.isFinite(value) ? `${Math.round(value)}${suffix}` : "—";
      const values = {
        resolution: stats?.width && stats.height ? `${stats.width} × ${stats.height}` : "—",
        fps: finite(stats?.fps, " fps"),
        bitrate: Number.isFinite(stats?.received_bps) ? `${(stats.received_bps / 1000000).toFixed(2)} Mbps` : "—",
        loss: stats?.packets > 0 ? `${(stats.lost / stats.packets * 100).toFixed(1)}%` : "—",
        rtt: finite(stats?.rtt_ms, " ms"), buffer: finite(stats?.jitter_ms, " ms"),
        decode: finite(stats?.decode_ms, " ms"),
        route: stats?.route === "relay" ? `${t("Chuyển tiếp", "Relay")}${stats.protocol ? " / " + stats.protocol.toUpperCase() : ""}`
          : stats?.route === "direct" ? t("Trực tiếp", "Direct") : "—",
      };
      for (const [key, value] of Object.entries(values)) byId(`network-${key}`).textContent = value;
      this.layout();
    }

    renderFiles(files) {
      const busy = (files?.items || []).filter(item => ["queued", "sending", "receiving", "saving"].includes(item.status)).length;
      byId("session-files-label").textContent = busy
        ? `${t("Truyền tệp", "Files")} (${busy})`
        : t("Truyền tệp", "Files");
      orb.classList.remove("has-file-updates");
      orb.setAttribute("aria-label", t("Menu điều khiển từ xa", "Remote control menu"));
      if (panel.hidden || this.page !== "files") {
        this.fileRows.clear();
        byId("file-transfer-list").replaceChildren();
        return;
      }
      this.renderLegacyFiles(files);
    }

    renderLegacyFiles(files) {
      const format = bytes => bytes < 1024 ? `${bytes} B` : bytes < 1024 * 1024
        ? `${(bytes / 1024).toFixed(1)} KiB` : bytes < 1024 * 1024 * 1024
        ? `${(bytes / (1024 * 1024)).toFixed(1)} MiB` : `${(bytes / (1024 * 1024 * 1024)).toFixed(1)} GiB`;
      const labels = {
        queued: t("Đang chờ", "Queued"),
        sending: t("Đang gửi", "Sending"),
        receiving: t("Đang nhận", "Receiving"),
        saving: t("Đang lưu", "Saving"),
        completed: t("Hoàn tất", "Completed"),
        cancelled: t("Đã hủy", "Cancelled"),
        failed: t("Thất bại", "Failed"),
      };
      const items = files?.items || [], list = byId("file-transfer-list");
      byId("file-transfer-select").disabled = !files?.ready;
      byId("file-transfer-storage").textContent = !files || files.canWriteFiles
        ? t("Tệp nhận về sẽ lưu trực tiếp vào thư mục tải xuống của trình duyệt theo cài đặt mặc định.", "Received files save directly to your browser's default downloads folder.")
        : t("Trang này không thể nhận luồng trực tiếp, vui lòng mở qua HTTPS hoặc localhost bằng trình duyệt hỗ trợ Service Worker; vẫn có thể gửi tệp.", "Direct file downloads require HTTPS or localhost with Service Worker support; sending still works.");
      byId("file-transfer-status").hidden = !!files?.ready;
      byId("file-transfer-status").textContent = files?.ready ? ""
        : files?.state === "unsupported" ? t("Máy từ xa chưa hỗ trợ truyền tệp với trình duyệt Web, vui lòng nâng cấp ứng dụng máy từ xa.", "Remote host does not support Web file transfer yet. Please update the remote app.")
        : files?.state === "closed" ? t("Kênh truyền tệp đã ngắt, vui lòng kết nối lại.", "File transfer channel closed. Please reconnect.")
        : t("Đang chờ kênh truyền tệp…", "Waiting for file transfer channel…");
      byId("file-transfer-feedback").textContent = files?.error || "";
      byId("file-transfer-empty").hidden = items.length > 0;
      for (const [item, row] of this.fileRows) if (!items.includes(item)) {
        row.element.remove();
        this.fileRows.delete(item);
      }
      for (const item of items) {
        let row = this.fileRows.get(item);
        if (!row) {
          const element = document.createElement("li");
          element.className = "file-transfer-item";
          const header = document.createElement("div");
          header.className = "file-transfer-header";
          const name = document.createElement("strong"), detail = document.createElement("p");
          name.textContent = item.name;
          name.title = item.name;
          const progress = document.createElement("progress");
          progress.max = 1;
          progress.setAttribute("aria-label", `${t("Tiến độ truyền", "Transfer progress")} ${item.name}`);
          const actions = document.createElement("div");
          actions.className = "file-transfer-actions";
          const cancel = document.createElement("button"), remove = document.createElement("button");
          cancel.type = remove.type = "button";
          cancel.textContent = t("Hủy", "Cancel");
          cancel.setAttribute("aria-label", `${t("Hủy", "Cancel")} ${item.name}`);
          remove.className = "file-transfer-remove";
          remove.textContent = "×";
          remove.setAttribute("aria-label", `${t("Xóa lịch sử", "Remove history")} ${item.name}`);
          remove.title = t("Xóa", "Remove");
          cancel.addEventListener("click", () => files.cancel(item));
          remove.addEventListener("click", () => files.remove(item));
          header.append(name, remove);
          actions.append(cancel);
          element.append(header, detail, progress, actions);
          list.append(element);
          row = { element, detail, progress, actions, cancel, remove };
          this.fileRows.set(item, row);
        }
        const running = ["queued", "sending", "receiving", "saving"].includes(item.status);
        row.detail.textContent = `${item.direction === "send" ? t("Gửi", "Send") : t("Nhận", "Receive")} · ${labels[item.status]} · ${format(item.bytes)} / ${format(item.total)}${item.detail ? " · " + item.detail : ""}`;
        row.progress.value = item.status === "completed" ? 1 : item.total ? item.bytes / item.total : 0;
        row.actions.hidden = !running;
        row.cancel.hidden = !running;
        row.remove.hidden = running;
      }
      this.layout();
    }

    beginDrag(event, target) {
      if (event.target.closest("#keyboard-close") || (event.button !== undefined && event.button !== 0) || this.drag) return;
      const touch = event.touches?.[0];
      if (event.touches && event.touches.length !== 1) return;
      const point = touch || event, rect = target.getBoundingClientRect();
      if (touch) event.preventDefault();
      control.cancelLocalInput();
      control.setDraggingPanel(true);
      this.drag = { target, touchId: touch?.identifier, x: point.clientX, y: point.clientY,
        left: rect.left, top: rect.top, moved: false };
      this.suppressClick = false;
    }

    moveDrag(event) {
      const drag = this.drag;
      if (!drag) return;
      const point = drag.touchId === undefined ? event : Array.from(event.touches || []).find(t => t.identifier === drag.touchId);
      if (!point || !Number.isFinite(point.clientX)) return;
      const dx = point.clientX - drag.x, dy = point.clientY - drag.y;
      if (!drag.moved && Math.hypot(dx, dy) < 4) return;
      event.preventDefault();
      drag.moved = true;
      if (drag.target === mouse) {
        control.virtualMouse.moveBy(dx, dy, true);
        drag.x = point.clientX;
        drag.y = point.clientY;
        return;
      }
      if (drag.target === orb) this.close();
      const position = this.place(drag.target, drag.left + dx, drag.top + dy);
      if (drag.target === orb) this.orbPosition = position;
      else this.keyboardPosition = position;
      this.layout();
    }

    endDrag(event, cancelled = false) {
      const drag = this.drag;
      if (!drag) return;
      if (event && !event.changedTouches && (drag.touchId !== undefined || event.button !== 0)) return;
      if (event?.changedTouches && !Array.from(event.changedTouches).some(t => t.identifier === drag.touchId)) return;
      this.drag = null;
      control.setDraggingPanel(false);
      this.suppressClick = drag.target === orb && (drag.moved || cancelled);
      if (drag.touchId !== undefined && !drag.moved && !cancelled && drag.target === orb) {
        this.toggle();
        this.suppressClick = true;
      }
    }

    toggle() {
      if (panel.hidden) this.showPage("main");
      else this.close();
    }

    bindEvents() {
      orb.addEventListener("click", () => {
        if (this.suppressClick) { this.suppressClick = false; return; }
        this.toggle();
      });
      for (const [target, draggable] of [[orb, orb], [byId("keyboard-header"), keyboard], [grip, mouse]]) {
        target.addEventListener("mousedown", event => this.beginDrag(event, draggable));
        target.addEventListener("touchstart", event => this.beginDrag(event, draggable), { passive: false });
      }
      grip.addEventListener("keydown", event => {
        const steps = { ArrowLeft: [-8, 0], ArrowRight: [8, 0], ArrowUp: [0, -8], ArrowDown: [0, 8] };
        const step = steps[event.key];
        if (!step) return;
        event.preventDefault();
        control.virtualMouse.moveBy(...step);
      });
      document.addEventListener("mousemove", event => this.moveDrag(event));
      document.addEventListener("touchmove", event => this.moveDrag(event), { passive: false });
      document.addEventListener("mouseup", event => this.endDrag(event, event.crossdeskPointerCancelled));
      document.addEventListener("touchend", event => this.endDrag(event));
      document.addEventListener("touchcancel", event => this.endDrag(event, true));
      document.addEventListener("pointercancel", event => {
        if (event.pointerType !== "touch" && this.drag?.touchId === undefined) this.endDrag(null, true);
      });
      window.addEventListener("blur", () => { this.endDrag(null, true); control.cancelLocalInput(); });
      document.addEventListener("visibilitychange", () => {
        if (document.hidden) { this.endDrag(null, true); control.cancelLocalInput(); }
      });
      document.addEventListener("fullscreenchange", () => {
        this.renderDisplayControls();
        control.applyDisplayLayout();
        this.layout();
      });
      document.addEventListener("webkitfullscreenchange", () => {
        this.renderDisplayControls();
        control.applyDisplayLayout();
        this.layout();
      });
      window.addEventListener("resize", () => this.layout());
      window.visualViewport?.addEventListener("resize", () => this.layout());
      window.visualViewport?.addEventListener("scroll", () => this.layout());
      shield.addEventListener("click", () => this.close());
      byId("session-menu-close").addEventListener("click", () => this.close());
      byId("session-menu-back").addEventListener("click", () => this.showPage("main"));
      byId("clipboard-manual").addEventListener("toggle", () => this.layout());
      byId("clipboard-automatic").addEventListener("click", () => void window.CrossDeskClipboard?.toggleAutomatic());
      byId("clipboard-send-local").addEventListener("click", () => void window.CrossDeskClipboard?.sendLocal());
      byId("clipboard-copy-remote").addEventListener("click", () => void window.CrossDeskClipboard?.writeRemote());
      byId("clipboard-send-text").addEventListener("click", async () => {
        const clipboard = window.CrossDeskClipboard;
        if (!clipboard?.ready) return;
        try {
          await clipboard.sendText(byId("clipboard-local").value);
          clipboard.feedback(t("Đã gửi sang máy từ xa", "Sent to remote"), { transient: true });
        } catch (error) { clipboard.feedback(error.message); }
      });
      byId("file-transfer-select").addEventListener("click", () => {
        if (!window.CrossDeskFiles?.ready) return;
        control.cancelLocalInput();
        this.filePickerSession = window.CrossDeskFiles;
        byId("file-transfer-input").click();
      });
      byId("file-transfer-input").addEventListener("cancel", () => { this.filePickerSession = null; });
      byId("file-transfer-input").addEventListener("change", event => {
        const files = this.filePickerSession;
        this.filePickerSession = null;
        try {
          if (files === window.CrossDeskFiles && files?.ready && event.target.files?.length)
            files.enqueue(Array.from(event.target.files));
        } catch (error) { files.error = error.message; files.notify(true); }
        finally { event.target.value = ""; }
      });
      panel.querySelectorAll("[data-page]").forEach(button => button.addEventListener("click", () => this.showPage(button.dataset.page)));
      panel.querySelectorAll("[data-setting]").forEach(button => button.addEventListener("click", () => {
        const settings = window.CrossDeskVideoSettings;
        if (!settings?.supported) return;
        session.requestVideoSettings({ ...settings.selection, [button.dataset.setting]: Number(button.dataset.value) });
      }));
      byId("video-settings-retry").addEventListener("click", () => {
        const values = window.CrossDeskVideoSettings?.requested;
        if (values) session.requestVideoSettings(values);
      });
      byId("display-resolution").addEventListener("change", event => {
        const context = this.resolutionContext;
        const [width, height] = event.target.value.split("x").map(Number);
        if (context) session.requestDisplayResolution(context.owner, context.displayId, context.displayKey, { width, height });
        this.renderResolutions(window.CrossDeskDisplayResolutions);
      });
      // Display fit & frame scale controls
      panel.querySelectorAll("[data-display-fit]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const mode = btn.dataset.displayFit;
          control.setDisplayFitMode(mode);
          if (mode === "auto-fit" && control.state.autoMatchResolution) {
            this.triggerAutoFitResolution(false);
          }
          this.renderDisplayControls();
          this.layout();
        });
      });
      const frameSlider = byId("display-frame-scale");
      frameSlider?.addEventListener("input", () => {
        const val = Number(frameSlider.value) / 100;
        control.setFrameScale(val);
        this.renderDisplayControls();
      });
      byId("display-scale-dec")?.addEventListener("click", () => {
        control.setFrameScale((control.state.frameScale || 1) - 0.1);
        this.renderDisplayControls();
      });
      byId("display-scale-reset")?.addEventListener("click", () => {
        control.setFrameScale(1.0);
        control.setDisplayFitMode("auto-fit");
        this.renderDisplayControls();
      });
      byId("display-scale-inc")?.addEventListener("click", () => {
        control.setFrameScale((control.state.frameScale || 1) + 0.1);
        this.renderDisplayControls();
      });
      byId("display-auto-match")?.addEventListener("click", () => {
        control.setAutoMatchResolution(!control.state.autoMatchResolution);
        if (control.state.autoMatchResolution && control.state.displayFitMode === "auto-fit") {
          this.triggerAutoFitResolution(false);
        }
        this.renderDisplayControls();
      });
      byId("display-fit-now")?.addEventListener("click", () => {
        control.setDisplayFitMode("auto-fit");
        control.setFrameScale(1.0);
        control.setDisplayFitMode("auto-fit");
        const matched = this.triggerAutoFitResolution(true);
        this.renderDisplayControls();
        control.showPointerLockToast(
          matched
            ? t("Đã gửi yêu cầu khớp độ phân giải toàn màn hình", "Matching remote resolution to screen…")
            : t("Đã căn chỉnh khung hình Auto-Fit toàn màn hình", "Screen set to Auto-Fit"),
          2000
        );
      });
      byId("session-fullscreen")?.addEventListener("click", () => {
        this.close();
        void this.toggleFullscreen();
      });
      byId("display-fullscreen-btn")?.addEventListener("click", () => {
        void this.toggleFullscreen();
      });
      byId("session-keyboard").addEventListener("click", () => {
        this.close(); control.toggleVirtualKeyboard();
      });
      byId("session-mouse").addEventListener("click", () => {
        control.cancelLocalInput(); this.mouseVisible = !this.mouseVisible; this.close();
      });
      byId("session-mouse-mode").addEventListener("click", () => {
        const mode = control.state.mobileControlMode === "relative" ? "absolute" : "relative";
        control.setMouseMode(mode);
        this.updateMouse();
        control.showPointerLockToast(
          mode === "absolute"
            ? t("Chuột trực tiếp: di chuyển và click ngay trên màn hình", "Direct Mouse: move and click directly on screen")
            : t("Khóa chuột: click màn hình để khóa con trỏ (Esc để thoát)", "Pointer Lock: click screen to lock pointer (Esc to exit)"),
          2400
        );
      });
      byId("session-disconnect-cancel").addEventListener("click", () => this.showPage("main"));
      byId("session-disconnect-confirm").addEventListener("click", () => session.disconnect());
      document.addEventListener("keydown", event => {
        if (panel.hidden || !this.active) return;
        if (event.key === "Escape") {
          event.preventDefault();
          this.page === "main" ? this.close() : this.showPage("main");
        } else if (event.key === "Tab") {
          const buttons = [...panel.querySelectorAll("button:not(:disabled), select:not(:disabled), textarea:not(:disabled), input:not(:disabled), summary, a[href]")]
            .filter(el => el.getClientRects().length && (el.tagName === "SUMMARY" || !el.closest("details:not([open])")));
          const i = buttons.indexOf(document.activeElement), next = (i + (event.shiftKey ? -1 : 1) + buttons.length) % buttons.length;
          event.preventDefault(); buttons[next]?.focus();
        }
      });
    }
  }
  window.CrossDeskSessionControls = new SessionControls();
})();

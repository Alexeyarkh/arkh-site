/* Service and project pages: the cards are in the HTML (for search engines),
   this adds hover previews, the player modal and the Telegram links. */
(() => {
  const S = window.SITE || {};
  const $ = (s, c = document) => c.querySelector(s);
  const $$ = (s, c = document) => [...c.querySelectorAll(s)];
  const canHover = matchMedia("(hover: hover)").matches;

  $$(".js-tg").forEach(a => { a.href = S.TELEGRAM_URL || "#"; a.target = "_blank"; a.rel = "noopener"; });
  $$(".js-year").forEach(el => (el.textContent = new Date().getFullYear()));
  // project page player: open quieter — the reels are mixed loud
  const caseVideo = $(".case__player video");
  if (caseVideo) caseVideo.volume = .3;

  const stillViewer = $("#stillViewer");
  if (stillViewer && typeof stillViewer.showModal === "function") {
    const stills = $$("[data-case-still]");
    const fullFrame = document.createElement("img");
    $(".still-viewer__media", stillViewer).append(fullFrame);
    const caption = $("[data-still-caption]", stillViewer);
    let current = 0;
    let opener;

    function showStill(index) {
      current = (index + stills.length) % stills.length;
      const link = stills[current];
      fullFrame.alt = $("img", link).alt;
      fullFrame.src = link.href;
      caption.textContent = `${current + 1} / ${stills.length} · ${fullFrame.alt}`;
    }

    stills.forEach((link, index) => link.addEventListener("click", event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      opener = link;
      caseVideo?.pause();
      showStill(index);
      stillViewer.showModal();
    }));
    $$("[data-still-step]", stillViewer).forEach(button => button.addEventListener("click", () => {
      showStill(current + Number(button.dataset.stillStep));
    }));
    stillViewer.addEventListener("keydown", event => {
      if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
      event.preventDefault();
      showStill(current + (event.key === "ArrowRight" ? 1 : -1));
    });
    stillViewer.addEventListener("close", () => opener?.focus({ preventScroll: true }));
  }

  const modal = $("#modal");
  const works = S.WORKS || [];
  $$(".svc-grid .work").forEach(el => {
    const w = works.find(x => x.page === el.dataset.page);
    if (!w || !modal) return;
    const vid = $("video", el);
    if (canHover) {
      el.addEventListener("mouseenter", () => { vid.preload = "auto"; vid.play().catch(() => {}); });
      el.addEventListener("mouseleave", () => vid.pause());
    }
    el.addEventListener("click", e => { if (!e.target.closest("a")) { e.preventDefault(); openModal(w, el); } });
    el.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); openModal(w, el); } });
  });
  if (!modal) return;

  /* ---------- Player ---------- */
  const player = $(".modal__player", modal);
  let lastFocus = null;
  function openModal(w, trigger) {
    lastFocus = trigger;
    player.classList.toggle("modal__player--vertical", w.ratio === "vertical");
    player.innerHTML = `<video src="${w.video}" poster="${w.poster || ""}" controls autoplay playsinline></video>`;
    $(".modal__cat", modal).textContent = w.client || "";
    $(".modal__title", modal).textContent = w.title;
    $(".modal__task", modal).textContent = w.task || "";
    $(".modal__more", modal).href = w.page || "#";
    $("video", player).volume = .3;
    modal.classList.add("is-open"); modal.setAttribute("aria-hidden", "false");
    document.documentElement.style.overflow = "hidden";
    setTimeout(() => $(".modal__close", modal).focus(), 50);
  }
  function closeModal() {
    modal.classList.remove("is-open"); modal.setAttribute("aria-hidden", "true");
    const v = $("video", player); v && v.pause();
    setTimeout(() => (player.innerHTML = ""), 500);
    document.documentElement.style.overflow = "";
    lastFocus && lastFocus.focus();
  }
  $$("[data-close]", modal).forEach(b => b.addEventListener("click", closeModal));
  addEventListener("keydown", e => { if (e.key === "Escape" && modal.classList.contains("is-open")) closeModal(); });
})();

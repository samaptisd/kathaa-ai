document.addEventListener("DOMContentLoaded", function () {
  const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const toggle = document.querySelector("[data-nav-toggle]");
  const links = document.querySelector("[data-nav-links]");
  const themeSelect = document.querySelector('select[name="theme"]');
  if (themeSelect) {
    themeSelect.addEventListener("change", function () {
      document.body.dataset.theme = themeSelect.value;
    });
  }
  if (toggle && links) {
    toggle.addEventListener("click", function () {
      links.classList.toggle("open");
    });
  }
  document.querySelectorAll("[data-copy]").forEach(function (button) {
    button.addEventListener("click", function () {
      navigator.clipboard.writeText(button.dataset.copy || "");
    });
  });
  const unlockForm = document.querySelector("[data-unlock-form]");
  if (unlockForm) {
    const payAmount = unlockForm.querySelector("[data-pay-amount]");
    const chapterSelect = unlockForm.querySelector("[data-chapter-select]");
    const update = function () {
      const scope = unlockForm.querySelector('input[name="scope"]:checked')?.value || "chapter";
      const price = scope === "course" ? unlockForm.dataset.coursePrice : unlockForm.dataset.chapterPrice;
      if (payAmount) payAmount.textContent = `₹${price}`;
      if (chapterSelect) chapterSelect.hidden = scope !== "chapter";
    };
    unlockForm.querySelectorAll('input[name="scope"]').forEach(function (input) {
      input.addEventListener("change", update);
    });
    update();
  }
  const slider = document.querySelector("[data-slider]");
  if (slider) {
    const track = slider.querySelector("[data-slider-track]");
    const slides = Array.from(slider.querySelectorAll("[data-slide]"));
    const dots = Array.from(slider.querySelectorAll("[data-slide-to]"));
    const current = slider.querySelector("[data-slider-current]");
    const reducedMotion = prefersReducedMotion;
    let index = 0;
    let timer;
    const show = function (next) {
      index = (next + slides.length) % slides.length;
      if (track) track.style.transform = `translateY(-${index * 100}%)`;
      slides.forEach(function (slide, i) { slide.classList.toggle("active", i === index); });
      dots.forEach(function (dot, i) { dot.classList.toggle("active", i === index); });
      if (current) current.textContent = String(index + 1);
    };
    const start = function () {
      window.clearInterval(timer);
      if (!reducedMotion) timer = window.setInterval(function () { show(index + 1); }, 4200);
    };
    dots.forEach(function (dot) {
      dot.addEventListener("click", function () { show(Number(dot.dataset.slideTo)); start(); });
    });
    slider.addEventListener("mouseenter", function () { window.clearInterval(timer); });
    slider.addEventListener("mouseleave", start);
    slider.addEventListener("focusin", function () { window.clearInterval(timer); });
    slider.addEventListener("focusout", start);
    slider.addEventListener("keydown", function (event) {
      if (event.key === "ArrowDown" || event.key === "ArrowRight") { show(index + 1); start(); }
      if (event.key === "ArrowUp" || event.key === "ArrowLeft") { show(index - 1); start(); }
    });
    let dragStart = null;
    slider.addEventListener("pointerdown", function (event) {
      if (event.target.closest("[data-slide-to]")) return;
      dragStart = { x: event.clientX, y: event.clientY };
      slider.classList.add("dragging");
      slider.setPointerCapture(event.pointerId);
      window.clearInterval(timer);
    });
    slider.addEventListener("pointerup", function (event) {
      if (!dragStart) return;
      const dx = event.clientX - dragStart.x;
      const dy = event.clientY - dragStart.y;
      dragStart = null;
      slider.classList.remove("dragging");
      if (Math.abs(dy) > 40 || Math.abs(dx) > 40) show(index + (dy < 0 || dx < 0 ? 1 : -1));
      start();
    });
    slider.addEventListener("pointercancel", function () {
      dragStart = null;
      slider.classList.remove("dragging");
      start();
    });
    show(0);
    start();
  }
  if (!prefersReducedMotion) {
    document.querySelectorAll(".hero-card, [data-tilt]").forEach(function (card) {
      card.addEventListener("mousemove", function (event) {
        const rect = card.getBoundingClientRect();
        const x = (event.clientX - rect.left) / rect.width;
        const y = (event.clientY - rect.top) / rect.height;
        card.style.setProperty("--tilt-x", `${((0.5 - y) * 5).toFixed(2)}deg`);
        card.style.setProperty("--tilt-y", `${((x - 0.5) * 5).toFixed(2)}deg`);
        card.style.setProperty("--glow-x", `${(x * 100).toFixed(1)}%`);
        card.style.setProperty("--glow-y", `${(y * 100).toFixed(1)}%`);
      });
      card.addEventListener("mouseleave", function () {
        card.style.setProperty("--tilt-x", "0deg");
        card.style.setProperty("--tilt-y", "0deg");
        card.style.setProperty("--glow-x", "50%");
        card.style.setProperty("--glow-y", "50%");
      });
    });
  }
  if (!prefersReducedMotion) {
    document.addEventListener("pointermove", function (event) {
      const root = document.documentElement;
      root.style.setProperty("--mouse-x", `${((event.clientX / window.innerWidth) * 100).toFixed(1)}%`);
      root.style.setProperty("--mouse-y", `${((event.clientY / window.innerHeight) * 100).toFixed(1)}%`);
      root.style.setProperty("--mouse-nx", (event.clientX / window.innerWidth - 0.5).toFixed(3));
      root.style.setProperty("--mouse-ny", (event.clientY / window.innerHeight - 0.5).toFixed(3));
    });
  }
});

/* Liam site — client-side effects. No dependencies. */
(function () {
  "use strict";

  const ADJECTIVES = [
    "amazing", "legendary", "brilliant", "unstoppable", "hilarious",
    "kind", "a genius", "iconic", "the best", "absolutely amazing"
  ];

  const REASONS = [
    "Liam makes every room about 40% more fun just by walking in.",
    "Liam's laugh is scientifically proven to be contagious.",
    "Liam gives advice so good it should come with a subscription.",
    "Liam can turn a bad day around with one joke.",
    "Liam is the friend everyone wishes they had.",
    "Liam is loyal, generous, and always shows up.",
    "Liam's ideas are so good other people pretend they had them.",
    "Liam has main-character energy, but shares the spotlight.",
    "Liam is officially too cool for a single website. This is a start.",
    "Liam once made a Monday feel like a Friday.",
    "Liam's playlists are a public service.",
    "Liam is proof that legends walk among us."
  ];

  // Exported for tests (Node) — no DOM required for these helpers.
  const api = { ADJECTIVES, REASONS, nextReason };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  if (typeof document === "undefined") return;

  /** Returns the next unused reason index, cycling once all have been shown. */
  function nextReason(shown, total) {
    for (let i = 0; i < total; i++) if (!shown.has(i)) return i;
    shown.clear();
    return 0;
  }

  // --- Hero image fallback (if Blender render hasn't been generated yet) ---
  const hero = document.getElementById("hero-img");
  hero.addEventListener("error", function onErr() {
    hero.removeEventListener("error", onErr);
    hero.src = hero.dataset.fallback;
  });
  // The load may already have failed before this script ran.
  if (hero.complete && hero.naturalWidth === 0) hero.src = hero.dataset.fallback;

  // --- Typing effect ---
  const typed = document.getElementById("typed");
  let word = 0, chr = ADJECTIVES[0].length, deleting = true;
  function tick() {
    let delay = 90;
    if (deleting) {
      chr--;
      delay = 50;
      if (chr === 0) { deleting = false; word = (word + 1) % ADJECTIVES.length; }
    } else {
      chr++;
      if (chr === ADJECTIVES[word].length) { deleting = true; delay = 1800; }
    }
    typed.textContent = ADJECTIVES[word].slice(0, chr);
    setTimeout(tick, delay);
  }
  setTimeout(tick, 1800);

  // --- Reasons list ---
  const list = document.getElementById("reason-list");
  const shown = new Set();
  function addReason(celebrate) {
    const i = nextReason(shown, REASONS.length);
    if (shown.size === 0 && list.children.length >= REASONS.length) list.innerHTML = "";
    shown.add(i);
    const li = document.createElement("li");
    li.textContent = REASONS[i];
    list.appendChild(li);
    if (celebrate) burst(window.innerWidth / 2, window.innerHeight * 0.7);
  }
  for (let k = 0; k < 3; k++) addReason(false);
  document.getElementById("more").addEventListener("click", () => addReason(true));

  // --- Reveal panels + count-up stats ---
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => {
      if (!e.isIntersecting) return;
      e.target.classList.add("visible");
      e.target.querySelectorAll(".num").forEach(countUp);
      io.unobserve(e.target);
    });
  }, { threshold: 0.2 });
  document.querySelectorAll(".panel").forEach((p) => io.observe(p));

  function countUp(el) {
    const target = Number(el.dataset.target);
    const start = performance.now(), dur = 1500;
    (function step(now) {
      const t = Math.min((now - start) / dur, 1);
      el.textContent = Math.round(target * (1 - Math.pow(1 - t, 3))).toLocaleString();
      if (t < 1) requestAnimationFrame(step);
    })(start);
  }

  // --- Starfield + confetti canvas ---
  const canvas = document.getElementById("sky");
  const ctx = canvas.getContext("2d");
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let stars = [], confetti = [];
  const COLORS = ["#ffd166", "#ff4fa3", "#3de8ff", "#ffffff"];

  function resize() {
    canvas.width = innerWidth * devicePixelRatio;
    canvas.height = innerHeight * devicePixelRatio;
    ctx.setTransform(devicePixelRatio, 0, 0, devicePixelRatio, 0, 0);
    stars = Array.from({ length: Math.floor(innerWidth * innerHeight / 6000) }, () => ({
      x: Math.random() * innerWidth, y: Math.random() * innerHeight,
      r: Math.random() * 1.6 + 0.2, p: Math.random() * Math.PI * 2
    }));
  }
  addEventListener("resize", resize);
  resize();

  function burst(x, y) {
    if (reduced) return;
    for (let i = 0; i < 60; i++) {
      const a = Math.random() * Math.PI * 2, s = Math.random() * 6 + 2;
      confetti.push({ x, y, vx: Math.cos(a) * s, vy: Math.sin(a) * s - 3, life: 90,
        c: COLORS[i % COLORS.length], w: Math.random() * 6 + 3, rot: Math.random() * 6 });
    }
  }
  canvas.style.pointerEvents = "none";
  addEventListener("click", (e) => { if (e.target.id !== "more") burst(e.clientX, e.clientY); });

  function frame(t) {
    ctx.clearRect(0, 0, innerWidth, innerHeight);
    for (const s of stars) {
      ctx.globalAlpha = 0.5 + 0.5 * Math.sin(t / 800 + s.p);
      ctx.fillStyle = "#fff";
      ctx.beginPath(); ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2); ctx.fill();
    }
    ctx.globalAlpha = 1;
    confetti = confetti.filter((c) => c.life-- > 0);
    for (const c of confetti) {
      c.vy += 0.15; c.x += c.vx; c.y += c.vy; c.rot += 0.2;
      ctx.save(); ctx.translate(c.x, c.y); ctx.rotate(c.rot);
      ctx.globalAlpha = Math.min(1, c.life / 30);
      ctx.fillStyle = c.c; ctx.fillRect(-c.w / 2, -c.w / 4, c.w, c.w / 2);
      ctx.restore();
    }
    if (!reduced) requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
})();

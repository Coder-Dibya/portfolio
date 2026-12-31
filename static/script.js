const $ = s => document.querySelector(s), root = document.documentElement;

// Drift demo: the further the data moves from its baseline, the higher the score
const canvas = $("#signal"), ctx = canvas.getContext("2d"), slider = $("#drift");
function draw(time = performance.now()) {
  const t = matchMedia("(prefers-reduced-motion: reduce)").matches ? 0 : time / 900;
  const d = slider.value / 100, css = getComputedStyle(root);
  const color = v => css.getPropertyValue(v);
  ctx.clearRect(0, 0, 520, 260);
  ctx.fillStyle = color("--line");
  ctx.fillRect(0, 90, 520, 80);               // normal band
  let outside = 0;
  for (let i = 0; i < 52; i++) {
    const y = 130 + Math.sin(i * 1.7) * 22 + Math.cos(i * 0.9) * 12 - d * i * 2 + Math.sin(t + i * .5) * 4;
    const bad = y < 90 || y > 170;
    if (bad) outside++;
    ctx.fillStyle = color(bad ? "--alert" : "--accent");
    ctx.beginPath(); ctx.arc(i * 10 + 5, y, 4, 0, 7); ctx.fill();
  }
  const pct = Math.round(outside / 52 * 100);
  const text = `${pct}% outside the normal range: ${pct > 20 ? "alert raised" : "healthy"}`;
  if ($("#status").textContent !== text) $("#status").textContent = text;
}
slider.addEventListener("input", draw);

// Theme
function setTheme(t) {
  root.dataset.theme = t;
  try { localStorage.setItem("theme", t); } catch {}
  draw();
}
let saved;
try { saved = localStorage.getItem("theme"); } catch {}
setTheme(saved || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light"));
$("#theme").onclick = () => setTheme(root.dataset.theme === "dark" ? "light" : "dark");

// Project filter
document.querySelectorAll("[data-f]").forEach(btn => btn.onclick = () => {
  document.querySelectorAll("[data-f]").forEach(b => b.setAttribute("aria-pressed", b === btn));
  document.querySelectorAll("article").forEach(a =>
    a.hidden = btn.dataset.f !== "all" && a.dataset.tag !== btn.dataset.f);
});

// Contact form
$("#form").addEventListener("submit", async e => {
  e.preventDefault();
  const form = e.target, reply = $("#reply");
  reply.textContent = "Sending…";
  try {
    const res = await fetch("/api/contact", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(Object.fromEntries(new FormData(form)))
    });
    const data = await res.json();
    reply.textContent = data.message;
    if (data.ok) form.reset();
  } catch {
    reply.textContent = "Message not sent. Please email me directly.";
  }
});

// Keep the chart moving
(function loop(time) { draw(time); requestAnimationFrame(loop); })(performance.now());

// Reveal on scroll
const seen = new IntersectionObserver(list => list.forEach(e => {
  if (e.isIntersecting) { e.target.classList.add("in"); seen.unobserve(e.target); }
}), { threshold: .1 });
document.querySelectorAll("section h2, article, dl div, .row, .panel").forEach(el => { el.classList.add("reveal"); seen.observe(el); });

// Spotlight follows the pointer on project cards
document.querySelectorAll("article").forEach(card => card.onpointermove = e => {
  const r = card.getBoundingClientRect();
  card.style.setProperty("--x", `${e.clientX - r.left}px`);
  card.style.setProperty("--y", `${e.clientY - r.top}px`);
});

// Scroll progress bar
addEventListener("scroll", () => {
  const max = root.scrollHeight - innerHeight;
  $("#bar").style.transform = `scaleX(${max ? scrollY / max : 0})`;
}, { passive: true });

// Project demos
document.querySelectorAll("[data-demo]").forEach(b => b.onclick = () => $("#demo-" + b.dataset.demo).showModal());
document.querySelectorAll("dialog .close").forEach(b => b.onclick = () => b.closest("dialog").close());

let count = 0, sum = 0;
const showCart = () => $("#total").textContent = count ? `${count} item(s), total ₹${sum}` : "Cart is empty";
document.querySelectorAll("[data-price]").forEach(b => b.onclick = () => { count++; sum += +b.dataset.price; showCart(); });
$("#clear").onclick = () => { count = sum = 0; showCart(); };

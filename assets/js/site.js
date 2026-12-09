// Kopioi-painikkeet laskutustiedoissa.
document.querySelectorAll("[data-copy]").forEach((btn) => {
  btn.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(btn.dataset.copy);
      btn.textContent = "Kopioitu";
      btn.classList.add("is-done");
      setTimeout(() => { btn.textContent = "Kopioi"; btn.classList.remove("is-done"); }, 1800);
    } catch {
      btn.textContent = "Valitse ja kopioi itse";
    }
  });
});

// Yhteinen työkaluvihje kaaviolle ja kartalle.
const tip = document.querySelector(".tip");
const showTip = (el, x, y) => {
  if (!tip) return;
  tip.querySelector("strong").textContent = el.dataset.tipValue;
  tip.querySelector("span").textContent = el.dataset.tipLabel;
  tip.hidden = false;
  const w = tip.offsetWidth, h = tip.offsetHeight;
  const left = Math.min(Math.max(8, x - w / 2), innerWidth - w - 8);
  const top = y - h - 14 < 8 ? y + 18 : y - h - 14;
  tip.style.transform = `translate(${Math.round(left)}px, ${Math.round(top)}px)`;
};
const hideTip = () => { if (tip) tip.hidden = true; };
const anchorOf = (el) => { const r = el.getBoundingClientRect(); return [r.left + r.width / 2, r.top]; };

document.querySelectorAll(".ychart a").forEach((a) => {
  const bar = a.querySelector(".ychart-bar");
  a.addEventListener("pointerenter", () => showTip(a, ...anchorOf(bar)));
  a.addEventListener("pointerleave", hideTip);
  a.addEventListener("focus", () => showTip(a, ...anchorOf(bar)));
  a.addEventListener("blur", hideTip);
});

// Kartta: lähin paikkakunta osoittimen alla (pienet pisteet ovat vaikeita osua).
const map = document.querySelector("[data-map]");
const cities = map ? [...map.querySelectorAll(".city")] : [];
if (map) {
  const svg = map.querySelector("svg");
  const pts = cities.map((g) => {
    const c = g.querySelector(".dot");
    return { g, dot: c, x: +c.getAttribute("cx"), y: +c.getAttribute("cy"), r: +c.getAttribute("r") };
  });
  const routeOf = new Map([...map.querySelectorAll(".route")].map((r) => [r.dataset.name, r]));
  let hovered = null;
  const setHover = (p) => {
    if (p === hovered) return;
    if (hovered) { hovered.g.classList.remove("is-hover"); routeOf.get(hovered.g.dataset.name)?.classList.remove("is-hover"); }
    hovered = p;
    if (!p) { hideTip(); return; }
    p.g.classList.add("is-hover");
    routeOf.get(p.g.dataset.name)?.classList.add("is-hover");
    showTip(p.g, ...anchorOf(p.dot));
  };
  svg.addEventListener("pointermove", (e) => {
    if (e.pointerType === "touch") return;
    const m = svg.getScreenCTM();
    if (!m) return;
    const pt = new DOMPoint(e.clientX, e.clientY).matrixTransform(m.inverse());
    let best = null, bestD = Infinity;
    for (const p of pts) {
      const d = Math.hypot(p.x - pt.x, p.y - pt.y) - p.r;
      if (d < bestD) { bestD = d; best = p; }
    }
    setHover(bestD < 14 ? best : null);
  });
  svg.addEventListener("pointerleave", () => setHover(null));

  // Listan kohde korostaa paikkakuntansa kartalla.
  const byName = new Map(cities.map((g) => [g.dataset.name, g]));
  document.querySelectorAll("li[data-city]").forEach((li) => {
    const g = byName.get(li.dataset.city);
    if (!g) return;
    li.addEventListener("pointerenter", () => { g.classList.remove("ping"); void g.getBBox(); g.classList.add("ping"); });
    li.addEventListener("pointerleave", () => g.classList.remove("ping"));
  });
}

// Vieritys: näkymän keskellä oleva vuosi korostuu kartalla ja kaaviossa.
const caption = document.querySelector("[data-caption]");
const years = [...document.querySelectorAll(".year[data-year]")];
const bars = new Map([...document.querySelectorAll(".ychart a")].map((a) => [a.dataset.year, a]));
if (map && years.length && "IntersectionObserver" in window) {
  let current = null;
  const setYear = (el) => {
    if (el === current) return;
    if (current) {
      current.classList.remove("is-active");
      bars.get(current.dataset.year)?.classList.remove("is-active");
    }
    current = el;
    if (!el) {
      delete map.dataset.active;
      map.querySelectorAll(".on").forEach((c) => c.classList.remove("on"));
      caption.textContent = caption.dataset.default;
      return;
    }
    const y = el.dataset.year;
    el.classList.add("is-active");
    bars.get(y)?.classList.add("is-active");
    map.dataset.active = y;
    cities.forEach((c) => {
      const on = c.dataset.years.split(" ").includes(y);
      c.classList.toggle("on", on);
      map.querySelector(`.route[data-name="${c.dataset.name}"]`)?.classList.toggle("on", on);
    });
    caption.textContent = el.dataset.summary;
  };
  const visible = new Set();
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => (e.isIntersecting ? visible.add(e.target) : visible.delete(e.target)));
    setYear(years.find((y) => visible.has(y)) || null);
  }, { rootMargin: "-40% 0px -55% 0px" });
  years.forEach((y) => io.observe(y));
}

addEventListener("scroll", () => {
  const a = document.activeElement;
  if (a && a.closest(".ychart")) showTip(a, ...anchorOf(a.querySelector(".ychart-bar")));
  else hideTip();
}, { passive: true });

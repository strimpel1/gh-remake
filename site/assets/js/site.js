/* Game Hacking from Scratch: site behaviour. No dependencies. Progress lives in localStorage only. */
(() => {
  const ROOT = window.GHROOT || "";
  const EPS = (window.GHFS || []).filter((e) => e.made);
  const KEY = "ghfs:done";
  const now = Date.now();
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const isOut = (iso) => iso && Date.parse(iso) <= now;
  const fmtDate = (iso, withTime) => {
    const d = new Date(iso);
    const o = withTime ? { weekday: "short", month: "short", day: "numeric", hour: "numeric", minute: "2-digit" } : { month: "short", day: "numeric", year: "numeric" };
    return d.toLocaleString(undefined, o);
  };

  /* ---------- progress */
  const getDone = () => { try { return new Set(JSON.parse(localStorage.getItem(KEY) || "[]")); } catch { return new Set(); } };
  const setDone = (s) => { try { localStorage.setItem(KEY, JSON.stringify([...s].sort((a, b) => a - b))); } catch {} };
  function nextUp(done) { return EPS.find((e) => !done.has(e.n)) || EPS[EPS.length - 1]; }
  function paintProgress() {
    const done = getDone();
    $$(".ep-row[data-ep]").forEach((r) => r.classList.toggle("is-done", done.has(+r.dataset.ep)));
    const count = EPS.filter((e) => done.has(e.n)).length;
    const up = nextUp(done);
    $$("[data-progress]").forEach((p) => {
      if (count) p.hidden = false;
      $(".bar i", p).style.width = (100 * count / EPS.length) + "%";
      $("span", p).textContent = `${count} of ${EPS.length} complete`;
    });
    $$("[data-continue]").forEach((a) => {
      if (!up) return;
      a.href = ROOT + up.url + "index.html";
      if (count && count < EPS.length) {
        const label = a.classList.contains("btn-sm") ? "Continue" : `Continue: Episode ${up.n}`;
        const svg = a.querySelector("svg");
        a.textContent = label + " ";
        if (svg) a.appendChild(svg);
      }
    });
    $$("[data-done]").forEach((b) => {
      const on = done.has(+b.dataset.done);
      b.classList.toggle("is-done", on);
      $("span", b).textContent = on ? "Completed" : "Mark as complete";
      b.setAttribute("aria-pressed", on);
    });
  }
  document.addEventListener("click", (ev) => {
    const b = ev.target.closest("[data-done]");
    if (!b) return;
    const s = getDone(); const n = +b.dataset.done;
    s.has(n) ? s.delete(n) : s.add(n);
    setDone(s); paintProgress();
  });

  /* ---------- release dates: badges, dates and the player follow the real clock */
  $$("[data-status]").forEach((b) => {
    if (isOut(b.dataset.publish)) {
      b.className = "badge badge-live"; b.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l11-6.5z" fill="currentColor"/></svg>Watch';
    } else {
      b.className = "badge badge-premiere"; b.textContent = "Premieres " + fmtDate(b.dataset.publish);
    }
  });
  $$("[data-date]").forEach((s) => {
    if (!s.dataset.date) return;
    s.textContent = isOut(s.dataset.date) ? "Out " + fmtDate(s.dataset.date) : "Premieres " + fmtDate(s.dataset.date, true);
  });

  /* ---------- player: our thumbnail until you press play, then YouTube */
  const player = $("[data-player]");
  let frame = null;
  function loadVideo(start = 0) {
    if (!player || !player.dataset.video) return;
    if (frame) {
      frame.contentWindow.postMessage(JSON.stringify({ event: "command", func: "seekTo", args: [start, true] }), "*");
      frame.contentWindow.postMessage(JSON.stringify({ event: "command", func: "playVideo", args: [] }), "*");
      return;
    }
    frame = document.createElement("iframe");
    frame.src = `https://www.youtube-nocookie.com/embed/${player.dataset.video}?autoplay=1&rel=0&modestbranding=1&enablejsapi=1&start=${start | 0}`;
    frame.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share";
    frame.allowFullscreen = true;
    frame.title = document.title;
    player.appendChild(frame);
  }
  if (player) {
    const live = isOut(player.dataset.publish) && player.dataset.video;
    if (!live) {
      player.classList.add("is-premiere");
      const p = $("[data-premiere]", player);
      if (p && player.dataset.publish) p.textContent = fmtDate(player.dataset.publish, true);
      $$("[data-seek]").forEach((b) => { b.disabled = true; b.title = "Chapters open when the episode premieres"; });
      const yl = $("[data-ytlink]"); if (yl) { yl.href = yl.href.includes("youtu.be") ? "https://www.youtube.com/@PixelCode_Academy?sub_confirmation=1" : yl.href; yl.lastChild.textContent = " Subscribe on YouTube"; }
    } else {
      $(".play", player).addEventListener("click", () => loadVideo(0));
      $$("[data-seek]").forEach((b) => b.addEventListener("click", () => {
        loadVideo(+b.dataset.seek);
        player.scrollIntoView({ behavior: "smooth", block: "center" });
      }));
    }
  }

  /* ---------- copy buttons on code */
  $$(".prose .hl, .source .hl").forEach((block) => {
    const btn = document.createElement("button");
    btn.className = "copy"; btn.type = "button"; btn.textContent = "Copy";
    btn.addEventListener("click", async () => {
      try { await navigator.clipboard.writeText($("pre", block).innerText); btn.textContent = "Copied"; btn.classList.add("ok"); }
      catch { btn.textContent = "Select and copy"; }
      setTimeout(() => { btn.textContent = "Copy"; btn.classList.remove("ok"); }, 1600);
    });
    block.appendChild(btn);
  });

  /* ---------- notes table of contents follows the reader */
  const tocLinks = $$(".toc a");
  if (tocLinks.length && "IntersectionObserver" in window) {
    const map = new Map(tocLinks.map((a) => [a.getAttribute("href").slice(1), a]));
    const io = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (en.isIntersecting) { tocLinks.forEach((a) => a.classList.remove("active")); const a = map.get(en.target.id); if (a) a.classList.add("active"); }
      });
    }, { rootMargin: "-20% 0px -70% 0px" });
    map.forEach((_, id) => { const h = document.getElementById(id); if (h) io.observe(h); });
  }

  /* ---------- mobile menu */
  const menuBtn = $("[data-menu]"); const nav = $("#nav");
  if (menuBtn) menuBtn.addEventListener("click", () => { const o = nav.classList.toggle("open"); menuBtn.setAttribute("aria-expanded", o); });

  /* ---------- search (Ctrl K or /) */
  const box = $("#search"); const input = box && $("input", box); const list = box && $(".search-results", box);
  let sel = 0, hits = [];
  const norm = (s) => s.toLowerCase();
  function render() {
    const q = norm(input.value.trim());
    const words = q.split(/\s+/).filter(Boolean);
    hits = EPS.map((e) => {
      const hay = norm(`episode ${e.n} ${e.title} ${e.arc} ${(e.learn || []).join(" ")}`);
      const score = words.every((w) => hay.includes(w)) ? (words.length ? words.reduce((s, w) => s + (norm(e.title).includes(w) ? 3 : 1), 0) : 1) : 0;
      const line = words.length ? (e.learn || []).find((l) => words.some((w) => norm(l).includes(w))) : "";
      return { e, score, line };
    }).filter((h) => h.score).sort((a, b) => b.score - a.score || a.e.n - b.e.n).slice(0, 8);
    sel = 0;
    list.innerHTML = hits.length ? hits.map((h, i) => `<li role="option" aria-selected="${i === 0}"><a href="${ROOT}${h.e.url}index.html">
      <img src="${ROOT}assets/img/ep${String(h.e.n).padStart(2, "0")}-sm.webp" alt="" loading="lazy">
      <span><small>Episode ${h.e.n} · ${h.e.dur}</small>${h.e.title}${h.line ? `<em>${h.line}</em>` : ""}</span></a></li>`).join("")
      : '<li class="search-empty">No episode matches that. Try a Windows call, a tool or a word like "pointer".</li>';
  }
  function open() { box.hidden = false; input.value = ""; render(); setTimeout(() => input.focus(), 10); document.body.style.overflow = "hidden"; }
  function close() { box.hidden = true; document.body.style.overflow = ""; }
  if (box) {
    $$("[data-search]").forEach((b) => b.addEventListener("click", open));
    box.addEventListener("click", (e) => { if (e.target === box) close(); });
    input.addEventListener("input", render);
    input.addEventListener("keydown", (e) => {
      const items = $$("li[role=option]", list);
      if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        e.preventDefault(); if (!items.length) return;
        sel = (sel + (e.key === "ArrowDown" ? 1 : -1) + items.length) % items.length;
        items.forEach((li, i) => li.setAttribute("aria-selected", i === sel)); items[sel].scrollIntoView({ block: "nearest" });
      } else if (e.key === "Enter" && items[sel]) { location.href = $("a", items[sel]).href; }
    });
    document.addEventListener("keydown", (e) => {
      if ((e.key === "k" && (e.ctrlKey || e.metaKey)) || (e.key === "/" && !/input|textarea/i.test(document.activeElement.tagName))) { e.preventDefault(); box.hidden ? open() : close(); }
      else if (e.key === "Escape" && !box.hidden) close();
    });
  }

  /* ---------- gentle reveal on scroll */
  if ("IntersectionObserver" in window && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
    const els = $$(".step, .arc, .rule-in, .need-card, .cta-in, .offer-in, .faq-list details, .tool-card");
    const io = new IntersectionObserver((entries) => entries.forEach((en) => { if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); } }), { rootMargin: "0px 0px -8% 0px" });
    els.forEach((el) => { el.classList.add("reveal"); io.observe(el); });
  }

  paintProgress();
})();

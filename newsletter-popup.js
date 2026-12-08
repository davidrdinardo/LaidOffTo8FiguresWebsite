/* =========================================================
   Laid Off To 8 Figures — newsletter popup
   Shows once per visitor (10 s on page or 40 % scroll, whichever
   first). Dismissing snoozes it for 7 days; subscribing — here or
   in the page form — hides it for good. Injected by this script so
   every page can share one copy of the markup.
   ========================================================= */
(() => {
  "use strict";

  const EMBED_ID = "aec6e9c6-726f-49a6-bc9c-11e1477ef783";
  const PUBLICATION_ID = "76beb43c-4af9-4c7e-b018-c9cf595cd163";
  const SUBMIT_URL = "https://embeds.beehiiv.com/api/submit";
  const HOSTED_FORM = "https://subscribe-forms.beehiiv.com/v3/forms/" + EMBED_ID;
  const KEY_SUBSCRIBED = "lo8f-subscribed";     // set on any successful signup
  const KEY_SNOOZE = "lo8f-popup-snooze";       // timestamp until which we stay quiet
  const SNOOZE_DAYS = 7;
  const DELAY_MS = 10000;
  const SCROLL_FRACTION = 0.4;

  const store = {
    get(k) { try { return localStorage.getItem(k); } catch { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch { /* private mode */ } },
  };

  if (store.get(KEY_SUBSCRIBED)) return;
  const snooze = Number(store.get(KEY_SNOOZE) || 0);
  if (snooze && Date.now() < snooze) return;
  // Deep links to the signup section (the episode pages' SUBSCRIBE links)
  // mean the visitor is already heading to the form — never interrupt them.
  if (location.hash === "#join") return;

  let shown = false;
  let lastFocus = null;

  function buildMarkup() {
    const overlay = document.createElement("div");
    overlay.className = "np-overlay";
    overlay.id = "np-overlay";
    overlay.innerHTML =
      '<div class="np-card" role="dialog" aria-modal="true" aria-labelledby="np-title">' +
      '  <button type="button" class="np-close" aria-label="Close">&times;</button>' +
      '  <div class="np-label"><span aria-hidden="true"></span>THE NEWSLETTER</div>' +
      '  <h2 class="np-title" id="np-title">One email,<br />every week.</h2>' +
      '  <p class="np-sub">New episodes a day early, one concrete move from each guest, and what David&#39;s testing in the business.</p>' +
      '  <form class="np-form" novalidate>' +
      '    <input type="email" name="email" placeholder="you@company.com" autocomplete="email" required aria-label="Your email" />' +
      '    <button type="submit">JOIN <span aria-hidden="true">&rarr;</span></button>' +
      "  </form>" +
      '  <p class="np-note" role="status">Free every week. Unsubscribe anytime.</p>' +
      "</div>";
    return overlay;
  }

  function close(snoozeIt) {
    const overlay = document.getElementById("np-overlay");
    if (!overlay) return;
    overlay.remove();
    document.removeEventListener("keydown", onKey);
    if (snoozeIt) store.set(KEY_SNOOZE, String(Date.now() + SNOOZE_DAYS * 86400000));
    if (lastFocus && document.contains(lastFocus)) lastFocus.focus();
  }

  function onKey(e) {
    if (e.key === "Escape") close(true);
  }

  async function submit(form, note) {
    const email = form.email.value.trim();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
      note.textContent = "Please enter a valid email.";
      note.className = "np-note err";
      return;
    }
    const btn = form.querySelector("button[type=submit]");
    btn.disabled = true;
    note.textContent = "Sending…";
    note.className = "np-note";
    let ok = false;
    try {
      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), 12000);
      const res = await fetch(SUBMIT_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json", Accept: "application/json" },
        signal: controller.signal,
        body: JSON.stringify({
          external_embed_id: EMBED_ID,
          publication_id: PUBLICATION_ID,
          email,
          captcha_token: null,
          utm_source: "laidoffto8figures.com",
          utm_medium: "website",
          utm_campaign: "popup",
          referrer: location.href,
          slim: false,
          user_agent: navigator.userAgent,
        }),
      });
      clearTimeout(timer);
      let data = {};
      try { data = await res.json(); } catch { /* non-JSON body */ }
      ok = res.ok && data.success !== false;
    } catch { ok = false; }
    btn.disabled = false;
    if (ok) {
      store.set(KEY_SUBSCRIBED, "1");
      note.textContent = "You’re in — check your inbox to confirm.";
      note.className = "np-note ok";
      setTimeout(() => close(false), 2200);
      return;
    }
    // Couldn't reach Beehiiv: hand off to the hosted form (popup-block safe).
    const fallback = new URL(HOSTED_FORM);
    fallback.searchParams.set("email", email);
    const win = window.open(fallback.href, "_blank");
    if (win) {
      try { win.opener = null; } catch { /* cross-origin */ }
      note.textContent = "We opened Beehiiv’s form in a new tab.";
      note.className = "np-note err";
    } else {
      note.textContent = "Taking you to Beehiiv’s form…";
      note.className = "np-note err";
      setTimeout(() => location.assign(fallback.href), 600);
    }
  }

  function show() {
    if (shown || store.get(KEY_SUBSCRIBED)) return;
    // Already looking at the page's own signup form? Don't interrupt.
    const pageForm = document.getElementById("join-form");
    if (pageForm) {
      const r = pageForm.getBoundingClientRect();
      if (r.top < innerHeight && r.bottom > 0) return;
    }
    shown = true;
    lastFocus = document.activeElement;
    const overlay = buildMarkup();
    document.body.appendChild(overlay);
    overlay.addEventListener("click", (e) => { if (e.target === overlay) close(true); });
    overlay.querySelector(".np-close").addEventListener("click", () => close(true));
    const form = overlay.querySelector(".np-form");
    const note = overlay.querySelector(".np-note");
    form.addEventListener("submit", (e) => { e.preventDefault(); submit(form, note); });
    document.addEventListener("keydown", onKey);
    setTimeout(() => form.email.focus({ preventScroll: true }), 150);
  }

  const timer = setTimeout(show, DELAY_MS);
  function onScroll() {
    const doc = document.documentElement;
    const max = doc.scrollHeight - innerHeight;
    if (max > 0 && scrollY / max >= SCROLL_FRACTION) {
      removeEventListener("scroll", onScroll);
      clearTimeout(timer);
      show();
    }
  }
  addEventListener("scroll", onScroll, { passive: true });
})();

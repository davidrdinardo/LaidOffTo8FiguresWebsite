#!/usr/bin/env node
/**
 * Sync YouTube uploads -> episodes.json
 *
 * Reads the channel's "uploads" playlist via the YouTube Data API v3 and writes
 * an episodes.json the static site consumes. No npm dependencies (uses global
 * fetch from Node 18+).
 *
 * Env / config:
 *   YOUTUBE_API_KEY   (required)  API key, provided as a GitHub Actions secret.
 *   Channel is read from youtube.config.json (handle or channelId), and can be
 *   overridden by env vars YOUTUBE_HANDLE / YOUTUBE_CHANNEL_ID.
 *
 * Flags:
 *   --offline          re-render the site from the existing episodes.json, no API calls.
 *   --allow-removals   let this run remove episode pages the removal guard would
 *                      otherwise refuse to delete (same as SYNC_ALLOW_REMOVALS=1).
 */

import { readFile, writeFile, mkdir, readdir, rm } from "node:fs/promises";
import { fileURLToPath, pathToFileURL } from "node:url";
import { dirname, join } from "node:path";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const API = "https://www.googleapis.com/youtube/v3";
const SITE = "https://laidoffto8figures.com";

const KEY = process.env.YOUTUBE_API_KEY;
// `--offline` skips the API and re-renders index.html from the existing
// episodes.json (handy after changing the markup templates below).
const OFFLINE = process.argv.includes("--offline");
// One-run override for the removal guard (see planRemovals below).
const ALLOW_REMOVALS =
  process.argv.includes("--allow-removals") ||
  /^(1|true|yes)$/i.test(process.env.SYNC_ALLOW_REMOVALS || "");
// (The key is checked in main(), not here, so importing this module for its
// exported helpers — e.g. from the test suite — never exits the process.)

/* ---- Load config ----------------------------------------------------- */
async function loadConfig() {
  let cfg = {};
  try {
    cfg = JSON.parse(await readFile(join(ROOT, "youtube.config.json"), "utf8"));
  } catch {
    /* config file optional if env vars are supplied */
  }
  const handle = process.env.YOUTUBE_HANDLE || cfg.handle || "";
  const channelId = process.env.YOUTUBE_CHANNEL_ID || cfg.channelId || "";
  const number = (name, fallback) => {
    const n = Number(cfg[name] ?? fallback);
    if (!Number.isFinite(n)) {
      throw new Error(`"${name}" in youtube.config.json must be a number (got ${JSON.stringify(cfg[name])}).`);
    }
    return n;
  };
  const maxEpisodes = number("maxEpisodes", 200); // cap on full episodes, applied after Shorts are filtered out; 0 = no cap
  const minDurationSeconds = number("minDurationSeconds", 0); // >0 filters out Shorts
  const maxRemovalsPerRun = number("maxRemovalsPerRun", 2); // most episodes one run may remove (see planRemovals)
  const tidyTitles = cfg.tidyTitles !== false; // default true
  return { handle, channelId, maxEpisodes, minDurationSeconds, maxRemovalsPerRun, tidyTitles };
}

/* ---- Tidy a raw YouTube title for display ----------------------------
   Drops a trailing " | …" suffix (guest name / channel tag) and any
   #hashtags, then collapses whitespace. Returns the original if cleaning
   would leave nothing. Toggle off with "tidyTitles": false in config.
--------------------------------------------------------------------- */
function cleanTitle(raw) {
  let t = String(raw);
  const pipe = t.indexOf(" | ");
  if (pipe !== -1) t = t.slice(0, pipe);        // strip suffix after first " | "
  t = t.replace(/#[^\s#]+/g, " ");               // remove hashtags
  t = t.replace(/\s{2,}/g, " ").trim();          // collapse whitespace
  t = t.replace(/[\s|:–—-]+$/u, "").trim();       // trim dangling separators
  return t || String(raw).trim();
}

/* ---- API helper ------------------------------------------------------- */
async function api(path, params) {
  const url = new URL(`${API}/${path}`);
  url.search = new URLSearchParams({ ...params, key: KEY }).toString();
  const res = await fetch(url);
  if (!res.ok) {
    const body = await res.text();
    throw new Error(`YouTube API ${path} -> ${res.status}: ${body.slice(0, 400)}`);
  }
  return res.json();
}

/* ---- Resolve channel -> uploads playlist ----------------------------- */
async function getUploadsPlaylist({ handle, channelId }) {
  let params;
  if (channelId) {
    params = { part: "contentDetails,snippet", id: channelId };
  } else if (handle) {
    params = { part: "contentDetails,snippet", forHandle: handle.replace(/^@/, "") };
  } else {
    throw new Error("No channel configured. Set `handle` or `channelId` in youtube.config.json.");
  }
  const data = await api("channels", params);
  const channel = data.items?.[0];
  if (!channel) throw new Error("Channel not found. Check the handle / channelId in youtube.config.json.");
  return {
    uploads: channel.contentDetails.relatedPlaylists.uploads,
    title: channel.snippet?.title || "",
  };
}

/* ---- Fetch all playlist items ----------------------------------------
   Reads the uploads playlist to the end. It holds every upload, Shorts
   included, so it must not be cut short here: stopping after the newest N
   items pushes the oldest full episodes out of the list as more Shorts are
   posted. The maxEpisodes cap is applied in main(), after Shorts are gone.
--------------------------------------------------------------------- */
const MAX_PLAYLIST_PAGES = 400; // safety ceiling: 400 pages x 50 = 20,000 uploads

async function getPlaylistVideos(playlistId) {
  const items = [];
  let pageToken = "";
  let pages = 0;
  do {
    if (pages >= MAX_PLAYLIST_PAGES) {
      throw new Error(
        `The uploads playlist did not end after ${MAX_PLAYLIST_PAGES} pages (${items.length} videos read). ` +
        "Stopping instead of publishing a partial list; raise MAX_PLAYLIST_PAGES in scripts/sync-youtube.mjs if the channel really is that large."
      );
    }
    const data = await api("playlistItems", {
      part: "snippet,contentDetails",
      playlistId,
      maxResults: "50",
      ...(pageToken ? { pageToken } : {}),
    });
    pages++;
    for (const it of data.items || []) {
      const title = it.snippet?.title || "";
      if (title === "Private video" || title === "Deleted video") continue;
      const videoId = it.contentDetails?.videoId;
      if (!videoId) continue;
      items.push({
        videoId,
        title,
        publishedAt: it.contentDetails?.videoPublishedAt || it.snippet?.publishedAt,
        thumbnail:
          it.snippet?.thumbnails?.maxres?.url ||
          it.snippet?.thumbnails?.high?.url ||
          it.snippet?.thumbnails?.medium?.url ||
          "",
      });
    }
    const next = data.nextPageToken || "";
    if (next && next === pageToken) {
      throw new Error("YouTube returned the same playlist page token twice; stopping instead of looping.");
    }
    pageToken = next;
  } while (pageToken);
  return items;
}

/* ---- Hydrate durations (videos.list, batches of 50) ------------------ */
async function addDurations(videos, minDurationSeconds) {
  const byId = new Map(videos.map((v) => [v.videoId, v]));
  const ids = [...byId.keys()];
  for (let i = 0; i < ids.length; i += 50) {
    const batch = ids.slice(i, i + 50);
    const data = await api("videos", { part: "contentDetails,snippet", id: batch.join(",") });
    for (const v of data.items || []) {
      const secs = isoToSeconds(v.contentDetails.duration);
      const ep = byId.get(v.id);
      if (ep) {
        ep.seconds = secs;
        ep.duration = fmtDuration(secs);
        ep.description = v.snippet?.description || "";
      }
    }
  }
  let out = [...byId.values()].filter((v) => typeof v.seconds === "number");
  if (minDurationSeconds > 0) out = out.filter((v) => v.seconds >= minDurationSeconds);
  return out;
}

function isoToSeconds(iso) {
  // P1DT2H3M4S: a day component appears on videos over 24h (long livestream
  // VODs); without it such a video would read as 0s and be dropped as a Short.
  const m = iso.match(/P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?)?/) || [];
  return (+(m[1] || 0)) * 86400 + (+(m[2] || 0)) * 3600 + (+(m[3] || 0)) * 60 + (+(m[4] || 0));
}
function fmtDuration(total) {
  const h = Math.floor(total / 3600);
  const m = Math.floor((total % 3600) / 60);
  const s = total % 60;
  const pad = (n) => String(n).padStart(2, "0");
  return h ? `${h}:${pad(m)}:${pad(s)}` : `${m}:${pad(s)}`;
}

/* ---- Main ------------------------------------------------------------- */
async function main() {
  const cfg = await loadConfig();
  if (OFFLINE) {
    const prev = JSON.parse(await readFile(join(ROOT, "episodes.json"), "utf8"));
    console.log(`▸ Offline: re-rendering site from episodes.json (${prev.episodes.length} episodes).`);
    const before = JSON.stringify(prev);
    applyOverrides(prev.episodes, await loadOverrides());
    assignSlugs(prev.episodes, prev.episodes);
    // No API offline, so removals are judged only by how many pages would go.
    const stale = await planRemovals({ previous: [], episodes: prev.episodes, cfg });
    if (JSON.stringify(prev) !== before) {
      await writeFile(join(ROOT, "episodes.json"), JSON.stringify(prev, null, 2) + "\n");
      console.log("✔ Stored slugs in episodes.json.");
    }
    await renderSite(prev.episodes, false, stale);
    return;
  }
  if (!KEY) {
    console.error("✖ YOUTUBE_API_KEY is not set. Add it as a repo secret (or run with --offline).");
    process.exit(1);
  }
  const outFile = join(ROOT, "episodes.json");
  const previous = await readPrevious(outFile);

  const { uploads, title } = await getUploadsPlaylist(cfg);
  console.log(`▸ Channel: ${title || "(unknown)"}  uploads=${uploads}`);

  // Whole playlist first, then drop Shorts, then cap: maxEpisodes counts full
  // episodes only.
  const listed = await getPlaylistVideos(uploads);
  let videos = await addDurations(listed, cfg.minDurationSeconds);

  // Newest first
  videos.sort((a, b) => new Date(b.publishedAt) - new Date(a.publishedAt));

  const total = videos.length; // every full episode on the channel
  const overCap = cfg.maxEpisodes > 0 ? videos.slice(cfg.maxEpisodes) : [];
  if (overCap.length) videos = videos.slice(0, cfg.maxEpisodes);
  console.log(
    `▸ Uploads: ${listed.length} videos, ${total} of them full episodes` +
    (cfg.minDurationSeconds > 0 ? ` (${cfg.minDurationSeconds}s or longer).` : ".")
  );
  if (overCap.length) {
    console.warn(`⚠ maxEpisodes (${cfg.maxEpisodes}) leaves out the ${overCap.length} oldest episode(s). Raise it in youtube.config.json to publish them.`);
  }

  // Episode numbers are remembered per video, like slugs, so a removal or a
  // filter change never renumbers the episodes that stay. New videos number
  // upward from the highest number ever assigned, oldest new video first.
  const knownNums = new Map(
    (previous?.episodes || [])
      .filter((e) => e.videoId && Number.isFinite(e.num))
      .map((e) => [e.videoId, e.num])
  );
  let nextNum = Math.max(0, ...knownNums.values());
  const fresh = videos
    .filter((v) => !knownNums.has(v.videoId))
    .sort((a, b) => new Date(a.publishedAt) - new Date(b.publishedAt));
  for (const v of fresh) knownNums.set(v.videoId, ++nextNum);

  const episodes = videos.map((v, i) => ({
    num: knownNums.get(v.videoId),
    title: cfg.tidyTitles ? cleanTitle(v.title) : v.title,
    duration: v.duration,
    url: `https://www.youtube.com/watch?v=${v.videoId}`,
    videoId: v.videoId,
    thumbnail: v.thumbnail,
    publishedAt: v.publishedAt,
    description: v.description || "",
    latest: i === 0,
  }));
  applyOverrides(episodes, await loadOverrides());
  assignSlugs(episodes, previous?.episodes || []);

  // Stops the run here, before anything is written, if it would remove pages it shouldn't.
  const stale = await planRemovals({
    previous: previous?.episodes || [],
    episodes,
    cfg,
    listedIds: new Set(listed.map((v) => v.videoId)),
    overCapIds: new Set(overCap.map((v) => v.videoId)),
  });

  // Skip the write when nothing but the timestamp would change — otherwise the
  // hourly Action commits (and redeploys the site) every run for no reason.
  const unchanged =
    previous &&
    previous.channel === title &&
    JSON.stringify(previous.episodes) === JSON.stringify(episodes);

  if (unchanged) {
    console.log(`✔ episodes.json already up to date (${episodes.length} episodes).`);
  } else {
    const payload = {
      channel: title,
      updatedAt: new Date().toISOString(),
      count: episodes.length,
      episodes,
    };
    await writeFile(outFile, JSON.stringify(payload, null, 2) + "\n");
    console.log(`✔ Wrote episodes.json (${episodes.length} episodes).`);
  }

  await renderSite(episodes, !unchanged, stale);
}

async function renderSite(episodes, changed, stale) {
  await updateEpisodeList(episodes);
  await updateEpisodeStructuredData(episodes);
  const touched = await writeEpisodePages(episodes, stale);
  await writeSitemap(episodes, changed, touched);
}

/* episodes.json from the last run. Missing is fine (first run); unreadable is
   not, because it holds every page's slug and losing it would rename pages. */
async function readPrevious(file) {
  let raw;
  try { raw = await readFile(file, "utf8"); } catch (err) {
    if (err.code === "ENOENT") return null;
    throw err;
  }
  try { return JSON.parse(raw); } catch (err) {
    throw new Error(`episodes.json is not valid JSON (${err.message}). Restore it from git before syncing: it holds the page URL of every episode.`);
  }
}

/* ---- Removal guard ----------------------------------------------------
   A removed episode page takes its search traffic with it, so the sync only
   removes pages on its own when YouTube confirms the video is gone (deleted,
   private or unlisted), and never more than maxRemovalsPerRun in one run.
   Anything else stops the run before a single file is written:
     - an episode whose video is still public should not have left the list
       (that is a sync bug, an API hiccup or a config change, not a deletion);
     - several episodes vanishing at once is more likely a fault than intent;
     - page folders that match no episode mean the slugs were lost.
   An intended clean-up goes through with --allow-removals, or
   SYNC_ALLOW_REMOVALS=1 (the "Allow removals" box on a manual workflow run).
   Returns the page folders under episodes/ that are safe to delete.
--------------------------------------------------------------------- */
async function planRemovals({ previous, episodes, cfg, listedIds = new Set(), overCapIds = new Set() }) {
  const current = new Set(episodes.map((e) => e.videoId));
  const missing = previous.filter((e) => e.videoId && !current.has(e.videoId));
  const verdicts = missing.length ? await explainMissing(missing, { cfg, listedIds, overCapIds }) : [];

  // What the clean-up would delete: everything under episodes/ that is not a
  // current episode page or one of its redirect stubs.
  const keep = new Set(episodes.flatMap((e) => [e.slug, ...(e.redirectFrom || [])]));
  let names = [];
  try { names = await readdir(join(ROOT, "episodes")); } catch { /* no pages yet */ }
  const stale = names.filter((name) => !keep.has(name));
  // Folders that belong to the missing episodes are accounted for above; the
  // rest match nothing we know about.
  const explained = new Set(missing.flatMap((e) => [e.slug, ...(e.redirectFrom || [])]));
  const stray = stale.filter((name) => !explained.has(name));

  const stillPublic = verdicts.filter((v) => !v.gone);
  const max = cfg.maxRemovalsPerRun;
  const plural = (n, word) => `${n} ${word}${n === 1 ? "" : "s"}`;
  const reasons = [];
  if (stillPublic.length) {
    reasons.push(`${stillPublic.length} of them ${stillPublic.length === 1 ? "is" : "are"} still public on YouTube, so ${stillPublic.length === 1 ? "its page" : "their pages"} should stay.`);
  }
  if (verdicts.length > max) {
    reasons.push(`${plural(verdicts.length, "removal")} in one run is more than maxRemovalsPerRun (${max}).`);
  }
  if (stray.length) {
    const shown = stray.slice(0, 8).map((name) => `episodes/${name}/`).join(", ");
    reasons.push(`${plural(stray.length, "page folder")} under episodes/ match no episode and would be deleted (${shown}${stray.length > 8 ? ", …" : ""}). That usually means a slug changed without a redirectFrom, or episodes.json lost its slugs: fix that (or restore episodes.json from git) rather than allowing this.`);
  }

  const lines = verdicts.map(({ ep, why }) => `    − EP ${ep.num} "${ep.title}" (${ep.videoId}): ${why}`);
  if (!reasons.length) {
    if (verdicts.length) {
      console.log(`▸ Removing ${plural(verdicts.length, "episode")} that ${verdicts.length === 1 ? "is" : "are"} gone from YouTube:`);
      for (const line of lines) console.log(line);
    }
    return stale;
  }

  const report = [
    ...(verdicts.length ? [`  This run would remove ${plural(verdicts.length, "episode")} from the site:`, ...lines] : []),
    "  Why this needs a decision:",
    ...reasons.map((r) => `    • ${r}`),
  ].join("\n");

  if (ALLOW_REMOVALS) {
    console.warn(`⚠ Removals allowed for this run (--allow-removals / SYNC_ALLOW_REMOVALS).\n${report}`);
    return stale;
  }

  if (process.env.GITHUB_ACTIONS) {
    // Shows on the run's summary page without opening the log.
    console.log(`::error title=YouTube sync stopped: episode pages would be removed::${reasons.join(" ")} Nothing was written. See the log for the list and how to allow it.`);
  }
  throw new Error(
    "Refusing to remove episode pages. Nothing was written.\n" +
    report + "\n" +
    "  If the removals are intended, run the sync once with removals allowed:\n" +
    "    GitHub: Actions → Sync YouTube episodes → Run workflow → tick \"Allow removals\".\n" +
    "    Locally: node scripts/sync-youtube.mjs --allow-removals"
  );
}

/* Asks YouTube about episodes that dropped out of the list. With an API key,
   videos.list returns public and unlisted videos; deleted and private ones
   are simply absent from the response. */
async function explainMissing(missing, { cfg, listedIds, overCapIds }) {
  const found = new Map();
  const ids = missing.map((e) => e.videoId);
  for (let i = 0; i < ids.length; i += 50) {
    const data = await api("videos", { part: "status,contentDetails", id: ids.slice(i, i + 50).join(",") });
    for (const v of data.items || []) found.set(v.id, v);
  }
  return missing.map((ep) => {
    const v = found.get(ep.videoId);
    const listed = listedIds.has(ep.videoId);
    const privacy = v?.status?.privacyStatus;
    if (!v && !listed) return { ep, gone: true, why: "deleted or made private on YouTube" };
    if (v && privacy && privacy !== "public") return { ep, gone: true, why: `set to ${privacy} on YouTube` };
    let why;
    if (overCapIds.has(ep.videoId)) {
      why = `still public, but over the maxEpisodes cap (${cfg.maxEpisodes}); raise maxEpisodes in youtube.config.json to keep it`;
    } else if (v && isoToSeconds(v.contentDetails?.duration || "") < cfg.minDurationSeconds) {
      why = `still public, but now shorter than minDurationSeconds (${cfg.minDurationSeconds}s)`;
    } else if (!listed) {
      why = "still public, but missing from the channel's uploads list";
    } else {
      why = "still in the channel's uploads list, but YouTube returned no details for it";
    }
    return { ep, gone: false, why };
  });
}

/* ---- Slugs: URL for each episode page, stable across runs ------------
   Reuses the slug an episode already had in the previous episodes.json so
   URLs never change when a title gets edited on YouTube.
--------------------------------------------------------------------- */
function slugify(str) {
  let s = String(str)
    .normalize("NFKD").replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/['’]/g, "")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "");
  if (s.length > 72) s = s.slice(0, 73).replace(/-[^-]*$/, ""); // cut at a word boundary
  return s || "episode";
}

/* overrides.json: hand-set title / slug / redirects for the odd video whose
   YouTube title is wrong (EP 2 was uploaded as "full video"). */
let OVERRIDES = null;
async function loadOverrides() {
  if (OVERRIDES) return OVERRIDES;
  try { OVERRIDES = JSON.parse(await readFile(join(ROOT, "overrides.json"), "utf8")); } catch { OVERRIDES = {}; }
  return OVERRIDES;
}
function applyOverrides(episodes, overrides) {
  const fixes = Object.entries(overrides._replace || {});
  const fix = (s) => fixes.reduce((acc, [a, b]) => acc.split(a).join(b), s || "");
  for (const ep of episodes) {
    if (fixes.length) { ep.title = fix(ep.title); ep.description = fix(ep.description); }
    const o = overrides[ep.videoId];
    if (!o) continue;
    if (o.title) ep.title = o.title;
    if (o.slug) ep.slug = o.slug;
    if (o.redirectFrom) ep.redirectFrom = o.redirectFrom;
  }
}

function assignSlugs(episodes, previous) {
  const known = new Map(previous.filter((e) => e.slug).map((e) => [e.videoId, e.slug]));
  const used = new Set();
  const overrides = OVERRIDES || {};
  // Remembered and overridden slugs are claimed first, so a NEW video whose
  // title happens to slugify to an existing episode's slug can never steal
  // that published URL out from under it.
  for (const ep of episodes) {
    let slug = overrides[ep.videoId]?.slug || known.get(ep.videoId);
    if (!slug) continue;
    if (used.has(slug)) slug = `${slug}-${ep.videoId.toLowerCase()}`;
    used.add(slug);
    ep.slug = slug;
  }
  for (const ep of episodes) {
    if (!ep.slug) {
      let slug = slugify(ep.title);
      if (used.has(slug)) slug = `${slug}-${ep.videoId.toLowerCase()}`;
      used.add(slug);
      ep.slug = slug;
    }
    ep.pageUrl = `${SITE}/episodes/${ep.slug}/`;
  }
}

/* ---- Sitemap: homepage + one entry per episode ----------------------- */
async function writeSitemap(episodes, changed, touched = new Set()) {
  const file = join(ROOT, "sitemap.xml");
  const today = new Date().toISOString().slice(0, 10);

  // Previous lastmod per URL, so dates only move when a page really changed.
  const prevLastmod = new Map();
  try {
    const prev = await readFile(file, "utf8");
    for (const m of prev.matchAll(/<loc>([^<]+)<\/loc>\s*<lastmod>(\d{4}-\d{2}-\d{2})<\/lastmod>/g)) {
      prevLastmod.set(m[1], m[2]);
    }
  } catch { /* first run */ }

  const homeLastmod = changed ? today : prevLastmod.get(`${SITE}/`) || today;
  // Episode pages: bump lastmod when this run rewrote the page (new show
  // notes, a transcript added, template changes), so search engines recrawl
  // pages whose content moved after publication. A page new to the sitemap
  // starts at its publish date; an untouched page keeps its previous date.
  const epLastmod = (ep) => {
    const prev = prevLastmod.get(ep.pageUrl);
    if (touched.has(ep.slug) && prev) return today;
    return prev || (ep.publishedAt || today).slice(0, 10);
  };
  const urls = [
    `  <url>\n    <loc>${SITE}/</loc>\n    <lastmod>${homeLastmod}</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>1.0</priority>\n  </url>`,
    `  <url>\n    <loc>${SITE}/about/</loc>\n    <lastmod>${prevLastmod.get(`${SITE}/about/`) || "2026-10-07"}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.8</priority>\n  </url>`,
    ...episodes.map((ep) =>
      `  <url>\n    <loc>${ep.pageUrl}</loc>\n    <lastmod>${epLastmod(ep)}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.7</priority>\n  </url>`),
  ];
  const xml = `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls.join("\n")}\n</urlset>\n`;
  let existing = "";
  try { existing = await readFile(file, "utf8"); } catch { /* none */ }
  if (xml !== existing) {
    await writeFile(file, xml);
    console.log(`✔ Wrote sitemap.xml (${urls.length} URLs).`);
  }
}

/* ---- Episode pages: episodes/<slug>/index.html ----------------------- */
function linkify(escaped) {
  return escaped.replace(/https?:\/\/[^\s<]+[^\s<.,;:!?)\]]/g, (u) =>
    `<a href="${u}" target="_blank" rel="noopener">${u.replace(/^https?:\/\/(www\.)?/, "")}</a>`);
}

function descriptionToHtml(desc, videoId) {
  const text = String(desc || "").replace(/\r\n?/g, "\n").trim();
  if (!text) return "          <p class=\"muted\">Show notes coming soon. Watch the full episode above.</p>";
  const paras = text.split(/\n{2,}/).map((p) => p.trim()).filter(Boolean);
  return paras.map((p) => {
    let html = escapeHtml(p);
    html = linkify(html);
    // Timestamps like 12:34 or 1:02:03 at the start of a line -> seek links
    html = html.replace(/^(\d{1,2}:\d{2}(?::\d{2})?)(?=\s)/gm, (t) => {
      const parts = t.split(":").map(Number);
      const secs = parts.length === 3 ? parts[0] * 3600 + parts[1] * 60 + parts[2] : parts[0] * 60 + parts[1];
      return `<a href="https://www.youtube.com/watch?v=${videoId}&t=${secs}s" target="_blank" rel="noopener">${t}</a>`;
    });
    // Style #hashtags. Only after whitespace/start and starting with a letter,
    // so escaped entities (&#39;) and URL fragments (/page#section) stay intact.
    html = html.replace(/(^|\s)#([A-Za-z]\w*)/g, '$1<span class="muted">#$2</span>');
    // Emoji-led heading lines ("🤝 Connect with Eric") become mono labels in
    // the site's own language. Only short headings: lines with links, emails
    // or real sentence content keep their text as written.
    html = html.split("\n").map((line) => {
      const m = line.match(/^\s*((?:[\p{Extended_Pictographic}\u{FE0F}\u{200D}\u{1F3FB}-\u{1F3FF}]\s*)+)(.+)$/u);
      if (!m) return line;
      const rest = m[2].trim();
      if (rest.length < 2 || rest.length > 40 || rest.includes("<a ") || rest.includes("@")) return line;
      return `<span class="notes-label">${rest}</span>`;
    }).join("\n");
    // A paragraph that is mostly timestamped lines is a chapter list; it gets
    // a class so the CSS can set it in columns.
    const chapterLines = p.split("\n").filter((l) => /^\d{1,2}:\d{2}/.test(l.trim())).length;
    const cls = chapterLines >= 3 ? ' class="chapters"' : "";
    return `          <p${cls}>` + html.replace(/\n/g, "<br />\n          ") + "</p>";
  }).join("\n");
}

function metaDescription(ep, tx) {
  if (tx?.summary) {
    const sum = String(tx.summary).replace(/\s+/g, " ").trim();
    return sum.length > 158 ? sum.slice(0, 155).replace(/\s+\S*$/, "") + "…" : sum;
  }
  const first = String(ep.description || "").replace(/\r\n?/g, "\n").split(/\n{2,}/)[0]
    .replace(/https?:\/\/\S+/g, "").replace(/\s+/g, " ").trim();
  const base = first || `Episode ${ep.num} of Laid Off To 8 Figures: ${ep.title}. Real founders on building 8-figure businesses, hosted by David DiNardo.`;
  return base.length > 158 ? base.slice(0, 155).replace(/\s+\S*$/, "") + "…" : base;
}

function humanDate(iso) {
  if (!iso) return "";
  return new Date(iso).toLocaleDateString("en-US", { year: "numeric", month: "long", day: "numeric", timeZone: "UTC" });
}

function isoDuration(d) {
  const parts = String(d || "").split(":").map(Number);
  if (parts.some(Number.isNaN) || !parts.length) return undefined;
  const [h, m, s] = parts.length === 3 ? parts : [0, parts[0], parts[1]];
  return `PT${h ? h + "H" : ""}${m}M${s}S`;
}

function episodeJsonLd(ep, meta, tx) {
  return JSON.stringify({
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": "PodcastEpisode",
        "@id": `${ep.pageUrl}#episode`,
        name: ep.title,
        url: ep.pageUrl,
        episodeNumber: ep.num,
        description: meta,
        ...(ep.publishedAt ? { datePublished: ep.publishedAt } : {}),
        ...(ep.thumbnail ? { image: ep.thumbnail } : {}),
        ...(isoDuration(ep.duration) ? { timeRequired: isoDuration(ep.duration) } : {}),
        partOfSeries: { "@type": "PodcastSeries", "@id": `${SITE}/#podcast`, name: "Laid Off To 8 Figures", url: `${SITE}/` },
        author: { "@type": "Person", "@id": `${SITE}/#person`, name: "David DiNardo" },
        ...(tx?.guest ? { actor: tx.guest.split(/\s*&\s*/).map((name) => ({ "@type": "Person", name })) } : {}),
        ...(tx?.summary ? { abstract: tx.summary } : {}),
        associatedMedia: { "@id": `${ep.pageUrl}#video` },
      },
      {
        "@type": "VideoObject",
        "@id": `${ep.pageUrl}#video`,
        name: ep.title,
        description: meta,
        thumbnailUrl: ep.thumbnail ? [ep.thumbnail] : undefined,
        uploadDate: ep.publishedAt,
        duration: isoDuration(ep.duration),
        contentUrl: ep.url,
        embedUrl: `https://www.youtube.com/embed/${ep.videoId}`,
      },
      {
        "@type": "BreadcrumbList",
        itemListElement: [
          { "@type": "ListItem", position: 1, name: "Home", item: `${SITE}/` },
          { "@type": "ListItem", position: 2, name: "Episodes", item: `${SITE}/#episodes` },
          { "@type": "ListItem", position: 3, name: ep.title, item: ep.pageUrl },
        ],
      },
    ],
  }, null, 2).replace(/<\//g, "<\\/");
}

/* ---- Transcript data: transcripts/<videoId>.json (optional) --------- */
async function loadTranscript(videoId) {
  try {
    const raw = await readFile(join(ROOT, "transcripts", `${videoId}.json`), "utf8");
    const tx = JSON.parse(raw);
    if (!Array.isArray(tx.segments) || !tx.segments.length) return null;
    return tx;
  } catch {
    return null;
  }
}

function fmtTimestamp(secs) {
  const h = Math.floor(secs / 3600), m = Math.floor((secs % 3600) / 60), s = secs % 60;
  const pad = (n) => String(n).padStart(2, "0");
  return h ? `${h}:${pad(m)}:${pad(s)}` : `${m}:${pad(s)}`;
}

function sectionLabel(n, text) {
  // A real heading, not a div: these labels are the only headings the episode
  // content sections have, so screen readers navigate by them.
  return `        <h2 class="section-label"><span>${String(n).padStart(2, "0")}</span> ${text}</h2>`;
}

/* Builds the numbered content sections of an episode page: summary and
   takeaways (when a transcript file exists), show notes, transcript. */
function episodeSections(ep, tx) {
  const out = [];
  let n = 1;

  if (tx?.summary) {
    out.push(`      <section class="episode-section episode-summary">\n${sectionLabel(n++, "IN THIS EPISODE")}\n        <p class="episode-lede">${escapeHtml(tx.summary)}</p>\n      </section>`);
  }
  if (Array.isArray(tx?.takeaways) && tx.takeaways.length) {
    const items = tx.takeaways.map((t) => `          <li>${escapeHtml(t)}</li>`).join("\n");
    out.push(`      <section class="episode-section episode-takeaways">\n${sectionLabel(n++, "KEY TAKEAWAYS")}\n        <ol class="takeaways">\n${items}\n        </ol>\n      </section>`);
  }

  out.push(`      <section class="episode-section episode-notes">\n${sectionLabel(n++, "SHOW NOTES")}\n        <div class="episode-body">\n${descriptionToHtml(ep.description, ep.videoId)}\n        </div>\n      </section>`);

  if (tx) {
    const words = tx.segments.reduce((a, s) => a + String(s.text).split(/\s+/).length, 0);
    const showSpeakers = tx.speakersVerified === true;
    const paras = tx.segments.map((s) => {
      const t = Number(s.start) || 0;
      const speaker = showSpeakers && s.speaker ? `<span class="tx-speaker">${escapeHtml(s.speaker)}</span>` : "";
      return `            <p><a class="tx-time" href="https://www.youtube.com/watch?v=${ep.videoId}&t=${t}s" target="_blank" rel="noopener" aria-label="Play from ${fmtTimestamp(t)}">${fmtTimestamp(t)}</a>${speaker}${escapeHtml(s.text)}</p>`;
    }).join("\n");
    out.push(`      <section class="episode-section episode-transcript" id="transcript">\n${sectionLabel(n++, "TRANSCRIPT")}\n        <details class="tx-details">\n          <summary class="tx-summary">Read the full transcript <span class="tx-meta">${words.toLocaleString("en-US")} words · ${ep.duration || ""}</span></summary>\n          <div class="tx-body">\n            <p class="tx-note muted">Transcribed automatically and lightly cleaned up; timestamps open the video at that moment.</p>\n${paras}\n          </div>\n        </details>\n      </section>`);
  }

  return { html: out.join("\n\n"), next: n };
}

function navLink(ep, kind) {
  if (!ep) return `<span class="nav-empty" aria-hidden="true"></span>`;
  const label = kind === "prev" ? "&larr; PREVIOUS EPISODE" : "NEXT EPISODE &rarr;";
  return `<a class="${kind}" href="/episodes/${ep.slug}/" rel="${kind}"><span class="nav-label">${label}</span><span class="nav-title">${escapeHtml(ep.title)}</span></a>`;
}

async function writeEpisodePages(episodes, stale = []) {
  const template = await readFile(join(ROOT, "scripts", "episode-template.html"), "utf8");
  const dir = join(ROOT, "episodes");
  await mkdir(dir, { recursive: true });
  let written = 0;
  const touched = new Set(); // slugs whose page content changed this run (feeds sitemap lastmod)

  for (let i = 0; i < episodes.length; i++) {
    const ep = episodes[i];
    const older = episodes[i + 1]; // list is newest-first
    const newer = episodes[i - 1];
    const tx = await loadTranscript(ep.videoId);
    const meta = metaDescription(ep, tx);
    const sections = episodeSections(ep, tx);
    const vars = {
      EPISODE_SECTIONS: sections.html,
      JOIN_NUM: String(sections.next).padStart(2, "0"),
      TITLE: escapeHtml(ep.title),
      META_DESCRIPTION: escapeHtml(meta),
      CANONICAL: ep.pageUrl,
      THUMB: ep.thumbnail || `https://i.ytimg.com/vi/${ep.videoId}/maxresdefault.jpg`,
      VIDEO_ID: ep.videoId,
      NUM: String(ep.num),
      NUM_PADDED: String(ep.num).padStart(2, "0"),
      DATE_ISO: (ep.publishedAt || "").slice(0, 10),
      DATE_HUMAN: humanDate(ep.publishedAt),
      DURATION: escapeHtml(ep.duration || ""),
      DESCRIPTION_HTML: descriptionToHtml(ep.description, ep.videoId),
      JSONLD: episodeJsonLd(ep, meta, tx),
      PREV_LINK: navLink(older, "prev"),
      NEXT_LINK: navLink(newer, "next"),
      YEAR: String(new Date().getFullYear()),
    };
    const html = template.replace(/\{\{(\w+)\}\}/g, (_, k) => (k in vars ? vars[k] : ""));
    const pageDir = join(dir, ep.slug);
    await mkdir(pageDir, { recursive: true });
    const file = join(pageDir, "index.html");
    let existing = "";
    try { existing = await readFile(file, "utf8"); } catch { /* new */ }
    if (existing !== html) { await writeFile(file, html); written++; touched.add(ep.slug); }
  }

  // Redirect stubs for renamed pages (overrides.json redirectFrom).
  for (const ep of episodes) {
    for (const old of ep.redirectFrom || []) {
      if (old === ep.slug) continue;
      const stubDir = join(dir, old);
      await mkdir(stubDir, { recursive: true });
      const target = `${SITE}/episodes/${ep.slug}/`;
      const stub = `<!DOCTYPE html>\n<html lang="en"><head><meta charset="UTF-8"><title>${escapeHtml(ep.title)}</title>\n<link rel="canonical" href="${target}">\n<meta http-equiv="refresh" content="0; url=${target}">\n<meta name="robots" content="noindex">\n</head><body><p>This episode moved to <a href="${target}">${target}</a>.</p></body></html>\n`;
      const stubFile = join(stubDir, "index.html");
      let existing = "";
      try { existing = await readFile(stubFile, "utf8"); } catch { /* new */ }
      if (existing !== stub) { await writeFile(stubFile, stub); console.log(`✔ Redirect: episodes/${old}/ → ${ep.slug}/`); }
    }
  }

  // Remove pages for episodes that no longer exist (deleted / private videos).
  // planRemovals() vetted this list before anything was written.
  for (const name of stale) {
    await rm(join(dir, name), { recursive: true, force: true });
    console.log(`✔ Removed stale episode page: episodes/${name}/`);
  }
  if (written) console.log(`✔ Wrote ${written} episode page(s) under episodes/.`);
  return touched;
}

/* ---- Replace the text between two HTML comment markers --------------- */
function replaceBetween(html, START, END, inner) {
  const s = html.indexOf(START);
  const e = html.indexOf(END);
  if (s === -1 || e === -1 || e < s) return html;
  return html.slice(0, s) + START + inner + END + html.slice(e + END.length);
}

function escapeHtml(str) {
  return String(str).replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  })[c]);
}

/* ---- Pre-render the episode list into index.html --------------------
   Crawlers and link previews don't run script.js, so the titles live in
   the HTML itself. Episodes past INITIAL_VISIBLE get `hidden`; script.js
   reveals them on VIEW MORE and reads the inline JSON for search.
--------------------------------------------------------------------- */
const INITIAL_VISIBLE = 5;

/* Homepage rows show a short label, like a guest list: the guest's name from
   the transcript file, or a hand-written label from labels.json for solo
   episodes. The full title stays in the link's title/aria-label and on the
   episode page. */
async function loadLabels() {
  try { return JSON.parse(await readFile(join(ROOT, "labels.json"), "utf8")); } catch { return {}; }
}
function trimTitle(title) {
  const head = title.split(/[:|.—–]/)[0].trim();
  if (head.length >= 8 && head.length <= 34) return head;
  if (title.length <= 34) return title;
  const words = title.split(/\s+/); let out = "";
  for (const w of words) { if ((out + " " + w).trim().length > 30) break; out = (out + " " + w).trim(); }
  return out + "\u2026";
}
/* Label + kind ("guest" or "solo") for the homepage filter. A labels.json
   entry marks a solo episode by definition; a transcript guest marks a guest
   episode; anything else (no transcript yet, or guest: null) is solo. */
async function episodeLabel(ep, labels) {
  if (labels[ep.videoId]) return { label: labels[ep.videoId], kind: "solo" };
  const tx = await loadTranscript(ep.videoId);
  if (tx && tx.guest) return { label: tx.guest, kind: "guest" };
  return { label: trimTitle(ep.title), kind: "solo" };
}

function episodeRow(ep, i) {
  const hidden = i >= INITIAL_VISIBLE ? " hidden" : "";
  const latest = ep.latest ? '<span class="ep-latest">LATEST</span>' : "";
  return (
    `      <li${hidden} data-kind="${ep.kind || "solo"}">\n` +
    `        <a class="episode-row" href="/episodes/${ep.slug}/" data-num="${ep.num}" title="${escapeHtml(ep.title)}" aria-label="Episode ${ep.num}: ${escapeHtml(ep.title)}">\n` +
    `          <span class="ep-num">${String(ep.num).padStart(2, "0")}</span>\n` +
    `          <span class="ep-title">${escapeHtml(ep.label || ep.title)}</span>\n` +
    `          <span class="ep-meta">${escapeHtml(ep.duration || "")}${latest}</span>\n` +
    `        </a>\n` +
    `      </li>\n`
  );
}

async function updateEpisodeList(episodes) {
  const file = join(ROOT, "index.html");
  let html;
  try { html = await readFile(file, "utf8"); } catch { return; }

  const labels = await loadLabels();
  for (const ep of episodes) {
    const { label, kind } = await episodeLabel(ep, labels);
    ep.label = label;
    ep.kind = kind;
  }

  const rows = "\n" + episodes.map(episodeRow).join("") + "        ";
  let out = replaceBetween(html, "<!-- EPISODES_LIST_START -->", "<!-- EPISODES_LIST_END -->", rows);

  const remaining = Math.max(0, episodes.length - INITIAL_VISIBLE);
  const viewMore = remaining
    ? `<button type="button" class="view-more">VIEW MORE (${remaining})</button>`
    : `<button type="button" class="view-more" hidden>VIEW MORE</button>`;
  out = replaceBetween(out, "<!-- VIEW_MORE_START -->", "<!-- VIEW_MORE_END -->", viewMore);

  const data = episodes.map(({ num, title, label, kind, duration, slug, latest }) => ({ num, title, label, kind, duration, url: `/episodes/${slug}/`, ...(latest ? { latest } : {}) }));
  // "</" can't appear inside a <script> body; JSON.stringify never emits it unescaped after this.
  const json = JSON.stringify(data).replace(/<\//g, "<\\/");
  out = replaceBetween(out, "<!-- EPISODES_DATA_START -->", "<!-- EPISODES_DATA_END -->",
    `\n  <script id="episodes-data" type="application/json">${json}</script>\n  `);

  if (out !== html) {
    await writeFile(file, out);
    console.log(`✔ Rendered ${episodes.length} episodes into index.html.`);
  }
}

/* ---- Inject per-episode JSON-LD into index.html --------------------- */
async function updateEpisodeStructuredData(episodes) {
  const START = "<!-- EPISODES_JSONLD_START -->";
  const END = "<!-- EPISODES_JSONLD_END -->";
  const file = join(ROOT, "index.html");
  let html;
  try { html = await readFile(file, "utf8"); } catch { return; }
  const s = html.indexOf(START);
  const e = html.indexOf(END);
  if (s === -1 || e === -1 || e < s) return;

  const jsonld = {
    "@context": "https://schema.org",
    "@type": "ItemList",
    name: "Episodes — Laid Off To 8 Figures",
    itemListElement: episodes.map((ep, i) => ({
      "@type": "ListItem",
      position: i + 1,
      item: {
        "@type": "PodcastEpisode",
        "@id": `${ep.pageUrl}#episode`,
        name: ep.title,
        url: ep.pageUrl,
        ...(ep.publishedAt ? { datePublished: ep.publishedAt } : {}),
        ...(ep.thumbnail ? { image: ep.thumbnail } : {}),
        partOfSeries: {
          "@type": "PodcastSeries",
          name: "Laid Off To 8 Figures",
          url: "https://laidoffto8figures.com/",
        },
      },
    })),
  };

  const block =
    START +
    '\n  <script type="application/ld+json">\n' +
    // "</" can't appear inside a <script> body (a title containing "</script"
    // would end the block early); escape it like the other inline JSON blocks.
    JSON.stringify(jsonld, null, 2).replace(/<\//g, "<\\/") +
    "\n  </script>\n  " +
    END;
  const out = html.slice(0, s) + block + html.slice(e + END.length);
  if (out !== html) {
    await writeFile(file, out);
    console.log(`✔ Updated episode structured data in index.html.`);
  }
}

// Pure helpers, exported for the test suite (scripts/sync-youtube.test.mjs).
export { slugify, isoToSeconds, fmtDuration, cleanTitle, escapeHtml, descriptionToHtml, assignSlugs, metaDescription };

// Run only when executed directly, not when imported by the tests.
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  main().catch((err) => {
    console.error("✖", err.message);
    process.exit(1);
  });
}

// touched 2026-10-15 to trigger a sync run

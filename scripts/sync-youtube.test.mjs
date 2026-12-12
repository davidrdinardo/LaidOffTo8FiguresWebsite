/**
 * Unit tests for the pure helpers in sync-youtube.mjs.
 * Run with:  node --test scripts/*.test.mjs
 * CI runs these on every pull request (.github/workflows/ci.yml).
 */
import { test } from "node:test";
import assert from "node:assert/strict";
import {
  slugify,
  isoToSeconds,
  fmtDuration,
  cleanTitle,
  escapeHtml,
  descriptionToHtml,
  assignSlugs,
  metaDescription,
} from "./sync-youtube.mjs";

test("escapeHtml escapes the five specials and nothing else", () => {
  assert.equal(escapeHtml(`<a href="x">&'</a>`), "&lt;a href=&quot;x&quot;&gt;&amp;&#39;&lt;/a&gt;");
  assert.equal(escapeHtml("plain text"), "plain text");
});

test("isoToSeconds parses hours/minutes/seconds and day components", () => {
  assert.equal(isoToSeconds("PT1H2M3S"), 3723);
  assert.equal(isoToSeconds("PT45S"), 45);
  assert.equal(isoToSeconds("PT3M"), 180);
  // A >24h livestream VOD must not read as 0s (it would be dropped as a Short)
  assert.equal(isoToSeconds("P1DT2H3M4S"), 93784);
});

test("fmtDuration formats with and without hours", () => {
  assert.equal(fmtDuration(3723), "1:02:03");
  assert.equal(fmtDuration(627), "10:27");
});

test("cleanTitle strips pipe suffixes and hashtags", () => {
  assert.equal(cleanTitle("Great Episode | Laid Off To 8 Figures"), "Great Episode");
  assert.equal(cleanTitle("Launch day #business #startup"), "Launch day");
  assert.equal(cleanTitle("   "), ""); // degenerate input stays safe
});

test("descriptionToHtml: escaped apostrophes survive the hashtag pass", () => {
  const html = descriptionToHtml("Here's why it won't fail", "VID1234567A");
  assert.ok(html.includes("Here&#39;s why it won&#39;t fail"), html);
  assert.ok(!html.includes('muted">#39'), "apostrophe entity must not be styled as a hashtag");
});

test("descriptionToHtml: real hashtags are styled, URL fragments are not", () => {
  const html = descriptionToHtml(
    "Watch #CanadianBusiness grow at https://example.com/page#section today",
    "VID1234567A"
  );
  assert.ok(html.includes('<span class="muted">#CanadianBusiness</span>'), html);
  assert.ok(html.includes('href="https://example.com/page#section"'), "href must stay intact");
});

test("descriptionToHtml: leading timestamps become seek links", () => {
  const html = descriptionToHtml("02:12 The Norm Won't Sell", "VID1234567A");
  assert.ok(html.includes("watch?v=VID1234567A&t=132s"), html);
});

test("descriptionToHtml: empty description renders the coming-soon note", () => {
  assert.ok(descriptionToHtml("", "VID1234567A").includes("Show notes coming soon"));
});

test("descriptionToHtml: emoji heading lines become mono labels, contact lines don't", () => {
  const html = descriptionToHtml(
    "🤝 Connect with Eric\nWebsite: zenbooks.ca\n\n📧 Business inquiries: me@daviddinardo.com",
    "VID1234567A"
  );
  assert.ok(html.includes('<span class="notes-label">Connect with Eric</span>'), html);
  assert.ok(html.includes("📧 Business inquiries: me@daviddinardo.com"), "email line stays verbatim");
});

test("descriptionToHtml: 3+ timestamped lines mark the paragraph as a chapter list", () => {
  const chapters = "00:00 Intro\n02:24 The Middle\n05:56 The End";
  const html = descriptionToHtml(chapters + "\n\nJust one 02:12 reference here", "VID1234567A");
  assert.ok(html.includes('<p class="chapters">'), html);
  assert.equal((html.match(/class="chapters"/g) || []).length, 1, "prose paragraph is not a chapter list");
});

test("slugify produces stable lowercase hyphenated slugs", () => {
  const s = slugify("He Ran a Law Firm. Then Built a $3M Empire!");
  assert.match(s, /^[a-z0-9-]+$/);
  assert.ok(!s.startsWith("-") && !s.endsWith("-"));
});

test("assignSlugs: a remembered slug is never stolen by a new same-title upload", () => {
  const previous = [{ videoId: "OLD12345678", slug: "my-great-title" }];
  // Newest first: the NEW colliding upload is assigned before the incumbent.
  const episodes = [
    { videoId: "NEW12345678", title: "My Great Title" },
    { videoId: "OLD12345678", title: "My Great Title" },
  ];
  assignSlugs(episodes, previous);
  assert.equal(episodes[1].slug, "my-great-title", "incumbent keeps its published URL");
  assert.equal(episodes[0].slug, "my-great-title-new12345678", "newcomer gets a suffixed slug");
});

test("assignSlugs: unchanged catalog reuses every slug verbatim", () => {
  const previous = [
    { videoId: "A1234567890", slug: "first-episode" },
    { videoId: "B1234567890", slug: "second-episode" },
  ];
  const episodes = [
    { videoId: "B1234567890", title: "Retitled Second Episode" },
    { videoId: "A1234567890", title: "First Episode" },
  ];
  assignSlugs(episodes, previous);
  assert.equal(episodes[0].slug, "second-episode", "a retitle must not move the page");
  assert.equal(episodes[1].slug, "first-episode");
});

test("metaDescription trims long summaries to ~158 chars on a word boundary", () => {
  const long = "word ".repeat(60).trim();
  const out = metaDescription({ description: "" }, { summary: long });
  assert.ok(out.length <= 158, `length ${out.length}`);
  assert.ok(out.endsWith("…"));
});

# Personal brand post formats — David DiNardo

David's own cheat sheet (added 2026-10-16), corrected in place on Dec 1 2026 so that it no longer contradicts SKILL.md. The paste-ready spec for every platform. Where the two still differ, SKILL.md wins. What was changed is listed at the end.

Voice: first person, plain, short sentences, no corporate words. Sounds like
David talking, not a script. One personal line per post connecting the lesson
to his own experience. Taxifi is lowercase in prose and appears as a
"Powered by" line, never as the subject.

Clips under 3 minutes ship as a set of three files from one cut (TikTok, YouTube
Shorts, Instagram Reel). Over 3 minutes = sell the full episode, not the clip.

---

## YouTube — full episode

Title (guest):  First Last: Hook            e.g. "Sergey Poltev: Your AI Is Only as Secure as Your Password"
Title (solo):   Hook only                   e.g. "The 4-Question Meeting I Stole From the Military"

Description:
  1–2 paragraphs — who the guest is, what the arc is, why it's worth an hour.
  Chapters — first line 00:00, MM:SS throughout, hook-style titles not topic labels. (Added Dec 8 2026: each title begins with a letter or a digit; the player drops a "$" or a quotation mark at the start.)
  Connect with [Guest] — LinkedIn / website / book.
  Get in Touch — laidoffto8figures.com, @davidrdinardo / @laidoffto8figures.
  Powered by Taxifi — one line + https://taxifi.ai
  Disclaimer — "This content is for general information only and is not financial, tax or legal advice."
  5 hashtags, always including #LaidOffTo8Figures #OttawaBusiness.
Tags: 15–20 comma-separated terms on a separate line.

## YouTube — Shorts (clip under 3 min)

Title:            hook only, never the guest's name first (guest and solo clips alike)
Description:      2–3 sentences in David's voice + "Full episode: [link]" + 5 hashtags + #Shorts
Pinned comment:   one line + episode link (added manually after it's live)
Frame-one hook:   the title burned into the first three seconds, in the two looks of the lo8f-tiktok-clips skill
Set Related video → full episode.

## Instagram — Reel (same clip)

Line 1:   "Comment EPISODE and I'll send you the full episode."   ← trigger first
Body:     3–5 short lines, more line breaks than LinkedIn, punchier
Last:     "Comment EPISODE for the full conversation."            ← trigger again
Hashtags: 5, dot-spaced, always #LaidOffTo8Figures · #OttawaBusiness
Mechanics: post from @davidrdinardo → Ottawa location → collab-invite
          @laidoffto8figures → tag guest. SOLO clip: no collab, no guest tag.
Never reuse the LinkedIn caption here or vice versa.

## Instagram — carousel

Upload the 10 JPEGs (1080×1080 square set), never the PDF.
Caption: trigger line → 2–3 line hook → "Swipe." → trigger line → 5 hashtags.

## TikTok

Line 1 is the hook (that's all that shows).
3–4 lines max. "Full episode link in bio."
5 inline hashtags, no dot-spacing. Same on-screen text as the Short.

## LinkedIn — episode post / carousel

Hook in the first 3 lines (all that shows before "see more").
Short paragraphs, story-led, founder voice. One line tying it to David's own experience.
No hashtags. No link in the body — "Link in the comments." then post the link
as the FIRST COMMENT.
Close with a question inviting disagreement ("Which one would you push back on?").
Tag the guest in the caption.
Carousel = PDF via "+ → Add a document". Document title under 58 characters.
Never drag-and-drop, never the photo button.

## Spotify

Same title as YouTube, exactly. Hook in first two lines.
"In this episode:" with → bullets. No hashtags. No links — "search [name] on
Laid Off to 8 Figures" instead. Same Powered by / disclaimer tail.
Description limit is 4,000 characters.
Thumbnail: the same YouTube thumbnail as a JPEG under 3 MB (1920×1080). The guest
composite comes out of the thumbnail pipeline as a ~350 KB JPEG already, so one
link serves YouTube and Spotify. A solo thumbnail generated as a Higgsfield PNG
(~3.8 MB) is rejected — "File size must be less than 3 MB" — and gets converted in
the Higgsfield sandbox (recipe in references/thumbnail.md). Deliver it as a file card — pull the
JPEG through sandbox_exec image_paths and SendUserFile it (references/thumbnail.md, step
6) — with the CloudFront link as the backup. Always include it with the Spotify package.

## Always check before posting

- Guest name spelling (Descript mangles names: Taxify→Taxifi, Involta→Envolta, 529→5to9).
- Burned-in captions for brand names.
- Clip in/out points — trim mid-word starts and ends.
- Episode number on anything that shows it.

---

## What was changed in this sheet since Oct 16 2026 (the lines above already say the new thing)

- **Shorts titles**: hook only, never the guest's name first. SKILL.md has the reason. (The sheet used to say "Guest: Quoted Hook".)
- **Frame-one hook**: the burned-in title is now the two looks in the `lo8f-tiktok-clips` skill (approved Nov 1 2026), not caps under 8 words.
- **Clip length**: about 30 seconds on every network (David, Nov 18 2026).
- **Spotify art**: since episode 63 David also gets a 3000x3000 square cover.
- **Instagram**: Reels now go through Metricool as drafts; the Ottawa location is still added by hand.
- **Hashtags on Instagram**: five, not ten, on Reels and carousels since episode 68 (Dec 2026). SKILL.md has the reason. (The sheet used to say ten.)
- **Clips ship as three files** (TikTok, YouTube Shorts, Instagram Reel), not a pair: the Reel has its own layout.
- **Instagram carousel**: its own square layout from `carousel.py`, with a "Comment EPISODE" close.

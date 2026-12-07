---
name: "podcast-with-guest"
description: "Packages a GUEST episode of David DiNardo's 'Laid Off to 8 Figures' podcast (David interviewing someone, two people on camera): the YouTube title, description, chapters and tags, the Spotify copy, the two-face thumbnail and square cover cut from the real footage, the trailer, Shorts, Reels and TikToks, the LinkedIn and Instagram carousel, posting through Metricool after David approves, and the website transcript. Use it whenever David names or uploads a recording with a guest, says 'podcast with guest', 'guest episode', 'interview', 'I had someone on', 'release the episode', or asks for a title, caption, thumbnail, trailer, clips, reels, carousel or anything else for an episode where another person is on with him, even if he asks for only one piece. Recordings where David is alone belong to the solo-podcast skill; the vertical clips themselves are cut with lo8f-tiktok-clips."
---

# Laid Off to 8 Figures — Podcast with Guest

David DiNardo hosts *Laid Off to 8 Figures* (founders who were laid off or walked away and built something real). He also runs Taxifi, an AI bookkeeping/tax/payroll platform for incorporated Canadian SMBs. The podcast is a one-way valve into Taxifi; Taxifi appears as a "Powered by" sponsor, never as the channel's identity.

**This skill is for episodes with a guest.** A solo episode (David alone, talking to camera) uses the `solo-podcast` skill: different thumbnail, first-person copy, a different deliverable list. The two are kept separate on purpose (David, Oct 2026 and again Nov 30 2026: "I want to separate it from the solo skill"); this one depends on nothing in the solo skill. The vertical clips are cut with `lo8f-tiktok-clips`, which serves both.

**Where this text comes from.** David saved the first version on Oct 23–26 2026 ("okay save this skill as Podcast with Guest"). It vanished from his account between Nov 14 and Nov 16. On Nov 30 2026 its full text, both reference sheets and the three thumbnail scripts were recovered from the session where it was last loaded, and this file is that text brought up to date with what changed afterwards (the Nov 1 clip format, drafts before posting, the episode 63 thumbnail). The carousel generator was not recovered and was rebuilt on episode 68; no trailer recipe was ever written, and the one here is still a proposal.

**These files are public.** The repo is public and GitHub Pages serves `.claude/` on laidoffto8figures.com. Write nothing here David would not want a stranger to read: no credentials, no private numbers, nothing about a guest or an episode that has not been released.

## Weekly rhythm (David, 2026-10-26)

**Every Monday: a solo episode. Every Wednesday: a guest episode.** The deliverable list below **will change week to week**: when David adds, drops or reshapes something, update this file in the same session and push it to the default branch so the next episode starts from the new state. Nothing is on a schedule (his call, "do not put it on a schedule yet"): each episode is produced in a session when he uploads the recording.

## Deliverables — guest episode

1. **YouTube copy:** title `First Last: Hook` with two or three alternates, description (hook paragraphs, chapters, Connect with the guest, Get in Touch, Powered by, disclaimer, 5 hashtags) and a Tags line. **David uploads the full episode himself from Descript** (why: "Posting").
2. **Spotify copy:** identical title, description with → bullets, no hashtags, no links.
3. **Thumbnail and square cover:** the two-face composite cut from the real footage, as file cards (variants A and B, then the one he picks), with CloudFront links as backup. The 1920×1080 JPEG serves YouTube and Spotify; since episode 63 he also gets a 3000×3000 square cover.
4. **Three clips,** each built with `lo8f-tiktok-clips` as three files (TikTok, YouTube Shorts and an Instagram Reel file with its own layout), each with a YouTube Short package, an Instagram Reel caption and a TikTok caption, plus the recommendation of which Reel promotes the episode on launch day (the one that makes the thumbnail's promise, and the guest's own win so they reshare it). More clips when he asks; episode 63 ended with fourteen, episode 68 had five.
5. **LinkedIn and Instagram carousel:** the 10-slide PDF for LinkedIn with its caption, document title and first comment, and a separately laid-out set of ten 1080×1080 squares for Instagram with its own caption. On episode 68 he asked for the two one after the other ("now do the linkedin carousel", then "now do the instagram carousel"): deliver both in one go.
6. **Trailer,** when he asks for one (added Nov 30 2026; see "Trailer").
7. **Website transcript** pushed to the site repo under the live YouTube video ID.
8. **Posting:** drafts in Metricool, live only after his yes.
9. **This skill,** updated and pushed whenever a format decision changed during the episode.

The episode is not done until every item exists, whatever he asked for first. He usually asks for one piece at a time: deliver that piece, and say in a line what the release still needs.

## Standing rules

- **Packaging is a read job; deliver it straight away.** A title, a description, a caption: he "expects the package immediately, formatted for copy-paste". No plan, no preamble.
- **Anything that edits in Descript, spends credits or posts gets his yes first.** His words: "tell me what you are going to do before you start creating so I can approve it" (episode 64) and "I want to approve them before they go out" (Nov 16 2026). He has also said "I don't want to have to approve each time". (Claude's reading: one plan before building, one approval before posting, and no more questions in between; make the call and say what was decided.) The plan is one message: the recording and its length, the episode number, the guest and the spelling to confirm, the title and thumbnail headlines, each clip (hook, source, speaker), the trailer lines if there is one, the expected Descript credits (25 to 30 a clip: episode 68's five clips and one fix came to about 150) and the questions only he can answer.
- **Treat his Descript drive as read-only unless he asked for an edit**, and never edit the original composition: every Underlord call targets a NEW composition's id. Underlord edits the original by default and has done so by accident. After every Underlord job, `get_project` and compare the original composition's length with what it was: on episode 68 a job that was told to copy from the original also took 1.1 seconds out of it, and a second job had to put it back.
- **Look for what should not go out.** Other companies, named people, deals in progress, money figures, politics, swearing. Raise each with a recommendation. A guest's story about a third party is the guest's to tell; a clip or thumbnail that headlines it is David's choice and worth a check with the guest.
- **Working renders are private**: `access_level: "private"` on every `publish_project` call.
- **Nothing on a recurring schedule.** One-off scheduled posts and one-off check-ins only.
- **Sandbox calls end at 60 seconds** (120 with `timeout_seconds: 120`), and a `background: true` job is stopped at 15 minutes: split longer work into chunks. Poll a background job's log and exit file. A call that "timed out" may have finished: look before repeating it.
- **The old auto-poster is switched off.** The scheduled task "Descript Shorts → YouTube queue" used to queue for YouTube any Descript project with exactly one video composition under three minutes and "reel", "short" or "done" in its name. David had it disabled on Dec 1 2026 ("switch off the old auto-poster"); it still exists and could be turned back on. Check `list_triggers` once at the start of an episode: if it is enabled again, never create a single-composition Descript project with one of those words in its name (name a transfer project like "LO8F ep68 transfer 1"). The uploader on his Mac mini that the task fed still runs hourly and posts whatever is already in its queue folder.
- **Tool names**, since they load on demand (`ToolSearch`, `select:<names>`): Descript `list_projects`, `get_project`, `export_transcript`, `publish_project`, `prompt_project_agent` (this is Agent Underlord), `wait_for_job`, `import_media`; Higgsfield `sandbox_exec`, `media_upload`, `media_confirm`, `upscale_image`, `remove_background`; Metricool `createScheduledPost`, `updateScheduledPost`, `getScheduledPosts`, `getBrandSettings`; one-off check-ins `mcp__claude-code-remote__send_later`.
- **Expect the session to restart.** Descript jobs and sandbox background jobs survive it. Note every job id, composition id, media id and link as it appears.

## Getting the transcript from Descript

When David names a clip or episode instead of pasting it, pull it rather than asking him to paste. `list_projects` (sort by `updated_at`, desc) → `get_project` → `export_transcript` with `format: "txt"` and `timecodes: {on_paragraphs: true, on_speakers: true}`. A full guest episode is 60,000–120,000 characters and is saved to a file: read all of it, in parts.

**Project names do not identify anything.** His drive has no folders and names collide constantly. A name match is a candidate, never an answer. When a name matches more than one project, take the one he touched most recently, name it back to him with its date in one line, and keep going. Raw recordings are named like `David_Oct16_10-47-04_2c20ed0f _kzx1djqh`.

**Cross-check the duration before packaging.** When a composition is a clean multiple of its source media, the clip is on the timeline more than once and the transcript reads as though he repeated himself. Say so with both numbers; it is an edit bug, not a speaking style.

**Speaker labels are usually missing.** Exports come back as merged paragraphs with the crosstalk run together: "hired technicians- Yep ... and look at it" is two people. A clip being David's or the guest's changes the framing, the tagging and the collab decision, so work out who is speaking from the content and say which reading you took in one line.

## Brand canon (do not re-derive these)

- **Handles:** Instagram personal @davidrdinardo (all Reels post here), podcast @laidoffto8figures (added as Instagram Collaborator on every guest post). LinkedIn: linkedin.com/in/davidrdinardo. YouTube: @davidrdinardo (channel name "David DiNardo | Laid Off to 8 Figures"). TikTok: @davidrdinardo.
- **Identity line (same everywhere):** laid off in 2014 → built & sold two 7-figure firms → now building Taxifi, AI accounting for small business. Host of Laid Off to 8 Figures. Don't drift from it in bios or intros.
- **Sites:** laidoffto8figures.com (podcast), daviddinardo.com (personal), taxifi.ai.
- **Host:** Spotify for Creators. Upload once → Apple auto-syncs.
- **Location tag:** Ottawa on every Instagram post.
- **Taxifi is lowercase** in prose; the promo code is `LAIDOFFTO8FIGURES` (1 month free).
- **Comment triggers:** LAIDOFF, EPISODE, PODCAST are live in Stan Store AutoDM. Any *new* keyword must be wired and tested in Stan before the post goes live; flag this every time a new trigger is used.

## Standing blocks

**Get in Touch (every YouTube description):**
```
📬 Get in Touch with David
Instagram: 📸 https://www.instagram.com/davidrdinardo
LinkedIn: 💼 https://www.linkedin.com/in/davidrdinardo
Website: https://laidoffto8figures.com
Email: me@daviddinardo.com
```

**Powered by (every episode, both platforms):**
```
🚀 Powered by
Taxifi —
AI-powered bookkeeping, tax & payroll for incorporated Canadian businesses. Visit https://taxifi.ai and use code LAIDOFFTO8FIGURES for 1 month FREE.
```

**Disclaimer (any episode touching money, tax, or investing):**
`This content is for general information only and is not financial, tax or legal advice.`

## Platform formats

`references/post-formats.md` is David's own one-page spec of every platform's format (Oct 16 2026, corrected in place on Dec 1 2026). The sections below add the reasoning and the edge cases, and **this file wins wherever the two differ**.

### Length decides what you're selling

**Under 3 minutes → sell the moment**: the clip set below. **Over 3 minutes → sell the full episode**: a title and caption that promote the *conversation*, not the excerpt. A four-minute excerpt is a sample, not a scroll-stopper: say who the guest is, what the arc is and why it is worth an hour, and point the CTA at the episode.

### YouTube — full episode
- Title: **`[First Last]: [Hook]`** (name first, for website integration). One recommended title plus 2–3 alternates.
- Description: 1–2 paragraph hook (who the guest is, the arc, why it is worth an hour), chapters, "🤝 Connect with [First name]" (website, LinkedIn, book, Instagram), Get in Touch, Powered by, disclaimer, 5 hashtags always including #LaidOffTo8Figures #OttawaBusiness. A real one is in `references/examples.md`.
- Chapters: first line `00:00`, generated from transcript timestamps, hook-style titles, not topic labels ("The Man by the River: Three Heart Attacks", not "Guest anecdote"). Keep every timestamp in the same shape (`00:51`, not `0:51`). Episode 61 had 15 for 71 minutes, episode 63 had 28 for 114.
- A `Tags:` line after the description, comma-separated, 15–20 terms.

### YouTube — clips/Shorts
Four things per clip: **Title**, **Description** (2–3 sentences + `Full episode: <link>` + 5 hashtags + `#Shorts`), **Pinned comment** (one line + link; added by hand after it is live), and the **hook text** burned into the first three seconds. Set Related video → full episode.

**Short-form titles never start with the guest's name.** On Shorts, Reels and TikTok the viewer doesn't know the guest, so a name in the title is dead space where the hook should be. The channel's own numbers bear this out: hook-only Shorts like "Their Best People Are 17 to 22" ran 1.1–1.9K while guest-named clips from the same episodes sat at 15–300. The Short title, the Reel caption's first line, the TikTok title and the hook text all lead with the line itself. The guest is still credited: in the description, the caption body, the LO8F tag on the clip, and the guest tag.

**Clips ship as a set: one cut, three files** (TikTok, YouTube Shorts, Instagram Reel). Write all three packages in one response even when David names only one. Every clip is posted to YouTube and TikTok; a Reel is posted for the clips he asks for (episode 68: three of the five). They are written separately from the same clip, because the CTA mechanics differ (a link on YouTube, a comment trigger on Instagram, "link in bio" on TikTok).

### Spotify
Same title as YouTube, exactly. Hook in the first two lines. "In this episode:" with `→` bullets. No hashtags. Links don't reliably work: say "search [name] on Laid Off to 8 Figures" instead of a URL. Same Powered by and disclaimer tail, with no Connect or Get in Touch block (links do not work there). 4,000 character limit. Always deliver the art with it: the thumbnail JPEG (under 3 MB) and the square cover.

### LinkedIn
- Carousels outperform trailer videos: default to a carousel for episode launches.
- **PDF only, via the document flow:** Start a post → "+" → "Add a document" → select PDF → a hook-style Document title under 58 characters. Never drag-and-drop, never the photo button.
- Link in the **first comment**, never the post body. No hashtags.
- Caption: hook in the first ~3 lines, David's raw first-person voice, one personal line connecting the guest's lesson to his own experience, close with a question inviting disagreement ("which one would you push back on?"). Tag the guest in the caption (David does the tagging when he posts; say where the name is).

### Instagram
- Reel caption: "Comment EPISODE and I'll send you the full episode." first, 3–5 short lines, "Comment EPISODE for the full conversation." last, **five** hashtags dot-spaced, always #LaidOffTo8Figures · #OttawaBusiness. (It was ten until episode 68. Several 2026 sources report that Instagram now caps a post at five; no official page could be reached to confirm it, and five is safe either way. Claude's call, not David's: if he asks for ten again, go back.)
- Post from @davidrdinardo → collab-invite @laidoffto8figures → tag the guest → Ottawa location.
- Carousels: the ten 1080×1080 JPEGs that `carousel.py` lays out for the square, never the PDF and never the 4:5 slides shrunk onto a square.
- Never reuse a LinkedIn caption on Instagram or the other way round (`references/platform-differences.md`).

### When the clip is David talking, not the guest
Package it in first person and say so: host clips build his authority rather than borrowing the guest's. The posting mechanics flip with it: skip the collab invite and the guest tag unless the guest appears in the clip, because a tag reads as a claim they said something they didn't. When David quotes a guest in a clip that is otherwise his, credit them out loud in the caption.

## The thumbnail — real faces, never generated

**Locked 2026-10-23 — David: "This is perfect and how I want to do the thumbnail moving forward."** Modelled on Diary of a CEO: two very large edge-cropped faces, guest LEFT, David RIGHT, near-black backdrop, three centred Title Case white lines with one line on a red-orange bar, small white "LO8F" badge top-left. Do not restyle it or offer alternatives to it; change only the three lines and the frames per episode. **The faces are frames from the episode recording, upscaled and cut out, never generated**: generated faces were rejected twice ("the images don't look like us"). **The type never touches a face** ("make sure the text do not exceed on the faces"): every line keeps at least 60 px clear of both silhouettes, and `thumb_compose.py` measures and prints the gaps.

The newest approved one is episode 63, where he asked for the title "bigger a bolder ... everything else remains the same": Montserrat Black at 126 px, faces at 9 % and 91 % of the width, plus a square cover for Spotify. Build to that.

The three lines are the episode's claim, 2–3 words each, number-led when there is a number ("$25 Million / Raised With / No VCs"), pulled from the recommended title so thumbnail and title make the same promise. He changes his mind on headlines, so show two or three before polishing one. Pairing to look for in the frames: **guest mid-sentence with energy, David listening with a finger at his temple** (his pick); the alternate is guest laughing and David looking straight at camera.

**What episode 68 settled (Nov 30 2026).** Three rounds of feedback, in his words: "looks very AI generated clean it up", then, pointing at the episode 63 thumbnail, "I like how that one is laid out for the podcast guest", then of a posed portrait against studio frames, "I like the 2nd or third one as its more real life". What follows from that:
- **David's side is a candid studio frame of him**, mid-conversation: listening with a hand at his temple, or looking toward the guest. Not his half of a selfie (he holds the phone, so his face is closest to the lens and distorts: "[the guest] looks great mine does not"), and not a posed smiling portrait. First choice is a frame from the episode itself; when the recording cannot be reached, the approved studio frames of him in his Higgsfield library are listed in `references/thumbnail.md`. Tell him which recording the frame is from.
- **The guest may come from a selfie or a photo David sends** when there are no frames; that half was approved straight away.
- **Do not run the AI upscaler on a face that is already big enough.** A phone photo has the face at 400 px or more; upscaling it made the skin waxy and over-saturated, which is what read as AI. Use the photo's own pixels and take only the cut-out's edge from the upscaled copy. Small faces from 1080p video frames still need the upscaler, as on episodes 61 and 63.
- **Match the layout to episode 63 by measurement, not by eye.** `THUMB_MATCH_EP63=1` in front of `thumb_compose.py` places each face on the face boxes measured on that thumbnail, and `thumb_measure.py` prints how close a finished thumbnail is. The older head-silhouette rule drifts on anything that is not a studio close-up.
- **When he does not like his side, show him two or three different frames of himself at once** instead of one new guess at a time.

The build (frames → crop → `upscale_image` → `remove_background` → `thumb_layers.py` → `thumb_compose.py` → `thumb_square.py` → look → upload → file card) is in `references/thumbnail.md`, with the full spec table and every failure that was caught. Read it before building. **Deliver the files, not only links** ("let me be able to download the thumbnail"): anything under 512 KiB returned through `image_paths` lands on the session's disk and can be sent with `SendUserFile`.

## Trailer

David's editor used to cut a trailer for every episode, and the first skill listed "a trailer" among the deliverables, but no recipe for one was ever written down and none was built for episodes 61–63. He asked for one again on Nov 30 2026. Until he has approved one built this way, say in the plan that the format below is a proposal, and record his words here once he has.

- **What it is:** 30 to 45 seconds of the episode's best lines, hard-cut together: four to six single sentences, mostly the guest's, ordered so each raises the stakes and the last one lands. A number, a confession, a decision, a line that makes someone ask what happened next. Each must make sense alone, come from a clean-sounding stretch, and stay true to what the speaker meant in context.
- **Vertical cut** (Reels, TikTok, Shorts): one Underlord job builds a NEW 1080×1920 composition "Trailer – Vertical" from the pieces, each framed on whoever is speaking; then it is finished exactly like a clip with `lo8f-tiktok-clips` (hook title for three seconds, LO8F tag, one-word captions). Keep it near 30 seconds like every other vertical clip (the 30 to 45 above is for the 16:9 cut). Open question for David the first time: whose name the tag carries when the lines are both his and the guest's.
- **16:9 cut**: a NEW composition "Trailer – <Guest>" (1920×1080), same pieces, hard cuts, Studio Sound 70, no captions, no music, no titles. Episodes 57 and 59 opened on a cut like this (59 lists "00:00 Cold open"). To put it on the episode, a NEW composition "YouTube – Full Episode" plays it first and then the entire original; David publishes that one from Descript, and every chapter time moves later by the trailer's length.
- Not for LinkedIn: carousels win there.

Briefs are in `references/examples.md`. This section is **not yet proven**. What the one run taught (episode 68, 16:9 cut only): 33 seconds from six lines cost about 41 credits, the job changed the original composition's length although it was told to copy, and David dropped the trailer before watching it, so nothing about the format is approved.

## Clips

Hand over to `lo8f-tiktok-clips` (format approved Nov 1 2026: "the TikToks are perfect"). For a guest episode:

- **Check that Descript can render before promising anything.** `publish_project` fails with "One or more media files in this project have not finished uploading" until the recording's video is fully on Descript's servers, even though the transcript is readable and Underlord will cut from it (its previews come back black). On episode 68 that lasted for hours while the app looked finished on David's side. Try one private render of the original before the plan goes out; if it is refused, say so in the plan, and ask him to leave Descript open, re-import the file, or send a link Descript can import from.
- **Bring the recording into the sandbox first** (`publish_project` the original at 1080p, private; `curl -sL` the `download_url` in the background; episode 63's file was 6835 s). The thumbnail frames come from the same file.
- **Echo.** Episode 63 had room echo baked into the recording (180–630 s, around 1080 s, and from about 5850 s on); David heard it at once ("sounds like it echos") and two published clips had to be replaced. Check the stretch before paying for a cut: `python3 /home/user/skill/scripts/echocheck.py <recording.mp4> <start s> <end s>` on the downloaded recording (clean is under 0.15, echo over 0.3); `finish.sh` prints the same number for every finished cut.
- **Cameras.** The recording is one file that switches between a wide two-shot and a close-up of each person. Ask Underlord first who sits where and how the angles change, then give it a crop per speaker and per angle. Mute the other person's short interjections ("Yeah", "Right"); if that leaves a phrase repeated back to back, cut the first.
- **About 30 seconds** each (David, Nov 18 2026), one idea, ending on the punchline. The tag reads the guest's name; David's name when the clip is his story.
- Map the whole conversation before cutting and tell him the ceiling. Three for release week unless he asks for more.

**What episode 68's five clips taught (Nov 30 2026).** Each cut cost 15–35 Descript credits and took about three minutes; five clips plus one fix came to about 150.

- **Frame 0 can be the wrong camera.** On a switched recording a sentence often starts a few frames before the picture cuts to the speaker, so a piece opened on David's camera for 0.2 s while the guest spoke, and frame 0 is the TikTok cover. Tell Underlord to check the first and last half-second of every piece for a camera change and say what it did; then look at frame 0 of each finished clip yourself. Repair without another Underlord job: grab the first good frame and overlay it on the opening (`ffmpeg -i raw.mp4 -i first.png -filter_complex "[0:v][1:v]overlay=enable='lt(t,0.2)'" -c:a copy fixed.mp4`), then run `finish.sh <key> fixed.mp4`. At the end of a piece Underlord trims the tail instead, which is fine when no words are lost.
- **Underlord's crop positions are estimates.** One clip came back with the guest sliding out of the left edge on the later pieces. Look at the whole sheet from `finish.sh` (frames at 0, 1, 2.5, 3.4, 8, 14, 22 and 30 s, nothing in between) and at `<key>_cuts.jpg`, not only the hook frames, and send a fix job with a position per piece. Giving the range that worked on the other clips ("position x was between -0.11 and +0.05") made the later clips land first time.
- **The caption shows the reference text, not what was heard.** `captions.py` aligns `<key>_ref.txt` to the audio and stops only below a 0.80 match (this clip scored 0.96), so one or two words that are not in the cut still get burned in. When Underlord's report words a line differently from the transcript, or the heard count differs from the reference count, transcribe that second or two on its own (`WhisperModel('small.en')` on an `ffmpeg -ss … -t 3` slice) and correct the reference before finishing. On this episode a two-word aside from the transcript was not in the cut and would have been captioned.
- **The same evening's audit found more.** A second look at every picture cut found a 7-frame and a 2-frame flash of David's camera inside two clips and three letterboxed seconds in a third, all in files that had already been uploaded as drafts. `framecheck.py` in the clips skill now checks every cut and the whole clip for bars, and that skill's "Repairing a cut without Underlord" and "Platform fit" sections hold the fixes and the per-platform layout. Run the full check before the approval message, not after.
- **A cut can come back short.** Asked for 26–34 s, one came back at 20 s and Underlord said so instead of padding. A complete thought at 20 s was kept.
- **Upload slots:** ask `media_upload` for at most four files per call (each slot is a 2,000-character URL) and only when the renders exist; `put.sh` proves each landed.
- **Reels:** three Reels were published through Metricool with `collaborators: []` and went live on time. Collaborators with a guest handle are still untried; David adds the collaborator, the guest tag and the Ottawa location by hand.

## The carousel (the highest-leverage deliverable)

Ten slides, 1080×1350, near-black, red headlines: a cover with the guest's SURNAME in red, eight numbered lessons pulled from the transcript (concrete numbers, named frameworks, the guest's own phrasing, one slide where David connects it to his own experience) and a closing slide. LinkedIn gets the PDF; Instagram gets its own square set, laid out for 1080×1080 with a "Comment EPISODE" close in place of "link in the comments". Approved on episode 61 ("the linkedin carousel is perfect") and again on 63 in the same format ("way better"). The generator is `scripts/carousel.py` (rebuilt for episode 68, Dec 1 2026); the spec, the episode 63 and 68 notes and how to run it are in `references/carousel.md`.

## Posting — Metricool (brand 7590780, America/Toronto)

- **Drafts first, always.** Create every post with `draft: true`, send David one message with the links to watch and the proposed times, and release (`updateScheduledPost`, `draft: false`, the whole body again) only on his yes. Request bodies are in `references/examples.md`.
- **One post per network per clip**: YouTube and TikTok need different copy. Instagram Reels go through Metricool too, using the clip's `_ig` file and `collaborators: []`. David adds the @laidoffto8figures collaborator, the guest tag and the Ottawa location by hand after it is live; sending handles in `instagramData.collaborators` has never been tried. The LinkedIn and Instagram carousels are David's to post by hand (LinkedIn is not on Metricool, and its document upload is manual); an Instagram carousel through Metricool is possible but untried.
- **When the episode is not live yet**, a Short that goes out first carries no `Full episode:` line (never a placeholder) and David sets its Related video by hand; the remaining drafts get the line when he sends the link. The Reel's "Comment EPISODE" promise needs the episode live and his Stan Store AutoDM pointed at it: say so in the approval message.
- **Times.** His channel's best: weekdays at 4 pm Toronto (Wed/Thu strongest) and 10 am for YouTube; 10 am, 6 pm and 12 pm for TikTok; weekends about 40 % weaker. There is no standing calendar (the Oct 2026 plan of one clip a day, Tue/Wed/Thu, is gone). Propose one; he decides. On episode 68 he overrode a five-day spread: one clip on all three networks the night the audit finished, then "release the rest of the clips tomorrow", with YouTube and TikTok "whenever you think" (10:00, 12:00, 16:00 and 18:30, TikTok two minutes after each) and Instagram "one in the morning and one at night" (08:30 and 20:00). Schedule a one-off check-in (`send_later`) for just after the last slot of each batch and report the live links.
- **Lead time**: Metricool refuses a time in the past and a session turn can take a while, so give every slot at least 15 minutes. The `date` field needs Toronto's UTC offset for that date (`TZ=America/Toronto date -d '<date> <time>' +%:z`). Every update returns a new `id`; the `uuid` stays.
- **The full episode does not go through Metricool or through the sandbox. David uploads it himself** from Descript (Publish → YouTube) or YouTube Studio. Tried on episode 61 and it failed in public: a 71-minute 1080p export is a 7 GB stream, Metricool's ingest stopped at 631 MB, YouTube showed "Processing abandoned" and David had to delete the broken upload from his channel; Higgsfield's upload rejects anything over a few hundred MB. Give him the title, description, tags and thumbnail, and do not try to automate this again without a new way to host the file. (A short solo episode does fit; that is the solo skill's business.)
  - *Episode 68, Nov 30 2026.* David said "You should be able to push the youtube its all connected". The accounts are connected; the file size is the obstacle. Agent Underlord has no tool that publishes to YouTube. A route that was measured but **never finished**: the 64-minute recording re-encoded in the sandbox to 1080p at 870 kbps video comes to about 465 MB, close to the largest file Higgsfield hosting has carried (457 MB, a solo episode; 614 MB was refused), so aim a little lower, and a 20-second sample held up against the source (SSIM 0.977). The encode has to run in chunks (a background job ends at 15 minutes; about 11 minutes per 642 s chunk with three in parallel on the XL sandbox) with the audio levelled separately (the recording measured -24 LUFS; `loudnorm2.py`'s two-pass method to -14). David called it off part-way and uploaded it himself, so whether Metricool and YouTube accept that file is unknown. If he asks again, say what it costs (about 25 minutes, a visibly lighter file) and offer a private upload first.
  - When he publishes from Descript, tell him the recording's loudness if it is far below -14 LUFS, so he can turn on Studio Sound or raise the level.
- **After the full episode is live** he sends the link. Put the id into `Full episode: https://youtu.be/<id>` on the YouTube Shorts drafts and use it for the website transcript.
- After the scheduled time, `getScheduledPosts` shows each post's `status`; report a link only when it reads `PUBLISHED` with a `publicUrl`.
- **Three days after the last clip, review the results on each platform** (`lo8f-tiktok-clips`, step 7, and its `references/results.md`): schedule that one-off check-in when the clips go live. David, Dec 7 2026: "always check the results so we can keep on tweaking the clip to see what resonates with the users on each specific platform". Read that file before choosing the clips for the next episode.

The first runs, word for word, are in `references/posting-history.md`.

## Verification — do this every time

Descript mangles proper nouns constantly. **Never** publish a name straight from a transcript. Confirmed misfires so far: "NetLibby" (Netlify), "Taxify" (Taxifi), "Peter Gilligan" (Peter Gilgan), "Martin Dezza/Desza" (Martin DeSouza, handle @martindesza), Jean-Luc Boissoneault vs. Boissonneault, "529 Society" / "Five2nine" (5to9 Society, Christine Song's company), "Involt" / "Involta" (Envolta, David's first firm), "Carbon" (Karbon, the practice software), "Somure" (Saumure).

Before delivering, flag for David:
1. **Guest name spelling and handle**: critical for carousels, where the surname is on all 10 slides.
2. **Episode number**: the highest `num` in `episodes.json` on the default branch plus one; say it is a guess so he can correct it.
3. **Burned-in captions** for tool and brand names in any clip that mentions them.
4. **Composition vs. source duration**, whenever the transcript came from Descript.
5. **Any number that appears in only one place** in the transcript; attribute contested stats to the speaker ("Chris's number") rather than stating them flat.

## How to respond

Short request → short answer. He asks "give me a title and caption for youtube" and expects the package immediately, formatted for copy-paste, followed by at most 2–3 lines of tactical notes (sequencing advice, a verification flag, an edit suggestion). No recaps of what he already knows.

## Website transcript — every full episode

Once the full episode is on YouTube (he sends the link, or says "I just released an episode"), publish the transcript: `guest` is the guest's full name as the YouTube title spells it, the export comes from the composition that was published so the times match, and from a cloud session with this repo attached the commit goes to the default branch from a separate worktree. The steps are under "Website transcript" in `references/examples.md`. Do it without being asked on full episodes; clips have no page.

## Before the first sandbox job

Commit and push, then in the repo run `bash .claude/skills/podcast-with-guest/scripts/sandbox_sync.sh` and run the one command it prints with `sandbox_exec` (`timeout_seconds: 120`; it takes about half a minute). This is the one to run for a guest episode, whatever the clips skill says about the solo one: both install the clips scripts, and only this one adds the thumbnail scripts. It installs the clips scripts in `/home/user/skill/scripts` and this skill's in `/home/user/skill/guest`, verified against this checkout. The sandbox is wiped after about a day idle. `wait_for_job` with `wait_seconds: 45`, repeated.

## Scripts

| Script | What it does | State |
|---|---|---|
| `sandbox_sync.sh` | Prints the one command that installs and verifies every script in the sandbox. | Ran Nov 30 and Dec 1 2026. |
| `thumb_sharpest.py` | Picks the sharpest of several frame grabs. | Recovered, unchanged. |
| `thumb_layers.py` | Background, the three-line headline and the badge. | Recovered; `THUMB_WEIGHT=900` added for the episode 63 title (it makes the badge Black too; that is how episode 68's accepted thumbnail was built). **Without it the script draws the older, lighter title.** |
| `thumb_compose.py` | Puts the two cut-outs on it, cleans the plant and hairline, measures the gap between type and faces. | Recovered; saves the prepared cut-outs. Added: `THUMB_MATCH_EP63=1`, `THUMB_DEGREEN_GUEST=1`, `THUMB_DEGREEN_DAVID=0`. Ran on episode 68. **Without `THUMB_MATCH_EP63=1` and explicit positions it builds the superseded Oct 23 layout**: copy the commands in `references/thumbnail.md`. |
| `thumb_measure.py` | Prints where the two faces sit on a finished thumbnail, beside the episode 63 values. | New on Nov 30 2026; ran on episode 68. |
| `thumb_square.py` | The 3000×3000 cover from the same cut-outs. | New on Nov 30 2026, matched to the episode 63 cover. Places by head outline, not by `THUMB_MATCH_EP63`, and ignores `THUMB_TEXT_DX`: look at the preview. |
| `checksheets.sh` | Time-stamped contact sheets of a video. `bash checksheets.sh <video.mp4> <outdir> "" ""` gives the overview sheet of a whole recording (the two quoted lists are b-roll and card times from the solo edit: leave them empty). | A copy of the solo script; its header describes the solo use. |
| `loudnorm2.py` | Two-pass loudness fix for a 16:9 render: `python3 loudnorm2.py <in.mp4> <out.mp4> [-14]`. | A copy of the solo script. |
| `carousel.py` | The ten-slide carousel: the 4:5 set and PDF for LinkedIn, a separately laid-out square set for Instagram. Runs in the cloud session itself, no sandbox needed (`pip install img2pdf`). | Rebuilt Dec 1 2026 for episode 68. |

## Not recovered, not yet proven

- `carousel.py` was rebuilt for episode 68; David has not yet confirmed that the rebuild matches the carousels he approved on episodes 61 and 63.
- `shorts_angle_check.py` (measured the camera-angle switches inside a Short): lost. `facecheck.py` in the clips skill covers the same check.
- Instagram collaborators through Metricool on a guest Reel: not yet tried.
- The Instagram clip layout (`_ig` file) and the five-hashtag Reel caption were introduced by Claude on episode 68; David posted with them and has not commented on either.
- Pushing a full guest episode to YouTube through Metricool from a compressed file: measured, started, called off (see "Posting").
- A thumbnail built entirely from the episode's own frames has not been made since the rebuild: episode 68's used a selfie for the guest and a library frame for David because the recording could not be rendered.
- The trailer on episode 68 was cut (33 seconds, six lines, about 41 Descript credits for the 16:9 cut alone) and then dropped before David saw it play; the format is still unapproved.

## Keeping this skill current

- A cloud session works on its own branch, and new sessions read the repo's default branch (`claude/laidoffto8figures-website-u7z4sl`; there is no `main`). A change that stays on the session branch is lost to every later session.
- After each guest episode, write down what it taught while it is fresh: what happened, on which episode and date, and the fix. Quote David where his words set a rule, and mark your own interpretations as yours. Move a "not yet proven" item out of that list once it has run.
- Save each episode's copy file as `references/copy/lo8f-ep<NN>-copy.md` once it is live, with the carousel spec beside it. The first skill was lost with no copy kept anywhere. Episode 68's are there.

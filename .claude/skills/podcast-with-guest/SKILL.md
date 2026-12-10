---
name: "podcast-with-guest"
description: "Packages a GUEST episode of David DiNardo's 'Laid Off to 8 Figures' podcast (David interviewing someone, two people on camera): the YouTube title, description, chapters and tags, the Spotify copy, the two-face thumbnail and square cover cut from the real footage, the trailer, Shorts, Reels and TikToks, the LinkedIn and Instagram carousel, posting through Metricool after David approves, and the website transcript. Use it whenever David names or uploads a recording with a guest, says 'podcast with guest', 'guest episode', 'interview', 'I had someone on', 'release the episode', or asks for a title, caption, thumbnail, trailer, clips, reels, carousel or anything else for an episode where another person is on with him, even if he asks for only one piece. Recordings where David is alone belong to the solo-podcast skill; the vertical clips themselves are cut with lo8f-tiktok-clips."
---

# Laid Off to 8 Figures — Podcast with Guest

David DiNardo hosts *Laid Off to 8 Figures* (founders who were laid off or walked away and built something real). He also runs Taxifi, an AI bookkeeping/tax/payroll platform for incorporated Canadian SMBs. The podcast is a one-way valve into Taxifi; Taxifi appears as a "Powered by" sponsor, never as the channel's identity.

**This skill is for episodes with a guest.** A solo episode (David alone, talking to camera) uses the `solo-podcast` skill: different thumbnail, first-person copy, a different deliverable list. The two are kept separate on purpose (David, Oct 2026 and again Nov 30 2026: "I want to separate it from the solo skill"); this one depends on nothing in the solo skill. The vertical clips are cut with `lo8f-tiktok-clips`, which serves both.

**Where this text comes from.** David saved the first version on Oct 23–26 2026 ("okay save this skill as Podcast with Guest"). It vanished from his account between Nov 14 and Nov 16. On Nov 30 2026 its full text, both reference sheets and the three thumbnail scripts were recovered from the session where it was last loaded, and this file is that text brought up to date with what changed afterwards (the Nov 1 clip format, drafts before posting, the episode 63 thumbnail). The carousel generator was not recovered and was rebuilt on episode 68; no trailer recipe was ever written, and the one here is still a proposal.

**These files are public.** The repo is public and GitHub Pages serves `.claude/` on laidoffto8figures.com. Write nothing here David would not want a stranger to read: no credentials, no private numbers, nothing about a guest or an episode that has not been released.

## Run sheet: from "I uploaded one" to the results review

Work down this list; each step names the section that holds the detail. Keep a state file in the scratchpad (`ep<NN>-state.md`: project and composition ids, job ids, media ids, links, post uuids, credits spent) and add to it as things appear. After a restart, read it before doing anything. **The scratchpad can be emptied when the container is replaced**, so whatever cannot be found again also goes where a restart does not reach: every post's uuid, network and clip into the text of each check-in; the copy file to David as a file card whenever it changes; and the state file itself into the sandbox (`/home/user/ep<NN>/state.md`, written with a quoted heredoc) at three points: the plan approved, the drafts created, the posts released.

1. **Read first:** steps 1 and 7 of `lo8f-tiktok-clips/SKILL.md`, its `references/results.md` (what worked on each platform, and the test planned for this batch) and "Not recovered, not yet proven" at the end of this file. If the last episode's clips have been out for three days or more and `results.md` still lists their review as pending, run that review first (the clips skill, step 7): the choice of clips rests on it.
2. **Preflight** (free, a few minutes, nothing is edited):
   - `list_triggers`: "Descript Shorts → YouTube queue" must read `enabled: false`. If it is on, tell David before anything else.
   - `getBrandSettings`: Instagram and TikTok read `davidrdinardo`, and YouTube is linked.
   - Higgsfield `balance`. Descript's AI credits cannot be read from here: the plan gives the estimate so he can check.
   - Find the recording (`list_projects`, newest first) and name it back to him with its date and length.
   - Ask Descript for one private 1080p render of the original composition ("Clips"). If it is refused ("have not finished uploading"), one refusal is enough: go to "When the recording cannot be rendered yet", below.
   - The episode number ("Verification").
3. **Read the whole transcript** while the render runs, and map it: title options, chapters, every clip candidate ranked against the reference clip, eight carousel lessons, anything that should not go out.
4. **Send the copy package at once** (YouTube and Spotify; it needs no approval). Before it goes, run `python3 .claude/skills/podcast-with-guest/scripts/live_check.py lint <copy file> <length of the recording in seconds>` in the repo and fix every `PROBLEM` line ("YouTube — full episode").
5. **The recording into the sandbox, and the free checks on every clip candidate.** This is still before the plan: none of it spends a credit, and a line that is promised in the plan and then turns out to sit in echo, or to be spoken while the listener's camera is on screen, costs David a second approval. In order: the sandbox install ("Before the first sandbox job") → the download and the loudness ("Clips") → `echocheck.py` on each candidate's stretch → which camera is on screen for each sentence (`lo8f-tiktok-clips`, step 2b.2). Replace a candidate that fails.
6. **The plan message,** with the questions only he can answer ("What to ask David"; template in `references/examples.md`). Wait for his yes.
7. **Build** in this order, so a restart costs the least: the thumbnail and the square cover ("The current build" at the top of `references/thumbnail.md`; no Descript credits, so it goes first) → the clips, one at a time, each finished, checked and uploaded before the next → a cover image for every Short (`lo8f-tiktok-clips`, step 3b) → the carousel → the trailer, if he asked for one.
8. **Drafts in Metricool and the approval message** ("Posting"; template in `references/examples.md`), with the copy file, the thumbnail, the square cover, the Short covers and the carousel files as file cards.
9. **On his yes:** release the drafts he said yes to. A Reel waits until the episode is public and the Stan Store reply points at it ("Posting"). Schedule the one-off check-ins: one for ten minutes after the last slot of each day's posts (the live links, and what YouTube shows as each Short's cover) and one for three days after the last clip (the results review).
10. **When the episode is live** (he sends the link, or only says "I uploaded"): if there is no link, find it instead of asking. In the sandbox, `curl -s 'https://www.youtube.com/feeds/videos.xml?channel_id=UCkawS1ZSCfr9cAcGgWRcZxg' | grep -o -E '<yt:videoId>[^<]*|<title>[^<]*|<published>[^<]*' | sed -n 2,7p` lists the channel's two newest videos with their ids and times (episode 69 was found this way a few minutes after he uploaded). Check that it is public (in the sandbox, `curl -s -o /dev/null -w '%{http_code}' 'https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v=<id>&format=json'` prints 200). Then:
    - **Check the live episode against what was delivered.** In the sandbox: `python3 /home/user/skill/guest/live_check.py live <video id> <copy file> <thumbnail file>` (put the copy file into the sandbox with a quoted heredoc; without it the script still compares the chapter list the player shows with the description), and `... live_check.py spotify <copy file> <thumbnail file>` for the newest episode on Spotify's public page. Each `PROBLEM` line goes to David with the exact fix: only he can edit a live episode ("When something goes wrong").
    - Add the `Full episode:` line to every Short that has not gone out yet ("Posting" says how, without un-releasing one).
    - Publish the website transcript ("Website transcript").
    - Save the copy file and the carousel spec in `references/copy/`.
11. **The final report** (`references/examples.md`): what is live, and the list of what only he can do.
12. **The results review,** three days after the last clip (`lo8f-tiktok-clips`, step 7).
13. **Update this skill** with what the episode taught and push it to both branches ("Keeping this skill current").

## When the recording cannot be rendered yet

`publish_project` answers "One or more media files in this project have not finished uploading" until the recording's video is fully on Descript's servers, even while the transcript reads and the app on David's side looks finished. Episode 68 waited for hours. On episode 69 the connector refused about ten renders over two hours, and still refused after the app itself had published the recording. What to do, in this order:

1. **One refused test render is enough; do not keep retrying.** Everything that needs only the transcript goes ahead: the copy package, the clip candidates, the carousel text, the plan.
2. **Ask for the share link in the plan message:** "Descript will not give me the video yet. In the Descript app, open the recording, Export → Publish, 1080p, anyone with the link, and send me the link." With it the recording comes into the sandbox (`lo8f-tiktok-clips`, step 2b: `sharelink.sh`), fifteen minutes after he published on episode 69, and the thumbnail frames, the Short covers and the clips are all cut from that file without a Descript credit. Clips cut that way have no Studio Sound and no filler-word cleanup: say so in the plan.
3. **If the app cannot publish either,** the upload really is unfinished: he leaves Descript open on the computer that holds the recording, and one render is tried when he says it is done.
4. **Order no Underlord cut while the render is refused.** Underlord will cut from a recording that cannot be rendered (its previews come back black); episode 69 spent 21 credits on such a cut.
5. **The thumbnail waits for the recording.** A thumbnail cut from a phone photo is the last resort, for the day he has to publish before any video can be had: the one built that way on episode 69 was replaced the day after it went out ("it looks too blurry"). If one has to be made, tell him it is a stand-in and redo it from frames when the recording arrives. A photo he attaches in chat reaches Higgsfield only by the route in `references/thumbnail.md` ("A photo David attaches in chat").
6. **Afterwards** remind him that the share page can go back to private, and name any transfer project he can delete.

## What to ask David

He uploads and says a line or two; everything else is asked once, in the plan message, not in pieces. Nothing he has already said is asked again.

- **The guest:** full name, title and company as they should be spelled (the transcript is not a source), their website, LinkedIn link, Instagram and TikTok handles, and a book or offer to link.
- **A selfie with the guest,** or any photo of the two of them. It is the carousel cover. The thumbnail comes from frames of the recording; a face cut from the photo is the last resort ("When the recording cannot be rendered yet"), and his own half is never used.
- **The episode number,** put as "the site says the next one is NN".
- **The release:** the day the full episode goes live, and whether he publishes the recording as it is or a composition with something on the front. The chapter times and the `Full episode:` line depend on it.
- **How many clips and Reels,** only if he has not said. The default is three clips, each to YouTube and TikTok, and one Reel on launch day.
- **Anything to keep out:** raise what you found (names, numbers, a deal in progress) and ask whether there is more.
- **The auto-reply:** "Comment EPISODE" in his Stan Store has to point at the new episode before the first Reel goes out.
- **The share link, when the test render was refused:** he publishes the original from the Descript app and sends the link ("When the recording cannot be rendered yet").
- **With two guests, which one is on the thumbnail:** propose the guest the headline is about ("Two guests").
- A trailer is planned only when he raises it.

## Two guests (episode 69, Dec 7–8 2026)

Rob Saric and Raj Thukral of Caretrics came on together. What was done, and David took all of it as proposed ("Everything is good"):

- **Title:** `First Last & First Last: Hook`. The site's transcript file takes `guest: "First Last & First Last"`.
- **Who is who** comes from the conversation and the footage, never from matching faces: who introduces themselves first, who says what about their own past, which seat and which clothes that voice belongs to in the recording. Write it in the state file (seat, clothing, speaker) before the first clip is planned. Use each guest's own stated pronouns, and none where they are not stated.
- **Thumbnail: one guest on the left, David on the right, as always.** The first thumbnail had the two guests and no David, cut from a phone photo; a day after publishing he asked for it to be replaced: "I dont like the two of them ... it looks too blurry redo those thumnbails with me and just rob". (Claude's reading: he named the guest himself that time; next time propose the guest the headline is about, say so in the plan, and do not offer a layout with both guests.)
- **Clips:** the tag and the description carry the name of whoever speaks in that clip; the tags list both guests and the company. Spread the clips over both guests where the material allows (two and one on episode 69).
- **Carousel:** the cover takes the two first names in the name line and the COMPANY in red where a surname would be (`"first": "Rob & Raj", "surname": "CARETRICS"`, footer `CARETRICS × DAVID DINARDO`); the closing quote is credited to the guest who said it. The cover band is the photo of all three; the Instagram square gets its own band of the two guests (`band_instagram`, see `references/carousel.md`).
- **Copy:** "🤝 Connect with Rob and Raj", one line per guest plus the company; the LinkedIn caption names and tags both.
- **A photo of three** is still the carousel cover. It is not the thumbnail: that is one guest and David, from frames of the recording.

## Weekly rhythm (David, 2026-10-26)

**Every Monday: a solo episode. Every Wednesday: a guest episode.** (Episodes 68 and 69 went out on a Monday and a Tuesday: the day is the one he gives in the plan.) The deliverable list below **will change week to week**: when David adds, drops or reshapes something, update this file in the same session and push it to the default branch so the next episode starts from the new state. Nothing is on a schedule (his call, "do not put it on a schedule yet"): each episode is produced in a session when he uploads the recording.

## Deliverables — guest episode

1. **YouTube copy:** title `First Last: Hook` with two or three alternates, description (hook paragraphs, chapters, Connect with the guest, Get in Touch, Powered by, disclaimer, 5 hashtags) and a Tags line. **David uploads the full episode himself from Descript** (why: "Posting").
2. **Spotify copy:** identical title, description with → bullets, no hashtags, no links.
3. **Thumbnail and square cover:** the two-face composite cut from the real footage, as file cards, with CloudFront links as backup. The headline is settled in the plan message (he picks one of the two or three offered, or the first stands). Then both frame pairings, A and B, are built with that headline and both go into the approval message with A recommended; the square cover is built from A and rebuilt only if he picks B. The build does not stop to ask in between. The 1920×1080 JPEG serves YouTube and Spotify; since episode 63 he also gets a 3000×3000 square cover.
4. **Three clips,** each built with `lo8f-tiktok-clips` as three files (TikTok, YouTube Shorts and an Instagram Reel file with its own layout), each with a YouTube Short package, a TikTok caption and an Instagram Reel caption. Every clip goes to YouTube and TikTok. **One Reel goes out on launch day: the clip closest to the reference clip** in the clips skill (the viewer's own hidden money problem, with a number in the first line). That replaces the older rule of picking the guest's own win so they reshare it: on episode 68 the clip about the guest's own story was near the bottom on every platform. More clips and more Reels when he asks; episode 63 ended with fourteen clips, episode 68 with ten clips and four Reels.
5. **LinkedIn and Instagram carousel:** the 10-slide PDF for LinkedIn with its caption, document title and first comment, and a separately laid-out set of ten 1080×1080 squares for Instagram with its own caption. On episode 68 he asked for the two one after the other ("now do the linkedin carousel", then "now do the instagram carousel"): deliver both in one go. **Episode 69 (Dec 8 2026): he skipped it.** With the carousel built and delivered he said "I dont want to do a carousel give me the best clip for the linkedin audience and I will post that manually". He got one clip (the founder story with a rule in it, in the Instagram layout, whose title and tag sit inside a 4:5 crop), its download link, and a LinkedIn caption in his voice with the link as first comment (saved in `references/copy/lo8f-ep69-copy.md`). Asked whether that holds from now on, he answered "this episode only": the carousel stays a standing deliverable, and a clip for LinkedIn is something he may ask for instead.
6. **Trailer,** when he asks for one (added Nov 30 2026; see "Trailer").
7. **Website transcript** pushed to the site repo under the live YouTube video ID.
8. **Posting:** drafts in Metricool, live only after his yes.
9. **This skill,** updated and pushed whenever a format decision changed during the episode.

The episode is not done until every item exists, whatever he asked for first. He usually asks for one piece at a time: deliver that piece, and say in a line what the release still needs.

## Standing rules

- **Packaging is a read job; deliver it straight away.** A title, a description, a caption: he "expects the package immediately, formatted for copy-paste". No plan, no preamble.
- **Anything that edits in Descript, spends credits or posts gets his yes first.** His words: "tell me what you are going to do before you start creating so I can approve it" (episode 64) and "I want to approve them before they go out" (Nov 16 2026). He has also said "I don't want to have to approve each time". (Claude's reading: one plan before building, one approval before posting, and no more questions in between; make the call and say what was decided.) The plan is one message (template: `references/examples.md`, "The plan message"): the recording and its length, the episode number, the guest and the spelling to confirm, the title and thumbnail headlines, each clip (hook, source, speaker), the trailer lines if there is one, the expected Descript credits (25 to 30 a clip with its repairs; a single cut ran 15 to 35. Episode 68's first five clips and one fix came to about 150, the second five with their repairs about 140. Clips cut in the sandbox cost none) and the questions only he can answer.
- **Treat his Descript drive as read-only unless he asked for an edit**, and never edit the original composition: every Underlord call targets a NEW composition's id. Underlord edits the original by default and has done so by accident. After every Underlord job, `get_project` and compare the original composition's length with what it was: on episode 68 a job that was told to copy from the original also took 1.1 seconds out of it, and a second job had to put it back.
- **Look for what should not go out.** Other companies, named people, deals in progress, money figures, politics, swearing. Raise each with a recommendation. A guest's story about a third party is the guest's to tell; a clip or thumbnail that headlines it is David's choice and worth a check with the guest.
- **Working renders are private**: `access_level: "private"` on every `publish_project` call.
- **Nothing on a recurring schedule.** One-off scheduled posts and one-off check-ins only.
- **Sandbox calls end at about 60 seconds** from this side, whatever `timeout_seconds` says (seen again on episode 69): keep a foreground command under 50 seconds. A `background: true` job is stopped at 15 minutes: split longer work into chunks. Poll a background job's log and exit file. A call that "timed out" may have finished: look before repeating it.
- **What the cloud session cannot reach, the sandbox can.** YouTube, Descript's share pages and media, CloudFront and the live site answer 403 from the session's proxy. Fetch them in the sandbox, and bring a picture back through `image_paths` (512 KiB a call for all its pictures together: keep each file under 480 KiB).
- **The old auto-poster is switched off.** The scheduled task "Descript Shorts → YouTube queue" used to queue for YouTube any Descript project with exactly one video composition under three minutes and "reel", "short" or "done" in its name. David had it disabled on Dec 1 2026 ("switch off the old auto-poster"); it still exists and could be turned back on. Check `list_triggers` at the start of every episode and tell him if it reads enabled. **Whether it is on or off, never create a single-composition Descript project with one of those words in its name**: name a transfer project like "LO8F ep68 transfer 1". The uploader on his Mac mini that the task fed still runs hourly and posts whatever is already in its queue folder.
- **Tool names**, since they load on demand (`ToolSearch`, `select:<names>`): Descript `list_projects`, `get_project`, `export_transcript`, `publish_project`, `prompt_project_agent` (this is Agent Underlord), `query_project_agent` (a read-only question to it), `wait_for_job`, `import_media`; Higgsfield `sandbox_exec`, `media_upload`, `media_confirm`, `upscale_image`, `remove_background`, `jobs_wait`, `balance`; Metricool `createScheduledPost`, `updateScheduledPost`, `getScheduledPosts`, `getBrandSettings`, `getAnalyticsDataByMetrics`; one-off check-ins `mcp__claude-code-remote__send_later`, and `mcp__claude-code-remote__list_triggers` for the auto-poster check; `SendUserFile` puts a file card in the chat. Call `wait_for_job` with `wait_seconds: 45` and repeat it: the default wait dies at the connector's 60 seconds.
- **What a session needs for all this:** this repo attached, with a shell that can push (the skill files, `sandbox_sync.sh`, the website transcript); the Descript, Higgsfield and Metricool connectors; `send_later` for the check-ins and `SendUserFile` for file cards. If one is missing, say in the plan what cannot be done, instead of finding out half-way. Without the repo, the scripts go into the sandbox by heredoc (the header of `sandbox_sync.sh` says how); without `send_later`, tell David when to ask for each check.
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
- Title: **`[First Last]: [Hook]`** (name first, for website integration). One recommended title plus 2–3 alternates. YouTube stops at 100 characters, and lists and search show about the first 60 to 70: with two guests the names take 25 of them, so the hook's number comes straight after the colon.
- Description: 1–2 paragraph hook (who the guest is, the arc, why it is worth an hour), chapters, "🤝 Connect with [First name]" (website, LinkedIn, book, Instagram), Get in Touch, Powered by, disclaimer, 5 hashtags always including #LaidOffTo8Figures #OttawaBusiness. A real one is in `references/examples.md`.
- Chapters: first line `00:00`, generated from transcript timestamps, hook-style titles, not topic labels ("The Man by the River: Three Heart Attacks", not "Guest anecdote"). Keep every timestamp in the same shape (`00:51`, not `0:51`). Episode 61 had 15 for 71 minutes, episode 63 had 28 for 114. **Every chapter title begins with a letter or a digit.** The player's chapter list drops a symbol at the start of a title: on episode 69 "$160,000 in Old Receivables Down to $50,000" showed as "160,000 in Old Receivables ...", and on episode 68 a title written wholly in quotation marks lost them. Write "From $160,000 in Old Receivables to $50,000". At least three chapters and none shorter than 10 seconds, or YouTube shows none at all. `scripts/live_check.py lint <copy file>` checks all of this, with the 100-character title, the 5,000-character description and the 500-character tag limits: run it before the copy goes out (run sheet, step 4).
- A `Tags:` line after the description, comma-separated, 15–20 terms.

### YouTube — clips/Shorts
Four things per clip: **Title**, **Description** (2–3 sentences + `Full episode: <link>` + 5 hashtags + `#Shorts`), **Pinned comment** (one line + link; added by hand after it is live), and the **hook text** burned into the first three seconds. Set Related video → full episode. The pinned comment is written into the copy file under each Short (`Pinned comment:`, one line and the link) so that he can paste it; the copy files of episodes 68 and 69 left it out.

**Short-form titles never start with the guest's name.** On Shorts, Reels and TikTok the viewer doesn't know the guest, so a name in the title is dead space where the hook should be. The channel's own numbers bear this out: hook-only Shorts like "Their Best People Are 17 to 22" drew many times the views of the guest-named clips from the same episodes. The Short title, the TikTok title and the hook text all lead with the line itself; on a Reel the caption opens with the "Comment EPISODE" trigger and the line comes straight after it. The guest is still credited: in the description, the caption body, the LO8F tag on the clip, and the guest tag.

**Every YouTube Short also gets a cover image** (since Dec 8 2026, episode 69: David chose the version with the last title line on a red bar). It is drawn from a frame of the recording with `lo8f-tiktok-clips`, step 3b, goes into the Short's post as `videoThumbnailUrl`, and the file goes to David as well: a Short that went out without one, or whose cover did not take, can only get it by hand in YouTube Studio. Sent with the post, the cover showed on episode 69's third clip (checked with `live_check.py short`, which reads the Short's `sardefault.jpg`).

**Clips ship as a set: one cut, three files** (TikTok, YouTube Shorts, Instagram Reel). Write all three packages in one response even when David names only one. Every clip is posted to YouTube and TikTok; one Reel goes out on launch day and more when he asks (episode 68: four of the ten). They are written separately from the same clip, because the CTA mechanics differ (a link on YouTube, a comment trigger on Instagram, "link in bio" on TikTok).

### Spotify
Same title as YouTube, exactly. Hook in the first two lines. "In this episode:" with `→` bullets. No hashtags. Links don't reliably work: say "search [name] on Laid Off to 8 Figures" instead of a URL. Same Powered by and disclaimer tail, with no Connect or Get in Touch block (links do not work there). 4,000 character limit. The art (the thumbnail JPEG, under 3 MB, and the square cover) follows with the approval message: the copy goes out before it exists.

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

**The build to follow is "The current build" at the top of `references/thumbnail.md`:** one guest and David, both from frames of the recording. It is the build of the episode 69 redo, which David uploaded and answered with "okay everything looks great" (Dec 8 2026). The paragraphs below are how the recipe got there, episode by episode.

The look itself was last changed on episode 63, where he asked for the title "bigger a bolder ... everything else remains the same": Montserrat Black at 126 px, faces at 9 % and 91 % of the width, plus a square cover for Spotify. Build to that.

The three lines are the episode's claim, 2–3 words each, number-led when there is a number ("$25 Million / Raised With / No VCs"), pulled from the recommended title so thumbnail and title make the same promise. He changes his mind on headlines, so show two or three before polishing one. Pairing to look for in the frames: **guest mid-sentence with energy, David listening with a finger at his temple** (his pick); the alternate is guest laughing and David looking straight at camera.

**What episode 68 settled (Nov 30 2026).** Three rounds of feedback, in his words: "looks very AI generated clean it up", then, pointing at the episode 63 thumbnail, "I like how that one is laid out for the podcast guest", then of a posed portrait against studio frames, "I like the 2nd or third one as its more real life". What follows from that:
- **David's side is a candid studio frame of him**, mid-conversation: listening with a hand at his temple, or looking toward the guest. Not his half of a selfie (he holds the phone, so his face is closest to the lens and distorts: "[the guest] looks great mine does not"), and not a posed smiling portrait. First choice is a frame from the episode itself; when the recording cannot be reached, the approved studio frames of him in his Higgsfield library are listed in `references/thumbnail.md`. Tell him which recording the frame is from.
- **The guest may come from a selfie or a photo David sends** when there are no frames; that half was approved straight away. (One guest's face in a selfie of two is large. The two small faces cut from a photo of three on episode 69 were not accepted.)
- **Do not run the AI upscaler on a face that is already big enough.** A face that is already about 350 px wide in the source (any phone photo) has all the detail the thumbnail needs; upscaling it made the skin waxy and over-saturated, which is what read as AI. Use the photo's own pixels and take only the cut-out's edge from the upscaled copy. Small faces from 1080p video frames still need the upscaler, as on episodes 61 and 63.
- **Match the layout to episode 63 by measurement, not by eye.** `THUMB_MATCH_EP63=1` in front of `thumb_compose.py` places each face on the face boxes measured on that thumbnail, and `thumb_measure.py` prints how close a finished thumbnail is. The older head-silhouette rule drifts on anything that is not a studio close-up.
- **When he does not like his side, show him two or three different frames of himself at once** instead of one new guess at a time.

**What episode 69 added (Dec 7 2026): both faces from one phone photo.** There were no frames (Descript would not render) and two guests, so both faces were cut from the selfie of the three. Two frontal faces lit by a warm indoor lamp do not sit on the episode 63 face boxes and do not match the studio colour, so `thumb_compose.py` alone gave uneven, orange faces with a hard shoulder edge. `scripts/thumb_selfie.py` is the composer that was written for it: size and position per face, the colour levelled to the approved thumbnails, the photo's own pixels blended into the upscaled skin, the cut-out edge pulled in. The square cover needed the right-hand head moved in (`THUMB_SQUARE_RIGHT='0.79,0.45'`), because a face looking straight at the camera is cut through the glasses at the usual 86 %. David published the episode with that thumbnail and asked for it to be replaced the next day. Commands and numbers: `references/thumbnail.md`, "Episode 69".

**The episode 69 redo (Dec 8 2026): "it looks too blurry redo those thumnbails with me and just rob".** Rebuilt in the locked layout from two frames of the recording, the guest on the left and David on the right. What it added to the recipe:
- **Cut the raw crops out first.** Higgsfield's upscaler queue took 16 minutes for one frame and had not returned the other after 40 (the credits are taken when the job is sent: do not send it twice). `remove_background` on the raw 800×760 crops is back in seconds, and `thumb_cut.py` puts that alpha on whichever upscale arrives. Start the upscales and the raw cut-outs together, and show David a draft from the raw cut-outs while the queue runs.
- **`thumb_upscale_local.py` is the stand-in** when an upscale does not come back: free, 20 seconds, sharper than the raw frame but smoother than Higgsfield's. Blend a quarter of the raw crop back in, say which face it was used on, and use Higgsfield's result whenever it is there.
- **A mirrored frame turns the microphone's lettering backwards.** `thumb_mic.py` paints it out. Look at the microphone on the square cover, where all of it shows.
- **Look at the outlines brightened.** Dark clothing against the dark backdrop hides a notched edge, and a light rim behind dark hair shows only on the square cover. `thumb_cut.py` rebuilds the clothing edge and can pull the outline in.
- **`THUMB_DEGREEN_DAVID=0` when no plant is left in his cut-out:** the cleanup punched holes in his hair.
- **New files get new names** (`-v2`) when they replace something he has already uploaded.
Commands and numbers: `references/thumbnail.md`, "Episode 69 redo". He uploaded both files the same afternoon: "okay everything looks great".

The build, step by step, is at the top of `references/thumbnail.md` (frames → crops → `upscale_image` and the raw cut-out together → `thumb_cut.py` → `thumb_layers.py` → `thumb_compose.py`, B then A → `thumb_square.py` → look → file cards), followed by the spec table and every failure that was caught. Read it before building. **Deliver the files, not only links** ("let me be able to download the thumbnail"): anything under 512 KiB returned through `image_paths` lands on the session's disk and can be sent with `SendUserFile`.

## Trailer

David's editor used to cut a trailer for every episode, and the first skill listed "a trailer" among the deliverables, but no recipe for one was ever written down and none was built for episodes 61–63. He asked for one again on Nov 30 2026. Until he has approved one built this way, say in the plan that the format below is a proposal, and record his words here once he has.

- **What it is:** 30 to 45 seconds of the episode's best lines, hard-cut together: four to six single sentences, mostly the guest's, ordered so each raises the stakes and the last one lands. A number, a confession, a decision, a line that makes someone ask what happened next. Each must make sense alone, come from a clean-sounding stretch, and stay true to what the speaker meant in context.
- **Vertical cut** (Reels, TikTok, Shorts): one Underlord job builds a NEW 1080×1920 composition "Trailer – Vertical" from the pieces, each framed on whoever is speaking; then it is finished exactly like a clip with `lo8f-tiktok-clips` (hook title for three seconds, LO8F tag, one-word captions). Keep it near 30 seconds like every other vertical clip (the 30 to 45 above is for the 16:9 cut). Open question for David the first time: whose name the tag carries when the lines are both his and the guest's.
- **16:9 cut**: a NEW composition "Trailer – <Guest>" (1920×1080), same pieces, hard cuts, Studio Sound 70, no captions, no music, no titles. Episodes 57 and 59 opened on a cut like this (59 lists "00:00 Cold open"). To put it on the episode, a NEW composition "YouTube – Full Episode" plays it first and then the entire original; David publishes that one from Descript, and every chapter time moves later by the trailer's length.
- Not for LinkedIn: carousels win there.

Briefs are in `references/examples.md`. This section is **not yet proven**. What the one run taught (episode 68, 16:9 cut only): 33 seconds from six lines cost about 41 credits, the job changed the original composition's length although it was told to copy, and David dropped the trailer before watching it, so nothing about the format is approved.

## Clips

Hand over to `lo8f-tiktok-clips` (format approved Nov 1 2026: "the TikToks are perfect"). For a guest episode:

- **Check that Descript can render before promising anything** (preflight, step 2 of the run sheet). When it will not: "When the recording cannot be rendered yet", near the top. Order no Underlord cut until one render of the original has succeeded.
- **Bring the recording into the sandbox first** (`publish_project` the original at 1080p, private; `curl -sL` the `download_url` in the background; episode 63's file was 6835 s; episode 68's 64 minutes took nine minutes to render and one to download, 5.3 GB). The thumbnail frames and the carousel photos come from the same file (`thumb_frames.py`). Measure its loudness while it is there: `ffmpeg -hide_banner -nostats -i full.mp4 -vn -af ebur128 -f null - 2>&1 | grep -A1 'Integrated loudness'` (ten seconds). Episode 68 read -21.6 LUFS, seven to eight decibels under the -14 that players expect: tell David the number before he publishes.
- **Echo.** Episode 63 had room echo baked into the recording (180–630 s, around 1080 s, and from about 5850 s on); David heard it at once ("sounds like it echos") and two published clips had to be replaced. Check the stretch before paying for a cut: `python3 /home/user/skill/scripts/echocheck.py <recording.mp4> <start s> <end s>` on the downloaded recording (clean is under 0.15, echo over 0.3); `finish.sh` prints the same number for every finished cut.
- **Cameras.** The recording is one file that switches between a wide two-shot and a close-up of each person. Ask Underlord first who sits where and how the angles change, then give it a crop per speaker and per angle. Have the other person's short interjections ("Yeah", "Right") cut out of the timeline, not muted: a muted word leaves a silent gap and the picture of someone talking (the brief in `references/examples.md` words it). If that leaves a phrase repeated back to back, cut the first.
- **About 30 seconds** each (David, Nov 18 2026), one idea, ending on the punchline. The tag reads the guest's name; David's name when the clip is his story.
- Map the whole conversation before cutting and tell him the ceiling. Three for release week unless he asks for more.

**What episode 68's clips taught (five on Nov 30, five more on Dec 3 2026).** Each cut cost 15–35 Descript credits and took about three minutes; the first five plus one fix came to about 150, the second five with their repairs about 140. The brief that the second batch used, and that came back clean, is in `references/examples.md` ("Guest clip brief for Underlord"): start from it.

- **Frame 0 can be the wrong camera.** On a switched recording a sentence often starts a few frames before the picture cuts to the speaker, so a piece opened on David's camera for 0.2 s while the guest spoke, and frame 0 is the TikTok cover. Tell Underlord to check the first and last half-second of every piece for a camera change and say what it did; `framecheck.py` now stops on any picture cut inside the first or last second, and the cuts sheet shows frame 0. The repair, without another Underlord job, is in the clips skill under "Repairing a cut without Underlord" (the next frames of the right camera played backwards; the older trick of laying a still frame over the opening froze the picture and is retired). At the end of a piece Underlord trims the tail instead, which is fine when no words are lost.
- **Underlord's crop positions are estimates.** One clip came back with the guest sliding out of the left edge on the later pieces. Look at the whole sheet from `finish.sh` (frames at 0, 1, 2.5, 3.4, 8, 14, 22 and 30 s, nothing in between) and at `<key>_cuts.jpg`, not only the hook frames, and send a fix job with a position per piece. Giving the range that worked on the other clips ("position x was between -0.11 and +0.05") made the later clips land first time.
- **The caption shows the reference text, not what was heard.** `captions.py` aligns `<key>_ref.txt` to the audio and stops only below a 0.80 match (this clip scored 0.96), so one or two words that are not in the cut still get burned in. It now prints a `CHECK` line for every word where the two differ: settle each one on every clip, transcribing that second or two on its own when in doubt (`WhisperModel('small.en')` on an `ffmpeg -ss … -t 3` slice), and correct the reference before uploading. On this episode a two-word aside from the transcript was not in the cut and would have been captioned.
- **The same evening's audit found more.** A second look at every picture cut found a 7-frame and a 2-frame flash of David's camera inside two clips and three letterboxed seconds in a third, all in files that had already been uploaded as drafts. `framecheck.py` in the clips skill now checks every cut and the whole clip for bars, and that skill's "Repairing a cut without Underlord" and "Platform fit" sections hold the fixes and the per-platform layout. Run the full check before the approval message, not after.
- **A cut can come back short.** Asked for 26–34 s, one came back at 20 s and Underlord said so instead of padding. A complete thought at 20 s was kept.
- **Upload slots:** ask `media_upload` for one clip's three files per call (each slot is a 2,000-character URL) and only when the renders exist; `put.sh` proves each landed. Upload the Instagram file of every clip, planned Reel or not.
- **Reels:** four Reels were published through Metricool with `collaborators: []` and went live on time. Collaborators with a guest handle are still untried; David adds the collaborator, the guest tag and the Ottawa location by hand.

## The carousel (the highest-leverage deliverable)

Ten slides, 4:5 (1080×1350, drawn at twice that), near-black, red headlines: a cover with the guest's SURNAME in red, eight numbered lessons pulled from the transcript (concrete numbers, named frameworks, the guest's own phrasing, one slide where David connects it to his own experience) and a closing slide. LinkedIn gets the PDF; Instagram gets its own square set, laid out for 1080×1080 with a "Comment EPISODE" close in place of "link in the comments". Approved on episode 61 ("the linkedin carousel is perfect") and again on 63 in the same format ("way better"). The generator is `scripts/carousel.py` (rebuilt for episode 68, Dec 1 2026); the spec, the episode 63 and 68 notes and how to run it are in `references/carousel.md`. The cover photo is the selfie when there is one; without one, both photos are cut from the recording with `thumb_frames.py` (same file).

## Posting — Metricool (brand 7590780, America/Toronto)

- **Drafts first, always.** Create every post with `draft: true`, send David one message with the links to watch and the proposed times, and release (`updateScheduledPost`, `draft: false`, the whole body again) only on his yes. Request bodies are in `references/examples.md`.
- **One post per network per clip**: YouTube and TikTok need different copy. Instagram Reels go through Metricool too, using the clip's `_ig` file and `collaborators: []`. David adds the @laidoffto8figures collaborator, the guest tag and the Ottawa location by hand after it is live; sending handles in `instagramData.collaborators` has never been tried. The LinkedIn and Instagram carousels are David's to post by hand (LinkedIn is not on Metricool, and its document upload is manual); an Instagram carousel through Metricool is possible but untried.
- **When the episode is not live yet**, a Short that goes out first carries no `Full episode:` line (never a placeholder) and David sets its Related video by hand; the Shorts that have not gone out yet get the line when he sends the link. **A Reel stays a draft until two things are true:** the episode answers as public (the check in step 10 of the run sheet) and David has said that the Stan Store reply points at it. Its caption promises "Comment EPISODE and I'll send you the full episode", and on episode 68 the Reel went out before there was an episode to send. If he says to release everything before that, release the Shorts and TikToks, tell him the Reel waits for those two things, and release it when he says so. (Claude's rule, drawn from that episode; he has not been asked about it.)
- **Times.** His channel's best: weekdays at 4 pm Toronto (Wed/Thu strongest) and 10 am for YouTube; 10 am, 6 pm and 12 pm for TikTok; weekends about 40 % weaker. There is no standing calendar (the Oct 2026 plan of one clip a day, Tue/Wed/Thu, is gone). Propose one; he decides. On episode 68 he overrode a five-day spread: one clip on all three networks the night the audit finished, then "release the rest of the clips tomorrow", with YouTube and TikTok "whenever you think" (10:00, 12:00, 16:00 and 18:30, TikTok two minutes after each) and Instagram "one in the morning and one at night" (08:30 and 20:00). Schedule a one-off check-in (`send_later`) for ten minutes after the last slot of each day's posts, with every post's uuid, network and clip in its text, and report the live links and what YouTube shows as each Short's cover (`live_check.py short <short id> <episode id> <cover file>` in the sandbox).
- **Lead time**: Metricool refuses a time in the past and a session turn can take a while, so give every slot at least 15 minutes. The `date` field needs Toronto's UTC offset for that date (`TZ=America/Toronto date -d '<date> <time>' +%:z`). Every update returns a new `id`; the `uuid` stays.
- **The full episode does not go through Metricool or through the sandbox. David uploads it himself** from Descript (Publish → YouTube) or YouTube Studio. Tried on episode 61 and it failed in public: a 71-minute 1080p export is a 7 GB stream, Metricool's ingest stopped at 631 MB, YouTube showed "Processing abandoned" and David had to delete the broken upload from his channel; Higgsfield's upload rejects anything over a few hundred MB. Give him the title, description, tags and thumbnail, and do not try to automate this again without a new way to host the file. (A short solo episode does fit; that is the solo skill's business.)
  - *Episode 68, Nov 30 2026.* David said "You should be able to push the youtube its all connected". The accounts are connected; the file size is the obstacle. Agent Underlord has no tool that publishes to YouTube. A route that was measured but **never finished**: the 64-minute recording re-encoded in the sandbox to 1080p at 870 kbps video comes to about 465 MB, close to the largest file Higgsfield hosting has carried (457 MB, a solo episode; 614 MB was refused), so aim a little lower, and a 20-second sample held up against the source (SSIM 0.977). The encode has to run in chunks (a background job ends at 15 minutes; about 11 minutes per 642 s chunk with three in parallel on the XL sandbox) with the audio levelled separately (the recording measured between -24 and -21.6 LUFS, depending on the render; `loudnorm2.py`'s two-pass method to -14). David called it off part-way and uploaded it himself, so whether Metricool and YouTube accept that file is unknown. If he asks again, say what it costs (about 25 minutes, a visibly lighter file) and offer a private upload first.
  - When he publishes from Descript, tell him the recording's loudness if it is far below -14 LUFS, so he can turn on Studio Sound or raise the level.
- **After the full episode is live** he sends the link. Put `Full episode: https://youtu.be/<id>` into every Short that has not gone out yet, whether it is still a draft or already released and waiting for its slot. It is an `updateScheduledPost` with the whole body, the same time and the same `draft` value the post has now: sending `draft: true` on a released post would pull it back. Use the same id for the website transcript.
- After the scheduled time, `getScheduledPosts` shows each post's `status`; report a link only when it reads `PUBLISHED` with a `publicUrl`.
- **Three days after the last clip, review the results on each platform** (`lo8f-tiktok-clips`, step 7, and its `references/results.md`): schedule that one-off check-in when the clips go live. David, Dec 7 2026: "always check the results so we can keep on tweaking the clip to see what resonates with the users on each specific platform". Read that file before choosing the clips for the next episode.

The first runs, word for word, are in `references/posting-history.md`.

## When something goes wrong

Each of these has happened. None of them needs a question to David unless it says so.

- **Descript will not render** ("have not finished uploading"): "When the recording cannot be rendered yet", near the top.
- **The live episode is not what was delivered** (`live_check.py live` prints a `PROBLEM`: a chapter the player shows differently, a description that is not the delivered one, another thumbnail). Only David can edit a live episode. Give him the exact line to change and where (YouTube Studio → Content → the episode → Details), and correct the saved copy file to what is live once he has changed it. Episode 69's two "$" chapters were found this way, a few hours after it went out.
- **Underlord changed the original composition.** After every job, `get_project`: the original's length must be what it was at the start (write that number in the state file). If it moved, send one job that names the original's id and its correct length and asks for the change to be undone and nothing else touched; check the length again before any more cutting.
- **A cut comes back with a flash of the other camera, black bars, the wrong first frame or a drifting crop.** `finish.sh` stops or marks it. The repairs that need no credits are in the clips skill ("Repairing a cut without Underlord"); a crop that drifts takes the framing-fix brief in `references/examples.md`.
- **Underlord says the credits have run out.** Stop cutting, tell David what is finished and what is not, and wait for him.
- **The session restarts.** Read the state file. Descript compositions, Higgsfield uploads and Metricool drafts all survive; a sandbox background job usually does too. If the sandbox has been wiped (a day idle), run the install again; the finished files are on the CDN links in the state file, and a raw cut comes back with a private `publish_project` of its composition, which costs nothing.
- **A message arrives twice.** After a restart the last request can be delivered again in the middle of the work. It is the same request: check the state file and `getScheduledPosts` before building or posting anything a second time.
- **A post did not go out, or a clip has to change after its draft exists.** Clips skill, step 4.
- **The YouTube link he sends does not answer 200** on the check in step 10 of the run sheet: the video is private, scheduled or mistyped. Tell him, and hold the transcript and the `Full episode:` lines until it does.
- **A Short is live with no row in Metricool's analytics** (one of ten on episode 68): confirm it with the same check and name it to him in the results review.

## Verification — do this every time

Descript mangles proper nouns constantly. **Never** publish a name straight from a transcript. Confirmed misfires so far: "NetLibby" (Netlify), "Taxify" (Taxifi), "Peter Gilligan" (Peter Gilgan), "Martin Dezza/Desza" (Martin DeSouza, handle @martindesza), Jean-Luc Boissoneault vs. Boissonneault, "529 Society" / "Five2nine" (5to9 Society, Christine Song's company), "Involt" / "Involta" (Envolta, David's first firm), "Carbon" (Karbon, the practice software), "Somure" (Saumure), "Caretrix" / "CareTrix" / "Charactrix" / "Catrix" (Caretrics), "Sarik" (Saric), "Dukrel" (Thukral), "Anderson Horowitz" (Andreessen Horowitz), "SaaSNorth" / "Sass Nor" (SaaS North). A name spelled out letter by letter on air is transcribed with the same mistakes ("C-A-R-E-D-R-I-C-S"): correct it and tell David it could not be checked by ear.

Before delivering, flag for David:
1. **Guest name spelling and handle**: critical for carousels, where the surname is on all 10 slides.
2. **Episode number**: the highest `num` in `episodes.json` on the default branch plus one (`git fetch origin claude/laidoffto8figures-website-u7z4sl && git show FETCH_HEAD:episodes.json | grep -o '"num": *[0-9]*' | grep -o '[0-9]*' | sort -n | tail -1`; the session's own branch may not have the file). The site numbers episodes in the order they went up on YouTube, so a solo episode released in between moves it: ask him to confirm, because the number is printed on every carousel slide.
3. **Burned-in captions** for tool and brand names in any clip that mentions them.
4. **Composition vs. source duration**, whenever the transcript came from Descript.
5. **Any number that appears in only one place** in the transcript; attribute contested stats to the speaker ("Chris's number") rather than stating them flat.

## How to respond

Short request → short answer. He asks "give me a title and caption for youtube" and expects the package immediately, formatted for copy-paste, followed by at most 2–3 lines of tactical notes (sequencing advice, a verification flag, an edit suggestion). No recaps of what he already knows.

## Website transcript — every full episode

Once the full episode is on YouTube (he sends the link, or says "I just released an episode"), publish the transcript: `guest` is the guest's full name as the YouTube title spells it, the export comes from the composition that was published so the times match, and from a cloud session with this repo attached the commit goes to the default branch from a separate worktree. The steps are under "Website transcript from a cloud session" in `references/examples.md`. Do it without being asked on full episodes; clips have no page.

## Before the first sandbox job

Commit and push, then in the repo run `bash .claude/skills/podcast-with-guest/scripts/sandbox_sync.sh` and run the one command it prints with `sandbox_exec` (it takes about half a minute; if the call is cut off, look whether it finished before running it again, with `background: true`). For a guest episode run this one, not the solo skill's: both install the clips scripts, and only this one adds the thumbnail scripts. It installs the clips scripts in `/home/user/skill/scripts` and this skill's in `/home/user/skill/guest`, verified against this checkout. The sandbox is wiped after about a day idle.

## Scripts

| Script | What it does | State |
|---|---|---|
| `sandbox_sync.sh` | Prints the one command that installs and verifies every script in the sandbox. | Ran Nov 30, Dec 1, Dec 7 and Dec 8 2026. |
| `thumb_frames.py` | Frames straight from the recording: a stamped contact sheet of a stretch, the 800×760 head-and-shoulders crop for the thumbnail, the 4:5 portrait and the two-person cover band for the carousel. | New on Dec 7 2026, tested on the episode 68 recording; made the frames of the episode 69 thumbnail (Dec 8). Commands in `references/thumbnail.md` and `references/carousel.md`. |
| `thumb_sharpest.py` | Picks the sharpest of several frame grabs. | Recovered, unchanged; ran on Dec 7 2026. `thumb_frames.py crop` does the same and finds the face itself. |
| `thumb_layers.py` | Background, the three-line headline and the badge. | Recovered; `THUMB_WEIGHT=900` added for the episode 63 title (it makes the badge Black too; that is how episode 68's accepted thumbnail was built). **Without it the script draws the older, lighter title.** |
| `thumb_compose.py` | Puts the two cut-outs on it, cleans the plant and hairline, measures the gap between type and faces. | Recovered; saves the prepared cut-outs. Added: `THUMB_MATCH_EP63=1`, `THUMB_DEGREEN_GUEST=1`, `THUMB_DEGREEN_DAVID=0`. Ran on episode 68. **Without `THUMB_MATCH_EP63=1` and explicit positions it builds the superseded Oct 23 layout**: copy the commands in `references/thumbnail.md`. |
| `thumb_measure.py` | Prints where the two faces sit on a finished thumbnail, beside the episode 63 values. | New on Nov 30 2026; ran on episode 68. |
| `thumb_selfie.py` | Composer for a thumbnail whose two faces both come from one phone photo: size and position per face, colour levelled to the approved thumbnails. Run after `thumb_layers.py` and one `thumb_compose.py` run. | Written on episode 69 (Dec 7 2026) for the thumbnail that went live and was replaced a day later ("too blurry"). A last resort, not a layout to offer. Takes over a minute: run it in the background. |
| `thumb_cut.py` | Builds a cut-out for `thumb_compose.py` from an upscaled frame and the alpha of the RAW crop's cut-out: no second `remove_background`, no waiting for the upscaler before cutting. Rebuilds a dark-clothing edge, can blend some of the raw crop back and pull the outline in. | New on Dec 8 2026 (episode 69 redo); made both cut-outs of the delivered pair. |
| `thumb_upscale_local.py` | 4× upscale of a frame crop inside the sandbox (Real-ESRGAN general model through onnxruntime), no credits, 20 seconds. | New on Dec 8 2026. The stand-in for `upscale_image` when its queue does not return; Higgsfield's result is the better one. |
| `thumb_mic.py` | Paints the lettering off the microphone in a frame that gets mirrored. | New on Dec 8 2026; used on David's frame. |
| `thumb_square.py` | The 3000×3000 cover from the same cut-outs. | New on Nov 30 2026, matched to the episode 63 cover. Places by head outline, not by `THUMB_MATCH_EP63`, and ignores `THUMB_TEXT_DX`: look at the preview. `THUMB_SQUARE_RIGHT='0.79,0.45'` (and `THUMB_SQUARE_LEFT`) move a head, for a face that looks straight at the camera (episode 69). It reads the cut-outs that the LAST `thumb_compose.py` run prepared: compose B first and A last, then run it (the cover is made from A before he has chosen). If he picks B, compose B again and run it again. |
| `checksheets.sh` | Time-stamped contact sheets of a video. `bash /home/user/skill/guest/checksheets.sh <video.mp4> <outdir> '' ''` gives the overview sheet of a whole recording (the two quoted lists are b-roll and card times from the solo edit: leave them empty). | A copy of the solo script; its header describes the solo use. |
| `loudnorm2.py` | Two-pass loudness fix for a 16:9 render: `python3 /home/user/skill/guest/loudnorm2.py <in.mp4> <out.mp4> [-14]`. | A copy of the solo script. No step of the run sheet uses it; it is for a 16:9 file that has to be levelled here (the trailer, or the compressed-episode route under "Posting"). |
| `live_check.py` | `lint <copy.md> [length s]`: the copy before it goes out (chapters, YouTube's limits, the standing blocks, tags, Spotify), in the repo. `live <video id> [copy.md] [thumbnail.jpg]`, `short <short id> [episode id] [cover.jpg]` and `spotify [copy.md] [thumbnail.jpg]`: the public pages once things are live, in the sandbox. | New on Dec 8 2026, from the audit of episode 69's release. Tested on the copy files and the live pages of episodes 68 and 69; it found the two chapters whose "$" the player drops. |
| `carousel.py` | The ten-slide carousel: the 4:5 set and PDF for LinkedIn, a separately laid-out square set for Instagram. Runs in the cloud session itself, no sandbox needed (`pip install img2pdf`). | Rebuilt Dec 1 2026 for episode 68. |

## Not recovered, not yet proven

- `carousel.py` was rebuilt for episode 68; David has not yet confirmed that the rebuild matches the carousels he approved on episodes 61 and 63.
- `shorts_angle_check.py` (measured the camera-angle switches inside a Short): lost. `facecheck.py` in the clips skill covers the same check.
- Instagram collaborators through Metricool on a guest Reel: not yet tried.
- Clips cut in the sandbox instead of by Underlord (all three of episode 69). They carry no Studio Sound, and David has not yet said how they sound.
- A Short's cover image sent through Metricool (`videoThumbnailUrl`): YouTube showed it on episode 69's third clip, where it was added to a post that was already released (clips skill, step 3b). A cover that is in the body from the first draft on has not been run yet. Every cover still goes to David as a file.
- The run order with the recording and the echo and camera checks before the plan (run sheet, step 5), the Reel held until the episode is public, and `live_check.py` in steps 4 and 10: all three were written after episode 69's release (Dec 8 2026) and have not yet been through a release from the start.
- The pinned-comment line in the copy file: asked for by his format sheet, left out of the copy files so far.
- The Instagram clip layout (`_ig` file) and the five-hashtag Reel caption were introduced by Claude on episode 68. Four Reels went out with them, one of which became his best clip so far; he has not commented on the layout or the hashtag count in words.
- Pushing a full guest episode to YouTube through Metricool from a compressed file: measured, started, called off (see "Posting").
- A carousel with no selfie: the cover band and the portrait were cut from the recording and run through `carousel.py` on Dec 7 2026 as a test; David has not seen one built that way.
- The trailer on episode 68 was cut (33 seconds, six lines, about 41 Descript credits for the 16:9 cut alone) and then dropped before David saw it play; the format is still unapproved.

## Keeping this skill current

- A cloud session works on its own branch, and new sessions read the repo's default branch (`claude/laidoffto8figures-website-u7z4sl`; there is no `main`). A change that stays on the session branch is lost to every later session.
- After each guest episode, write down what it taught while it is fresh: what happened, on which episode and date, and the fix. Quote David where his words set a rule, and mark your own interpretations as yours. Move a "not yet proven" item out of that list once it has run.
- **Write the copy file as the episode goes**, in the scratchpad (`lo8f-ep<NN>-copy.md`: the YouTube and Spotify copy, the carousel captions, then every clip's three captions as they are posted), and send it to David as a file card whenever it changes: the scratchpad can be cleared by a restart, the card in the chat cannot. It stays out of the repo until the episode is public. Then save it as `references/copy/lo8f-ep<NN>-copy.md` with the carousel spec beside it. The first skill was lost with no copy kept anywhere. Episode 68's are there, with all ten clips as posted, and episode 69's with its clips added as each goes out.
- **Getting a change onto the default branch** from a cloud session, after it is committed and pushed on the session's own branch (no pull request: David asked for the skills to go straight there):
  ```
  git fetch origin claude/laidoffto8figures-website-u7z4sl
  git checkout -q -B default-sync FETCH_HEAD
  git cherry-pick <commit> [<commit> ...]
  git push origin default-sync:claude/laidoffto8figures-website-u7z4sl
  git checkout <session branch> && git branch -D default-sync
  ```
  Then check that the two agree: `git fetch origin claude/laidoffto8figures-website-u7z4sl && git diff --stat HEAD FETCH_HEAD -- .claude` prints nothing.
- **Nothing private goes in.** Results are written as ranks and multiples of the median, never as counts. A guest's details stay out until the episode is public.

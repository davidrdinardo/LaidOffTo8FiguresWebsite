---
name: "lo8f-tiktok-clips"
description: "Cuts, styles, uploads and schedules vertical clips from a Laid Off to 8 Figures episode in the approved LO8F TikTok format (DOAC-style white-box uppercase hook title for the first 3 s, LO8F + speaker-name tag top-left for the whole clip, white one-word captions), plus the matching YouTube Shorts variant (white title with one red word) and an Instagram Reel variant of that look placed for Instagram's screen. Use this whenever David asks for TikToks, Shorts, clips, reels, 'three more clips', 'post them to TikTok/YouTube', 'post the next one on Instagram', 'same format as last time', or wants a clip cover/thumbnail like Diary of a CEO, even if he doesn't say TikTok. Solo and guest episodes both use it for their Shorts."
---

# LO8F clips — the approved TikTok format (and the YouTube Shorts twin)

David approved this exact look on episode 63 (Craig Gauthier, Nov 1 2026): "the TikToks are perfect", and again on the nine solo Shorts of episode 64. Reproduce it, don't reinvent it. Every clip ships as a **set of three files** from one Descript cut: a TikTok render, a YouTube Shorts render and an Instagram Reel render. They differ only in the 3-second hook title and, on Instagram, where the title and the tag sit. All three carry the LO8F tag for the entire runtime. (Until Dec 1 2026 it was a pair and the YouTube render doubled as the Reel.)

**Nothing goes out without David's yes.** He confirmed on Nov 16 2026: "I want to approve them before they go out." Every post is created as a draft, he gets the files to watch, and it goes live only after he approves. This holds for follow-up requests too ("three more", "post the next one").

## What a finished clip looks like

- 1080x1920, 30 fps, **about 30 seconds**, one idea, ends on the punchline. No intro, no outro, no music. David set the length on Nov 18 2026: "I want all reels shorts and tiktok to be around 30 seconds". It applies to every clip on every network. (Claude's reading of "around": aim for 30 s, accept 25–35 s. Before that the range was 30–50 s, and the episode 65 Shorts ran 45, 41 and 37 s.)
- **0.0–3.0 s, hook title** burned into the picture (this is the thumbnail: TikTok uses frame 0, YouTube picks a frame from this window):
  - **TikTok**: 2–3 lines, each in its own white rounded box, black UPPERCASE Inter Bold 92 px, centred, lower third (`y_center 0.70`). A box holds about 13 characters: it may be at most 840 px wide (x 120–960) so it stays clear of TikTok's buttons, and `hookstyle.py` stops on a wider line. Split it onto another line (four lines are fine).
  - **YouTube**: 3 short lines, white Inter Bold 118 px, one key word in red (232,35,35), soft blurred shadow, `y_center 0.72`. No boxes.
- **Whole clip, tag top-left** at (60,110): white pill "LO8F" (Inter ExtraBold 34) with the speaker's name under it (Inter SemiBold 24, white). Guest name normally; David's name when the clip is his story or the episode is solo. All three files (on Instagram the tag sits 190 px lower).
- **3.0 s → end, captions**: one word at a time, white Manrope 800, 140 px, upright, 14 px black outline, soft shadow, centred near (540, 1114). Never in a box, never italic, nothing under the hook. They are burned in by `scripts/captions.py`, not made in Descript (see "Things that went wrong").
- **Crop**: fills the frame, speaker's eyes near the horizontal centre and about 22 % from the top. The numbers differ per shoot; measure, don't assume.
- **Audio**: Studio Sound on at intensity 70 in Descript, then normalised to about −14 LUFS by `finish.sh`. Audio must come from a clean part of the recording (see echo).

`references/examples.md` has the hook lines that were approved, the framing numbers per episode and the list of things that went wrong once.

## Scripts

| Script | What it does |
|---|---|
| `bootstrap.sh` | Fetches the fonts and the face model into the sandbox and checks the tools. Run first, every job. |
| `hookstyle.py` | Draws the overlays: TikTok hook, YouTube hook, Instagram hook, and the LO8F tag in its two positions. Stops when a TikTok line is wider than 840 px, or when a YouTube line is still wider than 820 px at the smallest size. |
| `captions.py` | Times the words with faster-whisper, takes the spelling from your reference text, writes one PNG strip per word. Prints a line starting `CHECK` for every place where the reference and the audio differ. |
| `framecheck.py` | Fails when any stretch of a cut is letterboxed, when two picture cuts are under a second apart (a flash of another camera), or when the picture cuts inside the first or last second (the clip opens or closes on the wrong camera). Writes a sheet of every cut, eight frames to a row. `FRAMECHECK_OK=1` accepts a flash or an end cut after a look; bars are never waived. Run it on the cut without overlays. |
| `echocheck.py` | Room-echo strength of a stretch of the recording, before a clip is cut from it. |
| `finish.sh` | Runs framecheck and captions, burns captions + hook + tag, normalises loudness, builds the check sheets, then prints the echo strength and the face position per 4 s block. Does not upload. |
| `put.sh` | Uploads the files that have a slot in `uploads.txt` (`_tt`, `_yt`, `_ig`), proves each landed and prints its public link. |
| `facecheck.py` | Reports where the face sits and whether it changes size (camera-angle switches), with `LOOK` on a block that is off-centre, too high or low, or a different size. `finish.sh` runs it on every cut. |

In the sandbox the scripts are in `/home/user/skill/scripts/`; every command below is written with that path. **Put every piece of text you pass to a script in single quotes.** Inside double quotes the shell reads `$30,000` as the variable `$3` followed by `0,000`, and the amount disappears from the title without an error.

The Higgsfield sandbox is wiped after about a day idle. At the start of every job, run the `sandbox_sync.sh` of the skill that sent you here (`bash .claude/skills/solo-podcast/scripts/sandbox_sync.sh` for a solo episode, `bash .claude/skills/podcast-with-guest/scripts/sandbox_sync.sh` for a guest episode) in the repo and run the one command it prints with `sandbox_exec`: it downloads every script from GitHub at the checked-out commit into `/home/user/skill/scripts/` (and that skill's own scripts into `/home/user/skill/solo/` or `/home/user/skill/guest/`), checks each against this checkout's sha256 and runs `bootstrap.sh` (tested Nov 18 2026; push first). If the repo is ever made private the downloads fail: then write each script there with a heredoc (`cat > name <<'EOF'`), compare `sha256sum` with the repo copies and run `bash bootstrap.sh`.

## Pipeline

### 1. Plan every clip in one pass
- Get the transcript with timestamps (`export_transcript`, txt, `timecodes on_paragraphs`), or reuse the packaging session's `export.txt`. Read it; don't search keywords only.
- Map the WHOLE episode to candidate clips before cutting the first one, and tell David the ceiling. About one distinct clip per minute of a solo episode: the six-minute episode 64 gave six clean Shorts, and Shorts 7–9 had to reuse lines.
- **Read `references/results.md` before choosing anything**, and run the results review (step 7) if clips have gone out since its last entry. Then rank the candidates against the reference clip (section "The reference clip" below) and against what that file says works on each platform: the strongest clip for a platform goes out first there, and the one closest to the reference gets the Instagram slot.
- Choose segments that stand alone: a contrarian claim, a number, a story with a last line. Pick them to land at about 30 seconds after cleanup: roughly 75–90 spoken words at David's pace (the 37 s episode 65 Short was 101 words). If a story needs longer, cut it to its hook and its last line instead of running long, or split it into two clips. Check the Descript project's composition names ("Short N – title") and note which sentences each existing clip uses, so a new batch doesn't repeat them. If it must repeat, say so in the report.
- **Echo zones.** Some recordings carry room echo (autocorrelation peak at ~35–45 ms, strength > 0.3; clean is < 0.15). Never cut from a bad zone; David hears it instantly ("sounds like it echos"). Filtering doesn't fix it. Ep 63 bad zones: 180–630 s, ~1080 s, 5850 s to the end. `python3 /home/user/skill/scripts/echocheck.py <recording> <start s> <end s>` measures a stretch before a cut is paid for, and `finish.sh` prints the echo strength of every finished cut.
- **Camera-angle switches.** David's solo recordings are one file that cuts to a wider side camera for a few seconds at a time. A clip that includes such a stretch needs a second framing for it (step 2).

### 2. Cut in Descript (Agent Underlord)
One agent job per project at a time; small single-clip jobs finish in 1–3 min, multi-clip prompts stall. A one-piece clip costs about 20 AI credits, a framing fix about 8; guest clips stitched from three or four pieces ran 15 to 35 each on episode 68. Say the expected total before starting (credits ran out once on episode 63). Pass `client_model` with this session's own model id. Prompt template (fill the quotes with the exact transcript words):

```
Build one new vertical Short in this project. Work ONLY inside a NEW composition that you create; never edit the original composition (<id>) or any existing composition. Every edit call must target the new composition's id.
New composition name: "Short N – <Title>". Canvas 1080x1920 (9:16), 30 fps.
Content: copy these pieces of the original recording into the new composition, in this order, joined with hard cuts:
Piece A — starts on the words "<first words>" and runs through "<last words>". (Skip "<lead-in to drop>": the Short must START on the word "<word>".)
Piece B — "<...>"
Cleanup inside the pieces only: remove filler words and false starts; shorten any pause of 0.6 s or longer to about 0.3 s. Do not cut any real words. Target length 28–33 s; if it comes out over 35 s, tell me the duration and which sentence could be dropped, and do not trim it yourself.
Framing: the camera video must FILL the whole 1080x1920 canvas, no black bars. On every clip: layer box 1080 × 1920 centred at (540, 960), fill mode, zoom <Z>x, pan x <PX>, y <PY>. (Or: copy the video layer's size, position, zoom and pan exactly from composition "<a Short that rendered correctly>" (<id>).)
Camera angle switch: between source media time <t0> s and <t1> s the picture cuts to a wider side camera. If any part of that range is inside this Short, split the clip exactly there (hard cuts) and on that piece ONLY use zoom <Z2>x, pan x <PX2>, y <PY2>. Tell me whether the range is in the Short and at what composition times.
Audio: Studio Sound on at 70%.
Do NOT add captions, titles, text layers, music, b-roll or transitions. Do not publish.
Report: the new composition id, final duration, first and last words of each piece as they now read, and confirmation from a rendered frame of every scene that it fills the canvas.
```
- Framing numbers in Descript's terms: pan = −(focal − 0.5) × scaled source size ÷ canvas size. Episode 64 (solo): front camera zoom 1.03, pan x −0.0814, y +0.0144; side camera zoom 1.19, pan x +0.2069, y +0.0571. Guest episodes: guest on the right of the wide frame → focal (0.55, 0.516); David on the left → (0.47, 0.50), scale 1.03. These hold only while the cameras and desk stay put: check with `facecheck.py` on the first cut of every new recording and adjust.
- Don't trust the report on framing. Episode 64 Shorts 5 and 6 rendered as a letterboxed strip while Underlord said the crop was applied. The fix that worked in one job: "copy the video layer's size, position, zoom and pan from <good Short> onto every clip in <these compositions>".
- `publish_project` 1080p with `access_level: "private"` → `download_url` (valid 24 h). Private keeps the cut off a public share page and the download works the same (tested Nov 18 2026). One publish per project at a time; it normally takes a minute, occasionally ten. A publish can run while the next cut is being built. Call `wait_for_job` with `wait_seconds: 45` and repeat: the default wait dies at the connector's 60-second limit.

### 3. Finish in the Higgsfield sandbox
Work in `/home/user/shorts`, scripts in `/home/user/skill/scripts`.
1. `python3 /home/user/skill/scripts/hookstyle.py s9 'WHO DO YOU|TELL YOU|LOST $30,000?' 'Who Do You|Tell You Lost|$30,000?' '$30,000' 'Eric Saumure' /home/user/shorts` → `hook_s9_tt.png`, `hook_s9_yt.png`, `hook_s9_ig.png`, `label_s9.png`, `label_s9_ig.png`. Arguments: key, TikTok lines, YouTube lines, the red word or words (several separated by `|`), the name on the tag, the folder. Single quotes, because of the dollar sign. A TikTok line whose box is wider than 840 px (about 13 characters) stops with an error: split it onto another line. A YouTube line shrinks to fit 820 px and stops if it still does not fit at 86 px. Look at the three hook PNGs before going on.
2. Write `<key>_ref.txt`: the words of the cut exactly as spoken and as they should read on screen (take them from the transcript, apply the same skips you gave Underlord). Write it with a quoted heredoc, `cat > /home/user/shorts/<key>_ref.txt <<'EOF'` … `EOF`: with the quotes around `EOF` the shell leaves `$30,000` alone.
3. `bash /home/user/skill/scripts/finish.sh s9 '<descript download_url>' /home/user/shorts` with `background: true`, as a command of its own (never followed by `put.sh`); about 3 minutes a clip. It stops if any stretch of the cut is letterboxed, if two picture cuts are less than a second apart (a flash of the other camera), if the picture cuts inside the first or last second (the clip opens or closes on the wrong camera), if fewer than 80 % of the reference words are found in the audio, or if the loudness is outside −16.5 to −13 LUFS. When it stops on bars, a flash or an end cut, see "Repairing a cut without Underlord" below. `FRAMECHECK_OK=1` in front of the command accepts a flash or an end cut once the cuts sheet shows the right speaker on both sides of every cut; it does not accept bars.
4. **Read the log, every clip.** `CHECK` lines list each word where the reference text and the audio differ. The caption shows the reference, so decide each one: a mishearing by the transcriber stays; a word Underlord cut, muted or kept that the reference has wrong gets fixed in `<key>_ref.txt`, and the clip is finished again. When in doubt, transcribe that second or two on its own (`ffmpeg -ss <t> -t 3` into `WhisperModel('small.en')`). `LOOK` lines mark a 4-second block where the eyes are outside 45–55 % across or 16–24 % from the top, or the face is 10 % bigger or smaller than in the clip as a whole: look at that part of the sheet, and if the speaker is off-centre or cropped, send Underlord a position fix for that piece (6 to 10 credits), publish again and finish again. An echo strength over 0.3 means the clip is cut from a bad stretch: choose another moment.
5. Look at `<key>_cuts.jpg` (the frame before and after every picture cut, plus the first and last frame, eight to a row: every one must show the speaker), then at `<key>_sheet.jpg` and `<key>_ytsheet.jpg` (three YouTube frames, then three Instagram frames) through `image_paths` (keep the total under 512 KiB): hook legible, tag present, captions white and upright with no box, first caption after 3.0 s, face not covered in the hook window. If the speaker's hand covers the face at 1 s (ep 63 Short 14), keep frame 0 for TikTok and set the YouTube cover offset to a clean frame. A clip that opens on the side camera (ep 64 Short 8) gets a YouTube cover offset after the angle change.
6. If the clip contains a side-camera stretch, measure it on its own: `python3 /home/user/skill/scripts/facecheck.py <key>_raw.mp4 <t0> <t1>`. Size difference should be within about 5 %, eyes near the centre.
7. Only now request upload slots: `media_upload` with `files` for **all three**, `<key>_tt.mp4`, `<key>_yt.mp4` and `<key>_ig.mp4`, whether or not a Reel is planned (one clip per call: each slot is a 2,000-character URL and four is the most a call carries). The sandbox is wiped after a day and an Instagram file that was never uploaded has to be rendered again: on Dec 7 2026 the best clip of a batch could not be offered as a Reel for that reason. Append lines `<key>_tt <media_id> <upload_url>` to `uploads.txt`; `bash /home/user/skill/scripts/put.sh <key> /home/user/shorts` within minutes, as a command of its own. Slots are single-use, and slots requested hours earlier answer 400 even though the response says 24 h. `put.sh` prints OK and the public link only when that link returns the same byte count as the local file.
8. `media_confirm` the ids. The public link `put.sh` printed is the `media` of the Metricool post. Write each clip's key, composition id, three media ids and three links into a state file in the scratchpad as they appear: a session restart loses everything that is only in the conversation.

**Repairing a cut without Underlord** (episode 68, Nov 30 2026: David asked for "a full audit before it's released" and it found three defects that the five-sample check and the half-second sheets had passed).
- *A few frames of the other camera* (7 frames in one clip, 2 in another, at the end of a piece): replace them with the frames before them played backwards. `ffmpeg -i raw.mp4 -filter_complex "[0:v]trim=end_frame=A,setpts=PTS-STARTPTS[a];[0:v]trim=start_frame=A-N:end_frame=A,setpts=PTS-STARTPTS,reverse[b];[0:v]trim=start_frame=A+N,setpts=PTS-STARTPTS[c];[a][b][c]concat=n=3:v=1:a=0[v]" -map "[v]" -map 0:a -c:a copy -c:v libx264 -preset fast -crf 12 fixed.mp4` (A = first bad frame = cut time × 30, N = bad frames). The audio is untouched. When the flash is at the START of a piece inside the clip, use the frames after it instead: the same command with the middle part `trim=start_frame=A+N:end_frame=A+2*N` (written as numbers), reversed.
- *A letterboxed piece* (three seconds that a fix job had added without the crop): rebuild those frames from the full recording in the sandbox. Find the piece by matching frames (the letterboxed strip was the source at 0.5625 × 1.3 scale; `cv2.matchTemplate` over scales finds it, then a per-frame match with a penalty for jumps gives the source frame of every output frame, including the pause Underlord removed inside the piece), crop the source so the eyes sit where they do in the neighbouring pieces (yunet eye-to-mouth distance about 13 % of the frame height, eyes at 50 % x, 20 % y), and splice with the same `trim`/`concat` pattern.
- *The clip opens on the wrong camera* (24 frames of the host before the cut to the guest, Dec 3 2026): replace the bad opening with the next frames of the right camera played backwards: `ffmpeg -i raw.mp4 -filter_complex "[0:v]trim=start_frame=N:end_frame=2*N,setpts=PTS-STARTPTS,reverse[a];[0:v]trim=start_frame=N,setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1:a=0[v]" -map "[v]" -map 0:a -c:a copy -c:v libx264 -preset fast -crf 12 fixed.mp4` (N = bad frames = cut time × 30, written as numbers). Same length, audio untouched. This replaces the older advice to overlay a still frame, which freezes the picture.
- Then `bash /home/user/skill/scripts/finish.sh <key> fixed.mp4 /home/user/shorts`, with `FRAMECHECK_OK=1` only if the repaired cut still trips the end-cut rule and the sheet shows the right speaker throughout.

**Platform fit** (same audit; David: "make sure all the formats are suitable for TikTok for TikTok, YouTube for YouTube, Instagram for Instagram"). The numbers are from creator guides, not official specs, and the guides disagree by tens of pixels: roughly 110 px top, 320 px bottom and 120 px right on TikTok; 120 / 300 / 100–190 on Shorts; 220 / 400 / 110 on Reels, whose feed preview is also a 4:5 centre crop (y 285–1635).
- The TikTok hook boxes stay inside x 120–960 (840 px): a wider line is split onto another line (four lines sit at `y_center` 0.685). `captions.py` now shrinks a word wider than 840 px (`CAPTION_MAXW`).
- The YouTube title text stays within about 820 px (size 112–118).
- Instagram gets its own file, `<key>_ig.mp4`, not the YouTube one: the same white-and-red title raised to `y_center` 0.665 (0.645 with four lines) so it clears the username and caption block, and the LO8F tag moved down 190 px to y 300 so it survives the feed crop. `hookstyle.py` and `finish.sh` build it with the other two since Dec 1 2026. Four Reels went out this way on episode 68, one of them his best clip so far ("The reference clip", below). He has not commented on the layout itself, so it stays; if he objects, post the YouTube file to Instagram again.
- Reel caption: five hashtags, not ten. Several 2026 sources report that Instagram caps posts and Reels at five; it could not be confirmed from an official page, and five is safe either way.

### 4. Drafts, approval, then live (Metricool brand 7590780, America/Toronto)
A cloud session can restart and lose hours mid-job (it cost eight on Nov 13). Metricool holds posts on its side, so finish and upload ALL files first, then create every post in one go.
- Create each post with `draft: true` at its intended time, a separate post per network. Pair times: TikTok two minutes after the YouTube Short. Spread clips across the day (for example 11:00, 17:00, 20:00), not minutes apart. There are no standing default times: propose them in the approval message.
- Send David one message: a table of clip, hook, length and proposed time, plus the link to each file (the CloudFront links open in a browser). If he wants the files in chat, see step 5.
- On his yes, flip each to `draft: false` with `updateScheduledPost`, keeping the full body. Updating changes the post `id`; the `uuid` stays. If the time has passed, move it at least 15 minutes ahead (Metricool refuses a time in the past and a turn can take a while).
- TikTok: `providers [{"network":"tiktok"}]`, `tiktokData {privacyOption PUBLIC_TO_EVERYONE, title "<hook as a sentence>", autoAddMusic false, disableComment/Duet/Stitch false, photoCoverIndex 0}`. Text: the hook line, one or two plain sentences, "Full episode link in bio." (or "<Guest> on Laid Off to 8 Figures."), then five hashtags on one line: `#entrepreneur #business #podcast` and two that fit the clip.
- YouTube: `youtubeData {title "<Hook In Title Case>", type "short", privacy "public", category "EDUCATION", madeForKids false, tags [...]}`, `videoCoverMilliseconds 1000` (or the clean-frame offset). Text: two or three sentences in David's voice, blank line, `Full episode: <youtu.be link>`, blank line, then one line of hashtags: `#LaidOffTo8Figures #OttawaBusiness`, three that fit the clip, and `#Shorts` last (his format sheet: "5 hashtags + #Shorts"). When the episode is not live yet, leave the `Full episode:` line out (no placeholder) and add it when David sends the link, to every Short that has not gone out yet, whether it is still a draft or already released and waiting for its slot. It is an `updateScheduledPost` with the whole body, the same time and the same `draft` value the post has now: sending `draft: true` on a released post would pull it back.
- Instagram Reel: the `_ig` file, `providers [{"network":"instagram"}]`, `instagramData {type "REEL", collaborators [], showReelOnFeed true}`, `videoCoverMilliseconds 1000` (or the clean-frame offset used on the Short). Caption: first line "Comment EPISODE and I'll send you the full episode.", three to five short lines, last line "Comment EPISODE for the full conversation.", then five hashtags separated by " · ", always `#LaidOffTo8Figures · #OttawaBusiness`. Which clip gets the Reel: the one closest to the reference clip (below). One Reel per request unless he asks for more (episode 68: one the first night, then "one in the morning and one at night"). Metricool cannot set the Ottawa location.
- **These hashtag lines are the rule.** Older examples in the reference files carry other sets (four tags and `#Shorts`, or the podcast's own tags on TikTok); they were posted that way and are not the pattern.
- After the scheduled time, confirm with `getScheduledPosts`. Report a link only when the status is `PUBLISHED` and there is a `publicUrl`: the id TikTok shows under `AWAITING_CONFIRMATION` is temporary and changes.
- **Schedule the check-in when the posts are released**, for ten minutes after the last slot (`send_later`), and write every post's uuid, network and clip into the message itself: the check-in may run after a restart with nothing else to go on.
- **A post that did not go out.** Still pending within half an hour of its slot: check once more twenty minutes later. An error status and no `publicUrl`: create it again once, for at least 15 minutes ahead, with the same body (David approved it going out; that approval covers the retry), and tell him. If it fails again, stop and give him the error text.
- **Changing a clip after its draft exists** (a caption typo, a bad frame, a new title). Finish the corrected file under the same key, request NEW upload slots (a slot works once, and the old media id keeps the old file), `put.sh`, `media_confirm`, then `updateScheduledPost` on each of that clip's posts with the whole body again and the new link as `media`. Note the new post ids, and tell David which drafts changed. A post that is already live is never swapped or deleted without his yes.
- **A message that arrives twice.** After a restart the last request can be delivered again mid-turn. Check the state file and `getScheduledPosts` before building or posting anything a second time.

### 5. Show David the files in chat (when he asks for the file itself)
The cloud container cannot fetch cloudfront or Descript media hosts, only `storage.googleapis.com`. To deliver a file: `import_media` the cloudfront URL into a **new one-file Descript project** (one file per project — a multi-composition project publishes 50 kbps junk). Name that project plainly, for example "LO8F ep68 transfer 1": a scheduled task on David's account, "Descript Shorts → YouTube queue", used to queue for YouTube any single-composition project under three minutes with "short", "reel" or "done" in its name. He had it switched off on Dec 1 2026, but it still exists, so keep those words out of the name. Then `publish_project` 1080p, then in the sandbox `curl -s -D - -o /dev/null -r 0-0 "<download_url>"` and take the `location:` header, download that locally with curl, verify bitrate ≈ 10–12 Mbps, `SendUserFile` with `display: render`. Name files `lo8f-ep<NN>-short<N>-<slug>-{tiktok,youtube,instagram}.mp4`.

### 6. What only David can do (list it in the final report every time)
- YouTube Studio: set "Related video" on each Short to the full episode. Links in Shorts descriptions are not clickable, so this is the only tap-through.
- Instagram: add the Ottawa location; check that the "Comment EPISODE" auto-reply fires on Reels posted through Metricool.
- TikTok: the bio link should point at the episode or the site.
- Pinned comment on each Short.

### 7. Results review: every batch, each platform on its own
David, Dec 7 2026: "always check the results so we can keep on tweaking the clip to see what resonates with the users on each specific platform". This is part of the job, not an extra. The running record is `references/results.md`.

**When.**
- When a batch goes live, schedule a one-off check-in (`send_later`) for three days after its last post, with every post uuid in the message. Metricool has no numbers on the day of posting (a same-day pull on Dec 3 came back empty), and a clip is still climbing for a day or two.
- At the start of the next clip request, before choosing moments, if anything has gone out since the last entry in `references/results.md`.
- Whenever David mentions how a clip did. His screenshot or number is the cue to pull all of them, not only that one.

**Pull** with `getAnalyticsDataByMetrics` (brand 7590780), from the first post of the batch to today, plus the previous 30 days for a baseline:
- Instagram Reels (`reels`): `IGRE02` date, `IGRE03` caption, `IGRE06` url, `IGRE23` views, `IGRE11` reach, `IGRE10` likes, `IGRE07` comments, `IGRE21` shares, `IGRE12` saves, `IGRE24` average watch time, `IGRE30` skip rate in the first three seconds.
- TikTok (`posts`): `TKPO02` date, `TKPO05` caption, `TKPO07` views, `TKPO08` likes, `TKPO10` shares, `TKPO13` full-watch rate (often empty).
- YouTube (`videos published in range`): `YTVP02` date, `YTVP17` title, `YTVP06` views, `YTVP08` average view duration, `YTVP09` likes. The long-form episode is in the same list: leave it out of the Shorts comparison. A Short that Metricool published but that has no row here gets named to David so he can look at it in YouTube Studio.
- If the ids are refused, `getAnalyticsAvailableMetrics` with the network and connector lists the current ones.

**Read each platform against itself.** Never compare a Reel's views with a TikTok's.
- Work out the platform's median views over its last ten or so clips and express every clip as a multiple of it. Three times the median or more is a winner; under half is a miss.
- Instagram: shares and saves per view say whether people passed it on, and the skip rate says whether the first three seconds held. TikTok: views against the flat floor most clips sit on, then likes. YouTube: views, then average view duration against the clip's length.
- For each winner and each miss, write down what differs from the middle of the pack: the subject, the kind of hook (a number, a confession in the first person, a question, a claim), who it is about (the viewer, the guest, the product), length, the posting day and hour, the caption. Say which differences are tangled together: two clips posted on different days with different hooks do not tell you which one did it.
- Line the same clip up across the three platforms. Where it ranks differently, that difference is the platform lesson.

**Tweak one thing per platform in the next batch,** written as a test: what changes, on which platform, and what result would confirm it. Subject choice, hook wording, title, caption, length and posting time are yours to propose in the plan. The approved look (title box, tag, captions) changes only when David asks.

**Record and report.**
- Add a dated entry to `references/results.md`: the ranking per platform as multiples of the median, what the last test showed, and the next test. Update the "what works here" notes at the top when two batches agree; drop a note when a batch contradicts it. Correct "The reference clip" below if a new clip beats it.
- The repository is public: write ranks and multiples there, not raw counts, reach, watch time or audience figures. Metricool keeps the raw numbers.
- Tell David in one short message: one table per platform (clip, views, how many times the median), the one or two things the numbers say, and the test planned for the next batch. Say plainly when a pick of yours was wrong.
- Nothing already live is deleted, re-posted or moved on the strength of a review. A re-post or an extra Reel is offered and waits for his yes.

## Reporting
A short table: clip, hook, length, TikTok time, YouTube time, Instagram time (or "file ready, not scheduled"), and whether each is a draft or live. Mention which speaker name is on the tag, any lines reused from earlier clips, the Descript credits spent against the estimate, and the list from step 6. Add the date of the results check-in (step 7), and after that check-in send the per-platform review.

## Lessons from the second batch of episode 68 (Dec 3 2026)

- **A clip can open on the wrong camera.** One clip showed the host for its first 0.8 s (24 frames) before cutting to the guest. That is one cut, not a flash, so the old check passed it. `framecheck.py` now fails on any picture cut inside the first or last second; look at the cuts sheet, and only then pass `FRAMECHECK_OK=1`. Repair without Underlord: replace the bad opening frames with the next frames of the right camera played in reverse (same frame count, audio untouched).
- **Underlord may mute a filler word instead of cutting it**, or cut a word the reference still has. `captions.py` now prints a `CHECK` line for every such word (step 3.4): settle each one before the clip is uploaded.
- **Framing drifts between pieces.** Eyes should sit about 16-24 % from the top and 45-55 % across. Eyes at 13 % or a face at 37 % across needs a small position job in Underlord (about 6-10 credits each), then republish and finish again. `finish.sh` now runs `facecheck.py` on every cut and marks such a block `LOOK`.
- **Only the Instagram file of the clip that was posted as a Reel was uploaded.** The other four were lost when the sandbox was wiped, so the batch's best clip could not be offered as a Reel four days later without rendering it again. Upload all three files of every clip (step 3.7).
- **Do not chain `put.sh` after `finish.sh` in one background command**: the upload then runs before the sheets have been looked at.
- Five clips cost about 140 Descript credits including the repairs.

## The reference clip: what David's audience looks for

David, Dec 7 2026, about the episode 68 Reel "1 In 4 Owners Delayed Their Own Pay": "that clip we can use as a reference of what my audience looks for". It is his best clip so far by a wide margin, and the numbers back him on every platform:

- **Instagram:** more than 20 times the views of any other Reel since early November (the three other episode 68 Reels included), with the most shares and saves by far and the lowest skip rate in the first three seconds.
- **TikTok and YouTube Shorts:** the two clips on this same subject ("1 in 4 owners delayed their own pay" and "I held back my own pay. Told no one.") ranked first and second on TikTok, and the second one was the top Short of the episode. So it is the subject that travels, not one lucky post.

What the reference clip has, in the order it seems to matter (the last column is my reading of the numbers, not something David said):

| Trait | In the reference clip | What ranked low without it |
|---|---|---|
| It is about the viewer's own hidden problem | Owners holding back their own pay and telling no one | The guest's biography (the campaign he turned down), product and app clips, AI and tech opinions |
| It says "you are not the only one" | A quiet, slightly shameful habit turns out to be common: this is what gets shared and sent to another owner | Advice and frameworks, which are liked but not passed on |
| A hard number from original data in the first line | "1 in 4", from a survey of 565 owners; the stat is the hook on screen and the first words spoken | Hooks that are a claim or a question with no number |
| Money, and the owner's own pocket | Pay, cash flow, who gets paid first | Marketing, speaking, banking systems |

How to use it:

- When mapping an episode, mark every moment where the guest or David names something owners do or feel in private (money first: pay, debt, losses, cash flow; then stress and isolation), and every statistic from the guest's own data. A moment with both is the lead clip.
- Write the hook as the number or the confession itself ("1 in 4 owners…", "I held back my own pay."), not as a description of the topic.
- The Instagram slot goes to the clip closest to the reference, even when an earlier Reel covered the same subject. On Dec 3 a different subject was picked to avoid repeating it, and that Reel did under a twentieth of the reference; the same-subject clip was the day's best on TikTok and YouTube.
- One clip is one data point. The results review (step 7) runs after every batch; correct this section when a batch contradicts it, and replace the reference when a clip beats it.

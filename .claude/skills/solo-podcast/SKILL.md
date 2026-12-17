---
name: "solo-podcast"
description: "Packages a SOLO episode of David DiNardo's 'Laid Off to 8 Figures' podcast (David alone, talking to camera or walking through a screen, no guest) from raw recording to posted: the long-form edit in Descript with b-roll, purple concept cards, captions and music, the solo thumbnail in Higgsfield, first-person YouTube copy with chapters, three Shorts with covers, the website transcript, and posting through Metricool after David approves. Use it whenever David names or uploads a recording where only he speaks, says 'solo episode', 'solo podcast', 'just me', 'I recorded one by myself', 'edit another video', or asks for the edit, a title, description, thumbnail, Shorts or anything else for an episode with no guest. For the Shorts themselves it hands over to the lo8f-tiktok-clips skill."
---

# Solo episode — raw recording to posted

This skill was rebuilt on Nov 16 2026 after the original vanished from David's account, from the two approved solo episodes (62 and 64). It has run end to end twice: episode 65 (Nov 16–18 2026, a talk to camera) and episode 67 (Nov 24–26 2026, a screen-share demo). It was audited on Nov 18 and again on Dec 10 2026, before episode 70: every script was re-run in a fresh sandbox against episode 67's files, the hosted template and photo, the accounts and the install command were checked, the text was brought into line with the clips and guest skills, and two checks were added for the one thing that went out wrong (`transcript_lint.py`, `caption_check.py`). `references/recipe.md` holds the read-backs, the Underlord briefs, the message and copy templates and the longer procedures; read it before the first Underlord job. What has not been proven yet is listed near the end.

**These files are public.** The repo is public on GitHub, and GitHub Pages serves the `.claude/` folder on laidoffto8figures.com (checked Dec 10 2026). Write nothing here that David would not want a stranger to read: no credentials, no private numbers, no name he asked to keep generic, no plans he has not announced.

## What David gets, in order

1. A plan he approves before anything is edited or spent.
2. The long-form edit ("YouTube – Full Edit"), loudness-corrected, with its captions checked against the transcript.
3. The thumbnail.
4. The copy file: YouTube title, description, chapters, tags; Shorts and Reel copy; Spotify and LinkedIn drafts.
5. Three Shorts of about 30 seconds, each as three files (TikTok, YouTube Shorts, Instagram Reel) with a cover image for the YouTube Short — built with the `lo8f-tiktok-clips` skill.
6. Everything queued in Metricool as drafts, posted only after his yes.
7. The website transcript once the YouTube link exists, and a check that every post went out.
8. A results review three days after the last clip.

## Standing rules

- **David decides twice: the plan, and the posting.** He asked for both: "tell me what you are going to do before you start creating so I can approve it" (episode 64) and "I want to approve them before they go out" (Nov 16 2026). During episode 65 he also said several times "I don't want to have to approve each time", and on episode 67 "You make the decisions". (Claude's reading: two approvals per episode and no more. Between them, make the call, do the work and say what was decided.) The permission pop-ups in the app are a separate thing: they stop when the mode dropdown is set to Auto, and a cloud session cannot change that or write permission rules for itself.
- **Plan first.** One message, before anything is edited or spent: the recording and its length, what the free look at it found (section 0), the episode number, the working title and thumbnail lines, each Short (topic, first and last words, planned length), the deliverables, the expected Descript credits and Higgsfield credits, and the questions only he can answer. Credits so far: a 7-minute episode took 108 Descript credits (episode 65), a 15-minute one 145 (episode 67: 52 and 27 for the two passes, about 15 a Short, 23 for two text fixes); two thumbnail variants cost 5.5 Higgsfield credits. After he approves it, don't ask again for routine steps.
- **Look for what he may not want named.** Read the transcript for other companies, people, deals in progress and money figures, and ask about them in the plan with a recommendation. On episode 65 the question was whether to name another company, and he chose not to.
- **Keep it generic when he says so.** That covers the title, description, thumbnail, tags, Shorts copy, the choice of Short segments (cut around the sentences that say the name) and the website transcript, where the name becomes a bracketed stand-in such as "[the company]" or "[name removed]". Make that replacement before the transcript's first commit: the repo is public and its history keeps every version. The video itself still says and captions the name; tell him that.
- **A recording that shows a screen is audited first.** Episode 67 was a screen-share demo and showed bank account numbers. Look at the picture and read every screen for private details before the plan is final, hide them in the source before Descript, and change the format (no punch-ins, b-roll only on camera, boxed captions over the screen, Shorts from the on-camera parts). The steps are in `references/recipe.md` under "Episode 67". A government or bank portal, an inbox, a client file: assume there is something on it.
- **Nothing is posted without his yes.** Drafts, links to watch, then live. One approval message covering every post is enough ("yes post them at those times", "yes post with A2"). Say in that message that the transcript will be pushed to the website, so his yes covers it.
- **Check the title and thumbnail against the recording.** The episode 65 working title said "Founder's Number"; the recording says the speaker was not the founder. Read the transcript for the facts a title claims.
- **Never edit the original composition.** Every Underlord call targets the new composition's id. Underlord edits the original by default; on episode 64 its first pass dropped music, captions and b-roll into the original. After every Underlord job, `get_project`: the original's length must be what it was (write that number in the state file).
- **After every Underlord job, read what it did to the words.** Export the transcript, save it, run `transcript_lint.py` on it with the previous export (section 2). This holds for text-only fixes too: on episode 67 a job that removed one quotation mark also broke a word eight minutes earlier, and that caption went live.
- **Working renders are private.** Pass `access_level: "private"` on every `publish_project` call. The download link works the same, and nothing is left on a share page. Left to the default, Descript publishes unlisted.
- **Solo means first person.** No guest block, no collaborator tag, no "X on Laid Off to 8 Figures". The clip tag reads "David DiNardo".
- **Thumbnails come from Higgsfield**, in his approved layout (section 3). No other tool, no invented layout.
- **Nothing on a recurring schedule.** One-off scheduled posts and one-off check-ins only.
- **Keep a state file.** `ep<NN>-state.md` in the scratchpad: project and composition ids, the original's length, job ids, media ids and links, post uuids, credits spent, what David has approved. Add to it as things appear and read it first after a restart. The scratchpad can be emptied when the container is replaced, so the same facts also go where a restart does not reach: every post's uuid, network and clip into the text of each check-in, the copy file to David as a file card whenever it changes, and the state file into the sandbox (`/home/user/ep<NN>/state.md`, quoted heredoc) when the plan is approved, when the drafts exist and when the posts are released.
- **Sandbox calls end at about 60 seconds** from this side, whatever `timeout_seconds` says. Keep a foreground command under 50 seconds; anything longer runs with `background: true` and is polled (its log and its `.exit` file). A background job is stopped at 15 minutes: split longer work. A call that "timed out" may have finished: look before repeating it.
- **What the cloud session cannot reach, the sandbox can.** YouTube, CloudFront, Descript's media links, the live site and Higgsfield's upload host all answer 403 from the session. Fetch and upload from the sandbox, and bring a picture back through `image_paths` (512 KiB a call). A photo David attaches in chat gets to Higgsfield through Descript (recipe, "A photo David attaches in chat").
- **The old auto-poster is switched off; keep it that way.** The scheduled task "Descript Shorts → YouTube queue" used to queue for YouTube any Descript project with one video composition under three minutes and "reel", "short" or "done" in its name. It read `enabled: false` on Dec 10 2026. Check `list_triggers` at the start of every episode and tell David if it is on. Never give a single-composition project one of those words in its name: call a transfer project "LO8F ep70 transfer 1".
- **Expect the session to restart.** Descript jobs, Higgsfield uploads, Metricool drafts and sandbox background jobs survive it. After a restart check what finished (`wait_for_job`, the sandbox `.bg/*.log` files, `getScheduledPosts`) before starting anything again. A tool call that comes back with "did not run" may have run. A message from David that reappears word for word right after a restart is a redelivery; answer it once.

## Before you start

- **Tools** load on demand (`ToolSearch`, `select:<names>`), and again after every restart: Descript `list_projects`, `get_project`, `export_transcript`, `publish_project`, `prompt_project_agent` (Agent Underlord), `wait_for_job`, `import_media`; Higgsfield `sandbox_exec`, `media_upload`, `media_confirm`, `generate_image`, `jobs_wait`, `balance`; Metricool `createScheduledPost`, `updateScheduledPost`, `getScheduledPosts`, `getBrandSettings`, `getAnalyticsDataByMetrics`; `mcp__claude-code-remote__send_later` and `list_triggers`; `SendUserFile`. GitHub is the `gh` command and `git` in the shell: there is no GitHub tool to load.
- **Waiting on Descript.** Call `wait_for_job` with `wait_seconds: 45` and repeat. The default wait dies at the connector's 60-second limit.
- **Sandbox.** It is wiped after about a day idle. Push, then in the repo run `bash .claude/skills/solo-podcast/scripts/sandbox_sync.sh` and run the one command it prints with `sandbox_exec` and `background: true`; a minute later `tail -3 /home/user/sync.log` must end with "text reader ready". It installs the clips scripts in `/home/user/skill/scripts`, these scripts in `/home/user/skill/solo` and the guest skill's `live_check.py` in `/home/user/skill/guest`, each verified against this checkout. Work in `/home/user/ep<NN>`.
- **Preflight, free, while reading the transcript:**
  - `list_triggers`: the auto-poster reads `enabled: false`.
  - `getBrandSettings`: brand 7590780 lists Instagram and TikTok as `davidrdinardo` and a YouTube channel.
  - Higgsfield `balance` covers the thumbnail. Descript's credit balance cannot be read from here: the plan gives the estimate, and the report adds up `ai_credits_used` from every job.
  - In the sandbox, the template and the studio photo still answer 200 (`curl -sI` on the two links in the recipe).
  - `lo8f-tiktok-clips/references/results.md`: if the last batch of clips has been out three days or more and its review is still pending, run that review first (that skill's step 7). The choice of Shorts rests on it.

## 0. Find the recording, read it, look at it, plan

1. **Find it.** `list_projects` (sort `created_at`, newest first). Raw recordings are named like `David_Nov09_09-00-10_347de4af _i82y5k4j`, but he also uploads under working titles, and his drive has no folders: a name match is a candidate, not an answer. `get_project` gives the original composition id and its length; name the recording back to him with its date and length. If the same recording exists twice, use the one he named and leave the other for him to delete.
2. **Read it.** `export_transcript` (txt, `timecodes on_paragraphs`) of the ORIGINAL composition. Reading costs nothing and changes nothing.
3. **Look at it, before the plan.** One private 720p render of the ORIGINAL composition, downloaded in the sandbox as `raw.mp4`: this edits nothing, spends no credits and is visible to no one, and David asked for it on episode 67 ("do an audit so its perfect before editing it"). Then section 1: the layout sheet, the camera and framing numbers, the echo, the loudness, and on a screen recording the read of every screen. If Descript refuses the render ("have not finished uploading"), one refusal is enough: go on with what the transcript gives and follow "When the recording cannot be rendered yet" in the guest skill (he publishes it from the Descript app and sends the share link).
4. **Check each Short you are about to promise:** its stretch is on camera, in a clean stretch (`python3 /home/user/skill/scripts/echocheck.py raw.mp4 <start> <end>`, under 0.15 is clean), and not across a camera change. A line promised in the plan that then fails costs David a second approval.
5. **Episode number:** `git fetch origin claude/laidoffto8figures-website-u7z4sl && git show FETCH_HEAD:episodes.json`, the highest `num` plus one. A guest episode released in between moves it; say the number in the plan.
6. **Send the plan and stop until he answers.** Nothing is edited, generated or spent before that.

## 1. What the free look gives

- **The layout.** `ffmpeg -v error -y -i raw.mp4 -vf "fps=1/30,scale=320:-1,tile=6x6" -frames:v 1 -q:v 5 overview.jpg` and look at it: camera only, or a screen with David in a corner. For a screen recording continue in the recipe, "Episode 67".
- **Cameras, framing and echo.** `python3 /home/user/skill/solo/analyze_raw.py raw.mp4` as a background command. It prints the side-camera stretches in source seconds, the zoom and pan for each camera, and the echo strength. A seven-minute file takes about 50 seconds. Keep the output; the Shorts need it. On a recording with a screen share, run it only on the on-camera stretches (cut them out with `ffmpeg -ss … -t …`): the small corner face makes the whole-file numbers meaningless, and the intro and the outro can need different numbers.
- Check values. Episode 64: 6 hard cuts, stretches 70.03–74.37, 254.57–258.30, 381.27–384.07, front zoom 1.03, side 1.18. Episode 65: 0 hard cuts, front zoom 1.03, pan x −0.056, y −0.015. Episode 67's opening 150 s of the raw recording: 0 hard cuts, zoom 1.08, pan x +0.0355, y −0.0045, echo 0.099. The script is for the raw recording only: on the same stretch of the finished edit (Dec 10 2026) the front-camera numbers held (zoom 1.08, pan x +0.0357, y −0.0056), but it counted 16 hard cuts and read the b-roll as a side camera.
- Not every recording has a second camera. When the script prints the NOTE about no hard cuts, look at a frame from each "side-camera stretch"; if the room looks the same, use the front-camera framing for everything.
- **Echo:** under 0.15 is clean, over 0.3 is echo. Never cut a Short from a stretch the script flags.
- **Loudness and pauses:** `ffmpeg -hide_banner -i raw.mp4 -af loudnorm=print_format=summary -vn -f null -` (background for a long file). Episodes 64 to 67 measured between −24 and −21.6 LUFS before the fix.

## 2. Long-form edit in Descript

Target, as read back from the approved episodes (details and per-clip tables in `references/recipe.md`):

| Element | Setting |
|---|---|
| Canvas | 1920×1080, new composition named "YouTube – Full Edit" |
| Cleanup | filler words, retakes and false starts removed; no silent gap of 0.8 s or longer left (1.0 s on a screen demo) |
| Audio | Studio Sound on at 70; clip gain 100 % |
| Punch-ins | 1.15× with content position y +0.075 on short stretches (3–10 s) at emphasis moments, about one a minute, hard cuts. None when a logo or a corner box is baked into the picture |
| Captions | "Karaoke: Preview", Plus Jakarta Sans 600, 60 px, white, no box, no outline, black shadow blur 12, centred at (960, 864), whole video. The style's active-word highlight box must be set to alpha 0: left alone it renders as a blue box behind the spoken word. Over a light screen share a second look with a dark box (recipe, "Episode 67") |
| Spelling | transcript text corrected in pass 1 so the captions read right: "Taxifi" (Descript hears "Taxify"), and any product or company name it mishears |
| Music | a lo-fi bed looped under the whole video at 4 % gain, no fades |
| B-roll | about one stock clip a minute of on-camera talk, 3–4 s each, muted, full-frame, hard cuts, each on the words that name what it shows |
| Purple cards | 3 s each, full-frame, at most one per minute, captions stay visible over them |
| Never | intro, outro, title cards, lower thirds, transitions |

Do it in two Underlord jobs with a look in between. Pass 1 took two to five minutes, pass 2 three to seven; a job far beyond that has stalled. Continue the same `conversation_id` for follow-ups on the same composition (it can come back with a new one; note it).

**After each job, before anything else** (the three checks):
- `get_project`: the original composition's length is unchanged.
- `export_transcript` the NEW composition (txt, `timecodes on_paragraphs`) and save it exactly as returned, correcting nothing while copying, as `ep<NN>/export-<step>.txt` in the scratchpad. Then `python3 .claude/skills/solo-podcast/scripts/transcript_lint.py export-<step>.txt export-<previous step>.txt`. Every `PROBLEM` is fixed before the next render; every `CHANGE` it lists must be one you asked for. The first export is compared with the raw transcript by eye, for real words that went missing.
- Read Underlord's report for what it says it could not do.

1. **Pass 1 — cleanup, sound, punch-ins, captions, music.** Create the new composition from the original first, then edit only inside it. Ask for a read-back of every setting. List the false starts you can see in the raw transcript word for word and say what each sentence should read afterwards; left to itself Underlord cut the real words "you're gonna" along with the stumble next to them (episode 65), and removed "like" where it meant "similar to" (episode 67).
2. **Check render.** Publish at 720p (private), download it, run `bash /home/user/skill/solo/checksheets.sh pass1.mp4 /home/user/ep<NN>/check1` and look at `overview.jpg`: captions on every frame, white, no coloured box. Put any fix at the top of the pass 2 brief and tell Underlord to shift the later times by whatever the fix adds or removes. All b-roll and card times come from the pass 1 export or its SRT: Underlord places things at raw-recording times unless given times measured on the edited timeline (that misplaced the b-roll on episode 64).
3. **Cards.** Choose the moments (a literal noun being said: bullhorn for distribution, calendar for annual billing, robot for AI). `python3 /home/user/skill/solo/concept_cards.py /home/user/ep<NN>/cards <icon> <icon> ...`, `media_upload` each PNG, PUT in the sandbox, `media_confirm`, then `import_media` the CloudFront URLs into the project. David cut 31 cards down to 7 on episode 62: "too many and awkward".
4. **Pass 2 — b-roll and cards** at the measured times, by composition id, with the exact start time and duration of each. Keep b-roll and cards off the punch-in scenes and off a screen share. Say what kind of stock clip is wanted, not only the subject: horizontal 16:9 source, adults in a business setting, no children or teenagers, no dancing, no other company's logo or product, and for a phone or laptop the screen must be visible.
5. **Verify by rendering, not by Underlord's word.** Publish at 1080p (private), download as `final.mp4`, then `bash /home/user/skill/solo/checksheets.sh final.mp4 /home/user/ep<NN>/check "<b-roll start times>" "<card start times>" "<a few other times>"`. Look at all four sheets: every b-roll clip suits its words and the show, captions sit over the cards and b-roll (Underlord's first attempt put the new layers above the captions), the spoken word has no box, nothing is black or out of place. Underlord says itself that it cannot see its renders.
6. **Read the captions off the render.** Put the latest export into the sandbox (`cat > /home/user/ep<NN>/export.txt <<'EOF'` … `EOF`) and run, as a background command, `PYTHONPATH=/pkg/:/home/user/pylib python3 /home/user/skill/solo/caption_check.py final.mp4 export.txt /home/user/ep<NN>/capcheck > capcheck.log 2>&1` (episode 67's 14 minutes took under 6 minutes, a little under half the video's length; a background job stops at 15 minutes, so an edit longer than 20 minutes is read in parts, `… final.mp4 export.txt capcheck1 0 1200`, then `… capcheck2 1200 2400`, and so on). It reads every caption as it is burned into the picture and compares each word with the transcript. Look at `capcheck/flags.jpg` for every `PROBLEM` and `NOTE`. A real one is fixed with the text-only brief in the recipe, and then everything from "after each job" runs again, the full render and this check included. No file goes to Metricool or to David with an open `PROBLEM`.
7. **Loudness.** `python3 /home/user/skill/solo/loudnorm2.py final.mp4 lo8f-ep<NN>-full.mp4` as a background command (two to four minutes). It measures, normalises in two passes with the picture copied untouched, and prints before and after (episode 65: −21.6 → −14.5 LUFS; episode 67: −21.7 → −14.1). Report the numbers.
8. **Upload the full file by streaming, the moment it is ready.** Request the slot (`media_upload`) only when the file exists: a slot that had waited three minutes answered 400. Then, as a background command, `curl -s -o put.out -w '%{http_code} %{size_upload}\n' -H "Content-Type: video/mp4" -H "Expect:" -T lo8f-ep<NN>-full.mp4 '<upload_url>'` (the usual `--data-binary` answered 400 for a 457 MB file). Check that the public link's content-length equals the local size, then `media_confirm`. **Size:** 357 MB (15 minutes) and 457 MB (7 minutes at a higher bitrate) went through; 614 MB was refused. A file over about 450 MB is either re-encoded smaller in the sandbox or uploaded by David himself: say which in the plan when the recording is longer than about 20 minutes.

## 3. Thumbnail

**The look, since episode 67.** David did not like the old template version ("I just dont like the thumbnail - Can you modify and tweak it") and sent a studio photo of himself. Of four options he chose the one that keeps the approved layout (dark studio, two pendant lamps, a white line over a second line on a red box, text on the left) with the person taken from his photo: "yes post with A2". (Claude's reading: this is the solo thumbnail from now on, the layout from the template and the person from his photo. He has said it about one episode; show two variants and let him say otherwise.)

`generate_image` with `model gpt_image_2_5`, `aspect_ratio 16:9`, `quality high`, `resolution 2k`, count 2, `use_unlim false`, and two reference images in this order: `medias: [{value: "f9d8d776-9ce1-41a8-90a3-43c2b7cc8644", role: "image"}, {value: "5d76e730-dcd5-46fc-b024-c8171f37481c", role: "image"}]` (the layout, then the photo; the server maps the role itself). Two variants cost 5.5 credits. The prompt is in `references/recipe.md`; change only the two text lines. Line 1 is bare white, line 2 sits on the red box; each line about 13 characters or fewer, all caps, together they say the episode's claim ("AI REPLACED" / "MY EDITOR", "DISTRIBUTION" / "IS THE MOAT", "THE TRICK" / "NO ONE DOES", "TAXIFI V2" / "IS HERE"). Then `python3 /home/user/skill/solo/thumb_finish.py <result url> lo8f-ep<NN>-thumbnail.jpg` for each, look at the previews through `image_paths`, read both lines letter by letter, pick the better one, `media_upload` that JPEG for `videoThumbnailUrl`.

**Showing it to him.** The preview that comes back through `image_paths` is saved in the session (the tool result names the path): copy it to the scratchpad and send both variants with `SendUserFile`, the recommended one first. Give the full-size CloudFront link on a line of its own, labelled "Thumbnail". On episode 65 the link sat in a table row and he had to ask where it was.

## 4. Copy

Write one file, `lo8f-ep<NN>-copy.md`, in the scratchpad and send it with `SendUserFile` whenever it changes. Formats and real examples are in `references/recipe.md`; the files of episodes 65 and 67 are in `references/copy/`.

- **Layout of the file:** `## YouTube`, then a line "Title:" followed by a fenced block, "Description:" and a fenced block, "Tags:" and a fenced block; `## Spotify` with "Description:" and a fenced block. David copies from the blocks, and `live_check.py` reads them.
- **Title**: the hook, no guest name, under about 70 characters ("Distribution Is the Moat: 3 Things I Learned at SaaS North").
- **Description**: two first-person paragraphs, "⏱ Chapters", the fixed contact and Taxifi blocks, the disclaimer, five hashtags starting `#LaidOffTo8Figures #OttawaBusiness`. About 15 tags; category EDUCATION.
- **Chapters**: 10–14, timed from the export of the FINAL composition (after pass 2 and every fix), first at 00:00, none shorter than 10 seconds, or YouTube shows no chapters at all. Every title begins with a letter or a digit: the player's chapter list drops a symbol at the start ("$160,000 in ..." showed as "160,000 in ...").
- **Check it before it goes anywhere:** `python3 .claude/skills/podcast-with-guest/scripts/live_check.py lint lo8f-ep<NN>-copy.md <length of the final edit in seconds>` in the repo, and fix every `PROBLEM` line.
- **Shorts and Reel copy**: see `lo8f-tiktok-clips`, step 4. Each clip has an Instagram file (`_ig`) of its own.
- **Spotify and LinkedIn**: drafts, labelled as drafts in the report (see the note in the reference file).
- **Keep it.** Once the posts are live, save the file as `references/copy/lo8f-ep<NN>-copy.md` with the real links and push it.

## 5. Shorts

Hand over to `lo8f-tiktok-clips`. Read its steps 1 and 7 and its `references/results.md` first: they say what has worked on each platform and which test is planned for this batch. Three by default, more only if the length supports it. What a solo episode adds:

- Every Short, Reel and TikTok runs about 30 seconds (David, Nov 18 2026); state the planned length of each in the plan.
- Give that skill the camera stretches and framing numbers from section 1. On a screen recording the Shorts come only from the on-camera stretches.
- The cuts go in the same Descript project, one Underlord job at a time, and each can run while the previous one publishes; a single-piece Short took about a minute and 12–16 credits. Use `/home/user/ep<NN>/shorts` as the work folder (third argument of `finish.sh`, second of `put.sh`).
- A cut can end a few frames into the next picture, or open on a blink that becomes the TikTok cover: look at the first and last frames on the cuts sheet, and repair in the sandbox (that skill, "Repairing a cut without Underlord").
- Each YouTube Short gets a cover image (that skill's step 3b). Show the covers with the drafts and send David the files.
- Leave the "Full episode:" line out of the YouTube Shorts drafts until the link exists, so a placeholder can never go live.

## 6. Drafts, approval, posting (Metricool brand 7590780, America/Toronto)

- **Create every draft before messaging him:** the long-form (`youtubeData {title, type "video", privacy "public", tags, category "EDUCATION", madeForKids false}`, `media` = the CloudFront URL of the normalised file, `videoThumbnailUrl` = the thumbnail URL), a YouTube and a TikTok post per Short, and the Reels. Working request bodies are in `references/recipe.md`; the Shorts, TikTok and Reel bodies follow `lo8f-tiktok-clips`, step 4.
- **Reels.** On episode 67 he asked for three, one a day ("just post the Instagram today and the second one tomorrow and the third one thursday"). (Claude's reading: propose that for every solo episode; he can change it.) The first Reel is the clip closest to that skill's reference clip. A Reel's caption promises "Comment EPISODE and I'll send you the full episode", so no Reel is scheduled earlier than two hours after the long-form slot, and the approval message asks David to point his "Comment EPISODE" auto-reply at the new episode once it is live.
- **Times.** Accepted so far: episode 65, long-form 12:00 pm, Shorts at 5:00 pm and 8:00 pm the same day and 11:00 am the next (TikTok two minutes after each), a Reel at 5:00 pm the next day. Episode 67, long-form 4:00 pm, Shorts at 5:00 pm and 8:00 pm and 11:00 am the next day, Reels at 6:00 pm, then 5:00 pm on the two following days. His channel's best hours (from the guest skill): weekdays at 4 pm (Wednesday and Thursday strongest) and 10 am for YouTube; 10 am, 6 pm and 12 pm for TikTok; weekends about 40 % weaker. Propose; he decides. The `date` field needs Toronto's UTC offset for that date: `TZ=America/Toronto date -d '<date> <time>' +%:z`.
- **The approval message** follows the layout in `references/recipe.md`: watch links, the thumbnail (both variants as files, the link on its own line), the Short covers, the copy file, the proposed times, what the checks found, what changed from the plan.
- **On his yes,** check the Toronto time, then set `draft: false` with `updateScheduledPost`, sending the full body and the `static.metricool.com` media and thumbnail URLs the create call returned. Draft slots pass while a yes is awaited (episode 67's noon slot did): move a passed slot at least 15 minutes ahead, re-time what follows it, and tell him the new times. Every update gives the post a new `id`; the `uuid` stays.
- **If David posts the long-form himself** (episode 70: he asked for the title and description, uploaded the file and sent the link with "Go post instagram youtube and tiktok"): confirm his link from the sandbox, never release the long-form draft (it would be a second copy; tell him to delete the draft in Metricool), release the rest with the `Full episode:` line already in the Shorts, and do the first check-in's steps at once. Details under "Episode 70" in `references/recipe.md`.
- **Straight after releasing,** schedule the one-off check-ins (`send_later`) and write every post's uuid, network, clip and time into their messages: one about 20 minutes after the long-form time, one about 15 minutes after the last post, one three days after the last post for the results review.

## 7. After posting

**First check-in, once the long-form shows `PUBLISHED` in `getScheduledPosts`** (if it is still processing, wait and look again; never guess the id):
- In the sandbox, check the live episode against what was delivered: put the copy file there with a quoted heredoc and run `python3 /home/user/skill/guest/live_check.py live <video id> lo8f-ep<NN>-copy.md lo8f-ep<NN>-thumbnail.jpg`. It reads the public page: the title, the description, the chapter list as the player shows it, and the thumbnail. A `PROBLEM` goes to David with the exact line to change: only he can edit a live episode.
- If the long-form has NOT published by then, set the first Reel back to a draft (`updateScheduledPost`, full body, `draft: true`) and tell David: its caption sends people to an episode that is not there.
- Add `Full episode: https://youtu.be/<id>` to every YouTube Short that has not gone out yet (`updateScheduledPost`, full body, the same time and the same `draft` value it has now, ids fresh from `getScheduledPosts`). Leave TikTok and Instagram alone.
- Publish the transcript, following "Website transcript from a cloud session" in `references/recipe.md`. In short: replace any generic-only names first, commit `transcripts/<videoId>.json` in a separate worktree at the head of the default branch, push it there, then start the "Sync YouTube episodes" workflow with `gh` so the page appears within a minute. Confirm the live page from the sandbox with `curl`.
- Save the copy file with the real links in `references/copy/` and push it.

**Second check-in, after the last post:** every post shows `PUBLISHED` with a `publicUrl`, and each YouTube Short shows its cover (`python3 /home/user/skill/guest/live_check.py short <short id> <episode id> <cover.jpg>` in the sandbox). If a post failed, follow `lo8f-tiktok-clips`, step 4 ("A post that did not go out").

**Third check-in, three days after the last post: the results review.** Follow `lo8f-tiktok-clips`, step 7: pull the Reels, TikTok and Shorts numbers from Metricool, compare each platform with itself, add the entry to that skill's `references/results.md` and send David the short per-platform review with the one change planned for the next batch (David, Dec 7 2026: "always check the results so we can keep on tweaking the clip"). The YouTube pull lists the long-form episode too: rank its views and average view against the last five episodes and say how its Shorts compare with it (episode 70: each Short had more than twenty times the episode's views at six days).

**Final report:** what is live with links, what is still scheduled, the loudness numbers, credits used against the estimate, anything that failed, and the list only David can do: Spotify upload (give him the link to the loudness-fixed file, not the Descript export, and tell him to download it soon), LinkedIn post, pinned comment and "Related video" on each Short in YouTube Studio, a cover for any Short whose cover did not take, the Ottawa location and the "Comment EPISODE" auto-reply on each Reel, TikTok bio link, deleting the unneeded Descript projects (name them: the unblurred original of a screen recording, any transfer project).

## 8. Changes after the drafts exist

- **A fix to the edit**: Underlord on the same composition, then the three checks of section 2, the full render, `checksheets.sh`, `caption_check.py`, `loudnorm2.py`, a NEW upload slot, then `updateScheduledPost` with the new CloudFront link as `media`. Metricool copied the old file when the draft was created, so the draft does not follow the file.
- **A change to the words**: `updateScheduledPost` with the full body. Update the copy file too.
- **A new thumbnail**: generate, finish, upload, then `updateScheduledPost` with the new link as `videoThumbnailUrl`.
- **After a post is live** Metricool cannot change it. Title, description and thumbnail changes are David's to make in YouTube Studio; say so instead of trying. A mistake burned into the picture of a live episode cannot be edited at all: the only cure is that David deletes the video and the corrected file is posted again. Prepare the corrected file, tell him at once with a recommendation, and never post a second copy without his yes. On episode 67 he did not answer and the episode stayed as it was.

## Scripts

| Script | Where it runs | What it does |
|---|---|---|
| `sandbox_sync.sh` | repo checkout | Prints the one command that installs and verifies every script in the sandbox, and the text reader. |
| `analyze_raw.py` | sandbox | Camera switches, framing numbers for the Shorts, echo check on the raw recording. |
| `concept_cards.py` | sandbox | Purple concept cards from Font Awesome icon names; `<number>:<icon>` draws a number beside the icon for list episodes. |
| `checksheets.sh` | sandbox | Time-stamped contact sheets of the edit: overview, b-roll, cards, other moments. |
| `transcript_lint.py` | repo checkout or sandbox | Reads a transcript export for what ends up wrong in the captions (a symbol inside a word, doubled words, lower-case sentence starts, stray commas, known mishearings) and lists every word that changed since the previous export. |
| `caption_check.py` | sandbox, background | Reads the captions burned into a render and compares every word with the transcript. |
| `loudnorm2.py` | sandbox, background | Two-pass loudness fix for the full episode, with before and after numbers. |
| `thumb_finish.py` | sandbox | Turns the Higgsfield result into the 1920×1080 JPEG and a preview. |
| `live_check.py` (guest skill) | repo checkout (`lint`), sandbox (`live`, `short`) | Checks the copy file before it is sent, and the live episode and Shorts against what was delivered. |

## Not yet proven

- `caption_check.py` and `transcript_lint.py` were written on Dec 10 2026 and have been through one new episode (70, Dec 11 2026: the lint caught a wrong cut, the caption check read all 9 minutes with one harmless note). Before that they were tested on episode 67's files only: the render that went out with the typo (flagged at 0:16) and the corrected one. They have not been through a new episode, a caption look other than episode 67's two, or an edit long enough to be read in parts.
- The run order with the render and the free checks before the plan (section 0) has run once (episode 70); episodes 65 and 67 looked at the recording after the plan.
- `live_check.py` was written for guest episodes. `lint` passes on episode 67's copy file in the new layout and `live` was run against the live episode 67 on Dec 10 2026; it has not been part of a solo release.
- The thumbnail with David's studio photo, and three Reels on three days, each rest on one episode.
- A YouTube Short's cover sent in the body from the first draft on (the clips skill has only added it to an existing post), and any cover on a solo Short.
- A long-form file over about 450 MB has one route, run once (episode 70): re-encode on the XL sandbox, see "Episode 70" in `references/recipe.md`.
- The exact Spotify and LinkedIn wording rules were never recovered; both go out as drafts.

## Keeping this skill current

- A cloud session works on its own branch, and new sessions read the repo's default branch (`claude/laidoffto8figures-website-u7z4sl`; there is no `main`). A change that stays on the session branch is lost to every later session. David asked for the skills to go straight to the default branch, with no pull request (Nov 18 2026, and again "yes put the skill notes on the default branch" on Nov 24). Commit and push on the session branch, then in a separate worktree at the head of the default branch cherry-pick the commit and push it there. Anything that changes the site's pages is either covered by his posting yes or asked first.
- Write down what an episode taught while it is fresh: what happened, on which episode and date, and the fix. Mark your own interpretations as yours, and quote David where his words set a rule. Move an item out of "Not yet proven" once it has run.
- Re-run a script before trusting a change to it, and run `sandbox_sync.sh` from the pushed commit afterwards: its checksums are the proof that the sandbox has what the repo has.

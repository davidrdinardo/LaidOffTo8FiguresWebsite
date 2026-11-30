---
name: "podcast-with-guest"
description: "Packages a GUEST episode of David DiNardo's 'Laid Off to 8 Figures' podcast (David interviewing someone, two people on camera) for release: the trailer and cold open, the two-face thumbnail and square cover built from real frames, the guest-format YouTube title, description and chapters, Shorts, Reels and TikToks, the full episode with its loudness fixed, drafts in Metricool, posting after David approves, and the website transcript. Use it whenever David names or uploads a recording with a guest, says 'guest episode', 'podcast with guest', 'interview', 'I had someone on', 'release the episode', or asks for a trailer, cold open, thumbnail, title, description, clips or anything else for an episode where another person is on with him, even if he asks for only one piece. Recordings where David is alone belong to the solo-podcast skill; the clips themselves are cut with lo8f-tiktok-clips."
---

# Guest episode — recording to released

This skill stands on its own: it shares nothing with `solo-podcast` except David's standing rules, and it hands the vertical clips to `lo8f-tiktok-clips`, which serves both.

It was written on Nov 30 2026. The first guest skill vanished from David's account between Nov 14 and Nov 16 2026 and could not be recovered, so this one was rebuilt from what the approved guest episodes left behind: the published videos and thumbnails of episodes 57, 59, 61 and 63, their Metricool posts, their Descript projects and the files uploaded while episode 63 was made. `references/recipe.md` holds that evidence, the briefs, the templates and the list of what is **not yet proven**. Read it before the first Underlord job. A piece marked "not yet proven" has not run end to end since the rebuild: watch it closely and write down what happened.

**These files are public.** The repo is public and GitHub Pages serves `.claude/` on laidoffto8figures.com. Write nothing here David would not want a stranger to read: no credentials, no private numbers, nothing about a guest or an episode that has not been released yet.

## What David gets, in order

1. A plan he approves before anything is built.
2. The trailer: a 16:9 cut that opens the episode (the cold open) and a vertical cut for Reels, TikTok and Shorts.
3. The thumbnail and the square cover.
4. The copy file: YouTube title, description, chapters, tags; clip and Reel copy; Spotify and LinkedIn drafts.
5. The clips (TikTok + YouTube pairs), built with `lo8f-tiktok-clips`.
6. The full episode file, loudness-corrected, with the cold open in front if he wants one.
7. Everything queued in Metricool as drafts, posted only after his yes.
8. The website transcript once the YouTube link exists, and a check that every post went out.

He often asks for only some of these ("trailer, thumbnails, reels"). Do what he asked, and say in the plan which of the others the release still needs.

## How a guest episode differs from a solo one

- **The conversation is not edited.** Episodes 61 and 63 went out at the full length of the recording (71 and 114 minutes). No b-roll, no purple cards, no punch-ins, no music, no cleanup pass. The recording arrives already switched between a wide two-shot and a close-up of each person. The work is around the episode, not inside it.
- **There is a second person.** Their name, company, links and anything they say about other people go out under David's name. Spelling comes from the guest's own site or from David, never from Descript's transcript.
- **The title leads with the guest**: "James Nguyen: How I Raised $25M With Zero VCs".
- **The thumbnail is built from real frames** of both people, not generated, so both faces are always right.
- **There are more clips.** Episode 61 had three on release day; episode 63 had fourteen over four days. The tag on a clip carries the guest's name unless the clip is David's story.

## Standing rules

- **David decides twice: the plan, and the posting.** His words: "tell me what you are going to do before you start creating so I can approve it" and "I want to approve them before they go out" (Nov 16 2026). He has also said "I don't want to have to approve each time" and answers routine questions with "you decide". (Claude's reading: two approvals per episode. Between them, make the call, do the work, say what was decided.)
- **Plan first, in one message, before anything is built or spent.** Contents are listed in step 0.
- **Look for what should not go out.** Read the transcript for other companies, named people, deals in progress, money figures, politics and swearing. Raise each one in the plan with a recommendation. A guest's story about a third party is the guest's to tell; a clip or a thumbnail that headlines it is David's choice, and worth a check with the guest.
- **Nothing is posted without his yes.** Drafts, links to watch, then live. One approval message covering every post is enough.
- **Check the title and thumbnail against the recording.** Every number and claim on them must be something that was said.
- **Never edit the original composition.** Every Underlord call targets a new composition's id. Underlord edits the original by default.
- **Working renders are private.** Pass `access_level: "private"` on every `publish_project` call; the default leaves the recording on an unlisted share page.
- **Nothing on a recurring schedule.** One-off scheduled posts and one-off check-ins only.
- **Sandbox calls end at 60 seconds.** Run anything longer with `background: true` and poll. A call that "timed out" may have finished: look before repeating it.
- **Expect the session to restart.** Descript jobs and sandbox background jobs survive it. Note every job id, composition id, media id and link as it appears, and after a restart check what finished before starting anything again.

## Before you start

- **Tools** load on demand: `ToolSearch` with `select:<tool names>` for the Descript, Higgsfield and Metricool tools. After a restart they have to be loaded again.
- **Waiting on Descript**: `wait_for_job` with `wait_seconds: 45`, repeated.
- **Sandbox**: the Higgsfield sandbox is wiped after about a day idle. Push, then in the repo run `bash .claude/skills/podcast-with-guest/scripts/sandbox_sync.sh` and run the one command it prints with `sandbox_exec` (timeout 120). Clips scripts land in `/home/user/skill/scripts`, this skill's in `/home/user/skill/guest`. Work in `/home/user/ep<NN>`.
- **Free checks while writing the plan**: `getBrandSettings` lists YouTube, TikTok and Instagram for brand 7590780; Descript's credit balance cannot be read, so add up `ai_credits_used` from every job and report the total.

## 0. Find the recording, read it, plan

- `list_projects` sorted by `created_at` or `updated_at`. Raw recordings are named like `David_Oct16_10-47-04_2c20ed0f _kzx1djqh`; `get_project` gives the original composition id and the length. A guest recording runs 40 minutes to two hours.
- `export_transcript` (txt, `timecodes on_paragraphs`) of the ORIGINAL composition. It is long (a 64-minute episode is about 75,000 characters and is saved to a file): read all of it, in parts. Reading costs nothing. Descript does not separate the two speakers; work out who is talking from the words.
- Episode number: `git fetch` the default branch, then the highest `num` in `episodes.json` plus one.
- Send the plan and stop until he answers. It carries:
  - the recording, its length, the episode number, the guest as heard and the spelling to confirm;
  - the working title ("Guest Name: Hook") and two or three thumbnail headlines;
  - the trailer: its lines with their times, and its two shapes;
  - each clip: hook, where it comes from, who is speaking; and how many more the episode could give;
  - expected Descript credits (about 20 a clip, about 30 for the two trailer cuts); the thumbnail costs none;
  - the questions only he can answer: the guest's name, links and Instagram handle; anything to leave out; whether the cold open goes on the episode; the release day.

## 1. Bring the recording into the sandbox

After the plan is approved: `publish_project` the ORIGINAL composition at 1080p, private, and download it in the sandbox as `/home/user/ep<NN>/full_raw.mp4` with a background `curl`. One download serves the thumbnail frames, the echo check and the full episode file. It is several GB for an hour (**not yet proven** at this size since the rebuild: check free space with `df -h /home/user` first, and if it will not fit, publish 720p for the frames and checks and say so).

- `bash /home/user/skill/guest/checksheets.sh full_raw.mp4 /home/user/ep<NN>/check` and look at `overview.jpg`: it shows the camera layout and how often the picture switches between the wide shot and the close-ups.
- Echo: episode 63 had room echo in three stretches (180–630 s, around 1080 s, and from 5850 s on) and clips cut from them had to be replaced. `finish.sh` in the clips skill prints the echo strength of every cut; a trailer line or a clip that measures over 0.3 is moved to another line.
- Loudness of the raw file: `ffmpeg -hide_banner -nostats -i full_raw.mp4 -vn -af ebur128 -f null - 2>&1 | tail -12`.

## 2. Trailer

A trailer is 30 to 45 seconds of the episode's best lines, hard-cut together: four to six single sentences, mostly the guest's, ordered so each raises the stakes and the last one lands. Episodes 57 and 59 opened on one (59 lists it as "00:00 Cold open", 68 seconds); 61 and 63 opened straight on the welcome. The exact format the first skill used is lost; the build below is Claude's (Nov 30 2026). Say so in the plan until David has approved one built this way, then record his words here.

Choosing lines: a number, a confession, a decision, a line that makes someone ask "what happened next?". Each must make sense alone, come from a clean-sounding stretch, and be true to what the guest meant in context. Do not open the trailer with the line that opens a clip posted the same day.

1. **16:9 cut.** One Underlord job, brief in `references/recipe.md`: a NEW composition "Trailer – <Guest>" (1920×1080), the pieces by their exact first and last words, hard cuts, Studio Sound 70, no captions, no music, no titles. Publish at 720p (private), download, `checksheets.sh` it and watch for a cut that lands mid-word.
2. **Vertical cut.** A second job: a NEW composition "Trailer – Vertical" (1080×1920) with the same pieces, each framed on whoever is speaking (framing numbers are in `lo8f-tiktok-clips`). Finish it exactly like a clip with that skill's `finish.sh`: a hook title for the first three seconds, the LO8F tag with the guest's name, one-word captions. It ships as a TikTok and YouTube pair; the YouTube file is the Reel.
3. **Cold open**, if David wants it on the episode: see step 6.

## 3. Thumbnail and square cover

The approved look (episodes 61 and 63): near-black background, the guest's head large at the left edge, David's at the right edge, a three-line Title Case headline between them with one line on a red box, the white "LO8F" badge top-left. Episode 63 also had a 3000×3000 square cover in the same style (headline on top, both heads below). The older brush-stroke style of episodes 57 and 59 is retired.

1. **Headline**: three short lines that together state the episode's claim, about 11 characters a line: "Every Rule" / "You Follow" / "Is Optional", "$25 Million" / "Raised With" / "No VCs". The red line is the twist or the number, usually the last.
2. **Frames**: from `full_raw.mp4`, grab a close-up of each person with `ffmpeg -ss <t> -i full_raw.mp4 -frames:v 1 f_<t>.png`. Take candidates at the moments of the strongest lines, put them on one sheet and choose: the guest animated and mid-sentence, David listening or reacting, both looking toward the middle of the picture, face at least 230 px tall in the frame.
3. **Tools**, once per sandbox, as a background command (about a minute): `PYTHONPATH=/pkg/ pip install -q --target /home/user/pylib rembg`. The plain `pip install` fails on the sandbox's default `PYTHONPATH`.
4. **Build**: `PYTHONPATH=/home/user/pylib:/pkg/ python3 /home/user/skill/guest/guest_thumb.py <guest frame> <david frame> "Line 1|Line 2|Line 3" 3 lo8f-ep<NN>-thumbnail.jpg --square lo8f-ep<NN>-cover.jpg` as a background command. Make two or three versions (different headline, different red line) so David can choose; episode 63 had two headlines.
5. **Look** at each `_preview.jpg` through `image_paths`: every word spelled right, nothing from the room clinging to a head (shelf objects did on the first test; `--hair 1.3` widens the cut for big hair or a hat), no hard edge on a shoulder, the headline not touching a face.
6. `media_upload` the JPEGs. The wide one is `videoThumbnailUrl`; the square one is for David's Spotify upload. The cloud container cannot fetch the CloudFront host, so give David each link on a line of its own, labelled.

## 4. Copy

One file, `lo8f-ep<NN>-copy.md`, sent with `SendUserFile`. The template and two real examples are in `references/recipe.md`.

- **Title**: "<Guest Name>: <Hook>", the hook being the guest's most surprising claim, under about 70 characters in all.
- **Description**: a first paragraph on who the guest is and the claims that make the episode worth an hour, in the third person with real numbers; a second on what the conversation covers or why it hit home for David; "⏱ Chapters"; "🤝 Connect with <First name>" with the guest's links; the fixed contact and Taxifi blocks; the disclaimer; five hashtags starting `#LaidOffTo8Figures #OttawaBusiness`.
- **Chapters**: one every three to five minutes (episode 61 had 15 for 71 minutes, episode 63 had 28 for 114), Title Case, each a claim or a moment rather than a topic, first at 00:00, none shorter than 10 seconds. Times come from the composition that is published: with a cold open in front, the first chapter is "00:00 Cold open" and every other time moves later by the trailer's length.
- **Tags**: about 16, starting with the guest's name and company and ending "Laid Off to 8 Figures", "David DiNardo". Category EDUCATION.
- **Clip and Reel copy**: see `lo8f-tiktok-clips`; guest clips close with "<Guest> on Laid Off to 8 Figures."
- **Spotify and LinkedIn**: drafts, labelled as drafts (the first skill's wording is lost).
- **Keep it.** Once the posts are live, save the file as `references/copy/lo8f-ep<NN>-copy.md` with the real links and push it.

## 5. Clips

Hand over to `lo8f-tiktok-clips`. For a guest episode:

- Map the whole conversation first and tell David the ceiling; an hour gives ten or more. Unless he says otherwise, build five for release week and offer the rest.
- About 30 seconds each (David, Nov 18 2026), one idea, ending on the punchline. A long story is cut to its hook and its last line.
- The tag reads the guest's name; David's name when the clip is his story.
- The picture switches cameras inside most 30-second stretches. Give Underlord the framing per speaker, and check the first cut of every new recording with `facecheck.py`.
- Use `/home/user/ep<NN>/shorts` as the work folder. Leave the "Full episode:" line out of the YouTube drafts until the link exists.

## 6. The full episode file

- **Without a cold open**: the file is `full_raw.mp4`.
- **With a cold open**: one Underlord job builds a NEW composition "YouTube – Full Episode": the trailer pieces first, then the entire original from its first word, hard cut between them, nothing else changed (brief in `references/recipe.md`). Publish it at 1080p, private, and download it. Confirm with `get_project` that its length is the original plus the trailer and that the original composition still has its old length. (**Not yet proven** since the rebuild.)
- **Loudness**: `python3 /home/user/skill/guest/loudnorm2.py <in.mp4> lo8f-ep<NN>-full.mp4` as a background job. Descript exports sat near −21.6 LUFS on episodes 64 and 65 and YouTube does not turn quiet videos up; the script brings the file to about −14 and copies the picture untouched. Report the before and after. A two-hour file may outlast the 15-minute limit on a background job: if it does, run the measuring pass and the encoding pass as two jobs (**not yet proven** at this length).
- **Upload by streaming**: with a new `media_upload` slot, `curl -H "Content-Type: video/mp4" -H "Expect:" -T lo8f-ep<NN>-full.mp4 '<upload_url>'` in the background, then check that the public link's content-length equals the local size, then `media_confirm`. If the file is too large for the slot, tell David and give him the Descript download link to upload in YouTube Studio himself; do not shrink the episode to make it fit without asking.

## 7. Drafts, approval, posting (Metricool brand 7590780, America/Toronto)

- Create every draft before messaging him: the full episode, a YouTube and a TikTok post per clip and for the vertical trailer, and one Reel. Request bodies are in `references/recipe.md`.
- There are no standing times. What went out before: episode 61's full episode on a Thursday at 1:20 pm with three clips the next day; episode 63's at 10:22 am with clips over the following four days, two to six a day, TikTok a minute or two after each YouTube Short. Propose times in the approval message. The trailer goes out before or with the episode, never after the clips.
- The `date` field needs Toronto's UTC offset for that date: `TZ=America/Toronto date -d '<date> <time>' +%:z`.
- Send David one approval message (layout in `references/recipe.md`): watch links each on its own line, the thumbnail and cover links, the copy file, the proposed times, what changed from the plan, and a line saying the transcript will be pushed to the website so his yes covers it.
- On his yes, set `draft: false` with `updateScheduledPost`, sending the whole body with the `static.metricool.com` links the create call returned. A time that has passed is moved at least 8 minutes ahead; tell him.
- Straight after releasing, schedule two one-off check-ins (`send_later`) and write every post uuid and id into their messages: one about 20 minutes after the full episode's time, one about 15 minutes after the last post.

## 8. After posting

**Once the full episode shows `PUBLISHED`** in `getScheduledPosts` (never guess the video id):
- From the sandbox: `curl -s "https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v=<id>&format=json"` returns the title, and `https://i.ytimg.com/vi/<id>/maxresdefault.jpg` viewed through `image_paths` is the custom thumbnail.
- Add `Full episode: https://youtu.be/<id>` to the YouTube Shorts that have not posted yet.
- Publish the transcript ("Website transcript" in `references/recipe.md`): `guest` is the guest's full name as the YouTube title spells it, and the export comes from the composition that was published, so the times match the video.

**After the last post**: every post shows `PUBLISHED` with a `publicUrl`. If one failed, report its `detailedStatus` and ask; recreating it blind risks a double post.

**Final report**: what is live with links, what is still scheduled, the loudness numbers, credits used, anything that failed, and the list only David can do: the Spotify upload (the loudness-fixed file and the square cover), the LinkedIn post, tagging or inviting the guest as a collaborator on Instagram, sending the guest their clips, the pinned comment and "Related video" on each Short in YouTube Studio, the Ottawa location and the "Comment EPISODE" auto-reply on the Reel, the TikTok bio link.

## Scripts

| Script | Where it runs | What it does |
|---|---|---|
| `sandbox_sync.sh` | repo checkout | Prints the one command that installs and verifies this skill's scripts and the clips scripts in the sandbox. |
| `guest_thumb.py` | sandbox | Builds the two-face thumbnail and the square cover from two frame grabs. Tested Nov 30 2026 on the episode 63 frames against the published thumbnail. |
| `checksheets.sh` | sandbox | Time-stamped contact sheets of a video: the whole recording, or the trailer. |
| `loudnorm2.py` | sandbox | Two-pass loudness fix for the full episode, with before and after numbers. |

`checksheets.sh` and `loudnorm2.py` are this skill's own copies, so a change to the solo skill cannot break a guest episode.

## Keeping this skill current

- A cloud session works on its own branch, and new sessions read the repo's default branch (`claude/laidoffto8figures-website-u7z4sl`; there is no `main`). A change that stays on the session branch is lost to every later session.
- After each guest episode, write down what it taught while it is fresh: what happened, on which episode and date, and the fix. Move a "not yet proven" step out of that list once it has run, with its numbers. Quote David where his words set a rule, and mark your own interpretations as yours.
- Re-run a script before trusting a change to it, and say here when something is untested.

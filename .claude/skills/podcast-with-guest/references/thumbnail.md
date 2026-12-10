# Guest thumbnail — the full recipe

Read this before building a thumbnail. **"The current build" is the order to follow.** After it come the reasons behind
it ("What changed since the first recipe"), the notes of each episode, and the recipe as it stood on Oct 26 2026, word for
word. Where they disagree, the current build wins, then the "What changed" list.

## The current build (one guest and David, both from frames of the recording)

The build of the episode 69 redo, which David uploaded on Dec 8 2026 and answered with "okay everything looks great".
`G=/home/user/skill/guest`; work in `/home/user/ep<NN>/thumb`; the recording is `/home/user/ep<NN>/full.mp4` (run sheet,
step 5). Keep every sandbox call under 50 seconds, or run it with `background: true`.

Before building: the three headline lines are settled in the plan message, as text (two or three options; he picks one or
the first stands). No preview picture is made for that choice, and the build does not stop to ask. With two guests, the
plan names the one guest who goes on the thumbnail: the one the headline is about.

1. **Overview and sheets.** `bash $G/checksheets.sh ../full.mp4 check '' ''` writes `check/overview.jpg` (which stretches
   are on whose camera). Then `python3 $G/thumb_frames.py sheet ../full.mp4 <start> <end> 3 pick/guest_sheet.jpg` for a
   stretch of the guest and one of David; both sheets in one `image_paths` call. Choose by eye. Pairing A: the guest
   mid-sentence, David listening (a hand at his temple, or looking across). Pairing B: the guest laughing, David looking
   at the camera.
2. **Crops.** `python3 $G/thumb_frames.py crop ../full.mp4 <t> pick/guest_a.png` (800×760, the sharpest frame within
   0.4 s; add `exact` for that very frame). Look at each crop: the sharpest frame can be a blink. Two per person, `_a`
   and `_b`.
3. **Upload the crops:** `media_upload` (the file names in one call), then in the sandbox
   `curl -f -X PUT -H 'Content-Type: image/png' --upload-file pick/guest_a.png '<upload url>'` for each, then `media_confirm`.
4. **For every crop, in the same step: `upscale_image` (bytedance, 4k; 2 credits, taken when the job is sent) AND
   `remove_background` on the RAW crop (1 credit, back in seconds).** Never send an upscale a second time: its queue has
   taken anything from a minute to more than 40. Download the raw cut-outs to `raw/guest_a.png` and so on (`curl -sL -o`),
   and each upscale to `guest_a_up.png` when it arrives (`jobs_wait`).
5. **A draft while the upscaler runs:** steps 9 and 10 with the raw cut-outs (`raw/guest_a.png`, `raw/david_a.png`) in
   place of the finished ones (tested Dec 8 2026). The layout and the mirroring can be judged on it, and David can be
   shown a preview that is marked as one. The gap print reads tighter on the raw outlines (53 px against 73 px on the
   finished episode 69 pair): read it again on the final.
6. **If an upscale has not come back** when everything else is ready: `python3 $G/thumb_upscale_local.py pick/david_a.png david_a_x4.png`
   (no credits, 20 seconds, softer than Higgsfield's). Use `0.25` as the blend in step 8 and tell David which face it is.
   Higgsfield's result is the better one whenever it is there, but do not hold the delivery for it and do not rebuild
   a delivered thumbnail when it arrives late: on episode 69 David's upscale came back hours after the stand-in had
   shipped, a copy was rebuilt with it, and side by side it showed a little more skin and beard texture at full size
   and no difference at the size YouTube shows a thumbnail. (The face also came out 3 % larger and 9 px closer to the
   headline, so a swap is a new build to check, not a drop-in.)
7. **Microphone lettering,** on a frame that shows the microphone and will be mirrored (the brand name would read
   backwards): `python3 $G/thumb_mic.py <in.png> <out.png> '<x0,y0,x1,y1[,min brightness]>' ...`, boxes in pixels of the
   800-wide crop (episode 69's are in the script's header). Run it on the upscale, and on the raw crop too when some of
   the raw crop is blended back.
8. **Cut-outs:** `python3 $G/thumb_cut.py pick/guest_a.png guest_a_up.png raw/guest_a.png guest_a.png 0` (raw crop,
   upscale, the raw crop's cut-out, output, share of the raw crop blended back: `0` for a Higgsfield upscale, `0.25` for
   the stand-in). A sixth argument pulls the outline in, in pixels: `6` when a light rim of the room shows behind the hair.
9. **Layers:** `THUMB_WEIGHT=900 python3 $G/thumb_layers.py '<Line 1>' '<Line 2>' '<Line 3>' <red line, counted from 0> 0.40`.
   Single quotes: a dollar amount inside double quotes is lost to the shell. The width rule is under "Text width" below.
10. **Compose B first, then A:**
    `THUMB_WEIGHT=900 THUMB_MATCH_EP63=1 python3 $G/thumb_compose.py guest_b.png david_b.png lo8f-ep<NN>-thumbnail-B.jpg <mirror guest 0|1> <mirror David 0|1> 0.27 0.09 0.91`,
    then the same with the `_a` cut-outs and `-A.jpg`. Mirror only a person who looks away from the middle. Put
    `THUMB_DEGREEN_DAVID=0` in front when no plant is left in his cut-out (the cleanup punches holes in his hair), and
    `THUMB_DEGREEN_GUEST=1` when the plant is behind the guest. Read the gap print: every gap 60 px or more. When a
    shoulder comes close on one side, `THUMB_TEXT_DX=<px>` in front of `thumb_layers.py` (negative moves the type left)
    before narrowing the width; then compose again.
11. **Square cover, straight after composing A** (it reads the cut-outs the last compose run prepared):
    `THUMB_WEIGHT=900 python3 $G/thumb_square.py '<Line 1>' '<Line 2>' '<Line 3>' <red line> lo8f-ep<NN>-spotify-cover.jpg`.
    If he picks B: compose B again, then the square again.
12. **Look,** through `image_paths`: the whole thumbnail; each face at full size beside its raw frame; the outlines
    brightened about 2.5 times (dark clothing on the dark backdrop hides a notched edge); the hairline and the microphone
    on the square cover at double size. `python3 $G/thumb_measure.py <thumbnail>` prints where the faces sit beside
    episode 63's values (within about 0.03 is a match).
13. **Deliver files, not only links.** The 16:9 JPEG (about 350 KB) comes back through `image_paths` as it is; the
    3000×3000 cover is saved again at quality 78 to 80 first (about 440 KB). Each picture lands on the session's disk at
    the path the result prints: copy it to the scratchpad under its real name and `SendUserFile` it. For a backup link,
    `media_upload` → PUT (`Content-Type: image/jpeg`) → `media_confirm`. A file that replaces one he has already uploaded
    gets a new name (`-v2`).
14. **After he has uploaded them,** in the sandbox: `python3 $G/live_check.py live <video id> <copy file> <thumbnail file>`
    says whether YouTube shows that picture, and `... live_check.py spotify <copy file> <thumbnail file>` whether
    Spotify's video does. The website follows by itself: it links YouTube's image. The square episode art on Spotify
    cannot be seen from outside; say so.

Cost: 2 Higgsfield credits per upscale and 1 per cut-out (six for one pairing, twelve for A and B), no Descript credits.

## What changed since the first recipe (the reasons behind the current build)

- **Two kinds of choice, two kinds of name.** *Headline options* are numbered (Headline 1, 2, 3) and offered as text in
  the plan message; he picks one, or the first stands, before anything is built. No preview picture is made for that
  choice. *Frame pairings* are lettered: A is the guest mid-sentence with David listening, a hand
  at his temple (his pick on episodes 61 and 68); B is the guest laughing with David looking at the camera. Files are named
  `lo8f-epNN-thumbnail-A.jpg` and `-B.jpg`. A and B are both built with the settled headline and both go into the
  approval message, A recommended. Do not stop the build to ask. Compose B first and A last, then `thumb_square.py`, so
  the cover carries A's faces; if he picks B, compose B again and run the square again.
- **Text width: one rule.** Start at 0.40, where lines of up to 11 characters land at 126 px. When the longest line has 12
  or 13 characters the type comes out smaller: raise the width in steps (0.42, 0.44, 0.47) until it is at least 110 px,
  read the gap print after each (every gap 60 px or more), and move the block toward the side with more room with
  `THUMB_TEXT_DX` before giving up size. Episode 68: 13 characters, 0.47, `THUMB_TEXT_DX=50`, 122 px, smallest gap 94 px.
  Reword the headline rather than go past 0.47 or under 110 px. (The 0.42 in the old recipe below was for the lighter weight.)
- **The upscaler is for small faces only.** A face about 350 px wide or more in the source (any phone photo) is used as it
  is, with only the cut-out's edge taken from the upscaled copy. A face from a 1080p video frame is smaller and needs it.
- **Episode 63 is the newest approved thumbnail, and it is bolder than the Oct 23 spec.** David, Oct 28-29 2026: "Make the
  title bigger a bolder so its more visual appealing everything else remains the same from the thumbnail". As built:
  Montserrat **Black**, 126 px, faces at 0.09 / 0.91 instead of 0.11 / 0.89. (Claude's reading: this is how he wants the
  title from now on. Build with these values, hold the result against the published episode 63 thumbnail at
  `https://i.ytimg.com/vi/7wCXH1C-47A/maxresdefault.jpg`, and keep the 60 px gap rule.) Commands:
  `THUMB_WEIGHT=900 python3 /home/user/skill/guest/thumb_layers.py 'Every Rule' 'You Follow' 'Is Optional' 2 0.40` (single quotes: a headline with a dollar amount in double quotes loses the amount to the shell), then
  `THUMB_MATCH_EP63=1 python3 /home/user/skill/guest/thumb_compose.py guest.png david.png lo8f-epNN-thumbnail-A.jpg <mirror guest> <mirror David> 0.27 0.09 0.91`.
  Always pass `THUMB_WEIGHT=900` and `THUMB_MATCH_EP63=1`: with neither, and with the positions left off, the scripts fall back to the older Oct 23 look (weight 800, faces at 11 % and 89 %).
  A text width of 0.40 with the Black weight lands on 126 px for lines of 10 to 11 characters (checked Nov 30 2026); 0.42 gives 134 px.
- **The headline may sit off-centre.** On the published episode 63 thumbnail the block is about 100 px right of centre,
  because the guest's shoulder reached further in than David's. When the gap check prints "TOO CLOSE" on one side only,
  put `THUMB_TEXT_DX=<px>` in front of the `thumb_layers.py` command (positive moves right) before shrinking the type.
- **A square cover goes with it.** On episode 63 David asked for "both version for spotify too" and got a 3000x3000 cover in
  the same style (headline on top, both heads below, badge bottom-centre). After `thumb_compose.py`:
  `THUMB_WEIGHT=900 python3 /home/user/skill/guest/thumb_square.py 'Line 1' 'Line 2' 'Line 3' 2 lo8f-epNN-spotify-cover.jpg`.
  The script that made the episode 63 cover was lost; `thumb_square.py` was written on Nov 30 2026 to match it.
  It reads `guest_prep.png` and `david_prep.png`, which the last `thumb_compose.py` run wrote: compose B first and A
  last, then run it (the cover is made from A before he has chosen). After a later experiment with other frames, compose
  the chosen pairing again before the square.
- **Scripts live in the repo now** and are installed by `sandbox_sync.sh` into `/home/user/skill/guest/`. Where the text
  below says `scripts/thumb_….py` or "copy them in with a heredoc", use that folder instead.
- **Frames come from one file now, with `thumb_frames.py`** (tested end to end on the episode 68 recording, Dec 7 2026;
  steps 1 and 2 of the old recipe below, with their HLS segments, are history). `publish_project` the original
  composition at 1080p, private (about nine minutes for 64 minutes of video), then in the sandbox, as a background job:
  `mkdir -p /home/user/epNN && cd /home/user/epNN && curl -sL -o full.mp4 '<download_url>'` (5.3 GB arrived in about a
  minute). Then, with `T=/home/user/skill/guest/thumb_frames.py`:
  0. `mkdir -p pick` (the commands below write there; `thumb_frames.py` also makes the folder itself).
  1. `bash /home/user/skill/guest/checksheets.sh full.mp4 check '' ''` writes `check/overview.jpg`, one stamped frame every
     minute or so of the whole recording (eight seconds to make). It shows which stretches are on the guest's camera, which
     on David's, and where the wide two-shot is.
  2. `python3 $T sheet full.mp4 <start> <end> 3 pick/guest_sheet.jpg` and the same for a stretch of David: about forty
     stamped frames each, both sheets in one `image_paths` call. Choose the moments by eye (what to look for is in step 2
     of the old recipe: the guest mid-sentence, David listening).
  3. `python3 $T crop full.mp4 <t> pick/guest.png` takes the sharpest frame within 0.4 s of that time and cuts the 800x760
     head-and-shoulders crop that `upscale_image` expects. **Look at the crop**: the sharpest frame was a blink on the first
     test. Give another time, or add `exact` to take the frame at exactly that time. Make two picks per person (pairings A
     and B). A face in these medium shots is about 220 px wide, so it needs the upscaler.
  From there, "The current build" from step 3 on. The whole chain, frames to finished files, first ran on one episode
  with the episode 69 redo (Dec 8 2026). `thumb_sharpest.py` still works (it ran on Dec 7) but assumes the face is in the middle of the
  frame; `thumb_frames.py` finds the face itself.
- **The plant can be behind either person.** The cleanup below runs on David's cut-out. On episode 63 the plant sat behind
  the guest: `THUMB_DEGREEN_GUEST=1` in front of the `thumb_compose.py` command runs the same cleanup on the guest.
- **Mirroring is per frame, not a rule.** The 1 1 in the example mirrored both episode 61 frames so they faced inward. Look
  at each frame: mirror only the person who is looking away from the middle.
- **Headline choices.** David changes his mind on headlines (episode 63 went from "AI Replaces / Lawyers, Not / Plumbers" to
  "Every Rule / You Follow / Is Optional"). Offer two or three headlines as Headline 1, 2, 3 in the plan message, as text.
- **Re-run on Nov 30 2026**: `thumb_layers.py`, `thumb_compose.py`, `thumb_square.py`, `thumb_measure.py` and the Higgsfield
  `upscale_image` and `remove_background` steps ran on episode 68 (below). `thumb_sharpest.py` and the frame-grab steps did
  not: there were no frames to grab.

## Episode 69 redo (Dec 8 2026): one guest and David, from the recording. The numbers behind the current build

The day after the episode went out with the selfie thumbnail (next section), David: "change the thumbnail for the youtube
and spotify to have just rob on the side I dont like the two of them for youtube and spotify it looks too blurry redo
those thumnbails with me and just rob". What that settles: **with two guests the thumbnail is still the locked layout, one
guest on the left and David on the right**, both from frames of the recording. He named the guest himself; it is the one
who tells the story behind the headline, "$3 Million In Revenue, 3% Margin" (Claude's reading: propose that guest next
time, in the plan). Faces cut from a phone photo of three people are too small: next to the studio thumbnails they read
as blurry.

Built in the sandbox from the 1080p recording (it was there by then), with `G=/home/user/skill/guest`:

1. **Frames.** Sheets and crops with `thumb_frames.py` as above: the guest at 2005.0 s (mid-sentence, brows up), David at
   2900.0 s (leaning in, looking across at the guests, mouth closed). Both looked away from the middle, so both are
   mirrored (`1 1`). The faces are about 220 px wide in the 800x760 crops.
2. **Cut the raw crops out at once; do not wait for the upscaler.** `upscale_image` (4k) was sent for both crops. One came
   back after 16 minutes; the other was still queued after 40. The credits are taken when a job is sent, so do not send it
   a second time. `remove_background` on the raw crops comes back in seconds, and its alpha fits any upscale of the same
   crop (`thumb_cut.py`). So: upload the crops, start both `upscale_image` jobs AND `remove_background` on both raw crops
   in the same step, and build a draft from the raw cut-outs while waiting. The layout, the mirroring and the gaps can all
   be judged on it, and David can be shown a preview.
3. **A stand-in when the upscaler does not return:** `python3 $G/thumb_upscale_local.py pick/dav.png dav_x4.png` (no
   credits, 20 seconds). It is sharper than the raw frame and smoother than Higgsfield's result: held side by side on the
   guest's face, Higgsfield's kept the real skin and beard detail. The delivered pair has the guest from Higgsfield's
   upscale and David from the stand-in, and David was told so.
4. **Microphone lettering.** David's frame has the microphone in it and is mirrored, so the brand name read backwards
   (small on the 16:9, in plain view on the square cover). `thumb_mic.py` paints it out; the boxes are in its header. Run
   it on the upscale, and on the raw crop too when some of the raw crop is blended back.
5. **Cut-outs** (raw crop, upscale, the raw crop's cut-out, output, share of the raw crop blended back, edge pull-in):
   `python3 $G/thumb_cut.py pick/rob.png rob_up.png raw/guest.png guest.png 0` for the Higgsfield upscale, and
   `python3 $G/thumb_cut.py pick/dav_mic.png dav_x4_mic.png raw/david.png david.png 0.25 6` for the stand-in. The 6 pulls
   the outline in by 6 px: a thin light rim of the room showed behind his head, only on the square cover. Both get the
   dark-clothing edge rebuilt smooth: a dark hoodie cut against the dark studio came back notched.
6. **Layers and compose:**
   `THUMB_TEXT_DX=-85 THUMB_WEIGHT=900 python3 $G/thumb_layers.py '$3 Million' 'In Revenue' '3% Margin' 2 0.38` (118 px), then
   `THUMB_DEGREEN_DAVID=0 THUMB_WEIGHT=900 THUMB_MATCH_EP63=1 python3 $G/thumb_compose.py guest.png david.png lo8f-ep69-thumbnail-A.jpg 1 1 0.27 0.09 0.91`.
   David leans in, so his shoulder comes up beside the bottom line: centred at width 0.40 the red bar overlapped it by
   9 px. Moved 85 px left and narrowed to 0.38, the smallest gap is 73 px. The plant cleanup on David is off: no plant was
   left in his cut-out, and the cleanup punched holes in his hair.
7. **Square cover:** `THUMB_WEIGHT=900 python3 $G/thumb_square.py '$3 Million' 'In Revenue' '3% Margin' 2 lo8f-ep69-spotify-cover.jpg`,
   at its default positions (two studio faces turned toward each other). Saved again at quality 80 to pass through
   `image_paths` (445 KB).
8. **The looks that found something:** each face at full size beside the raw frame; the outlines brightened about 2.5
   times (dark clothing on a dark background hides a ragged edge at normal brightness); the hairline on the square cover
   at double size; the microphone.
9. **Delivered** as `lo8f-ep69-thumbnail-v2.jpg` and `lo8f-ep69-spotify-cover-v2.jpg`: new names, so they cannot be mixed
   up with the files already uploaded. David replaces both himself (YouTube Studio and the Spotify episode). Credits: 4
   for the two upscales, 2 for the two cut-outs.
10. **Proof:** installed from the repo with `sandbox_sync.sh` and run again in an empty folder the same day (steps 3 to 7,
    including the stand-in's model download), the scripts gave the delivered thumbnail and cover byte for byte.
11. **After he uploaded them** ("okay I uploaded both", the same afternoon): `https://i.ytimg.com/vi/<video id>/maxresdefault.jpg`,
    fetched in the sandbox, showed the new thumbnail straight away. The website needs no change when a thumbnail is
    replaced: `episodes.json`, the episode page and the home page all link that same YouTube image. Spotify's public
    page showed the new picture as the episode's video thumbnail (`live_check.py spotify`); the square episode art and
    the description cannot be seen from outside, so say so. David, after uploading both: "okay everything looks great".

## Episode 69 (Dec 7 2026): two guests, both faces from one phone photo

Descript would not render that day, so there were no frames, and there were two guests. David sent a selfie of the three of
them (he holds the phone). Layout: the two guests, left and right in the order they stand in the photo; David is not on it.
He published the episode with this thumbnail, and the next day asked for it to be replaced (the redo above): "I dont
like the two of them ... it looks too blurry". Keep this section for the day a thumbnail really has to come from one
photo. It is not a layout to offer.

- **Crops.** From the 2160x2880 photo, a head-and-shoulders crop per guest (680x880 and 550x860; the face boxes were about
  290 and 250 px wide, under the 350 px at which the upscaler is skipped). Each went through `upscale_image` (2 credits) and
  `remove_background`. Save the two crops in the thumb folder as `g_left.png` and `g_right.png`: the composer blends them back in.
- **First pass, for the layers:** `thumb_layers.py` with the headline, then one run of `thumb_compose.py` with the left
  cut-out as the guest and the right one as "david". It writes `bg.png`, `text.png`, `text_boxes.json` and the cleaned
  cut-outs `guest_prep.png` and `david_prep.png`. Its own JPEG is not the thumbnail: the episode 63 face boxes were measured
  on studio faces turned toward each other, and two frontal faces under a warm lamp came out with orange patches, uneven
  brightness and a hard straight edge where a shoulder ran out of its crop.
- **Second pass, the one delivered** (`background: true`, about a minute):
  ```
  cd /home/user/<ep>/thumb
  python3 /home/user/skill/guest/thumb_selfie.py lo8f-epNN-thumbnail-A.jpg 0.22  0.52 0.125 0.467  0.50 0.885 0.40
  ```
  `0.22` is the share of the photo's own pixels blended into the upscaled skin (it keeps the skin from turning waxy). Then,
  for the left face and for the right: the height of the face box as a share of the frame height, the face centre across,
  and the eye line down. Those six numbers are found by looking: two or three tries, until both faces read the same size
  and the eye lines sit level. The script prints each face's levelled brightness and saturation (targets V 126 and S 104;
  the faces on the episode 63 and 68 thumbnails measure V 117 to 139) and the gap between every headline line and each face
  (97 px at the narrowest here; 60 is the floor). Run on Dec 8 2026 from the skill's copy, it reproduced the delivered file
  pixel for pixel.
- **Square cover, straight after** (it reads the toned cut-outs the composer leaves behind):
  `THUMB_WEIGHT=900 THUMB_SQUARE_RIGHT='0.79,0.45' python3 /home/user/skill/guest/thumb_square.py '<Line 1>' '<Line 2>' '<Line 3>' 2 lo8f-epNN-spotify-cover.jpg`.
  At the usual 86 % a face that looks straight at the camera is cut through the glasses.
- **Caught on the way:** the first upload still had the hard shoulder edge, and that file must not be handed out (the fade
  where a cut-out meets the straight side of its crop was added after it); a light fringe from the bright room around the
  hair (the edge is now opened and pulled in by 6 px); thin spikes of hair standing off the head (the opening removes them).
- Headline: `'$3 Million' 'In Revenue' '3% Margin'`, bar on the third line, width 0.40, `THUMB_WEIGHT=900`.

## Episode 68 (Nov 30 2026): what was learned, and the build David accepted

The recording could not be rendered that day, so there were no frames. David sent a phone selfie of himself and the guest.
What happened, in order, and what it changed:

- **First build, both faces from the selfie through the 4k upscaler: "looks very AI generated clean it up".** The faces were
  already about 350 px wide in the photo, so the upscaler added nothing but a waxy, over-saturated skin. Rebuilt from the
  photo's own pixels: resize the original crop to the cut-out's size with plain Lanczos and take only the alpha from the
  upscaled cut-out; pull the yellow phone cast toward neutral (red x0.965, blue x1.07), saturation 0.88, brightness 0.90 to
  0.95, and a light grain (sigma 4 to 5 at a third of the size) so it reads as footage.
- **"I like how that one is laid out", about the episode 63 thumbnail.** Measured with the face detector, the first builds had
  both heads too big and too high (guest eye line at 36 % of the height against 47 %; David's face centre at 86 % of the
  width against 92 %). `THUMB_MATCH_EP63=1` now places each face by its own box: face height 57.8 % / 53.4 % of the frame,
  face centre x 9.2 % / 91.6 %, eye line 46.7 % / 38.8 % (guest / David). `python3 thumb_measure.py <thumbnail>` prints the
  same numbers for any finished thumbnail; within about 0.03 is a match.
- **"[the guest] looks great mine does not".** David was holding the phone. His half of a selfie is never used again.
- **A studio frame of David talking, then his posed smiling portrait: "try again for me I dont like it", then "I like the 2nd
  or third one as its more real life"** when shown the portrait beside two candid studio frames. He liked both
  studio-frame versions; the one delivered has the guest from the selfie and David from the "listening, hand at temple" frame.

Approved studio frames of David in his Higgsfield library, for when the episode's own frames are out of reach (800x760 crops
from the episode 61 recording, both at `https://d2ol7oe51mr4n9.cloudfront.net/user_3CLxZGzAqms9f8ls8nQ54aDPtnw/<id>.png`):
`0d5e1147-9223-45a3-9da1-6d7ea5e128fe` (hand at temple, listening: his pick on episode 61 and again on 68) and
`aa0203a9-6b64-477c-a94c-355e49c95b04` (looking up, direct). Both need the upscaler and the plant cleanup, and both are
mirrored (`1`) to face the middle. They are already Higgsfield media, so `upscale_image` takes the id as it is. His smiling
portrait (`5d76e730-dcd5-46fc-b024-c8171f37481c`, the episode 67 photo) is for solo thumbnails, not this one.

The commands that produced the accepted thumbnail (headline of three lines, the longest 13 characters):
```
export THUMB_WEIGHT=900 THUMB_MATCH_EP63=1 THUMB_TEXT_DX=50
export THUMB_DEGREEN_GUEST=1   # this episode only: the selfie had a plant behind the guest's hair. Leave it off for a clean cut-out, where it nibbles dark hair.
python3 /home/user/skill/guest/thumb_layers.py '<Line 1>' '<Line 2>' '<Line 3>' 2 0.47        # 122 px
python3 /home/user/skill/guest/thumb_compose.py guest.png david.png lo8f-epNN-thumbnail.jpg 1 1 0.27 0.09 0.91   # min gap 94 px
python3 /home/user/skill/guest/thumb_square.py '<Line 1>' '<Line 2>' '<Line 3>' 2 lo8f-epNN-spotify-cover.jpg
```
With `THUMB_MATCH_EP63=1` the last three numbers of `thumb_compose.py` are ignored. A 13-character line lands at 110 to
122 px; only lines of 11 characters or fewer reach episode 63's 126 px. Move the block with `THUMB_TEXT_DX` toward the side
with more room before shrinking it.

Smaller things that cost a pass each:
- **A photo David attaches in chat cannot be uploaded to Higgsfield from the cloud session** (`upload.higgsfield.ai` is
  refused). Route: `import_media` by direct upload into a new one-file Descript project with a composition the size of the
  photo, `publish_project` at 4K (private), then in the sandbox `ffmpeg -ss 0.3 -i <download_url file> -frames:v 1` and
  crop from that frame. The transfer project is David's to delete afterwards.
- **In a two-person selfie each crop contains a piece of the other person** (a shoulder, a sleeve, hair), and it survives
  background removal. Fade it out of the alpha by position before compositing, with a soft ramp rather than a hard line,
  and look at the bottom corners of the result at full size.
- **Crop more body than the 800x760 spec when the head is large in the photo** (about 2.9 face-widths wide and 1.35 times
  as tall), or the cut-out ends above the bottom edge.
- **The plant cleanup is for cut-outs that still carry the plant.** On a clean cut-out it nibbles the dark hair and leaves the
  hairline ragged: `THUMB_DEGREEN_DAVID=0` skips it. On the episode 61 frames the plant is there and the cleanup is needed.
- **A photo taken against a light backdrop leaves a pale rim** on the dark background: shrink the alpha a few pixels
  (`MinFilter(13)` at 2800 px) before compositing.
- The square cover at 3000 px shows every flaw of a hairline three times larger than the thumbnail does. Look at it too.
- Cost: 2 Higgsfield credits per upscale; the 3000x3000 cover has to be re-saved at quality 78 to 80 (about 430 KB) to come
  back through `image_paths` as a file David can download.

## The recipe as it stood on Oct 26 2026 (word for word)

History. Where it differs from the first part of this file, the first part wins. `scripts/thumbnail.py` (named below) was a solo-era script and is not in this skill, and the solo thumbnail notes belong to the `solo-podcast` skill.

Every full episode gets one. **Thumbnails are made with Higgsfield's tools, never in Descript and never with `scripts/thumbnail.py`** (David decided this on 2026-10-16). Descript is for the edit and the Shorts; Higgsfield is for the thumbnail. Deliverable is one 1920×1080 JPEG that serves YouTube (limit 2 MB) and Spotify (limit 3 MB) alike.

**One layout here — the guest two-face composite.** The solo layout lives in the `solo-podcast` skill.

*SOLO episode → not this skill.* David right-of-centre in the studio, two uppercase lines on the left with line 2 on a red box, generated from the reference `f9d8d776-9ce1-41a8-90a3-43c2b7cc8644` — the full recipe is in `solo-podcast`.

*GUEST episode → the DOAC-style two-face composite, cut from the real footage.* **Locked 2026-10-23 — David: "This is perfect and how I want to do the thumbnail moving forward."** Do not restyle it, offer alternatives to it, or re-audit it; change only the three lines and the frames per episode. Modelled on Diary of a CEO: two very large edge-cropped faces, guest LEFT, David RIGHT, near-black backdrop, three centred Title Case white lines with the key phrase on a red-orange bar, small white "LO8F" badge top-left. **The faces are frames from the episode recording, upscaled and cut out — never generated, never "re-imagined" by an image model.** Generated faces were rejected twice on 2026-10-22 ("faces and images do not represent us — makes us look old", "the images don't look like us"). The old brush-stroke two-shot layout is retired.

**Hard spec (the audit).** Numbers measured off the two DOAC references David sent ("The Dead Come Back For Us", "Aliens Are Fighting Above Us") and the values our build uses — match these, don't eyeball:

| Element | DOAC references (measured) | Our spec (what `scripts/thumb_layers.py` + `thumb_compose.py` produce) |
|---|---|---|
| Canvas | 16:9 | 1920×1080, JPEG quality 92, 4:4:4 (~300–370 KB) |
| Background | flat near-black, rgb ≈ 23/24/25, no set, no lights | rgb(23,24,25) with a radial falloff to rgb(10,10,11) at the edges (75 % strength) |
| Faces | two, ~40 % of the frame each side, edge-cropped (shoulders run off the side and bottom), face brightness (HSV value) 95–102 | guest head centre x = 11 % W, head top at 3 % H; David head centre x = 89 % W, head top at 10 % H (about 2.5 % of each head runs off the frame edge, like DOAC); head width = 27 % W (measured over the band 6–26 % down the silhouette); both mirrored so they face inward; contrast ×1.07, saturation ×0.94 |
| Type | three lines, Title Case, white, extra-bold geometric sans, centred; block 25 %→75 % of width, top at 24 %, each line ≈14–15 % H | Montserrat ExtraBold, widest line ≤ 42 % W (lands at 122 px for 10–12-character lines), line height 1.08 em, block vertically centred (≈32 %→69 % H), pure white, no outline, no shadow, no italics. **The type never touches a face.** DOAC lets it run over the cheeks; David does not ("make sure the text do not exceed on the faces", 2026-10-23) — every line's box, red bar included, keeps **≥ 60 px** clear of both silhouettes. `thumb_compose.py` measures and prints the gaps (James episode: 76 px) |
| Red bar | one phrase only, solid, square corners, #D2483B | the sharpest line (usually the last) on rgb(210,72,59), padding 0.14 em sides / 0.08 em top-bottom |
| Badge | small white rounded tab top-left, ~9 % H tall, dark wordmark | white rounded rectangle at (2.5 % W, 4 % H), 8.5 % H tall, corner radius 18 % of its height, "LO8F" in Montserrat ExtraBold rgb(17,17,17) |
| Nothing else | — | no logos, no mic graphics, no gradient bands, no stroke, no emoji |

**Approved reference output** (EP 61, James Nguyen / Quantropi, 2026-10-23) — hold new ones against it: Higgsfield media_ids `3c4846fe-2a2a-4960-b970-01b94b007096` (**A: guest mid-sentence, David listening with a finger at his temple — David's pick, and the default pairing from now on**) and `97226738-4b53-4767-aca8-96e7fe15981e` (B: guest laughing, David direct look — the alternate to offer), at `https://d2ol7oe51mr4n9.cloudfront.net/user_3CLxZGzAqms9f8ls8nQ54aDPtnw/<media_id>.jpg`. Font 122 px, text block 41 % of the width, minimum text-to-face gap 76 px (A) / 88 px (B).

**The three lines** are the episode's claim in Title Case, 2–3 words each, number-led when there is a number: "$25 Million / Raised With / No VCs". Pull them from the recommended YouTube title so thumbnail and title make the same promise; if the title changes, regenerate (it is a 10-second re-render, not a new generation).

**How to build it — everything runs inside Higgsfield (`sandbox_exec`, `upscale_image`, `remove_background`, `media_upload`/`media_confirm`); the cloud session only orchestrates.** Confirmed end to end on the James Nguyen / Quantropi episode (EP 61), 2026-10-23.

1. **Get the footage into the sandbox.** From the long-form `publish_project` result, the `download_url` is an HLS→MP4 proxy; its `url=` query parameter decodes to an HLS playlist of ~400 `.ts` segments (signed Google Storage URLs, 12-hour expiry). Fetch segments individually (`segs/0001.ts …`) with curl — never `ffmpeg -c copy` straight off the playlist, that produced corrupt NAL units. Only the segments where each person is on camera alone (the close-up shots) are needed.
2. **Pick the frames.** `ffmpeg -ss <t> -i segs/NNNN.ts -frames:v 1 pick/p_NNNN_t.png` at 1-second steps through the candidate segments, then `python3 scripts/thumb_sharpest.py 'pick/p_NNNN_*.png'` picks the frame with the highest edge variance (sharpest face). What to look for: **guest mid-sentence (energy), David listening with a finger at his temple** — that pairing is the one David chose; the alternate is guest laughing + David looking straight at camera. Mouth-open-mid-word frames are fine for the guest, not for David. Make two picks per person so David gets an A and a B.
3. **Crop and upscale.** Crop each chosen frame to **800×760** around head and shoulders (face centred, ~60–80 px clear above the hair). `media_upload` the crops (small PNGs — the PUT works from the sandbox), `media_confirm`, then `upscale_image` (bytedance, 4k → 4096×3894), then `remove_background` on each upscale. `curl` the cutouts back into the sandbox as `thumb/<person>.png` (RGBA).
4. **Type layer.** `python3 scripts/thumb_layers.py '$25 Million' 'Raised With' 'No VCs' 2 0.42` (single quotes, or the shell eats `$25`) → writes `bg.png`, `text.png` and `text_boxes.json` (arguments: three lines, 0-based index of the boxed line, max text width as a fraction of the frame — 0.42 is the spec) and prints the font size and block top/bottom. The font is at `/usr/share/fonts/truetype/higgsfield/Montserrat-ExtraBold.ttf` in the sandbox.
5. **Composite.** `python3 scripts/thumb_compose.py guest.png david.png lo8f-epNN-thumbnail-A.jpg 1 1 0.27 0.11 0.89` (args: guest cutout, David cutout, output, mirror-guest, mirror-David, head-width fraction, guest head-centre x, David head-centre x). It writes the JPEG plus `_prev.jpg` (960×540) and `_zoom.jpg` (David's hairline), and prints the gap between every text line and each face — **if any gap is under 60 px (a raised hand, big hair, a wide smile), drop the text width to 0.40 or push the faces out another 1–2 %; never let the type overlap a face.** The first James render had the type 100 px into both faces; this check is what catches it. The script's `clean()` step exists because **the studio plant sits directly behind David's head and survives background removal**: it deletes anything green in the top 45 % of his silhouette, fits a robust parabola to the hairline and cuts everything above it (40 px margin at 4k), softens the hairline, and keeps only the largest connected component. Pass `_prev.jpg` and `_zoom.jpg` through `image_paths` and look before uploading — dark plant residue above David's hair is the failure mode that was caught twice; a flat-topped head means the dome fit clipped hair (raise the margin).
6. **Upload and deliver — as a file, not just a link.** `media_upload` with the output filenames, `curl -X PUT` in the sandbox, `media_confirm` → `https://d2ol7oe51mr4n9.cloudfront.net/<user>/<media_id>.jpg` (the permanent copy and the id the skill records). Then **get the bytes into the session through `image_paths`**: a `sandbox_exec` call with `image_paths: ["thumb/lo8f-epNN-thumbnail-A.jpg"]` (any PNG/JPEG, ≤ 512 KiB total — the composite is ~350 KB) returns the image to the model *and the harness writes it to disk byte-for-byte* at the path shown in the result (`[Image: source: …/tool-results/mcp-Higgsfield-blob-….jpg]`). Check its size/md5 against the sandbox copy, `cp` it into the scratchpad as `lo8f-epNN-thumbnail.jpg`, and `SendUserFile` it — David gets a download card on every device ("let me be able to download the thumbnail", 2026-10-23; confirmed identical md5, 1920×1080). Once he has picked A or B, send that one; the CloudFront link is the backup. The same file goes to YouTube and Spotify.

Sandbox files persist about 24 hours between calls (crops, upscales, cutouts, `bg.png`, `text.png`), so a wording change is a re-run of steps 4–5 only. Long commands time out at 120 s — fetch segments and extract frames in batches or with `background:true`.

**Spotify.** Spotify for Creators rejects thumbnails over **3 MB** ("File size must be less than 3 MB"). The guest composite is already a ~350 KB JPEG, so the same link works. A **solo** thumbnail generated as a Higgsfield 2k PNG (~3.8 MB) still needs the conversion, done in the sandbox because the cloud session can't reach the result URL: `media_upload` filename `thumbnail-spotify.jpg` → `sandbox_exec`: `curl -sfL -o thumb.png '<result png url>' && convert thumb.png -resize 1920x1080^ -gravity center -extent 1920x1080 -quality 85 -strip thumbnail-spotify.jpg && curl -f -X PUT -H "Content-Type: image/jpeg" --upload-file thumbnail-spotify.jpg '<upload_url>'` → `media_confirm`. Deliver the Spotify JPEG link with the Spotify copy every time; don't make him discover the 3 MB error in the upload dialog.

**Delivering any thumbnail:** the cloud session cannot fetch from any Higgsfield/CloudFront host (the egress proxy answers 403 on CONNECT) and relaying base64 through `sandbox_exec` output truncates — don't try either. **The way out is `image_paths`:** anything ≤ 512 KiB returned through it lands on the session's disk as the original bytes and can be sent with `SendUserFile` (step 6). For a solo thumbnail that comes out of `generate_image` as a 2k PNG over the limit, `curl` it into the sandbox and make the 1920×1080 JPEG first (that is the Spotify copy anyway), then pull that through `image_paths`. Always deliver the file card; give the CloudFront link alongside it as the backup, with "right-click → Save Image As / long-press → Save to Photos".

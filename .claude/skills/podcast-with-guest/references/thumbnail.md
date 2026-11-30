# Guest thumbnail — the full recipe

Read this before building a thumbnail. The first part is what changed after the recipe was written; the second part is the
recipe itself, word for word as it stood in the skill on Oct 26 2026 (recovered Nov 30 2026). Where the two disagree, the
first part wins.

## What changed since (read first)

- **Episode 63 is the newest approved thumbnail, and it is bolder than the Oct 23 spec.** David, Oct 28-29 2026: "Make the
  title bigger a bolder so its more visual appealing everything else remains the same from the thumbnail". As built:
  Montserrat **Black**, 126 px, faces at 0.09 / 0.91 instead of 0.11 / 0.89. (Claude's reading: this is how he wants the
  title from now on. Build with these values, hold the result against the published episode 63 thumbnail at
  `https://i.ytimg.com/vi/7wCXH1C-47A/maxresdefault.jpg`, and keep the 60 px gap rule.) Commands:
  `THUMB_WEIGHT=900 python3 /home/user/skill/guest/thumb_layers.py "Every Rule" "You Follow" "Is Optional" 2 0.40`, then
  `python3 /home/user/skill/guest/thumb_compose.py guest.png david.png lo8f-epNN-thumbnail-A.jpg <mirror guest> <mirror David> 0.27 0.09 0.91`.
  A text width of 0.40 with the Black weight lands on 126 px for lines of 10 to 11 characters (checked Nov 30 2026); 0.42 gives 134 px.
- **The headline may sit off-centre.** On the published episode 63 thumbnail the block is about 100 px right of centre,
  because the guest's shoulder reached further in than David's. When the gap check prints "TOO CLOSE" on one side only,
  put `THUMB_TEXT_DX=<px>` in front of the `thumb_layers.py` command (positive moves right) before shrinking the type.
- **A square cover goes with it.** On episode 63 David asked for "both version for spotify too" and got a 3000x3000 cover in
  the same style (headline on top, both heads below, badge bottom-centre). After `thumb_compose.py`:
  `THUMB_WEIGHT=900 python3 /home/user/skill/guest/thumb_square.py "Line 1" "Line 2" "Line 3" 2 lo8f-epNN-spotify-cover.jpg`.
  The script that made the episode 63 cover was lost; `thumb_square.py` was written on Nov 30 2026 to match it.
- **Scripts live in the repo now** and are installed by `sandbox_sync.sh` into `/home/user/skill/guest/`. Where the text
  below says `scripts/thumb_….py` or "copy them in with a heredoc", use that folder instead.
- **The whole recording is easier to get than it was.** Step 1 below fetches HLS segments one by one. On episode 63 the full
  1080p file was simply downloaded into the sandbox (`curl -sL` on the publish `download_url`; it ended up as a 6835 s
  `full.mp4`). Try that first; fall back to segments if the download is cut off.
- **The plant can be behind either person.** The cleanup below runs on David's cut-out. On episode 63 the plant sat behind
  the guest: `THUMB_DEGREEN_GUEST=1` in front of the `thumb_compose.py` command runs the same cleanup on the guest.
- **Mirroring is per frame, not a rule.** The 1 1 in the example mirrored both episode 61 frames so they faced inward. Look
  at each frame: mirror only the person who is looking away from the middle.
- **Headline choices.** David changes his mind on headlines (episode 63 went from "AI Replaces / Lawyers, Not / Plumbers" to
  "Every Rule / You Follow / Is Optional"). Offer two or three headlines as A, B, C previews before polishing one.
- **Re-run on Nov 30 2026**: `thumb_layers.py`, `thumb_compose.py` and `thumb_square.py` ran in the sandbox on the
  episode 63 frames with stand-in cut-outs. The Higgsfield `upscale_image` and `remove_background` steps were last run on
  episode 63 and were not repeated in the rebuild.

## The recipe as it stood on Oct 26 2026 (word for word)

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
4. **Type layer.** `python3 scripts/thumb_layers.py "$25 Million" "Raised With" "No VCs" 2 0.42` → writes `bg.png`, `text.png` and `text_boxes.json` (arguments: three lines, 0-based index of the boxed line, max text width as a fraction of the frame — 0.42 is the spec) and prints the font size and block top/bottom. The font is at `/usr/share/fonts/truetype/higgsfield/Montserrat-ExtraBold.ttf` in the sandbox.
5. **Composite.** `python3 scripts/thumb_compose.py guest.png david.png lo8f-epNN-thumbnail-A.jpg 1 1 0.27 0.11 0.89` (args: guest cutout, David cutout, output, mirror-guest, mirror-David, head-width fraction, guest head-centre x, David head-centre x). It writes the JPEG plus `_prev.jpg` (960×540) and `_zoom.jpg` (David's hairline), and prints the gap between every text line and each face — **if any gap is under 60 px (a raised hand, big hair, a wide smile), drop the text width to 0.40 or push the faces out another 1–2 %; never let the type overlap a face.** The first James render had the type 100 px into both faces; this check is what catches it. The script's `clean()` step exists because **the studio plant sits directly behind David's head and survives background removal**: it deletes anything green in the top 45 % of his silhouette, fits a robust parabola to the hairline and cuts everything above it (40 px margin at 4k), softens the hairline, and keeps only the largest connected component. Pass `_prev.jpg` and `_zoom.jpg` through `image_paths` and look before uploading — dark plant residue above David's hair is the failure mode that was caught twice; a flat-topped head means the dome fit clipped hair (raise the margin).
6. **Upload and deliver — as a file, not just a link.** `media_upload` with the output filenames, `curl -X PUT` in the sandbox, `media_confirm` → `https://d2ol7oe51mr4n9.cloudfront.net/<user>/<media_id>.jpg` (the permanent copy and the id the skill records). Then **get the bytes into the session through `image_paths`**: a `sandbox_exec` call with `image_paths: ["thumb/lo8f-epNN-thumbnail-A.jpg"]` (any PNG/JPEG, ≤ 512 KiB total — the composite is ~350 KB) returns the image to the model *and the harness writes it to disk byte-for-byte* at the path shown in the result (`[Image: source: …/tool-results/mcp-Higgsfield-blob-….jpg]`). Check its size/md5 against the sandbox copy, `cp` it into the scratchpad as `lo8f-epNN-thumbnail.jpg`, and `SendUserFile` it — David gets a download card on every device ("let me be able to download the thumbnail", 2026-10-23; confirmed identical md5, 1920×1080). Once he has picked A or B, send that one; the CloudFront link is the backup. The same file goes to YouTube and Spotify.

Sandbox files persist about 24 hours between calls (crops, upscales, cutouts, `bg.png`, `text.png`), so a wording change is a re-run of steps 4–5 only. Long commands time out at 120 s — fetch segments and extract frames in batches or with `background:true`.

**Spotify.** Spotify for Creators rejects thumbnails over **3 MB** ("File size must be less than 3 MB"). The guest composite is already a ~350 KB JPEG, so the same link works. A **solo** thumbnail generated as a Higgsfield 2k PNG (~3.8 MB) still needs the conversion, done in the sandbox because the cloud session can't reach the result URL: `media_upload` filename `thumbnail-spotify.jpg` → `sandbox_exec`: `curl -sfL -o thumb.png '<result png url>' && convert thumb.png -resize 1920x1080^ -gravity center -extent 1920x1080 -quality 85 -strip thumbnail-spotify.jpg && curl -f -X PUT -H "Content-Type: image/jpeg" --upload-file thumbnail-spotify.jpg '<upload_url>'` → `media_confirm`. Deliver the Spotify JPEG link with the Spotify copy every time; don't make him discover the 3 MB error in the upload dialog.

**Delivering any thumbnail:** the cloud session cannot fetch from any Higgsfield/CloudFront host (the egress proxy answers 403 on CONNECT) and relaying base64 through `sandbox_exec` output truncates — don't try either. **The way out is `image_paths`:** anything ≤ 512 KiB returned through it lands on the session's disk as the original bytes and can be sent with `SendUserFile` (step 6). For a solo thumbnail that comes out of `generate_image` as a 2k PNG over the limit, `curl` it into the sandbox and make the 1920×1080 JPEG first (that is the Spotify copy anyway), then pull that through `image_paths`. Always deliver the file card; give the CloudFront link alongside it as the backup, with "right-click → Save Image As / long-press → Save to Photos".

# The LinkedIn and Instagram carousel

**The generator is `scripts/carousel.py`, rebuilt on Dec 1 2026 for episode 68** from the spec and notes below (the first
script was lost with the first skill). `python3 scripts/carousel.py <spec.json> <outdir>`: the spec holds the names, the
two photos, the four cover lines, eight lessons, the closing quote and the call to action (the shape is in the script's
docstring); keep it outside the repo until the episode is public, then save it in `references/copy/` beside the copy file. It writes ten 2160x2700 JPEGs, the 1080x1080 Instagram squares, `carousel.pdf`
(img2pdf from the JPEGs) and `sheet.jpg` to look at. `pip install img2pdf` first; the Liberation fonts stand in for
Arimo, Tinos and Cousine (same metrics). It stops when a cover line is too wide or a lesson is too long for the slide.

Episode 68 as built: the cover band is the selfie cropped to the two faces (about 2:1); the odd-numbered lessons (01, 03, 05, 07: slides 2, 4, 6, 8) sit over one studio
frame of the guest (a 864x1080 crop of the recording, eyes open, looking toward the host; a frame with the eyes down was
thrown out); the even slides are solid with a large faint numeral; lesson 08 (slide 9) is David's own take, in the first person;
the closing quote is the guest's sticky-note answer. Delivered: the PDF, a zip of both slide sets, a preview sheet and a
captions file (LinkedIn document title, caption, first comment; Instagram caption with five hashtags). **David has not
yet said whether this rebuild matches the episode 61 and 63 look**: if he corrects it, change the script and note it here.

**No selfie: both photos from the recording** (tested Dec 7 2026 on the episode 68 recording; the cover came out looking
like a real two-shot). With the recording in the sandbox as `full.mp4` and `T=/home/user/skill/guest/thumb_frames.py`:
`python3 $T crop full.mp4 <t> pick/david.png` and `... pick/guest.png` (the same crops the thumbnail uses, or new ones with
both looking toward the other person), then `python3 $T band pick/david.png pick/guest.png pick/band.jpg` puts them side
by side with a soft seam, in the order the two sat so that both look toward the middle (about 2:1, 150 KB), and
`python3 $T closeup full.mp4 <t> pick/closeup.jpg` cuts the 864x1080 portrait of the guest for the odd slides (eyes open,
looking toward the host). Both come back through `image_paths` in one call. This replaces `thumb/twoshot.py`, which was
lost. A wide two-shot frame is no use for the cover: the faces are about 100 px wide.

**Two guests (episode 69, Dec 7 2026).** The cover's name line takes both first names and the company stands in red where
the surname would be: `"first": "Rob & Raj", "surname": "CARETRICS", "footer": "CARETRICS × DAVID DINARDO"`; `quote_by`
names the guest who said the closing line. The cover band was the selfie of all three, cropped to about 2:1. On the square
that band did not work (the square cover shows a shallower strip and the name covers its lower third, so three heads were
cut), so the Instagram cover got its own picture through the optional key `"band_instagram"`: the two guests' thumbnail
cut-outs side by side on near-black, 2.5:1, heads in the top 60 %. The odd slides carried a 4:5 crop of the photo.

**Getting the photos and delivering the files.** The script runs in the cloud session, but the photos start in the Higgsfield sandbox (the selfie band, a frame of the guest cropped from the recording). Save each as a JPEG under 512 KiB there, return it through `sandbox_exec` `image_paths` (one or two per call), and copy it from the session's `tool-results` folder next to the spec. The PDF, the two zips of slides, the preview sheets and the captions file go to David with `SendUserFile`. He posts both carousels by hand: LinkedIn through "Add a document", Instagram by uploading the ten squares in order.

## Episode 63, the newest approved carousel (Oct 29-30 2026)

David asked for "the same format as you did for james nguyen" and approved the result ("way better"). As built:
dark background, mono eyebrow, the first name in serif italic and the SURNAME in red serif bold on the cover over a soft
black-and-white band of the selfie, a short lead (bold red clause, then white), slides 01-08 numbered with a red bold
headline (56 px) and upright white body text (38 px), odd slides over a faded close-up of the guest, and a closing slide
with one white quote. Fonts were Arimo, Tinos and Cousine. Rendered at twice the size (2160x2700) and saved as a lossless
PDF, because the first version was "blurry" on LinkedIn; italic white body text read as "weird" and became upright pure
white; the cover's red and white text was "very blurry" until it was set at 39 px bold. Delivered: the PDF, the slide
images, and a file with the LinkedIn caption and first comment.

## The spec as it stood on Oct 26 2026 (word for word)

History, kept for the rules that were learned. Where it differs from the top of this file or from `scripts/carousel.py`, the script wins: the script now takes a spec file (there is nothing to edit at its top), draws upright pure-white body text at twice the size, and uses the Liberation fonts with DejaVuSerif-Bold for the cover. `thumb/twoshot.py`, named below for the no-selfie route, was not recovered and is no longer needed: `thumb_frames.py band` (top of this file) makes the two-person photo.

### The carousel (the highest-leverage deliverable)

Approved again on EP 61, 2026-10-23 ("the linkedin carousel is perfect"), built from the real-footage two-shot rather than a selfie — that route is now standard whenever there is no selfie.

Style: *Open Residency* editorial. 1080×1350, near-black #0e0e0e, off-white #f2efe9 text, true red #e0241b accent. Cover = giant red **SURNAME** in DejaVuSerifCondensed-Bold over a darkened B&W studio selfie, with the first name small in serif italic above. 8 numbered lessons (01–08) alternating photo-background and solid-dark slides, red bold headline + white italic body. Slide 10 = CTA, ideally the guest's sticky-note answer. Mono letterspaced header and footer on every slide.

Run `scripts/carousel.py` — edit the `PHOTO`, `name`, cover paragraph, `lessons` list, footer and EP number at the top, then render. It outputs 10 JPEGs plus a PDF built with **img2pdf from JPEG inputs** (this specific encoding is what LinkedIn accepts; PIL's native PDF save was rejected).

Rules learned the hard way:
- Cap the cover font size in a `while` loop against `W - 80` or long surnames overflow the frame.
- Studio selfies are shot close — if a cover crop lands on foreheads, go **full typographic** instead (a stat + a stack diagram reads better than a bad crop). Face crops only work when the photo has room.
- Always `view` the rendered cover and at least one photo slide before presenting.
- Deliver both the PDF and the individual JPEGs, then the LinkedIn caption.

Pull the 8 lessons from the transcript: prefer concrete numbers, named frameworks, and the guest's own phrasing over generic advice. Reserve one slide for a moment where David connects it to his own experience.

**No studio selfie? Build the photo from the thumbnail cutouts (EP 61, 2026-10-23).** In the Higgsfield sandbox the guest and David cutouts from the thumbnail pipeline (`*_prep.png`) composite onto the near-black backdrop as a 1080×1350 two-shot — guest head centre 27 % W, David 73 % W, head tops at 24–27 % H, head width 36 % W (`thumb/twoshot.py`) — saved as a JPEG under 480 KB and pulled into the session through `image_paths`. The faces land inside the cover's 1080×560 band and the `left`/`right` crops of the photo slides isolate each person. Result is indistinguishable from a selfie-based set once grayscaled and darkened.

**Cloud-session notes:** `pip install img2pdf` first (not preinstalled; LinkedIn rejected PIL's native PDF, img2pdf-from-JPEG is accepted). DejaVuSerifCondensed-Bold and DejaVuSerif-Italic are absent — `scripts/carousel.py` falls back to DejaVuSerif-Bold and LiberationSerif-Italic, which match the style. Keep the cover paragraph to 2 + 2 lines at 40 px (≈ 44 characters per line): a one-word orphan on the red clause is the thing to re-check after `view`. Deliver the PDF (LinkedIn), a zip of the ten 4:5 JPEGs plus the `instagram/` 1080×1080 squares, then the LinkedIn caption and the Instagram carousel caption.

# The LinkedIn and Instagram carousel

**The generator script is lost.** `scripts/carousel.py` was not recoverable when the skill was rebuilt on Nov 30 2026, and
neither was the episode 63 build script. What survives is the spec below (word for word from the skill as of Oct 26 2026)
and the notes on the episode 63 carousel, which is the newest one David approved. The next time he asks for a carousel,
rebuild the generator from these, check the result against the episode 61 and 63 PDFs if he still has them (he uploaded
`lo8f-ep61-nguyen-carousel.pdf` once as the format to copy), and save the new script into `scripts/`.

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

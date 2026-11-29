# E2M Lab website — project notes for Claude Code

Static website for the Energy-to-Motion Lab (E2M), Faculty of Mechanical
Engineering, Technion. PI: Ofek Peretz. Plain HTML + CSS + one small JS
file, no build step, no framework. Hosted on GitHub Pages; each push to
`main` goes live within about a minute. `README.md` has the deployment and
custom-domain steps and the current TODO list.

## Layout of the folder

- `index.html`, `research.html`, `publications.html`, `people.html`,
  `join.html`, `404.html` — the pages. The header and footer are repeated
  verbatim in every file; a change to either must be made in all six.
  The same holds for the visitor-counter line at the end of each `<body>`
  (GoatCounter, account `e2mlab`, statistics at
  `https://e2mlab.goatcounter.com`). It counts page views, sets no
  cookies, and is the site's only third-party request. Ofek asked for it
  on 2026-11-29.
  `404.html` additionally carries a `<base href>` pointing at the site
  root, because GitHub Pages serves it at whatever address was requested
  and its relative paths would break one folder down. Its skip link
  therefore reads `404.html#main`. Change the base when the site moves to
  its own domain.
- `css/style.css` — all styling. Colour and type tokens live in `:root` at
  the top. Headings are condensed with `font-stretch` (Archivo variable
  font, self-hosted in `fonts/`, SIL OFL). Body text is normal width.
- `js/site.js` — the only script. It plays the `data-loop` clips only
  while they are near the screen, leaves every clip paused for visitors
  with `prefers-reduced-motion`, marks the section being read in the
  research page's theme links, and opens full-length clips in the
  `<dialog id="lightbox">` at the bottom of `research.html`.
- `img/` — photos, figures, video poster frames, and `og-card.jpg`, the
  1200 × 630 picture that link previews show. `tools/make_card.py` redraws
  the card and the two favicon PNGs at the folder root (`favicon-32.png`,
  `apple-touch-icon.png`).
- `video/` — short muted loops and `*-full.mp4` versions that open on
  click. The hero loop uses `autoplay`. Every loop further down the page
  uses `data-loop preload="none"` instead, so it downloads only when the
  visitor scrolls near it.
- `papers/` — one PDF per publication; `papers/README.txt` lists the exact
  file names the links expect and which are still missing.
- `videos/` (plural), `raw/`, `*_raw.mp4`, `e2m-lab-site.zip` — raw source
  material. `.gitignore` keeps it local; it is never pushed. In `papers/`
  only `<year>-*.pdf` and `README.txt` are tracked, so a PDF dropped in
  under its download name stays local until it is renamed.
- `.gitattributes` — every text file is stored and checked out with LF
  line endings, whatever the OS.

## Design rules (keep these)

- Quiet, report-like. One accent colour (`--ember`, amber) used for marks,
  the current-page tab, and the pipeline rail. Deep-water blue-black ink on
  near-white paper. No gradients, no decorative animation, no emoji.
- Sentence case everywhere. No all-caps labels, no arrows in link text, no
  middle-dot separators. Numbered markers only for real sequences (the
  model → wave tank → ocean pipeline, the "how to apply" steps).
- British spelling (modelling, centimetres, recognised).
- Every number on the site traces to a paper or the job talk. The wave
  energy harvester figures come from Peretz et al., Device 4, 101166 (2026):
  310 mW peak / 52.3 mW average in the tank; 430 mW peak / 72.1 mW average
  at Genova; 140 mW peak / 22.4 mW average at Scripps; Cd 1.807 up /
  0.142 down; up to 65 % modelled mechanical efficiency.

## Recurring tasks

**Add a paper.** Copy an existing `<li class="pub">` block in
`publications.html` into the right year. Title links to the DOI; the
`pub-files` row has `PDF` (→ `papers/<year>-<venue>-<short-title>.pdf`)
and `Publisher` (→ DOI). Use `pub-note` only for awards or press.
Add the PDF to `papers/` under that name; compress it if it is more than
a few MB (the Device PDF went from 29 MB to 4.4 MB by re-encoding its
figure images with PyMuPDF `rewrite_images`).

**Add a video loop.**
```
ffmpeg -i raw.mp4 -ss <start> -t <len> -an -vf "fps=30,scale=1280:-2:flags=lanczos" \
  -c:v libx264 -crf 26 -preset slow -pix_fmt yuv420p -movflags +faststart video/<name>.mp4
ffmpeg -i video/<name>.mp4 -frames:v 1 -q:v 3 img/<name>-poster.jpg
```
Seamless loop from real footage: take the second after the segment as a
"tail" and crossfade it into the head with `xfade` (see the ocean clip:
main 30–38 s, tail 38–39 s, 1 s fade). Animations that build up a plot get
a `tpad=stop_mode=clone:stop_duration=1.5` hold instead. Keep loops around
1–3 MB. A full-length `*-full.mp4` (1280 or 1920 wide) is optional; wire
it with `data-full="video/<name>-full.mp4"` on the `<video>` and a
`<a class="watch-full" href=... data-full=...>` link, and it opens in the
dialog. Do not crop content out of frames; trimming empty margins is fine.

In the page, a loop below the first screen is written
`<video data-loop muted loop playsinline preload="none" poster=...>`,
with no `autoplay`. For footage of periodic motion, cut a whole number of
periods and keep the fade short, because a long crossfade shows a ghost
of the second pose. The swimmer loop is two 4.43 s strokes starting at
29.5 s of `videos/Fish exp.mp4`, with a 0.2 s fade.

**Add news.** New `<li>` at the top of the `Recent` list in `index.html`,
with `<time datetime="YYYY-MM">`.

**Add a person.** Copy the `<article class="person">` block in
`people.html`; portrait goes in `img/`.

**Add a possible project.** Copy a `<li class="project">` block in the
`Possible projects` section of `join.html`. Each entry is a title and one
paragraph that states the question and what the student would do. The
four entries there now come from the ISF proposal 1947/27 (its three
objectives) and from the lattice model in
`Grants/ISF/Simulation/background`. The proposal is unpublished, so the
entries carry its concepts and none of its numbers. The clip under the
cards, `video/lattice-swimmer.mp4`, is the model's "Eel" preset, which
Ofek asked for on 2026-11-29 in place of a ring clip. It was exported
frame by frame from the model page with the live loop paused, after
2 s of model time. Two gait cycles of 820 model steps each fill 164
frames, and a 0.2 s fade hides the drift of the background dots at the
seam. The frame is trimmed from 768 to 560 px high (empty water only).

**Check links** before pushing: `python tools/check_links.py` (from the
folder root). Every relative `href`/`src`/`poster`/`data-full` and CSS
`url()` must exist with the exact letter case (GitHub Pages is
case-sensitive, Windows is not), and every anchor must match an `id`. A
file known to be missing can be listed in `KNOWN_MISSING` inside the
script, where it comes out as a warning. The list is empty now. Exit
status 0 means clean.

## Open items

- `papers/`: the Physical Review Applied PDF (2022, "Flows in straws") is
  not in the folder, so its `PDF` link was taken out of
  `publications.html` on 2026-11-29. A comment at that entry holds the
  line to put back once the file is added. (The Ichthyology and
  Herpetology entry was removed from `publications.html` on 2026-09-08 at
  Ofek's request.)
- `people.html`: portrait photo not yet added (placeholder figure).
- `join.html`: building and room number in the address; confirm the
  wording "Funded positions are available".
- Each page's `<head>` carries an `og:image` with the absolute address
  `https://ofekperetztechnion.github.io/e2m-lab-site/img/og-card.jpg`. Once the
  custom domain is live, replace that address in the five pages, and
  change the `<base href>` in `404.html` to the new root
  (`https://<domain>/`).
- `img/`: eight files are no longer used by any page. Five were never
  wired in (`combustion-array-sparks.jpg`, `heave-plate-flaps.jpg`,
  `heave-plate-render.jpg`, `scripps-pier.jpg`, `wave-tank.jpg`). Three
  were replaced on 2026-11-29 (`combustion-principle.png` and
  `harvester-render.png` by WebP copies, `swimmer-top.jpg` by the swimmer
  loop). Keep or delete.
- The interactive lattice model is not on the site, only a clip of it.
  Its repository, `ofekperetztechnion/actuator-simulations`, is private.
  Ask Ofek before publishing the model page or its code.
- Possible next block: a second model → bench → field pipeline for the
  micro-combustion work (lumped model → single actuator → digging in sand)
  when those clips are available.

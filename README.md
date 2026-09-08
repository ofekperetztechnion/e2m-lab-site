# E2M Lab website

Static website for the Energy-to-Motion Lab (E2M), Faculty of Mechanical
Engineering, Technion. Plain HTML and CSS, no build step, no framework.
Anything you can open in a text editor you can edit.

## What's in the folder

| File / folder | What it is |
|---|---|
| `index.html` | Home |
| `research.html` | Research themes, results, methods and facilities |
| `publications.html` | Papers, work in preparation, patents |
| `people.html` | PI bio and (future) team |
| `join.html` | Open positions, how to apply, contact |
| `404.html` | Shown by GitHub Pages for missing addresses |
| `css/style.css` | All styling. Colours and type are tokens in the `:root` block at the top. |
| `fonts/` | Archivo variable font (SIL Open Font License, see `fonts/OFL.txt`), self-hosted so the site makes no third-party requests |
| `img/` | Photos and figures. Most were extracted from the job-talk slides; replace with originals where you have them. |
| `video/` | Short muted clips that loop in place of stills: the hero (array ignition) and the harvester triptych (model, wave tank, ocean), plus the `*-full.mp4` versions that open in the dialog on click |
| `js/site.js` | The only script: keeps clips paused for visitors who prefer reduced motion, and opens the full-length clips in the dialog at the bottom of `research.html` |
| `papers/` | PDFs of the papers, one per publication (see `papers/README.txt` for the expected file names) |
| `favicon.svg` | Browser-tab icon |
| `.nojekyll` | Tells GitHub Pages to serve the files exactly as they are |
| `tools/check_links.py` | Link checker to run before every push (see "Editing the site") |

## Preview locally

Double-click `index.html`. Everything, including the font, loads from the
folder, so it works offline.

## Publish on GitHub Pages

1. Sign in to GitHub and create a new **public** repository, for example
   `e2m-lab-site` (the name only affects the temporary address).
2. Upload the whole folder, keeping the structure: `index.html` at the
   root, with `css/`, `fonts/`, and `img/` next to it. In the browser:
   *Add file → Upload files*, drag everything in, *Commit*. Or push with git.
3. In the repository go to **Settings → Pages**. Under *Build and
   deployment* choose **Deploy from a branch**, branch `main`, folder
   `/ (root)`, and save.
4. Within a minute or two the site is live at
   `https://<your-username>.github.io/e2m-lab-site/`.

All links in the site are relative, so it works both in that sub-folder and
on your own domain.

## Point your own domain at it

1. Buy a domain from any registrar (Cloudflare Registrar, Namecheap,
   Google/Squarespace, an Israeli registrar). Something like `e2mlab.com`
   or `e2m-technion.com`. Expect roughly 10–15 USD a year.
2. In the registrar's DNS panel add these records:

   | Type | Name | Value |
   |---|---|---|
   | A | `@` | `185.199.108.153` |
   | A | `@` | `185.199.109.153` |
   | A | `@` | `185.199.110.153` |
   | A | `@` | `185.199.111.153` |
   | CNAME | `www` | `<your-username>.github.io` |

   Optional IPv6 (AAAA, name `@`): `2606:50c0:8000::153`,
   `2606:50c0:8001::153`, `2606:50c0:8002::153`, `2606:50c0:8003::153`.
   These are GitHub's published addresses; confirm them against
   <https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site>
   in case they change.
3. Back in the repository, **Settings → Pages → Custom domain**: type the
   domain (e.g. `e2mlab.com`) and save. GitHub adds a file called `CNAME`
   to the repository; leave it there. Also change the `<base href>` near
   the top of `404.html` to `https://<your-domain>/`, so the error page
   keeps its stylesheet and links at the new address.
4. Wait for the DNS check to turn green (minutes, occasionally a few
   hours), then tick **Enforce HTTPS**.
5. Recommended: in your GitHub account settings, **Pages → Add a domain**
   to verify ownership. It prevents anyone else from claiming the domain
   on GitHub Pages.

## Editing the site

- **New paper**: in `publications.html`, copy an existing `<li class="pub">…</li>`
  block into the right year and edit it: the DOI link in the title and in
  "Publisher", and the PDF file name (then put the PDF in `papers/`). Add a `<p class="pub-note">` line
  only for awards or press.
- **News**: in `index.html`, add an `<li>` at the top of the `Recent` list.
- **New lab member**: in `people.html`, copy the `<article class="person">`
  block. Put the portrait in `img/` and reference it with an `<img>` tag as
  shown in the comment inside the block.
- **Header and footer** are repeated in every HTML file. If you change a
  menu item, change it in all six files (search and replace works well).
- **Colours and fonts** live in the `:root` block at the top of
  `css/style.css`. Headings are condensed with `font-stretch`; body text is
  normal width.
- **Before pushing**, run `python tools/check_links.py` from the folder
  root. It reports any relative link, image, video or anchor that does not
  resolve. Every push to `main` goes live within about a minute.

## Adding a video clip

Clips are muted, looping, and a few megabytes at most. To prepare one:

```bash
# trim (-ss start, -t length), drop audio, 30 fps, 1280 px wide, web-friendly encode
ffmpeg -i raw.mp4 -ss 00:00:02 -t 8 -an -vf "fps=30,scale=1280:-2:flags=lanczos" \
       -c:v libx264 -crf 26 -preset slow -pix_fmt yuv420p -movflags +faststart video/clip.mp4
# first frame as the poster image (shown before the clip loads, and instead of it under reduced motion)
ffmpeg -i video/clip.mp4 -frames:v 1 -q:v 3 img/clip-poster.jpg
```

Then drop this where an `<img>` would go:

```html
<video autoplay muted loop playsinline poster="img/clip-poster.jpg" width="1280" height="720"
       aria-label="One sentence saying what the clip shows">
  <source src="video/clip.webm" type="video/webm">
  <source src="video/clip.mp4" type="video/mp4">
</video>
```

The WebM is optional (it is usually smaller); to make one:
`ffmpeg -i video/clip.mp4 -an -c:v libvpx-vp9 -crf 33 -b:v 0 video/clip.webm`

Keep the total weight of all looping clips under roughly 40 MB so the site
stays quick. Full-length versions (the `*-full.mp4` files) are only loaded
when a visitor clicks a clip or its "watch the full clip" link, so they can
be larger; they open in the dialog at the bottom of `research.html`.

## Before going live

- [ ] If a higher-resolution export of the array-ignition clip exists, swap it
      in for `video/array-ignition.mp4` (the current one is 512 × 256 px).
- [ ] Two PDFs are still missing from `papers/`: the *Physical Review Applied*
      paper and the *Ichthyology and Herpetology* paper (once published). Add
      them with the file names listed in `papers/README.txt`, or remove those
      two "PDF" links from `publications.html`. For papers that are not open access, the accepted-manuscript
      version is the one publishers generally allow on a lab site.
- [ ] Add a portrait: save it as `img/ofek-peretz.jpg` and swap it into
      `people.html` (see the comment in the file).
- [ ] When the *Ichthyology and Herpetology* paper is published, add its
      DOI link in `publications.html` (every other paper already links to
      its publisher page).
- [ ] Add the building and room number to the address in `join.html`.
- [ ] Check the funding sentence in `join.html` ("Funded positions are
      available") against what you can actually offer.
- [ ] Replace slide-extracted photos in `img/` with originals where you have
      them; most are 500–1000 px wide.
- [ ] Read the numbers in `research.html` against the papers. They were
      taken from the job talk and research statement.
- [ ] Once the domain is live, add an `og:image` meta tag with an absolute
      URL to each page's `<head>` so links preview with a picture.

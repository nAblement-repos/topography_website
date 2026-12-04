# Topography Consulting LLC website: developer handoff

Internal document. It lives outside `site/` and is never deployed.
Last updated: 1 December 2026 (premium design pass on top of `19ad728`; see section 3a).

## 1. Architecture (unchanged in principle)

A static site. No framework, no runtime dependencies, no third-party scripts.

| Path | What it is |
| --- | --- |
| `site/` | **The publish directory.** Everything in it is public once deployed. |
| `site/*.html` | Generated pages. Do not hand-edit; edit `tools/build.py` and rebuild. |
| `site/assets/css/styles.css` | The whole design system (tokens at the top). |
| `site/assets/js/main.js` | All interactions, about 400 lines, no dependencies. |
| `site/assets/fonts/` | Self-hosted Marcellus and Inter (SIL Open Font License; licence files alongside), latin subsets. |
| `site/assets/img/*.jpg` | Source photos (also the `<picture>` fallback). |
| `site/assets/img/opt/` | Responsive WebP derivatives (640 / 1200 / 2000 px). |
| `site/assets/img/contours-*.svg` | Generated topographic line art. |
| `site/assets/logo/` | Approved logo SVGs, plus the generated horizontal header lockup. |
| `tools/build.py` | Assembles the four pages from shared header, footer and sections. |
| `tools/contours.py` | Generates the contour SVGs (needs `numpy`). |
| `tools/optimize-images.mjs` | Generates WebP derivatives and crops (needs `sharp`). |
| `content/` | Client source material. **Not public, but tracked in Git** (see section 9). |
| `vercel.json` | Static hosting config: publishes `site/`, no build step, security and cache headers. |

### Rebuilding

```bash
python3 tools/build.py site                     # staging build (default; noindex)
SITE_ENV=production SITE_URL=https://www.topographyllc.com python3 tools/build.py site
FORM_ENDPOINT=https://formspree.io/f/XXXXXXX python3 tools/build.py site   # once a form service is approved

# only when changing artwork or photos:
pip install numpy && python3 tools/contours.py site/assets/img
npm i --no-save sharp@0.33.5 && node tools/optimize-images.mjs
```

`build.py` uses only the Python standard library.

## 2. Local preview

```bash
cd site && python3 -m http.server 8000      # then open http://localhost:8000
```

Use a local server, not a double-click on the HTML file. Over `file://` Chrome blocks
self-hosted web fonts (a CORS rule), so the pages fall back to Georgia and the system
sans-serif. Everything else, contour art included, works over `file://`.

## 3. What changed

**Design system**: rebuilt `styles.css` around tokens. Colors come from the approved logo
files (forest `#215A39`, navy `#094368`, wordmark `#0A3F68`), with deep navy `#0E2836`, warm
ivory `#F7F6F0`, sand `#EEECE3`, sage `#B7C8BD` and copper `#D58B55`. Copper is used only
for the animated route, link dots, focus rings on dark surfaces and a few hairlines. Type is
Cormorant Garamond for display and Manrope for everything else, with `clamp()` sizes: hero
48 to 104 px, section headings 36 to 60 px, subheadings 24 to 32 px, body 16 to 18 px,
nav and footer 15 px, labels 12 to 13 px. The mono font, uppercase micro-labels,
coordinates, numbered labels, the depth gauge and the continuously drifting backgrounds
are gone.

**Content**: about 45% less visible copy. Removed: the readout cards, "Why Topography" on
the homepage, the image band slogans, the "range of experience" strip, the waypoint
"Approach" section and the repeated stakeholder descriptions. Navigation metaphors now
appear in two places only (hero heading and intro heading), plus the founder's own words on
About.

**Homepage**: an asymmetric hero (heading left, animated logo right) over a darkened ocean
photo. Then a short introduction with three inline credibility facts, interactive service
rows with a swapping image, the founder section with portrait and pull quote, and a forest
green closing CTA.

**Services**: split hero with the port photo, a one-line regulatory frameworks list, and
four accessible accordion items (ballast water, biofouling, compliance programs and project
management, system approvals and risk assessment). Then "Who we work with", engagement
terms, a clear statement that onboard sampling and testing is referred to
EnviroManagement, Inc., and a CTA.

**About**: three sections (professional background, the story behind the name with the
mountain photo, experience and qualifications timeline). All facts come from the client
questionnaire and bio. No awards, clients or statistics were added.

**Contact**: heading, clickable email and phone, "Sedona, Arizona / Serving clients
globally", and a five-field form (see section 6). The P.O. Box is no longer published (see
the checklist).

**Footer**: one consistent type system (Manrope 15 px), white knockout logo, tagline,
page links, contact, copyright, and a contour ridge along the bottom edge. No privacy link,
because no policy exists yet.

### Signature logo animation (home hero)

- Uses the approved `Topography-Logo-White-Knockout.svg` paths. `build.py` splits the
  emblem's 20 sub-paths into five groups (waves, mountains, summit contours, compass, ring
  and letters). Holes stay with the shapes they cut, so even-odd fill renders identically.
  The script asserts every sub-path is used exactly once.
- Sequence, 1.9 s, Web Animations API, no library:
  1. Each contour's outline draws on (`pathLength` plus `stroke-dashoffset`), from the sea
     up to the north point.
  2. Two clipped copies of the emblem part about 16 units either side of the north line,
     and a copper route traces up through the opening.
  3. The halves close, fills arrive, the strokes and the route fade, and the wordmark
     settles in.
  4. The first ring contours open around the emblem. While the visitor scrolls through
     the hero, a growing `clip-path` circle extends those rings into a full topographic
     field (`contours-rings.svg` has no lines inside the emblem's radius).
- When the sequence ends, the temporary copies are removed and the untouched original
  vector is shown. **Verified pixel-identical** to the approved SVG (0 differing pixels at
  728 × 635).
- The heading and CTA are never delayed. The emblem is hidden at most 2.5 s by a CSS
  failsafe in case the script fails.
- `prefers-reduced-motion`: no drawing, no ring growth; the static logo and static rings
  show. Without JavaScript: the static logo shows and the ring field is hidden.
- Under 900 px wide, the hero shows the approved emblem-only crop (same vectors, icon
  viewBox), because the header already shows the full name.
- The header logo is static: a horizontal lockup generated from the approved emblem and
  wordmark vectors (`Topography-Lockup-Horizontal-*.svg`). **This arrangement needs client
  approval.**

## 3a. Premium design pass (1 December 2026)

Supersedes the type and layout notes in section 3 where they differ.

**Type.** Newsreader (display serif; optical size pinned at 56, weight 300 to 600, italic
300 to 500) replaces Cormorant Garamond. Archivo (weight 300 to 700, width 100 to 125%)
replaces Manrope. Section labels use Archivo at 118% width, uppercase, with an index number
and a hairline. Italics are limited to one phrase per heading. Fonts were subset with
fontTools to Latin plus typographic punctuation: about 150 KB in total.

**Contour system.** Contour art is drawn as CSS masks (`.topo` plus `--chart`, `--band`,
`--peak`, `--soft` or `--hero`), so each section tints the same SVG to its own palette.
Crops are faded at their edges with a composited gradient so lines never end on a box edge.
Two new compositions were generated (`contours-chart.svg`, a bathymetric field;
`contours-band.svg`, a dense ridge). A few layers drift slightly with scroll
(`data-parallax`), never on reduced motion.

**Copy (second revision).** Visible text cut roughly in half (home 467 to 235 words,
services 548 to 253, about 475 to 187). Marketing phrasing removed; what remains is the
services, the frameworks, the facts from the client documents, and Marcie's own quotes.

**Home.** Hero with a three-line headline sized to its own column (container query units,
capped by viewport height), so the CTAs stay in the first screen from 1280 × 600 up to
2560 × 1440 and on a 375 × 667 phone; chart graticule, film grain, and a legend bar linking to
three services (hidden below 1100 px wide or 760 px tall). Then a one-line statement with
three figures; areas of expertise with a sticky image that follows the item in the middle of
the viewport and a numbered indicator (each item carries its own image below 1000 px); a
full-bleed regulatory frameworks band; the founder quote; a closing contact band.

**Services.** One ivory surface from the hero to the closing band: no alternating panels, no
note boxes, no outlined numerals. Each service is a row (small numeral, title and one-line
summary, a short list behind a single hairline), separated by space and one divider.
Frameworks, clients and terms sit in a three-column summary below (`#regulatory`). Anchor
IDs are unchanged, so `services.html#biofouling` still works.

**About.** Oversized name with portrait, one statement and one paragraph, the name story
beside a large image (with "No problems; only solutions."), then the timeline.

**Contact.** Details panel on navy overlapping the hero; underlined form fields.

**Technical.** Dark sections use `overflow: clip` (with `hidden` as fallback) so sticky
children work. Cross-page fade via `@view-transition` where supported. The accordion script
was removed; the expertise observer and a throttled parallax loop were added. The footer
keeps logo, pages, contact and location only.

**Tested (Microsoft Edge 158 via Playwright, local server):** all four pages at 375×667, 393×852,
412×915, 768×1024, 820×1180, 1180×820, 1366×1024, 1280×720, 1280×600, 1366×768, 1536×864,
1440×900, 1512×982, 1728×1117, 1920×1080 and 2560×1440: no horizontal overflow, hero CTAs
fully in view, no text under 12 px, no console errors. Also reduced motion, sticky behaviour at
1024, 1280 and 1440, the services deep link, the mobile menu (focus, inert, Escape), and
link, anchor and asset integrity. Not re-run: Lighthouse, html-validate, Safari, Firefox,
real devices.

## 3b. Editorial refinement pass (1 December 2026, uncommitted, awaiting client review)

Supersedes 3 and 3a where they differ. Reference studied: privalia.ch (restraint, natural-colour
photography, one left alignment line, solid colour bands, no decoration). Its branding, content
and code were not used.

**Type.** One family: Inter (SIL OFL, `site/assets/fonts/inter-latin.woff2`, 73 KB, weight
100 to 900 plus the optical-size axis, so large headings use Inter's display cut automatically).
Newsreader and Archivo are removed; no italics anywhere. Scale: hero 38 to 74 px, page H1 36 to
60 px, H2 30 to 44 px, H3 19 to 23 px, body 16 to 17 px, all weight 400 or 500.

**Grid.** Every section sits on a 12-column grid (`.g12`), 1344 px max width, one gutter.

**Photography.** Natural colour only, square corners, no filters, nothing drawn over a photo.
No editorial photo appears on more than one page:

| Page | Photos |
| --- | --- |
| Home | `coast-california` (hero), `bwms-sampling-point`, `hull-drydock`, `vgp-regulations`, `crew-boarding` (expertise), `marcie-world-maritime-day` |
| Services | `fremantle-harbor` (opening), `bulk-carrier`, `biofouling-closeup` |
| About | `marcie-merksamer`, `marcie-panel`, `galapagos-shore` |

`biofouling-closeup.jpg` is "Zoom sur le biofouling d'une coque de bateau (Ifremer 00567-67892 -
43665)", Olivier Dugornay / Ifremer, CC BY 4.0, from Wikimedia Commons; it is credited in its
caption. The grayscale `exp-*` derivatives were removed (they duplicated the Services photos).
Compliance Programs and System Approvals have no photo until suitable ones are supplied
(checklist item 4). Unused stock files remain in `site/assets/img/` (`cliffs-mist`,
`coast-aerial`, `forest-lake`, `hero-wave`, `ocean-surface`, `open-ocean`, `peaks-clouds`,
`port-ship`, `reef`, `reef-wall`) and can be deleted before launch.

**Contour lines.** Animated only in the home hero (unchanged). Elsewhere: one static, faint
contour at the lower-left edge of Regulatory frameworks, and the footer band. No parallax.

**Home.** Hero layout, logo animation and rings unchanged; new copy ("Expertise in maritime
environmental compliance." plus a one-line lede). Introduction: one statement and three small
facts (no oversized numbers). Areas of expertise: colour photos in a stationary frame with a
600 ms layered crossfade; items are 38vh, so the frame is pinned for under one screen (780 px
at 1440×900), and the last photo holds briefly before release. Regulatory frameworks:
typography only, grouped International / United States / National, regional and class.
Founder: rectangular photo on columns 1 to 5, quote and biography on 7 to 12.

**Services.** Full-bleed Fremantle opening; overview statement with a four-column index; then
four compositions: split with the photo running to the right edge (ballast water), panorama
then two columns on navy (biofouling), typography only on sand (programs), narrow heading with
a statement-size description (approvals); frameworks / clients / terms; closing band.

**About.** Name, role and portrait on the grid; Professional background (four paragraphs);
Industry involvement (BEMA, IMO, EnviroManagement, Cal Poly as plain rows beside the panel
photo); The story behind Topography (photo runs to the left edge, "No problems; only
solutions." as a short quotation). The 26 / 24 figures and the separate quote section are gone.

**Contact.** Navy heading; contact details as one hairline list (no icons, no card) and the form,
both starting on the same line of the grid.

**Tested (Chrome 158 via Playwright, local server):** all four pages at 375×667, 393×852,
412×915, 768×1024, 820×1180, 1024×768, 1180×820, 1280×600, 1280×720, 1366×768, 1440×900,
1536×864, 1728×1117, 1920×1080, 2560×1440, and 1440×900 at 150% and 200% zoom and 1280×720 at
125%: no horizontal overflow, home hero fills the first screen on desktop with its buttons in
view, no text under 12 px, no broken images, no contour layer over a photograph, no console
errors. Reduced motion and JavaScript off: all content visible. Links, anchors and assets
resolve. Not re-run: Lighthouse, html-validate, Safari, Firefox, real devices.

## 3c. Third design pass (1 December 2026, uncommitted, awaiting client review)

Supersedes 3b where they differ.

**Type.** Display: Libre Caslon Display (SIL OFL, `site/assets/fonts/libre-caslon-display-latin.woff2`,
24 KB, one weight) for headings, statements and quotations. Chosen after rendering nine candidates
in the real hero (Cormorant Infant, Cormorant Garamond, Libre Caslon Display, GFS Didot, Bodoni
Moda, Newsreader, Prata, Marcellus, Fraunces). Text and interface: Inter. No italics.

**Photography.** New general photography from Wikimedia Commons, each file checked for a licence
that permits commercial use, downloaded, resized and served locally (no hotlinking). Sources and
licences are in `CREDITS` in `tools/build.py` and on the generated `credits.html` (linked in the
footer). CC BY-SA files are cropped/resized only. Placement (no photograph is used twice):

| Page | Photos |
| --- | --- |
| Home | `fjord-tip` (hero), `cargo-ship-aerial`, `hull-drydock-barge`, `container-port-aerial`, `arctic-container-ship` (expertise), `cargo-ship-panorama` (band), `marcie-world-maritime-day` |
| Services | `pier-aerial` (band under the opening), `ballast-discharge`, `hull-inspection`, `harbour-dusk` (band), `bulk-carrier-bridge` |
| About | `marcie-merksamer`, `marcie-panel`, `sedona-cathedral-rock` + `galapagos-shore` (diptych) |

Unused files still in `site/assets/img/` (earlier drafts and client photos not currently placed):
`bulk-carrier`, `bwms-sampling-point`, `cliffs-mist`, `coast-aerial`, `coast-california`,
`crew-boarding`, `forest-lake`, `fremantle-harbor`, `hero-wave`, `hull-drydock`, `ocean-surface`,
`open-ocean`, `peaks-clouds`, `port-ship`, `reef`, `reef-wall`, `vgp-regulations`. Remove before
launch unless reinstated.

**Rhythm.** Immersive and compact sections alternate: hero (photo) / introduction (centred
statement, ivory) / areas of expertise (full-height photo bleeding to the left edge, navy) /
regulatory frameworks (typography, paper) / panorama band / founder (photo anchored to the left
edge, deep green) / closing band (ivory, contour signature) / footer. Contours: animated in the
hero, static in the closing band and footer only.

**Motion.** Hero lines rise in sequence; photographs open with a short clip-path reveal and settle
from 108% scale (`.rp`); full-bleed bands drift by at most 8% of their height (`[data-parallax]`);
expertise photos crossfade (800 ms) with a slow settle. All of it is disabled under reduced motion.

**Tested** as in 3b, plus `credits.html`: all clear at the same 18 viewport/zoom configurations;
reduced motion and JavaScript off show all content; links, anchors and assets resolve.

## 3d. Refinement pass (1 December 2026, uncommitted, awaiting client review)

Subtraction and finishing only; typography, navigation and section structure unchanged.

- **Home:** the founder quote section ("From the boiler suit to the business suit", photo and
  biography) is removed. The page now runs hero, introduction, areas of expertise, regulatory
  frameworks, panorama band, closing band.
- **About:** the World Maritime Day panel photo and the Sedona/Galapagos diptych are removed. One
  landscape (`sedona-cathedral-rock`, captioned "Cathedral Rock, Sedona, Arizona, where Topography
  is based") now opens "The story behind Topography". Industry involvement is typography only.
- **Services:** the frameworks / clients / terms block and the closing band share one ivory surface
  (`.closing`) and one contour field that rises from beneath the lists into the call to action
  (behind the call to action only on narrow screens). Two hairlines drawn on the grid keep the two
  parts distinct. System Approvals is on the same ivory.
- **Contour treatment (all pages):** every static contour layer uses one reusable mask in `.topo`:
  the artwork intersected with a horizontal and a vertical gradient (`--fx-l`, `--fx-r`, `--fy-t`,
  `--fy-b` set the fade lengths per use). Layers sit inside their section, so no line is ever cut
  by a section edge. Only the decorative layer is masked, never content.
- **Hero rings:** the growing field has a soft radial edge (mask) instead of a clip circle, the
  field thins out toward the foot of the hero, and its opacity eases out with scroll (smoothstep,
  `--ring-o`). Shapes, colours and animation unchanged.
- Closing bands that follow a section of the same colour use `cta--ruled` (a grid hairline instead
  of a change of background).
- Now unused client files: `marcie-world-maritime-day`, `marcie-panel`, `galapagos-shore`.
- Tested: all five pages at the 18 viewport/zoom configurations listed in 3b: all clear.

## 3e. Individual endings and About personality (1 December 2026, uncommitted, awaiting client review)

- **Home:** closing heading is now "Start a conversation." Its contour lines are the approved
  `contours-peak.svg` artwork inlined by `emerging_contours()` in `build.py` (56 lines, ordered
  outward from the summit). As the band scrolls into view (`p` from 0 to 1) each line draws in over
  its own slice of the range and the layer's opacity rises from 0.035 to 0.18; the mapping is
  continuous both ways. The layer is masked at every edge and sits behind the content. Reduced
  motion or no JavaScript: lines shown fully drawn.
- **Home, Regulatory frameworks:** the left column is centred vertically on the whole group of
  categories (`align-items: center` on the grid); stacks on mobile.
- **Services:** ends with its own compact conclusion (`svc_close()`): "Find the right approach for
  your operations.", one supporting line, an outlined "Contact Topography" button, on the shared
  closing surface.
- **About:** no closing band and no Sedona photograph. The story opens with a drawn cross-section
  from mountains to the sea floor (`profile_svg()`, drawn once when it enters view), the story
  gains one detail from the questionnaire (the compass in the mark as her personal reminder to stay
  true to her direction), and the page ends on a quiet deep-green "Working principle" with "No
  problems; only solutions." and her solution-based approach.
- **Contact:** heading "Tell us about your project." on two deliberate lines, a very faint static
  contour in the opening, small uppercase column labels, the details list in Caslon, and an
  integrated form with underline-only fields and a refined focus state.
- The generic closing band (`cta()`) has been removed; each page now has a distinct ending.
- `sedona-cathedral-rock` is no longer used on the site and has been removed from `CREDITS`; the
  file remains in `site/assets/img/` and can be deleted before launch.

## 3f. Typography and transitions (1 December 2026, uncommitted, awaiting client review)

- **Display face:** Marcellus (SIL OFL, `site/assets/fonts/marcellus-latin.woff2`, 15 KB, one weight)
  replaces Libre Caslon Display. Chosen after rendering five candidates in the live hero (Marcellus,
  Libre Caslon Display, Newsreader, GFS Didot, Cormorant Garamond 500): inscriptional, low contrast,
  architectural and timeless without fragile hairlines. Display sizes reduced slightly and tracking
  set to neutral because Marcellus sets wider. Inter remains for text, navigation and buttons.
- **Hero actions:** left-aligned under the supporting text; "Get in touch" is a text link with an arrow.
- **Waves into the introduction:** `.intro__field` continues the hero ring field on ivory (same
  artwork, centre, size and growing radius, set in `layoutRings()` / `updateRings()`), tinted a muted
  ocean, masked to the upper right of the section, with scroll-driven opacity peaking at 0.13 and
  reaching zero before Areas of expertise. Hidden under reduced motion and without JavaScript.
- **Home ending:** the separate closing band is gone. `footer(lead=True)` opens the home footer with
  "Independent expertise. Global perspective." and a single "Work with Topography" arrow link, the
  scroll-drawn contour lines (sage on dark) on the opposite side, then a grid hairline and the usual
  footer columns. Other pages use `footer()`.
- **Page entrances (Services, About):** the hero's rise language at 650 to 700 ms with short
  staggers (heading, supporting text, then photograph or portrait). CSS animations under `html.enter`,
  so they run on load, refresh and direct visits; `pageshow` replays them after back/forward cache
  restores. Disabled under reduced motion.

## 3g. About composition and Contact typewriter (1 December 2026, uncommitted, awaiting client review)

- **About, Professional background:** two columns kept; the pull statement is centred vertically on
  the whole text block (`align-self: center`).
- **About, Industry involvement:** heading across the full width, then the four roles as a two-by-two
  grid (role label, organisation, description); single column under 760 px.
- **About, The story behind Topography:** centred heading and narrow introduction, then the
  mountains-to-sea-floor drawing (`profile_svg()`) as the focal point. The three features sit at
  x = 200, 600 and 1000 of 1200, the centres of the three four-column spans below, so a survey
  marker and a fine leader line drop from each onto its column ("Mountains", "Coast", "Sea floor",
  each with one line drawn from the existing story text). The line draws left to right (2.6 s) and
  markers and columns follow in sequence (0.8 s + 0.45 s per feature). A short centred paragraph
  closes the section. On phones the columns stack with a fine left rule and no leader lines.
- **Contact typewriter:** the heading's characters are all laid out from the start (only opacity
  changes), so its size is reserved; they appear on an ease-in-out curve over about 950 ms while a
  1.5 px cursor follows and then fades. A visually hidden copy carries the heading for screen readers.
  Supporting text and the two columns rise in as the heading completes (900 to 1080 ms); the form is
  interactive throughout. Plays once per visit; static under reduced motion or without JavaScript
  (with a CSS failsafe that shows every character after 2.6 s).

## 3h. Responsive pass (3 December 2026, uncommitted, awaiting client review)

Inspected every page at 320, 360, 375, 390, 430, 768, 1024, 1366, 1440 and 1920 px (Chrome via
Playwright; Responsively App was not available in the session). Desktop layout unchanged. Fixes,
all in the "RESPONSIVE REFINEMENTS" block at the end of `styles.css` unless noted:

- Hero below 900 px is now full-viewport (it was sized to its content); an even dark scrim sits
  behind the full-width text and the photo is recentred so the surf is away from the text. On short
  phones (height up to 720 px) the hero emblem and the ring fields are hidden (the header carries the
  logo; the rings are positioned on the emblem). Both actions fit in the first screen at 320x568.
- Touch targets under 1024 px: header logo link, text links and footer links have 44 px hit areas.
- Home panorama band on phones: shorter and recentred on the ship.
- Home footer heading: one phrase per line on phones; spans 8 columns from 900 px; smaller size only
  between 900 and 1279 px (desktop size unchanged).
- About on small phones: smaller portrait, tighter top spacing and kicker tracking, so the name is in
  the first screen.
- About story drawing: `profile_svg()` now also emits a narrow-screen version (twice the vertical
  scale, heavier strokes and markers) shown below 700 px.
- Result: no overflow, clipped content, text under 12 px, overlaps, small tap targets or console
  errors on any page at any of the ten widths; reduced motion and no-JS show all content.

## 4. Functional now

Navigation (desktop and mobile; Escape closes, focus moves into the menu and back, the
page behind is `inert`). Logo animation and scroll stage. Scroll reveals. Sticky expertise
image. Service deep links such as `services.html#biofouling`.
Clickable email and phone. Contact form validation. Staging and production SEO switch.

## 5. Needs configuration before launch

1. **Production build**: `SITE_ENV=production SITE_URL=<confirmed hostname>`. This adds
   canonical and `og:url`, absolute `og:image`, an indexable `robots.txt` and `sitemap.xml`.
   The committed files are a staging build (`noindex`, `Disallow: /`, no sitemap).
2. **Contact form service** (section 6). Until then the form opens the visitor's email app
   and says so.
3. **Photography and headshot** (client checklist).

## 6. Contact form

- **Now (`FORM_ENDPOINT` empty):** submit validates the fields, then opens a pre-filled
  email to marcie@topographyllc.com in the visitor's mail app. The button reads "Continue in
  your email app", and a note under it says exactly that. Nothing is sent by the website and
  nothing is stored. Without JS the form is hidden and a direct email and phone fallback is
  shown.
- **When a service is approved:** rebuild with `FORM_ENDPOINT=<url>`. The form then POSTs
  `FormData` with `Accept: application/json` and shows a loading state ("Sending…"),
  success and error messages (the error message includes the direct email). A honeypot
  field (`_gotcha`, Formspree's convention) is included. Formspree also offers reCAPTCHA
  or hCaptcha in its dashboard if spam becomes a problem.
- Test before launch: a real submission reaches Marcie's inbox, the success message shows,
  an error shows when offline, and the spam filtering works.
- Fields: full name, company (optional), email, area of interest, message. Nothing else
  is collected.

## 7. Hosting and domain

`site/` is the publish directory as-is. There is no build step on the host; the HTML is
committed.

### Staging (Vercel, matching other Nablement projects)

1. Import the GitHub repo in Vercel. `vercel.json` sets output `site`, no build, no
   install, `cleanUrls: false` (so `about.html` links don't redirect).
2. The preview URL (`*.vercel.app`) is the staging site. The committed staging build
   already sends `noindex` and `Disallow: /`. Vercel also adds `X-Robots-Tag: noindex` on
   preview deployments.
3. Optionally turn on Vercel Deployment Protection (password) for previews.

**Netlify alternative:** publish directory `site`, build command empty. Put the headers
from `vercel.json` in a `netlify.toml` `[[headers]]` block.

### Production domain (only after ownership and DNS provider are confirmed)

1. Rebuild with `SITE_ENV=production SITE_URL=https://<chosen hostname>` and commit.
2. In the host's dashboard, add both `topographyllc.com` and `www.topographyllc.com`, and
   set one as primary. **Recommendation: `www` primary, apex redirects to it (308).**
   The hostname must match `SITE_URL`.
3. At the **existing** DNS provider, add only the records the host shows. For Vercel these
   have typically been `A @ 76.76.21.21` and `CNAME www cname.vercel-dns.com`; use the
   exact values shown in the dashboard at the time.
   - **Do not move nameservers to the host and do not delete or edit existing records.**
     Marcie's email runs on this domain: keep every `MX`, `TXT` (SPF, domain
     verification), DKIM (`CNAME`/`TXT` under `_domainkey`), DMARC (`_dmarc`) and any
     autodiscover or SRV records exactly as they are.
   - If an old `A`/`CNAME` for `@` or `www` points at a parking page, replace only that
     record.
   - Screenshot the full DNS zone before touching anything.
4. HTTPS: the host provisions the certificate automatically once DNS resolves (minutes to
   a few hours).
5. Verify:
   - both hostnames load over HTTPS and the non-primary one redirects;
   - `/robots.txt` allows crawling and `/sitemap.xml` lists the four pages on the right
     host;
   - view the source: canonical URLs use the final host and there is no `noindex`;
   - email to and from marcie@topographyllc.com still works (send a test both ways after
     the DNS change);
   - submit the sitemap in Google Search Console (needs a DNS TXT verification record:
     add it, don't replace anything).

### Recurring costs to confirm (check current pricing before committing)

- **Vercel**: the free Hobby plan is for non-commercial use. A business site should be on
  Pro (historically about $20 per member per month). Netlify's free tier permits
  commercial sites.
- **Formspree** (if chosen): has a free tier with a monthly submission cap; paid plans
  start at roughly $10 per month.
- **Domain renewal**: already owned by the client (registrar to be confirmed).
- **Stock photography**, if purchased.

## 8. Testing performed (25 November 2026)

Chrome 158 (headless, through Playwright), local server.

- Automated checks of all four pages at 375, 390, 768, 1024, 1280, 1440 and 1920 px:
  0 px horizontal overflow, no off-screen content, no text under 12 px and no console
  errors at any width. Full-page screenshots were reviewed visually at 375, 768 and
  1440 px, and the homepage hero at 1024 and 1920 px.
- Console and network: no errors or failed requests on any page.
- Logo: mid-animation and final frames captured. After the animation, the DOM is restored
  (no leftover clip paths or strokes) and the result is pixel-identical to the approved
  SVG.
- Accordion: deep link opens the right item; click and Enter toggle it; closed panels are
  `visibility: hidden` (not focusable).
- Mobile menu: opens, moves focus to the first link, makes the page `inert`, Escape closes
  and returns focus.
- Form: empty submit flags name, email and message, focuses the first field and announces
  a status message; a valid submit triggers the email hand-off and its status message.
  `endpoint` mode is **not tested** because no endpoint exists.
- JavaScript disabled: all content visible, accordion panels open, static logo, form
  replaced by the direct-contact note.
- Reduced motion: static logo, no reveals.
- HTML: all four pages pass `html-validate` (recommended rules, minus stylistic ones).
  No broken internal links, anchors or asset references.
- Lighthouse 12.2 (simulated throttling):

| Page | Mobile perf | Desktop perf | A11y | Best practices | SEO (production build) |
| --- | --- | --- | --- | --- | --- |
| Home | 88 | 99 | 100 | 100 | 100 |
| Services | 95 | 100 | 100 | 100 | 100 |
| About | 98 | 100 | 100 | 100 | 100 |
| Contact | 99 | 100 | 100 | 100 | 100 |

  Mobile numbers were measured with gzip but with an extra local `.html` → clean-URL
  redirect (about 750 ms) that `vercel.json` avoids. Staging builds score SEO 66 by
  design (`noindex`).

**Not tested:** Safari, Firefox, Edge, real iOS and Android devices, screen readers
(VoiceOver, NVDA), the form endpoint, and the deployed host's headers. Test these on the
staging URL before launch.

## 9. Security and confidential material

- No credentials, API keys or external scripts anywhere. Fonts are self-hosted, so there
  are no third-party requests at all.
- `content/` (client questionnaire with the mailing address, the bio .docx with the
  original headshot, the logo zip) is **not deployed**, because only `site/` is published.
  It **is tracked in Git** in this private repo, though. Recommended:
  1. Move these files to the shared Nablement drive and add `content/` to `.gitignore`
     going forward.
  2. They also remain in Git history (commit `6e00400`). If the repo could ever become
     public or be shared outside Nablement, purge them with `git filter-repo` and
     force-push. That rewrites history, so get approval and coordinate with anyone who
     has cloned the repo. Not done here.

## 10. Known limitations and open items

- Headshot is a 550 × 366 px crop from the bio document: soft on high-density screens.
- The nine stock photos came with the preliminary draft; their source and licence are
  undocumented. Biofouling uses a crop of `reef.jpg` without the divers; there is no
  ship-hull or onboard-operations photo yet.
- Unused in the current design but still in `site/`: `cliffs-mist`, `forest-lake`, the
  full `reef.jpg` (and their WebP files), and `contours-footer.svg`.
  Remove them before launch if they aren't chosen, to keep the deploy lean.
- "EPA Vessel General Permit" is listed because the client names it as a core regulation.
  No statement is made about its current status or its transition under the Vessel
  Incidental Discharge Act. Marcie should confirm the wording.
- `og:image` is the logo PNG; a 1200 × 630 social card would look better.
- CSS and JS are not minified: 31 KB and 15 KB uncompressed, small enough to leave.

"""Assemble the static pages for Topography Consulting LLC.

Usage (from the repo root):
    python3 tools/build.py site                                   # staging (default)
    SITE_ENV=production SITE_URL=https://www.topographyllc.com python3 tools/build.py site

Staging builds (the default) emit `noindex`, a robots.txt that disallows all
crawling, no canonical URLs and no sitemap, so a preview URL never competes
with the real site in search results. Production builds require SITE_URL and
emit canonical/Open Graph URLs, an indexable robots.txt and sitemap.xml.

FORM_ENDPOINT: leave empty until a form service (e.g. Formspree) has been
approved, configured and tested. While empty, the contact form composes an
email in the visitor's mail app and says so; it never claims to send anything.
"""
import glob, json, os, re, sys

SITE = sys.argv[1] if len(sys.argv) > 1 else "site"
ENV = os.environ.get("SITE_ENV", "staging").strip().lower()
URL = os.environ.get("SITE_URL", "").strip().rstrip("/")
FORM_ENDPOINT = os.environ.get("FORM_ENDPOINT", "").strip()
if ENV not in ("staging", "production"):
    sys.exit("SITE_ENV must be 'staging' or 'production'")
if ENV == "production" and not URL.startswith("https://"):
    sys.exit("Production builds need SITE_URL, e.g. SITE_URL=https://www.topographyllc.com")
PROD = ENV == "production"

EMAIL = "marcie@topographyllc.com"
PHONE_DISPLAY = "+1 805-331-0740"
PHONE_HREF = "+18053310740"
YEAR = 2026

ARROW = ('<svg class="i-arrow" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" '
         'stroke-width="1.5" aria-hidden="true" focusable="false"><path d="M4 12h15M13 6l6 6-6 6"/></svg>')


# ---------------------------------------------------------------------------
# Images: <picture> with WebP srcset + original JPEG fallback
# ---------------------------------------------------------------------------
def _dims(name):
    with open(os.path.join(SITE, "assets/img", name + ".jpg"), "rb") as f:
        data = f.read()
    i = 2
    while i < len(data):
        if data[i] != 0xFF: i += 1; continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            h = int.from_bytes(data[i + 5:i + 7], "big"); w = int.from_bytes(data[i + 7:i + 9], "big")
            return w, h
        i += 2 + int.from_bytes(data[i + 2:i + 4], "big")
    raise ValueError(name)


def pic(name, alt, sizes, cls="", eager=False, pos=None, early=False):
    w, h = _dims(name)
    widths = sorted(int(re.search(r"-(\d+)\.webp$", p).group(1))
                    for p in glob.glob(os.path.join(SITE, "assets/img/opt", name + "-*.webp")))
    srcset = ", ".join(f"assets/img/opt/{name}-{x}.webp {x}w" for x in widths)
    # eager: above-the-fold (high priority). early: fetched right away but at low
    # priority, for images that must be ready before they are shown (crossfades).
    load = ('fetchpriority="high" decoding="async"' if eager else
            'fetchpriority="low" decoding="async"' if early else 'loading="lazy" decoding="async"')
    style = f' style="object-position:{pos}"' if pos else ""
    c = f' class="{cls}"' if cls else ""
    return (f'<picture><source type="image/webp" srcset="{srcset}" sizes="{sizes}">'
            f'<img{c} src="assets/img/{name}.jpg" alt="{alt}" width="{w}" height="{h}" {load}{style}></picture>')


# ---------------------------------------------------------------------------
# Logo: split the approved vector into its drawn elements (no geometry change)
# ---------------------------------------------------------------------------
LOGO = open(os.path.join(SITE, "assets/logo/Topography-Logo-White-Knockout.svg")).read()
LOGO_VIEWBOX = re.search(r'viewBox="([^"]+)"', LOGO).group(1)
_icon_d, _word_d = re.findall(r' d="([^"]+)"', LOGO)
_subs = [s.strip() for s in re.split(r"(?=M)", _icon_d) if s.strip()]
assert len(_subs) == 20, "Logo structure changed: re-check the subpath grouping below"

# Subpath indices, in drawing order of the approved file. Holes stay with the
# shape they cut (compass 11 + 12-16, bottom wave 0 + 1) so even-odd fill
# renders exactly as the original.
GROUPS = [
    ("waves",     [[0, 1], [2], [3]]),
    ("mountains", [[4], [5], [8]]),
    ("summit",    [[9], [10]]),
    ("compass",   [[11, 12, 13, 14, 15, 16]]),
    ("ring",      [[17], [18], [7], [6], [19]]),
]
_used = sorted(i for _, parts in GROUPS for p in parts for i in p)
assert _used == list(range(20)), "every logo subpath must be used exactly once"


def mark_svg():
    groups = []
    for name, parts in GROUPS:
        paths = "".join(f'<path d="{" ".join(_subs[i] for i in p)}"/>' for p in parts)
        groups.append(f'<g class="mark__g" data-g="{name}">{paths}</g>')
    # The route: a thin line through the centre of the emblem, from the sea to
    # the north point. Hidden unless the animation runs.
    route = ('<path class="mark__route" d="M512.5 648 C 505 606 520 566 512.5 528 S 505 456 512.5 418 '
             'S 520 330 512.5 268" pathLength="1"/>')
    return (f'<svg class="mark" viewBox="{LOGO_VIEWBOX}" role="img" aria-labelledby="mark-title" data-mark data-anim="pending">'
            f'<title id="mark-title">Topography Consulting LLC</title>'
            f'<g class="mark__art" fill="#FFFFFF" fill-rule="evenodd">{"".join(groups)}</g>'
            f'{route}'
            f'<g class="mark__word" fill="#FFFFFF" fill-rule="evenodd"><path d="{_word_d}"/></g></svg>')


def write_lockups():
    """Horizontal header lockup built from the approved emblem and wordmark
    vectors (same paths, placed side by side). Flagged for client approval."""
    s = 170 / 474.6
    word_w, word_h = 848.4 - 176.0, 801.2 - 676.0
    gap = 44
    vw = round(170 + gap + word_w, 1)
    for variant, icon_fill, word_fill, defs in [
        ("White", "#FFFFFF", "#FFFFFF", ""),
        ("Color", "url(#g)", "#0A3F68",
         '<defs><linearGradient id="g" gradientUnits="userSpaceOnUse" x1="0" y1="232" x2="0" y2="549">'
         '<stop offset="0" stop-color="#215A39"/><stop offset="0.45" stop-color="#1C5246"/>'
         '<stop offset="1" stop-color="#094368"/></linearGradient></defs>'),
    ]:
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vw} 170">{defs}'
               f'<g transform="scale({s:.5f}) translate(-270.9 -189.4)"><path fill="{icon_fill}" fill-rule="evenodd" d="{_icon_d}"/></g>'
               f'<g transform="translate({170 + gap - 176.0:.1f} {(170 - word_h) / 2 - 676.0:.1f})"><path fill="{word_fill}" fill-rule="evenodd" d="{_word_d}"/></g></svg>')
        open(os.path.join(SITE, f"assets/logo/Topography-Lockup-Horizontal-{variant}.svg"), "w").write(svg)
    return vw


LOCKUP_W = write_lockups()


# ---------------------------------------------------------------------------
# Shared page parts
# ---------------------------------------------------------------------------
def head(title, desc, path, extra="", preload=""):
    if PROD:
        abs_url = f"{URL}/{path}"
        seo = (f'<link rel="canonical" href="{abs_url}">\n<meta property="og:url" content="{abs_url}">\n'
               f'<meta property="og:image" content="{URL}/assets/logo/og-logo.png">\n')
    else:
        seo = ('<meta name="robots" content="noindex, nofollow">\n'
               '<meta property="og:image" content="assets/logo/og-logo.png">\n')
    return f'''<!doctype html>
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
{seo}<meta name="theme-color" content="#0E2836">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Topography Consulting LLC">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="icon" href="favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="preload" href="assets/fonts/marcellus-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin>
{preload}<link rel="stylesheet" href="assets/css/styles.css">
<script>document.documentElement.classList.replace("no-js","js");document.documentElement.classList.add("enter")</script>
{extra}
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
'''


def header(active):
    def item(href, label, key):
        cur = ' aria-current="page"' if key == active else ""
        return f'<li><a href="{href}"{cur}>{label}</a></li>'
    cur_contact = ' aria-current="page"' if active == "contact" else ""
    return f'''<header class="site-header" data-header>
  <div class="wrap site-header__inner">
    <a class="brand" href="index.html" aria-label="Topography Consulting LLC, home">
      <img src="assets/logo/Topography-Lockup-Horizontal-White.svg" alt="" width="{LOCKUP_W:.0f}" height="170">
    </a>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">
      <span class="visually-hidden">Menu</span><i aria-hidden="true"></i><i aria-hidden="true"></i>
    </button>
    <nav class="nav" id="site-nav" aria-label="Primary">
      <ul>
        {item("index.html", "Home", "home")}
        {item("services.html", "Services", "services")}
        {item("about.html", "About", "about")}
      </ul>
      <a class="btn btn--line nav__cta" href="contact.html"{cur_contact}>Contact</a>
    </nav>
  </div>
</header>
'''


def topo(kind, cls=""):
    """Static contour signature drawn as a CSS mask (closing band and footer only)."""
    return f'<div class="topo topo--{kind}{(" " + cls) if cls else ""}" aria-hidden="true"><i class="glow" data-fade aria-hidden="true"></i></div><i class="fade" data-fade aria-hidden="true"></i>'




def svc_close():
    """Services only: a compact conclusion on the shared closing surface."""
    return f'''<section class="svc-close" aria-labelledby="svc-close-title">
  <div class="wrap g12">
    <h2 class="d2 svc-close__title reveal" id="svc-close-title">Find the right approach for your operations.</h2>
    <div class="svc-close__side reveal">
      <p>Quality service with honesty and integrity, in the most efficient and cost-effective manner.</p>
      <a class="btn btn--outline" href="contact.html">Contact Topography {ARROW}</a>
    </div>
  </div>
</section>
'''


# ---------------------------------------------------------------------------
# Home closing band: the approved contour artwork, inlined and split into its
# individual contour lines so they can draw in as the visitor scrolls. Lines
# are ordered outward from the summit, so the pattern emerges from the centre.
# ---------------------------------------------------------------------------
def emerging_contours():
    src = open(os.path.join(SITE, "assets/img/contours-peak.svg")).read()
    lines = []
    for width, d in re.findall(r'<path stroke-width="([^"]+)" d="([^"]+)"', src):
        for sub in re.split(r"(?=M)", d):
            sub = sub.strip()
            if not sub:
                continue
            nums = [float(n) for n in re.findall(r"-?\d+(?:\.\d+)?", sub)]
            xs, ys = nums[0::2], nums[1::2]
            cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
            dist = ((cx - 470) ** 2 + (cy - 400) ** 2) ** .5
            lines.append((dist, width, sub))
    lines.sort()
    far = lines[-1][0] or 1
    paths = "".join(f'<path d="{d}" stroke-width="{w}" pathLength="1" style="--o:{dist / far:.3f}"/>' for dist, w, d in lines)
    return (f'<div class="emerge" aria-hidden="true" data-emerge><svg viewBox="0 0 800 800" preserveAspectRatio="xMidYMid slice" '
            f'fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" focusable="false">{paths}</svg></div>')


def footer(lead=False):
    """Site footer. On the home page (lead=True) it opens with the closing invitation and the
    contour lines that emerge with scroll, so the end of the page is one composition."""
    lead_html = f'''{FAR_END}
  <div class="wrap g12 site-footer__lead" data-emerge-root>
    <h2 class="site-footer__title reveal"><span>Independent expertise.</span> <span>Global perspective.</span></h2>
    <div class="site-footer__invite">
      <img class="site-footer__mark" src="assets/logo/Topography-Logo-White-Knockout.svg" alt="Topography Consulting LLC" width="168" height="146" loading="lazy" data-end-mark>
      <p class="reveal"><a class="arrow-link" href="contact.html"><span>Work with Topography</span>{ARROW}</a></p>
    </div>
  </div>'''
    return f'''<footer class="site-footer{' site-footer--home' if lead else ''}">
  {lead_html if lead else topo("band", "site-footer__topo")}
  <div class="wrap g12 site-footer__top">
    <div class="site-footer__brand">
      {'' if lead else '<img src="assets/logo/Topography-Logo-White-Knockout.svg" alt="Topography Consulting LLC" width="152" height="132" loading="lazy">'}
      <p>Environmental Compliance Solutions</p>
    </div>
    <nav class="site-footer__nav" aria-label="Footer">
      <p class="site-footer__h">Pages</p>
      <ul>
        <li><a href="index.html">Home</a></li>
        <li><a href="services.html">Services</a></li>
        <li><a href="about.html">About</a></li>
        <li><a href="contact.html">Contact</a></li>
      </ul>
    </nav>
    <div class="site-footer__contact">
      <p class="site-footer__h">Contact</p>
      <a href="mailto:{EMAIL}">{EMAIL}</a>
      <a href="tel:{PHONE_HREF}">{PHONE_DISPLAY}</a>
    </div>
    <div class="site-footer__place">
      <p class="site-footer__h">Based in</p>
      <p>Sedona, Arizona<br>Serving clients globally</p>
    </div>
  </div>
  <div class="wrap site-footer__base">
    <p>&copy; <span data-year>{YEAR}</span> Topography Consulting LLC</p>
    <p><a href="credits.html">Photography credits</a></p>
  </div>
</footer>
<script src="assets/js/main.js" defer></script>
</body>
</html>
'''


# ---------------------------------------------------------------------------
# About: a cross-section from the mountains to the sea floor, drawn once as it
# comes into view. Smooth curve through hand-placed points (Catmull-Rom).
# ---------------------------------------------------------------------------
def _smooth(pts):
    d = f"M{pts[0][0]} {pts[0][1]}"
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i else pts[i]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[i + 2] if i + 2 < len(pts) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]} {p2[1]}"
    return d


def profile_svg():
    """Mountains, coast and sea floor. The three features sit at x = 200, 600 and 1000 of 1200, the
    centres of the three four-column spans below, so each survey marker and leader line drops onto
    its own column. The line draws left to right; markers and columns follow in sequence (CSS)."""
    land = [(0, 106), (60, 80), (115, 94), (200, 30), (252, 66), (300, 50), (362, 92), (424, 84), (486, 106),
            (546, 116), (600, 122), (652, 128), (712, 140), (782, 154), (850, 150), (922, 180), (1000, 208),
            (1052, 200), (1104, 174), (1152, 164), (1200, 168)]
    echo1 = [(x, y + 12) for x, y in land]
    echo2 = [(x, y + 24) for x, y in land]
    feats = [(200, 30), (600, 122), (1000, 208)]
    # profile__lit and profile__halo stay invisible unless the pinned scroll story is running (CSS, JS)
    marks = "".join(f'<g class="profile__mark" style="--k:{k}" data-story-mark data-x="{x}"><line x1="{x}" y1="{y + 10}" x2="{x}" y2="300"/>'
                    f'<circle cx="{x}" cy="{y}" r="4.5"/><circle class="profile__lit" cx="{x}" cy="{y}" r="4.5"/>'
                    f'<circle class="profile__halo" cx="{x}" cy="{y}" r="12"/></g>' for k, (x, y) in enumerate(feats))
    cols = [
        ("Mountains", "Where the peaks and valleys lie, and how steep the climb will be."),
        ("Coast", "Where the coastline offers a safe haven."),
        ("Sea floor", "How deep the water runs, beneath the peaks and valleys of the waves."),
    ]
    feat_html = "".join(f'<div class="profile__feat" style="--k:{k}" data-story-feat><h3>{h}</h3><p>{d}</p></div>' for k, (h, d) in enumerate(cols))
    # Narrow screens: the same cross-section with twice the vertical scale and strokes and markers
    # sized for a ~300 px wide drawing, so it stays legible instead of shrinking to a faint strip.
    nar = [(x, y * 2 + 20) for x, y in land]
    n1 = [(x, y + 26) for x, y in nar]
    n2 = [(x, y + 52) for x, y in nar]
    nmarks = "".join(f'<g class="profile__mark" style="--k:{k}"><circle cx="{x}" cy="{y * 2 + 20}" r="14"/></g>' for k, (x, y) in enumerate(feats))
    return f'''<figure class="profile draw">
      <svg class="profile__svg profile__svg--wide" viewBox="0 0 1200 300" fill="none" stroke-linecap="round" focusable="false" aria-hidden="true">
        <path class="profile__sea" d="M600 122 H1200"/>
        <path class="profile__echo" d="{_smooth(echo2)}" pathLength="1"/>
        <path class="profile__echo" d="{_smooth(echo1)}" pathLength="1"/>
        <path class="profile__line" d="{_smooth(land)}" pathLength="1" data-story-line/>
        <path class="profile__lead" d="{_smooth(land)}" pathLength="1" data-story-lead/>
        {marks}
        <circle class="profile__head" cx="0" cy="0" r="3.5" data-story-head/>
      </svg>
      <svg class="profile__svg profile__svg--narrow" viewBox="0 0 1200 560" fill="none" stroke-linecap="round" focusable="false" aria-hidden="true">
        <path class="profile__sea" d="M600 264 H1200"/>
        <path class="profile__echo" d="{_smooth(n2)}" pathLength="1"/>
        <path class="profile__echo" d="{_smooth(n1)}" pathLength="1"/>
        <path class="profile__line" d="{_smooth(nar)}" pathLength="1"/>
        {nmarks}
      </svg>
      <figcaption class="g12 profile__feats">{feat_html}</figcaption>
    </figure>'''


def jsonld():
    data = {
        "@context": "https://schema.org", "@type": "ProfessionalService",
        "name": "Topography Consulting LLC", "slogan": "Environmental Compliance Solutions",
        "email": EMAIL, "telephone": "+1-805-331-0740",
        "address": {"@type": "PostalAddress", "addressLocality": "Sedona", "addressRegion": "AZ", "addressCountry": "US"},
        "areaServed": "Worldwide",
        "founder": {"@type": "Person", "name": "Marcie M. Merksamer"},
        "knowsAbout": ["Maritime environmental compliance", "Ballast water management",
                       "IMO Ballast Water Management Convention", "US Coast Guard ballast water regulations",
                       "EPA Vessel General Permit", "Biofouling management", "Hull biofouling",
                       "Aquatic invasive species", "Marine biosecurity"],
    }
    if PROD:
        data["url"] = URL + "/"
        data["logo"] = URL + "/assets/logo/og-logo.png"
    return '<script type="application/ld+json">' + json.dumps(data, separators=(",", ":")) + "</script>"


# ---------------------------------------------------------------------------
# Photography. No editorial photograph appears on more than one page.
#   home      fjord-tip (hero), cargo-ship-aerial, hull-drydock-barge,
#             container-port-aerial, arctic-container-ship (expertise),
#             cargo-ship-panorama (band)
#   services  pier-aerial (opening), ballast-discharge, hull-inspection,
#             harbour-dusk (band), bulk-carrier-bridge
#   about     marcie-merksamer (portrait)
# Licensed photographs (Wikimedia Commons); listed on credits.html:
# (file, original title, author, licence, source page)
# ---------------------------------------------------------------------------
CREDITS = [
    ('fjord-tip', 'Tip of the fjord-Abstract.jpg', 'Marius Valen', 'CC BY-SA 4.0', 'https://commons.wikimedia.org/wiki/File:Tip_of_the_fjord-Abstract.jpg'),
    ('cargo-ship-aerial', 'Aerial photograph of a cargo ship.jpg', 'Wilfredor', 'CC BY-SA 3.0', 'https://commons.wikimedia.org/wiki/File:Aerial_photograph_of_a_cargo_ship.jpg'),
    ('hull-drydock-barge', 'Tank Barge GM 11105 in Dry Dock.jpg', 'GuavaTrain', 'CC0', 'https://commons.wikimedia.org/wiki/File:Tank_Barge_GM_11105_in_Dry_Dock.jpg'),
    ('container-port-aerial', 'MAERSK HANOI Container Ship (Port Koper SIKOP, 2023).jpg', 'Petar Milošević', 'CC BY-SA 4.0', 'https://commons.wikimedia.org/wiki/File:MAERSK_HANOI_Container_Ship_(Port_Koper_SIKOP,_2023).jpg'),
    ('arctic-container-ship', '2017-09-25 01 NUKA ARCTICA - IMO 9100231 - Sikuki Nuuk, Greenland.jpg', 'Gordon Leggett', 'CC BY 4.0', 'https://commons.wikimedia.org/wiki/File:2017-09-25_01_NUKA_ARCTICA_-_IMO_9100231_-_Sikuki_Nuuk,_Greenland.jpg'),
    ('cargo-ship-panorama', '2023-05-18 01 NCL IKORNNES – IMO 9347798.jpg', 'Gordon Leggett', 'CC BY-SA 4.0', 'https://commons.wikimedia.org/wiki/File:2023-05-18_01_NCL_IKORNNES_%E2%80%93_IMO_9347798.jpg'),
    ('pier-aerial', 'Construction of deepwater pier number 38 (5).jpg', 'IvanStudenov', 'CC BY-SA 4.0', 'https://commons.wikimedia.org/wiki/File:Construction_of_deepwater_pier_number_38_(5).jpg'),
    ('ballast-discharge', 'Tugboat Boss discharging ballast water before departure.jpg', 'W.carter', 'CC0', 'https://commons.wikimedia.org/wiki/File:Tugboat_Boss_discharging_ballast_water_before_departure.jpg'),
    ('hull-inspection', 'Inspection du sondeur sous la coque de la Thalassa dans le port de Brest (Ifremer 00567-67907 - 24981).jpg', 'Olivier Dugornay (Ifremer)', 'CC BY 4.0', 'https://commons.wikimedia.org/wiki/File:Inspection_du_sondeur_sous_la_coque_de_la_Thalassa_dans_le_port_de_Brest_(Ifremer_00567-67907_-_24981).jpg'),
    ('harbour-dusk', 'Sète Harbour Sunset 04.jpg', 'Christian Ferrer', 'CC BY 4.0', 'https://commons.wikimedia.org/wiki/File:S%C3%A8te_Harbour_Sunset_04.jpg'),
    ('bulk-carrier-bridge', 'Bufflehead-Tacony-MT.jpg', 'Chuck Homler, Focus On Wildlife', 'CC BY-SA 4.0', 'https://commons.wikimedia.org/wiki/File:Bufflehead-Tacony-MT.jpg'),
]
LICENCE_URL = {
    "CC BY-SA 4.0": "https://creativecommons.org/licenses/by-sa/4.0/",
    "CC BY-SA 3.0": "https://creativecommons.org/licenses/by-sa/3.0/",
    "CC BY 4.0": "https://creativecommons.org/licenses/by/4.0/",
    "CC0": "https://creativecommons.org/publicdomain/zero/1.0/",
}


# =====================================================================
# HOME
# =====================================================================
EXPERTISE = [
    ("ballast-water", "Ballast Water Management", "cargo-ship-aerial", "50% 40%",
     "A cargo ship under way on open water, seen from above",
     "IMO Convention, US Coast Guard and EPA requirements, from management plans to day-to-day compliance."),
    ("biofouling", "Biofouling Management", "hull-drydock-barge", "40% 55%",
     "A weathered hull in dry dock",
     "Involved in developing international biofouling management regulations, and in preparing ships to meet them."),
    ("programs", "Compliance Programs", "arctic-container-ship", "50% 55%",
     "A container ship working cargo beneath snow-covered mountains",
     "Programs, training and monitoring for ships, managed from scope to completion."),
    ("approvals", "System Approvals", "container-port-aerial", "55% 50%",
     "A container ship alongside a port terminal, seen from above",
     "Approval support for ballast water management systems, including chemical-based systems."),
]

exp_articles = "".join(f'''
      <article class="exp__item" data-exp="{i}">
        <div class="exp__thumb photo">{pic(img, alt, "(min-width: 1000px) 1px, 100vw", pos=pos)}</div>
        <h3 class="exp__title">{title}</h3>
        <p class="exp__text">{text}</p>
        <a class="link" href="services.html#{key}">Learn more {ARROW}</a>
      </article>''' for i, (key, title, img, pos, alt, text) in enumerate(EXPERTISE))
exp_media = "".join(f'''
          <div class="exp__img{' is-active' if i == 0 else ''}" data-exp-img="{i}">{pic(img, "", "(min-width: 1000px) 56vw, 1px", pos=pos, early=True)}</div>'''
                    for i, (key, title, img, pos, alt, text) in enumerate(EXPERTISE))
exp_ticks = "".join(f'<li class="{"is-active" if i == 0 else ""}" data-exp-tick="{i}"></li>' for i in range(len(EXPERTISE)))

FRAMEWORKS = ["International Maritime Organization (IMO)", "IMO Ballast Water Management Convention",
              "United States Coast Guard (USCG)", "US Environmental Protection Agency (EPA)",
              "EPA Vessel General Permit", "National and regional authorities", "Classification societies"]
FRAMEWORK_GROUPS = [
    ("International", FRAMEWORKS[0:2]),
    ("United States", FRAMEWORKS[2:5]),
    ("National, regional and class", ["National and regional authorities", "Ship classification societies"]),
]

# What clients get: her four points from the questionnaire, in her words.
WHY = [
    ("Experience", "26 years in ballast water management",
     "From onboard service technician to global maritime regulatory expert."),
    ("Regulation", "A participant at the IMO",
     "Marcie participates at the International Maritime Organization and stays abreast of global regulatory developments in biosecurity."),
    ("Network", "Global connections",
     "Across the regulatory and scientific communities, with a global network of service providers."),
    ("Service", "Honesty and integrity",
     "Quality service that supports clients in the most efficient and cost-effective manner."),
]
why_items = "".join(f'''
      <li class="why__row g12 reveal"><p class="kicker why__label">{l}</p><h3 class="why__title">{t}</h3><p class="why__text">{d}</p></li>''' for l, t, d in WHY)

# The hero's ring field carried down the page (placed and grown by main.js).
# Around the cursor the contour lines either clear (FADE, the default) or brighten (GLOW); both follow the
# cursor in main.js and CSS shows one of them (html[data-cursor="glow"] selects the second).
FADE = '<i class="fade" data-fade aria-hidden="true"></i>'
GLOW = '<i class="glow" data-fade aria-hidden="true"></i>'
FAR = f'<div class="far" data-far aria-hidden="true"><div class="far__art">{GLOW}</div>{FADE}<div class="far__cover"></div></div>'
# Home footer: the rings close back into the logo above the closing invitation.
FAR_END = (f'<div class="far far--end" data-far-end aria-hidden="true"><div class="far__art">{GLOW}</div><div class="far__cover"></div>'
           f'<div class="far__front"></div>{FADE}<i class="far__port"></i></div>')

home = head("Topography Consulting | Maritime Environmental Compliance",
            "Ballast water management, biofouling management and maritime environmental compliance consulting. IMO, USCG and EPA expertise from an independent consultant with 26 years in the field.",
            "", extra=jsonld(),
            preload='<link rel="preload" as="image" type="image/webp" href="assets/img/opt/fjord-tip-1200.webp" imagesrcset="assets/img/opt/fjord-tip-640.webp 640w, assets/img/opt/fjord-tip-1200.webp 1200w, assets/img/opt/fjord-tip-2000.webp 2000w" imagesizes="100vw" fetchpriority="high">\n'
            ) + header("home") + f'''
<main id="main">
<section class="hero on-dark" data-hero>
  <div class="hero__media">{pic("fjord-tip", "", "100vw", eager=True, pos="60% 50%")}</div>
  <div class="hero__grain" aria-hidden="true"></div>
  <div class="hero__field" aria-hidden="true"><div class="hero__rings" data-rings></div></div>
  <div class="wrap hero__grid">
    <div class="hero__copy">
      <p class="kicker hero__tagline">Environmental Compliance Solutions</p>
      <h1 class="hero__title"><span class="l">Expertise beyond</span> <span class="l">the surface.</span></h1>
      <div class="hero__foot">
        <p class="hero__lede">Independent consulting in maritime environmental compliance, specializing in ballast water management, biofouling and marine biosecurity.</p>
        <div class="actions">
          <a class="btn" href="services.html">Explore services {ARROW}</a>
          <a class="link link--arrow" href="contact.html">Get in touch {ARROW}</a>
        </div>
      </div>
    </div>
    <div class="hero__mark">{mark_svg()}</div>
  </div>
  <div class="hero__legend">
    <ul class="wrap">
      <li>26 Years in Ballast Water Management</li>
      <li>Participates at the International Maritime Organization</li>
      <li>In-Depth Knowledge of Chemical-Based Systems</li>
      <li>A Global Network of Service Providers</li>
    </ul>
  </div>
</section>

<section class="intro section bg-ivory has-far" aria-label="Introduction">
  {FAR}
  <div class="intro__field" aria-hidden="true"><div class="intro__rings" data-rings-intro></div></div>
  <div class="wrap">
    <p class="kicker reveal">Topography Consulting LLC</p>
    <p class="statement reveal">A specialized environmental compliance consultancy for the maritime industry, managing the biosecurity risks of aquatic invasive species that ships can carry around the world.</p>
    <p class="intro__sub reveal">Topography facilitates collaboration between shipowners, technology developers, equipment manufacturers, maritime service providers, and the regulatory and scientific communities.</p>
    <p class="reveal"><a class="link" href="about.html">About Topography {ARROW}</a></p>
  </div>
</section>

<section class="expertise on-dark" data-exp-root aria-labelledby="exp-title">
  <div class="wrap">
    <header class="g12 expertise__head">
      <div><p class="kicker reveal">Areas of expertise</p><h2 class="d2 reveal" id="exp-title">Ballast water and biofouling, from regulation to the ship.</h2></div>
      <p class="reveal">Ballast water management and biofouling management are Topography&rsquo;s core specializations, supported by regulatory and compliance program work.</p>
    </header>
    <div class="exp">
      <div class="exp__aside" aria-hidden="true">
        <div class="exp__media">{exp_media}
        </div>
        <ol class="exp__ticks">{exp_ticks}</ol>
      </div>
      <div class="exp__list">{exp_articles}
      </div>
    </div>
  </div>
</section>

<section class="frames section--compact bg-paper has-far" aria-labelledby="frames-title">
  {FAR}
  <div class="wrap g12">
    <div class="frames__head reveal">
      <p class="kicker">Regulatory frameworks</p>
      <h2 class="d2" id="frames-title">The requirements we work with every day.</h2>
      <p>Support for compliance with international, national and regional rules for ballast water and biofouling management on ships.</p>
    </div>
    <div class="frames__groups reveal">{"".join(f"""
      <div class="frames__group"><h3>{g}</h3><ul>{"".join(f"<li>{x}</li>" for x in items)}</ul></div>""" for g, items in FRAMEWORK_GROUPS)}
    </div>
  </div>
</section>

<section class="why on-dark has-far" aria-labelledby="why-title">
  {FAR}
  <div class="wrap">
    <header class="why__head">
      <p class="kicker reveal" id="why-title">Why Topography</p>
      <blockquote class="why__quote reveal"><p><span class="l"><span>&ldquo;We&rsquo;ve done everything from the</span></span> <span class="l"><span>boiler suit to the business&nbsp;suit.&rdquo;</span></span></p></blockquote>
      <p class="why__sig reveal"><span class="why__face photo">{pic("marcie-merksamer", "", "64px", pos="50% 20%")}</span><span class="why__name"><strong>Marcie Merksamer</strong>Founder, Topography Consulting LLC</span></p>
    </header>
    <ol class="why__rows">{why_items}
    </ol>
    <p class="why__more reveal"><a class="link" href="about.html">About Marcie {ARROW}</a></p>
  </div>
</section>

<div class="band" data-parallax aria-hidden="true">{pic("cargo-ship-panorama", "", "100vw", pos="50% 55%")}</div>

''' + "</main>\n" + footer(lead=True)


# =====================================================================
# SERVICES
# =====================================================================
SERVICE_DETAIL = [
    ("ballast-water", "Ballast Water Management",
     "Meeting IMO, US Coast Guard and EPA ballast water requirements.",
     ["IMO Ballast Water Management Convention", "US Coast Guard regulations", "EPA Vessel General Permit",
      "Management plans", "Contingency planning", "Compliance monitoring"]),
    ("biofouling", "Biofouling Management",
     "Preparing for international hull biofouling requirements as they develop.",
     ["International requirements", "Planning and strategy", "Marine biosecurity risk",
      "Links to technology, service and science communities"]),
    ("programs", "Compliance Programs",
     "Programs for ships, and the project management to put them in place.",
     ["Program development", "Training", "Compliance monitoring", "Stakeholder coordination", "Implementation support"]),
    ("approvals", "System Approvals",
     "Approval support for ballast water management systems, including chemical-based systems.",
     ["Class and administration approvals", "Aquatic toxicology", "Disinfection by-product risk assessment",
      "Dossiers and data analysis"]),
]
SVC_TEXT = {
    "ballast-water": "Support for compliance with the ballast water requirements of the International Maritime Organization, the US Coast Guard, the US Environmental Protection Agency, national and regional authorities and ship classification societies.",
    "biofouling": "Hull biofouling is the other main route by which ships carry aquatic invasive species. Topography is involved in the development of international biofouling management regulations and brings more than two decades of ballast water experience to the work.",
    "programs": "Environmental compliance programs for ships, from ballast water management plans and contingency planning to monitoring and crew training.",
    "approvals": "Approvals for ballast water management systems through classification societies and international administrations, with in-depth knowledge of chemical-based systems and the chemistry, aquatic toxicology and human health questions that come with them.",
}


def svc_list(items):
    return '<ul class="svc__list svc__list--2">' + "".join(f"<li>{x}</li>" for x in items) + "</ul>"


def svc_sections():
    (k1, t1, s1, l1), (k2, t2, s2, l2), (k3, t3, s3, l3), (k4, t4, s4, l4) = SERVICE_DETAIL
    return f'''
<section class="svc svc--split" id="{k1}" aria-labelledby="{k1}-title">
  <div class="svc__body reveal">
    <h2 class="d2 svc__title" id="{k1}-title">{t1}</h2>
    <p class="svc__lead">{s1}</p>
    <p class="svc__text">{SVC_TEXT[k1]}</p>
    {svc_list(l1)}
  </div>
  <div class="photo-wrap"><div class="photo rp">{pic("ballast-discharge", "A tugboat discharging ballast water over its side before departure", "(min-width: 1000px) 50vw, 100vw", pos="45% 60%")}</div></div>
</section>

<section class="svc svc--offset section on-dark bg-navy" id="{k2}" aria-labelledby="{k2}-title">
  <div class="wrap g12 svc__grid">
    <figure>
      <div class="photo rp">{pic("hull-inspection", "A diver inspecting equipment beneath the hull of a research vessel", "(min-width: 1000px) 56vw, 100vw", pos="50% 45%")}</div>
      <figcaption class="caption">Hull inspection beneath the research vessel Thalassa, Brest</figcaption>
    </figure>
    <div class="svc__body reveal">
      <h2 class="d2 svc__title" id="{k2}-title">{t2}</h2>
      <p class="svc__lead">{s2}</p>
      <p class="svc__text">{SVC_TEXT[k2]}</p>
      <ul class="svc__list">{"".join(f"<li>{x}</li>" for x in l2)}</ul>
    </div>
  </div>
</section>

<div class="band" data-parallax aria-hidden="true">{pic("harbour-dusk", "", "100vw", pos="50% 55%")}</div>

<section class="svc svc--text section bg-sand" id="{k3}" aria-labelledby="{k3}-title">
  <div class="wrap g12">
    <div class="svc__head reveal">
      <h2 class="d1 svc__title" id="{k3}-title">{t3}</h2>
    </div>
    <div class="svc__body reveal">
      <p class="svc__lead">{s3}</p>
      <p class="svc__text">{SVC_TEXT[k3]}</p>
      {svc_list(l3)}
    </div>
  </div>
</section>

<section class="svc svc--wide section bg-ivory" id="{k4}" aria-labelledby="{k4}-title">
  <div class="wrap g12 svc__grid">
    <div class="svc__main reveal">
      <h2 class="d2 svc__title" id="{k4}-title">{t4}</h2>
      <p class="statement">{s4}</p>
      <p class="svc__text">{SVC_TEXT[k4]}</p>
      {svc_list(l4)}
    </div>
    <figure>
      <div class="photo rp">{pic("bulk-carrier-bridge", "A bulk carrier passing through an open bascule bridge, seen from above", "(min-width: 1000px) 32vw, 100vw", pos="50% 70%")}</div>
    </figure>
  </div>
</section>'''


svc_toc = "".join(f'<li><a href="#{k}">{t} {ARROW}</a></li>' for k, t, s, _l in SERVICE_DETAIL)

services = head("Services | Ballast Water &amp; Biofouling Management Consulting",
                "Ballast water management (IMO BWM Convention, US Coast Guard, EPA Vessel General Permit), hull biofouling management, compliance programs and BWMS approvals for the maritime industry.",
                "services.html") + header("services") + f'''
<main id="main">
<section class="page-hero page-hero--split page-hero--photo on-dark" aria-labelledby="svc-title">
  <div class="page-hero__media" aria-hidden="true">{pic("pier-aerial", "", "100vw", eager=True, pos="50% 50%")}</div>
  <div class="wrap g12">
    <div class="page-hero__copy">
      <p class="kicker">Services</p>
      <h1 class="d1" id="svc-title">Ballast water, biofouling and the rules that govern them.</h1>
    </div>
    <p class="lead page-hero__aside">Consulting for shipowners, technology developers, equipment manufacturers, maritime service providers and regulatory bodies.</p>
  </div>
</section>

<section class="svc-toc section bg-ivory" aria-label="Overview">
  <div class="wrap g12">
    <div class="svc-toc__lead reveal">
      <p class="statement">Support for achieving and maintaining compliance with global ballast water and biofouling management regulations.</p>
      <p class="svc-toc__sub">Clients work directly with a specialist who participates at the International Maritime Organization.</p>
      <p class="svc-toc__sub">Every engagement is scoped to the project and billed at an hourly consulting rate. There are no fixed packages.</p>
    </div>
    <ol class="svc-toc__list reveal">{svc_toc}</ol>
  </div>
</section>
''' + svc_sections() + f'''

<div class="closing">
  {topo("peak", "closing__topo")}
<section class="svc-facts" id="regulatory" aria-label="Frameworks, clients and terms">
  <div class="wrap g12 svc-facts__inner">
    <div class="reveal">
      <h2 class="d3">Regulatory frameworks</h2>
      <ul>{"".join(f"<li>{f}</li>" for f in FRAMEWORKS)}</ul>
    </div>
    <div class="reveal">
      <h2 class="d3">Who we work with</h2>
      <ul>
        <li>Shipowners and operators</li>
        <li>Technology developers</li>
        <li>Equipment manufacturers</li>
        <li>Maritime service providers</li>
        <li>Regulatory bodies</li>
        <li>Industry associations, including BEMA</li>
      </ul>
    </div>
    <div class="reveal">
      <h2 class="d3">Terms</h2>
      <ul>
        <li>Scoped per project</li>
        <li>Hourly consulting rate</li>
        <li>No fixed packages</li>
        <li>Onboard sampling and testing referred to EnviroManagement,&nbsp;Inc.</li>
      </ul>
    </div>
  </div>
</section>
''' + svc_close() + "</div>\n</main>\n" + footer()


# =====================================================================
# ABOUT
# =====================================================================
ROLES = [
    ("Biosecurity &amp; Environmental Marine Association", "Secretary-General and co-founder, 2018",
     "BEMA is a non-profit, non-commercial and technically based association that gives equipment manufacturers and service providers in the marine biosecurity sector a unified voice. It has been granted Consultative Status with the IMO."),
    ("International Maritime Organization", "BEMA delegation",
     "Marcie represents BEMA on its delegation to the IMO and stays abreast of global regulatory developments in biosecurity."),
    ("EnviroManagement, Inc.", "Co-founder, 2002, and former Vice President",
     "An environmental services and consulting company. Topography refers clients to EnviroManagement for onboard compliance sampling and testing."),
    ("California Polytechnic State University", "B.S., Biological Sciences",
     "Concentration in Environmental Science, San Luis Obispo, California."),
]

about = head("About Marcie Merksamer | Topography Consulting",
             "Marcie M. Merksamer: environmental biologist with 26 years in aquatic invasive species and ballast water management, founder of Topography Consulting LLC and Secretary-General of BEMA.",
             "about.html") + header("about") + f'''
<main id="main">
<section class="ab-hero on-dark" aria-labelledby="about-title">
  <div class="wrap">
    <div class="g12 ab-hero__grid">
      <div class="ab-hero__field" aria-hidden="true">{GLOW}</div>{FADE}
      <div class="ab-hero__copy">
        <p class="kicker">Founder, Topography Consulting LLC</p>
        <h1 class="ab-hero__name" id="about-title"><span>Marcie</span> <span>Merksamer</span></h1>
        <p class="lead">An environmental biologist with 26 years of specialized experience in aquatic invasive species and ballast water management.</p>
      </div>
      <figure class="ab-hero__portrait">
        <div class="ab-hold" role="img" aria-label="Placeholder for a portrait of Marcie Merksamer">
          <p><strong>Headshot placeholder</strong>To be replaced with a higher-quality headshot</p>
        </div>
      </figure>
    </div>
    <ul class="g12 ab-creds">
      <li><strong>24 years</strong>Independent environmental consultant in the maritime sector</li>
      <li><strong>Secretary-General, BEMA</strong>Co-founder, and delegate to the International Maritime Organization</li>
      <li><strong>B.S., Biological Sciences</strong>California Polytechnic State University, San Luis Obispo</li>
    </ul>
  </div>
</section>

<section class="section bg-ivory" aria-labelledby="ab-bg-title">
  <div class="wrap g12">
    <div class="ab-bg__pull reveal">
      <p class="kicker" id="ab-bg-title">Professional background</p>
      <p class="statement">From onboard service technician to global maritime regulatory expert.</p>
    </div>
    <div class="ab-bg__body reveal">
      <p>Marcie has worked as an independent environmental consultant in the maritime sector for 24 years. Much of that work has involved helping clients obtain approvals for ballast water management systems through ship classification societies and international administrations.</p>
      <p>Managing those approvals has meant extensive research on aquatic toxicology for chemical-based systems, environmental and human health risk assessments of chemical disinfection by-products, complex regulatory agency interactions, and detailed dossier preparation and data analysis.</p>
      <p>She is familiar with the logistics of scientific testing of treatment systems on board ships, and with their operation, maintenance, crew interaction and crew training. She now applies her ballast water expertise to current developments in biofouling management.</p>
      <p>A primary goal in her work is to build productive working relationships between scientists, technology developers, industry and regulatory stakeholders.</p>
    </div>
  </div>
</section>

<section class="section bg-sand ab-ind" aria-labelledby="ab-ind-title">
  <div class="wrap g12">
    <h2 class="d2 ab-ind__title reveal" id="ab-ind-title">Industry involvement</h2>
    {"".join(f"""
    <div class="ab-role reveal">
      <p class="ab-role__role">{role}</p>
      <h3 class="d3">{org}</h3>
      <p class="ab-role__text">{text}</p>
    </div>""" for org, role, text in ROLES)}
  </div>
</section>

<section class="ab-story section bg-paper" aria-labelledby="ab-story-title" data-story>
  <div class="ab-story__track" data-story-track>
  <div class="ab-story__stage" data-story-stage>
  <div class="wrap">
    <header class="ab-story__intro">
      <h2 class="d1 reveal" id="ab-story-title">The story behind Topography</h2>
      <p class="reveal">The name reflects Marcie&rsquo;s passion for the Earth: from the mountains to the sea and every environment in between, a planet she wants to explore, protect and preserve for future generations.</p>
    </header>
    {profile_svg()}
  </div>
  </div>
  </div>
  <div class="wrap">
    <div class="ab-story__close g12">
      <img class="ab-story__mark reveal" src="assets/logo/Topography-Icon-Color.svg" alt="The Topography mark" width="320" height="320" loading="lazy">
      <div class="ab-story__words">
      <p class="reveal">Marcie plans her own explorations, on land and at sea, with paper maps and charts. Their lines also show that there is more than one way to reach a destination: over, under, around or through.</p>
      <p class="reveal">The compass at the center of the Topography mark is personal as well. For Marcie it is a reminder to stay aligned and true to her own ethics, passions and direction.</p>
      </div>
    </div>
  </div>
</section>

<section class="ab-close on-dark" aria-label="Working principle">
  <div class="wrap g12">
    <figure class="ab-close__quote reveal">
      <figcaption class="kicker">Working principle</figcaption>
      <blockquote><p class="statement hang">&ldquo;No problems; only solutions.&rdquo;</p></blockquote>
    </figure>
    <p class="ab-close__text reveal">Marcie prides herself on being a solution-based thinker. Each engagement begins by listening to a client&rsquo;s challenges, pinch points and needs, and then finding the path to compliance.</p>
  </div>
</section>
</main>
''' + footer()


# =====================================================================
# CONTACT
# =====================================================================
form_mode = "endpoint" if FORM_ENDPOINT else "email"
form_attrs = (f'action="{FORM_ENDPOINT}" method="POST"' if FORM_ENDPOINT else 'action="#" method="get"')
submit_label = "Send message" if FORM_ENDPOINT else "Continue in your email app"
form_note = ("" if FORM_ENDPOINT else
             f'<p class="form__note" id="form-note">This opens a pre-filled message in your email app. You can also write directly to <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>')


def field(fid, label_text, control, required=True):
    req = '<span class="field__req" aria-hidden="true">*</span>' if required else '<span class="field__opt">Optional</span>'
    return (f'<div class="field"><label for="{fid}">{label_text} {req}</label>{control}'
            f'<p class="field__error" id="{fid}-error" hidden></p></div>')


def tw_lines(*lines):
    """Every character is in the layout from the start (only its opacity changes), so the
    heading's full size is reserved and nothing shifts while it types."""
    n = 0; out = []
    for line in lines:
        chars = []
        for ch in line:
            chars.append(f'<span class="tw__c" style="--n:{n}">{"&nbsp;" if ch == " " else ch}</span>'); n += 1
        out.append('<span class="tw__line">' + "".join(chars) + '</span>')
    return " ".join(out)


contact = head("Contact | Topography Consulting LLC",
               "Contact Topography Consulting LLC about ballast water management, biofouling management and maritime environmental compliance. Based in Sedona, Arizona, serving clients globally.",
               "contact.html") + header("contact") + f'''
<main id="main">
<section class="page-hero page-hero--contact on-dark">
  {topo("peak", "contact__topo")}
  <div class="wrap g12">
    <div class="page-hero__copy">
      <p class="kicker">Contact</p>
      <h1 class="d1 tw" data-typewriter><span class="visually-hidden">Tell us about your project.</span><span class="tw__text" aria-hidden="true">{tw_lines("Tell us about", "your project.")}</span><span class="tw__cursor" aria-hidden="true"></span></h1>
      <p class="lead">Write or call directly, or send a short note below. Topography works with clients around the world.</p>
    </div>
  </div>
</section>

<section class="contact section bg-ivory">
  <div class="wrap g12">
    <div class="contact__info">
      <h2 class="contact__h">Direct</h2>
      <dl class="contact-list">
        <div><dt>Email</dt><dd><a href="mailto:{EMAIL}">{EMAIL.replace("@", "@<wbr>")}</a></dd></div>
        <div><dt>Phone</dt><dd><a href="tel:{PHONE_HREF}">{PHONE_DISPLAY}</a></dd></div>
        <div><dt>Location</dt><dd>Sedona, Arizona<span>Serving clients globally</span></dd></div>
      </dl>
    </div>
    <div class="contact__form">
      <h2 class="contact__h">Send a note</h2>
      <form class="form" {form_attrs} data-form data-mode="{form_mode}" data-email="{EMAIL}" novalidate{' aria-describedby="form-note"' if not FORM_ENDPOINT else ''}>
        <div class="form__row">
          {field("name", "Full name", '<input id="name" name="name" type="text" autocomplete="name" required aria-describedby="name-error">')}
          {field("company", "Company", '<input id="company" name="company" type="text" autocomplete="organization">', required=False)}
        </div>
        {field("email", "Email address", '<input id="email" name="email" type="email" autocomplete="email" required aria-describedby="email-error">')}
        {field("interest", "Area of interest", """<select id="interest" name="interest">
            <option>Ballast water management</option>
            <option>Biofouling management</option>
            <option>Regulatory compliance</option>
            <option>Compliance programs and project management</option>
            <option>System approvals and risk assessment</option>
            <option>Something else</option>
          </select>""", required=False)}
        {field("message", "Message", '<textarea id="message" name="message" rows="6" required aria-describedby="message-error"></textarea>')}
        <div class="form__hp" aria-hidden="true"><label for="website">Leave this field empty</label><input id="website" name="_gotcha" type="text" tabindex="-1" autocomplete="off"></div>
        <div class="form__actions">
          <button class="btn btn--dark" type="submit">{submit_label} {ARROW}</button>
        </div>
        {form_note}
        <p class="form__status" role="status" aria-live="polite" data-form-status></p>
      </form>
      <noscript><p class="form__note">The form needs JavaScript. Please email <a href="mailto:{EMAIL}">{EMAIL}</a> or call <a href="tel:{PHONE_HREF}">{PHONE_DISPLAY}</a>.</p></noscript>
    </div>
  </div>
</section>
</main>
''' + footer()


# =====================================================================
# PHOTOGRAPHY CREDITS (required by the CC BY and CC BY-SA licences)
# =====================================================================
credit_rows = "".join(
    f'<li><strong>{author}</strong><span>&ldquo;<a href="{page}">{title}</a>&rdquo;, '
    f'<a href="{LICENCE_URL[lic]}">{lic}</a>, via Wikimedia Commons. Cropped and resized.</span></li>'
    for _f, title, author, lic, page in CREDITS)
credits = head("Photography credits | Topography Consulting LLC",
               "Sources and licenses for the photographs used on the Topography Consulting LLC website.",
               "credits.html") + header("") + f'''
<main id="main">
<section class="page-hero on-dark">
  <div class="wrap g12"><div class="page-hero__copy"><h1 class="d1">Photography credits</h1>
    <p class="lead">The portrait of Marcie Merksamer was supplied by her. All other photographs are used under the licenses below.</p></div></div>
</section>
<section class="section bg-ivory">
  <div class="wrap"><ul class="credits">{credit_rows}</ul></div>
</section>
</main>
''' + footer()


# ---------------------------------------------------------------------------
for name, html in [("index.html", home), ("services.html", services), ("about.html", about), ("contact.html", contact), ("credits.html", credits)]:
    html = re.sub(r"\n\s*\n\s*\n+", "\n\n", html)
    open(os.path.join(SITE, name), "w", encoding="utf-8").write(html)
    print(name, len(html) // 1024, "KB")

PAGES = ["", "services.html", "about.html", "contact.html"]
if PROD:
    open(os.path.join(SITE, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {URL}/sitemap.xml\n")
    open(os.path.join(SITE, "sitemap.xml"), "w").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{URL}/{p}</loc></url>\n" for p in PAGES) + "</urlset>\n")
else:
    open(os.path.join(SITE, "robots.txt"), "w").write("# Staging build: keep out of search results.\nUser-agent: *\nDisallow: /\n")
    if os.path.exists(os.path.join(SITE, "sitemap.xml")):
        os.remove(os.path.join(SITE, "sitemap.xml"))
print(f"built for {ENV}" + (f" at {URL}" if PROD else " (noindex, no sitemap)"))

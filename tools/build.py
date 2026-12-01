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


def pic(name, alt, sizes, cls="", eager=False, pos=None):
    w, h = _dims(name)
    widths = sorted(int(re.search(r"-(\d+)\.webp$", p).group(1))
                    for p in glob.glob(os.path.join(SITE, "assets/img/opt", name + "-*.webp")))
    srcset = ", ".join(f"assets/img/opt/{name}-{x}.webp {x}w" for x in widths)
    load = 'fetchpriority="high" decoding="async"' if eager else 'loading="lazy" decoding="async"'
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
<link rel="preload" href="assets/fonts/newsreader-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/archivo-latin.woff2" as="font" type="font/woff2" crossorigin>
{preload}<link rel="stylesheet" href="assets/css/styles.css">
<script>document.documentElement.classList.replace("no-js","js")</script>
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


def label(n, text, cls=""):
    """Small expanded-sans section label with an index number and hairline."""
    num = f'<span class="label__n">{n}</span>' if n else ""
    c = f" {cls}" if cls else ""
    return f'<p class="label{c}">{num}<span class="label__rule" aria-hidden="true"></span><span>{text}</span></p>'


def topo(kind, cls="", parallax=None):
    """Decorative contour layer, drawn as a CSS mask so each section can tint it."""
    p = f' data-parallax="{parallax}"' if parallax else ""
    return f'<div class="topo topo--{kind}{(" " + cls) if cls else ""}" aria-hidden="true"{p}></div>'


FOOTER = f'''<footer class="site-footer">
  {topo("band", "site-footer__topo")}
  <div class="wrap site-footer__lead">
    <p class="site-footer__statement">Environmental compliance solutions for the maritime industry, from ballast water to biofouling.</p>
    <a class="btn btn--line" href="contact.html">Start a conversation {ARROW}</a>
  </div>
  <div class="wrap site-footer__top">
    <div class="site-footer__brand">
      <img src="assets/logo/Topography-Logo-White-Knockout.svg" alt="Topography Consulting LLC" width="152" height="132" loading="lazy">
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
    <p>Environmental Compliance Solutions</p>
  </div>
</footer>
<script src="assets/js/main.js" defer></script>
</body>
</html>
'''


def cta(tone="forest", title="Let&rsquo;s discuss your <em>compliance</em> needs.",
        text="Tell us about your vessels, your technology or the regulation in front of you. Every engagement starts with a conversation."):
    return f'''<section class="cta cta--{tone} on-dark">
  {topo("peak", "cta__topo", parallax="0.12")}
  <div class="wrap cta__grid">
    <div class="cta__main">
      {label("", "Contact", "reveal")}
      <h2 class="cta__title reveal">{title}</h2>
    </div>
    <div class="cta__side">
      <p class="reveal">{text}</p>
      <dl class="cta__direct reveal">
        <div><dt>Email</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd></div>
        <div><dt>Phone</dt><dd><a href="tel:{PHONE_HREF}">{PHONE_DISPLAY}</a></dd></div>
      </dl>
      <p class="reveal"><a class="btn" href="contact.html">Get in Touch {ARROW}</a></p>
    </div>
  </div>
</section>
'''


# ---------------------------------------------------------------------------
# Structured data (facts supplied by the client only)
# ---------------------------------------------------------------------------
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


# =====================================================================
# HOME
# =====================================================================
EXPERTISE = [
    ("ballast-water", "Ballast Water Management", "port-ship", "62% 50%",
     "Guidance on the IMO Ballast Water Management Convention, US Coast Guard regulations and the EPA Vessel General Permit, from management plans and contingency planning to day-to-day compliance.",
     "Ballast water services"),
    ("biofouling", "Biofouling Management", "reef-wall", "40% 50%",
     "Hull biofouling is the other main pathway for aquatic invasive species. We help clients prepare as international requirements take shape, with direct involvement in developing them.",
     "Biofouling services"),
    ("regulatory", "Regulatory Compliance", "open-ocean", "50% 50%",
     "Clear answers on IMO, USCG, EPA, national, regional and classification society requirements, from a specialist who takes part in regulatory work at the IMO.",
     "Regulatory frameworks"),
    ("programs", "Compliance Programs and Project Management", "coast-aerial", "50% 40%",
     "Compliance programs, training and monitoring for ships, with the project management to put them in place from scope to completion.",
     "Programs and project management"),
]

exp_articles = "".join(f'''
      <article class="exp__item" data-exp="{i}">
        <figure class="exp__thumb">{pic(img, "", "(min-width: 1000px) 1px, 100vw", pos=pos)}</figure>
        <p class="exp__n" aria-hidden="true">{i + 1:02d}</p>
        <h3 class="exp__title">{title}</h3>
        <p class="exp__text">{text}</p>
        <a class="link" href="services.html#{key}">{more} {ARROW}</a>
      </article>''' for i, (key, title, img, pos, text, more) in enumerate(EXPERTISE))
exp_media = "".join(f'''
          <div class="exp__img{' is-active' if i == 0 else ''}" data-exp-img="{i}">{pic(img, "", "(min-width: 1000px) 42vw, 1px", pos=pos)}</div>'''
                    for i, (key, title, img, pos, text, more) in enumerate(EXPERTISE))
exp_ticks = "".join(f'<li class="{"is-active" if i == 0 else ""}" data-exp-tick="{i}"><span>{i + 1:02d}</span>{title}</li>'
                    for i, (key, title, img, pos, text, more) in enumerate(EXPERTISE))

FRAMEWORKS = ["International Maritime Organization (IMO)", "IMO Ballast Water Management Convention",
              "United States Coast Guard (USCG)", "US Environmental Protection Agency (EPA)",
              "EPA Vessel General Permit", "National and regional authorities", "Classification societies"]

home = head("Topography Consulting | Maritime Environmental Compliance",
            "Ballast water management, biofouling management and maritime environmental compliance consulting. IMO, USCG and EPA expertise from an independent consultant with 26 years in the field.",
            "", extra=jsonld(),
            preload='<link rel="preload" as="image" type="image/webp" href="assets/img/opt/ocean-surface-1200.webp" imagesrcset="assets/img/opt/ocean-surface-640.webp 640w, assets/img/opt/ocean-surface-1200.webp 1200w, assets/img/opt/ocean-surface-2000.webp 2000w" imagesizes="100vw" fetchpriority="high">\n'
            ) + header("home") + f'''
<main id="main">
<section class="hero on-dark" data-hero>
  <div class="hero__media">{pic("ocean-surface", "", "100vw", eager=True, pos="50% 70%")}</div>
  <div class="hero__grain" aria-hidden="true"></div>
  <div class="hero__graticule" aria-hidden="true"></div>
  <div class="hero__field" aria-hidden="true"><div class="hero__rings" data-rings></div></div>
  <div class="wrap hero__grid">
    <div class="hero__copy">
      {label("", "Environmental Compliance Solutions", "hero__label")}
      <h1 class="hero__title"><span class="l">Navigating</span> <span class="l">complexity.</span> <span class="l l--em"><em>Charting</em> solutions.</span></h1>
      <div class="hero__foot">
        <p class="hero__lede">Independent environmental compliance consulting for the global maritime industry, specializing in ballast water and biofouling management.</p>
        <div class="actions">
          <a class="btn" href="services.html">Explore Services {ARROW}</a>
          <a class="link" href="contact.html">Get in Touch</a>
        </div>
      </div>
    </div>
    <div class="hero__mark">{mark_svg()}</div>
  </div>
  <div class="hero__legend">
    <div class="wrap hero__legend-inner">
      <ol>
        <li><a href="services.html#ballast-water"><span>01</span>Ballast water</a></li>
        <li><a href="services.html#biofouling"><span>02</span>Biofouling</a></li>
        <li><a href="services.html#regulatory"><span>03</span>Regulatory compliance</a></li>
      </ol>
      <p>Sedona, Arizona <span aria-hidden="true">&middot;</span> Serving clients globally</p>
    </div>
  </div>
</section>

<section class="intro">
  {topo("chart", "intro__topo", parallax="-0.06")}
  <div class="wrap intro__grid">
    {label("01", "The practice", "reveal intro__label")}
    <div class="intro__body">
      <p class="statement reveal">Topography Consulting helps the maritime industry meet complex environmental regulations, with <span class="hl">specialized expertise</span>, practical guidance and solutions built around each client.</p>
      <ul class="facts">
        <li class="reveal"><strong>26<small>years</small></strong><span>in ballast water management and aquatic invasive species</span></li>
        <li class="reveal"><strong>IMO</strong><span>direct participation in international regulatory work</span></li>
        <li class="reveal"><strong>Global</strong><span>clients, regulators and service networks worldwide</span></li>
      </ul>
    </div>
  </div>
</section>

<section class="expertise on-dark" data-exp-root>
  {topo("soft", "expertise__topo")}
  <div class="wrap">
    <header class="expertise__head">
      {label("02", "Areas of expertise", "reveal")}
      <h2 class="h2 reveal">Focused on the pathways invasive species travel.</h2>
      <p class="reveal">Ballast water and hull biofouling are the main ways ships carry aquatic invasive species. That is where our work is concentrated.</p>
    </header>
    <div class="exp">
      <div class="exp__aside" aria-hidden="true">
        <div class="exp__frame">
          <div class="exp__media">{exp_media}
            {topo("hero", "exp__overlay")}
          </div>
          <ol class="exp__ticks">{exp_ticks}</ol>
        </div>
      </div>
      <div class="exp__list">{exp_articles}
      </div>
    </div>
  </div>
</section>

<section class="frames on-dark">
  <div class="frames__media" data-parallax="0.08">{pic("hero-wave", "", "100vw", pos="50% 45%")}</div>
  {topo("band", "frames__topo")}
  <div class="wrap frames__grid">
    <div class="frames__copy">
      {label("03", "Regulatory frameworks", "reveal")}
      <h2 class="h2 reveal">Every layer of the rules, <em>read clearly.</em></h2>
      <p class="reveal">International conventions, national rules and class requirements overlap. We help clients see which apply, and what meeting them takes in practice.</p>
    </div>
    <ul class="frames__list reveal">{"".join(f"<li>{f}</li>" for f in FRAMEWORKS)}</ul>
  </div>
</section>

<section class="founder">
  <div class="wrap founder__grid">
    <figure class="founder__portrait reveal">
      {topo("peak", "founder__plate")}
      {pic("marcie-merksamer", "Marcie Merksamer, founder of Topography Consulting", "(min-width: 900px) 300px, 60vw")}
      <figcaption>Marcie M. Merksamer<span>Founder and environmental biologist</span></figcaption>
    </figure>
    <div class="founder__text">
      {label("04", "The founder", "reveal")}
      <blockquote class="founder__quote reveal"><p>&ldquo;We&rsquo;ve done everything from the boiler suit to the business&nbsp;suit.&rdquo;</p></blockquote>
      <p class="reveal">Marcie Merksamer has worked on ballast water management and aquatic invasive species for 26 years: onboard system testing and crew training, type-approval dossiers, toxicology and risk assessment, and regulatory work at the International Maritime Organization.</p>
      <p class="reveal"><a class="link" href="about.html">About Marcie {ARROW}</a></p>
    </div>
  </div>
</section>
''' + cta("forest") + "</main>\n" + FOOTER


# =====================================================================
# SERVICES
# =====================================================================
SERVICE_DETAIL = [
    ("ballast-water", "Ballast Water Management",
     "Guidance on meeting ballast water requirements set by the IMO, the US Coast Guard, the EPA, national and regional authorities and classification societies.",
     ["IMO Ballast Water Management Convention", "US Coast Guard ballast water regulations", "EPA Vessel General Permit",
      "Ballast water management plans", "Contingency planning", "Compliance monitoring and operational guidance"],
     "When to call", "When you need a clear reading of which requirements apply to your vessels and trade, and a practical plan for meeting them.", None),
    ("biofouling", "Biofouling Management",
     "Hull biofouling is the other main pathway for aquatic invasive species. We help clients prepare as international requirements develop.",
     ["Guidance on developing international biofouling management requirements", "Biofouling management planning and strategy",
      "Marine biosecurity risk considerations", "Connections to technology developers, service providers and the scientific community"],
     "Our involvement", "Topography takes part in developing international biofouling management regulations, and brings more than two decades of ballast water experience to the work.",
     ("reef-wall", "A school of fish along a reef wall", "45% 50%")),
    ("programs", "Compliance Programs and Project Management",
     "Environmental compliance programs for ships, and the project management to put them in place.",
     ["Environmental compliance program development", "Training programs", "Compliance monitoring programs",
      "Coordination among owners, technology suppliers, service providers and regulators", "Implementation support"],
     "How we work", "Each engagement is scoped to the project and managed with honesty and integrity, so goals are met as efficiently and cost-effectively as possible.", None),
    ("approvals", "System Approvals and Risk Assessment",
     "Support for ballast water management system approvals, with in-depth knowledge of chemical-based systems.",
     ["BWMS approvals through classification societies and international administrations", "Aquatic toxicology for chemical-based systems",
      "Environmental and human health risk assessment of disinfection by-products", "Dossier preparation and data analysis",
      "Regulatory agency interactions", "Onboard testing logistics"], "", "", None),
]


def svc_block(i, key, title, summary, items, note_label, note, media):
    lis = "".join(f"<li>{x}</li>" for x in items)
    note_html = (f'<aside class="sd__note reveal"><p class="sd__note-h">{note_label}</p><p>{note}</p></aside>' if note else "")
    media_html = (f'<figure class="sd__media reveal-img">{pic(media[0], media[1], "(min-width: 900px) 60vw, 100vw", pos=media[2])}</figure>'
                  if media else "")
    tone = " sd--dark on-dark" if media else ""
    return f'''
<section class="sd{tone}" id="{key}" aria-labelledby="{key}-title">
  {topo("soft", "sd__topo") if media else ""}
  <div class="wrap sd__grid">
    <header class="sd__head">
      <p class="sd__n reveal" aria-hidden="true">{i + 1:02d}</p>
      <h2 class="sd__title reveal" id="{key}-title">{title}</h2>
    </header>
    <div class="sd__body">
      <p class="sd__summary reveal">{summary}</p>{media_html}
      <p class="sd__h reveal">What it covers</p>
      <ul class="ticks reveal">{lis}</ul>{note_html}
    </div>
  </div>
</section>'''


svc_index = "".join(f'<li><a href="#{k}"><span>{i + 1:02d}</span>{t}</a></li>' for i, (k, t, *_r) in enumerate(SERVICE_DETAIL))

services = head("Services | Ballast Water &amp; Biofouling Management Consulting",
                "Ballast water management (IMO BWM Convention, US Coast Guard, EPA Vessel General Permit), hull biofouling management, compliance programs and BWMS approvals for the maritime industry.",
                "services.html") + header("services") + f'''
<main id="main">
<section class="page-hero page-hero--split on-dark">
  {topo("hero", "page-hero__topo")}
  <div class="wrap page-hero__grid">
    <div class="page-hero__copy">
      {label("", "Services")}
      <h1 class="h1">Specialized expertise. <em>Practical solutions.</em></h1>
      <p class="lead">Environmental compliance consulting built around the operational and regulatory realities of the maritime industry.</p>
      <ol class="page-hero__index">{svc_index}</ol>
    </div>
  </div>
  <div class="page-hero__media reveal-img">{pic("port-ship", "A loaded container ship alongside at a working port", "(min-width: 900px) 45vw, 100vw", eager=True, pos="58% 50%")}</div>
</section>

<section class="regs" id="regulatory" aria-labelledby="regs-title">
  <div class="wrap regs__grid">
    <div class="regs__head">
      {label("", "Regulatory frameworks", "reveal")}
      <h2 class="h3 reveal" id="regs-title">The rules we work with every day.</h2>
    </div>
    <ol class="regs__list reveal">{"".join(f"<li><span>{i + 1:02d}</span>{f}</li>" for i, f in enumerate(FRAMEWORKS))}</ol>
  </div>
</section>
''' + "".join(svc_block(i, *s) for i, s in enumerate(SERVICE_DETAIL)) + f'''

<section class="clients on-dark">
  {topo("band", "clients__topo")}
  <div class="wrap clients__grid">
    <div>
      {label("", "Who we work with", "reveal")}
      <h2 class="h2 reveal">Across the maritime value chain.</h2>
    </div>
    <ol class="clients__list reveal">
      <li><span>01</span>Shipowners and operators</li>
      <li><span>02</span>Technology developers</li>
      <li><span>03</span>Equipment manufacturers</li>
      <li><span>04</span>Maritime service providers</li>
      <li><span>05</span>Regulatory bodies</li>
      <li><span>06</span>Industry associations, including BEMA</li>
    </ol>
  </div>
</section>

<section class="engagement">
  <div class="wrap engagement__grid">
    <div class="engagement__col reveal">
      <p class="sd__h">Engagements</p>
      <h2 class="engagement__title">Scoped to the project. Billed hourly.</h2>
      <p>Every engagement is scoped to the work in front of you and billed at an hourly consulting rate. There are no fixed packages.</p>
    </div>
    <div class="engagement__col reveal">
      <p class="sd__h">Onboard sampling and testing</p>
      <h2 class="engagement__title">Referred to a trusted specialist.</h2>
      <p>Topography provides consulting and compliance guidance. For onboard compliance sampling and testing, we refer clients to EnviroManagement, Inc., the environmental services company Marcie co-founded in 2002.</p>
    </div>
  </div>
</section>
''' + cta("ocean") + "</main>\n" + FOOTER


# =====================================================================
# ABOUT
# =====================================================================
about = head("About Marcie Merksamer | Topography Consulting",
             "Marcie M. Merksamer: environmental biologist with 26 years in aquatic invasive species and ballast water management, founder of Topography Consulting LLC and Secretary-General of BEMA.",
             "about.html") + header("about") + f'''
<main id="main">
<section class="page-hero page-hero--about on-dark">
  {topo("chart", "page-hero__topo", parallax="0.1")}
  <div class="wrap about-hero">
    <div class="about-hero__copy">
      {label("", "About")}
      <h1 class="about-hero__name"><span>Marcie M.</span> <span>Merksamer</span></h1>
      <p class="lead">Founder of Topography Consulting LLC. Environmental biologist. Twenty-six years helping the maritime industry manage aquatic invasive species.</p>
    </div>
    <figure class="about-hero__portrait">
      {pic("marcie-merksamer", "Portrait of Marcie Merksamer", "(min-width: 900px) 300px, 60vw", eager=True)}
    </figure>
  </div>
</section>

<section class="bio">
  <div class="wrap bio__grid">
    {label("01", "Professional background", "reveal bio__label")}
    <div class="bio__body">
      <p class="statement statement--sm reveal">Trained as an environmental biologist, Marcie has worked on aquatic invasive species and ballast water management for 26 years, <span class="hl">24 of them as an independent environmental consultant</span> in the maritime sector.</p>
      <div class="bio__cols">
        <p class="reveal">Much of that work has involved helping clients obtain approvals for ballast water management systems through classification societies and international administrations. That has meant research on aquatic toxicology for chemical-based systems, environmental and human health risk assessments of disinfection by-products, dossier preparation, data analysis and complex agency interactions.</p>
        <p class="reveal">She also knows the practical side, from the logistics of testing systems on board ships to their operation, maintenance and crew training. She now applies that experience to biofouling management, with a constant aim: productive working relationships between scientists, technology developers, industry and regulators.</p>
      </div>
    </div>
  </div>
</section>

<section class="story">
  <div class="story__media reveal-img">{pic("peaks-clouds", "Mountain peaks rising above a sea of cloud at first light", "(min-width: 900px) 66vw, 100vw", pos="40% 50%")}</div>
  <div class="story__panel on-dark">
    {topo("peak", "story__topo")}
    {label("02", "Why Topography", "reveal")}
    <h2 class="h2 reveal">Over, under, around <em>or through.</em></h2>
    <p class="reveal">Marcie plans her own explorations on paper maps and charts, on land and at sea. Their lines show where the peaks and valleys are, how hard the climb will be and where the coastline offers safe harbor. They also show that there is more than one way to a destination.</p>
    <p class="reveal">The ocean has a topography too, in the peaks and valleys of its waves. The name reflects a passion for the planet, from the mountains to the sea, and a commitment to protecting it.</p>
  </div>
</section>

<section class="principles on-dark">
  {topo("soft", "principles__topo")}
  <div class="wrap">
    <div class="principles__head">
      {label("03", "How Marcie works", "reveal")}
      <blockquote class="principles__quote reveal"><p>&ldquo;No problems; only solutions.&rdquo;</p></blockquote>
    </div>
    <ol class="principles__list">
      <li class="reveal"><span class="principles__n">i</span><h3>Listen first</h3><p>Every engagement starts by understanding the client&rsquo;s pinch-points, challenges and needs, then charting a path to compliance.</p></li>
      <li class="reveal"><span class="principles__n">ii</span><h3>Honest and efficient</h3><p>Quality work delivered with honesty and integrity, as efficiently and cost-effectively as the project allows.</p></li>
      <li class="reveal"><span class="principles__n">iii</span><h3>Bring people together</h3><p>Productive working relationships between scientists, technology developers, industry and regulators.</p></li>
    </ol>
  </div>
</section>

<section class="experience">
  <div class="wrap experience__grid">
    <div class="experience__head">
      {label("04", "Experience and qualifications", "reveal")}
      <h2 class="h2 reveal">Twenty-six years in the field.</h2>
      <p class="reveal">Twenty-four of them as an independent environmental consultant in the maritime sector.</p>
    </div>
    <ol class="timeline">
      <li class="reveal"><span class="timeline__when">Today</span><div><h3>Founder and Owner</h3><p>Topography Consulting LLC</p></div></li>
      <li class="reveal"><span class="timeline__when">2018</span><div><h3>Co-founder and Secretary-General</h3><p>Biosecurity &amp; Environmental Marine Association (BEMA), a non-profit, technically based industry association with Consultative Status at the IMO. Marcie represents BEMA on the delegation to the IMO.</p></div></li>
      <li class="reveal"><span class="timeline__when">2002</span><div><h3>Co-founder and former Vice President</h3><p>EnviroManagement, Inc., an environmental services and consulting company</p></div></li>
      <li class="reveal"><span class="timeline__when timeline__when--sm">Education</span><div><h3>B.S., Biological Sciences</h3><p>Concentration in Environmental Science, California Polytechnic State University, San Luis Obispo</p></div></li>
    </ol>
  </div>
</section>
''' + cta("navy") + "</main>\n" + FOOTER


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


contact = head("Contact | Topography Consulting LLC",
               "Contact Topography Consulting LLC about ballast water management, biofouling management and maritime environmental compliance. Based in Sedona, Arizona, serving clients globally.",
               "contact.html") + header("contact") + f'''
<main id="main">
<section class="page-hero page-hero--contact on-dark">
  {topo("chart", "page-hero__topo")}
  <div class="wrap page-hero__grid">
    <div class="page-hero__copy">
      {label("", "Contact")}
      <h1 class="h1">Let&rsquo;s discuss your <em>compliance</em> needs.</h1>
      <p class="lead">A question about ballast water, biofouling or a regulation that affects your fleet or technology? Messages come straight to Marcie.</p>
    </div>
  </div>
</section>

<section class="contact">
  <div class="wrap contact__grid">
    <aside class="contact__details on-dark reveal">
      {topo("peak", "contact__topo")}
      <dl>
        <div><dt>Email</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd></div>
        <div><dt>Phone</dt><dd><a href="tel:{PHONE_HREF}">{PHONE_DISPLAY}</a></dd></div>
        <div><dt>Location</dt><dd>Sedona, Arizona<span>Serving clients globally</span></dd></div>
      </dl>
    </aside>

    <div class="contact__form reveal">
      <h2 class="h3">Send a note</h2>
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
''' + FOOTER.replace(f'    <a class="btn btn--line" href="contact.html">Start a conversation {ARROW}</a>\n', '')  # no self-link on Contact


# ---------------------------------------------------------------------------
for name, html in [("index.html", home), ("services.html", services), ("about.html", about), ("contact.html", contact)]:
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

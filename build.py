"""Build The Cure Salon Suites website into public/.

Edit the pages in src/pages, the shared pieces in src/partials, the tenant list and
locations below, then run:  python3 build.py
Commit src/ and public/ together. Netlify publishes public/ as-is (no build on Netlify).
"""
import hashlib
import html
import json
import pathlib
import re
import shutil

ROOT = pathlib.Path(__file__).parent
SRC, OUT = ROOT / "src", ROOT / "public"
SITE = "https://www.thecuresalonsuites.com"
PHONE, PHONE_LINK, EMAIL = "(513) 402-2368", "+15134022368", "leasing@thecuresalonsuites.com"
INSTAGRAM = "https://www.instagram.com/thecuresalonsuites"

# ---- Tenants: one list feeds Find a pro and both location pages --------------------------
# tags drive the filter chips: nails, brows, skin, hair, pmu, tattoo
TENANTS = {
    "springboro": [
        (1, "Mikayla Nails", "Builder gel &amp; Gel X nails", "nails", "https://mikaylasnails.glossgenius.com/services", "Book"),
        (2, "Miami Valley Microblading", "Permanent makeup &amp; microblading", "pmu brows", "https://www.miamivalleymicroblading.com/", "Book"),
        (3, "Phase Nails", "Builder gel &amp; Gel X nails", "nails", "https://www.instagram.com/phase.nails", "Instagram"),
        (4, "Hair by Ashley", "Hairstylist", "hair", "https://hair-by-ashley-103701.square.site/", "Book"),
        (5, None, "85 sq ft · sink in suite · $160/week", "open", "/lease/#suite-5", "See it"),  # open suite
        (6, "Liv’s Esthetics", "Lash extensions, facials &amp; brows", "skin brows", "https://livsesthetics.glossgenius.com", "Book"),
    ],
    "waynesville": [
        (1, "Cierra’s Esthetic Studio", "Waxing, brows &amp; lashes", "skin brows", "https://cierrabaker.glossgenius.com/services", "Book"),
        (2, "The Fine Print Tattoo", "Fine line tattoos", "tattoo", "https://1xr24uw2j6r.typeform.com/to/GYuiMYMh", "Request"),
        (3, "Nailed by Jae", "Builder gel &amp; Gel X nails", "nails", "https://nailedbyjae.glossgenius.com/services", "Book"),
        (4, "Skin by Logan Joanne", "Facials, lashes, brows &amp; makeup", "skin brows", "https://skinbylj.glossgenius.com/", "Book"),
    ],
}

LOCATIONS = {
    "springboro": {
        "key": "springboro", "town": "Springboro", "street": "15 South Main Street, Suite 1", "zip": "45066",
        "suites": 6, "suites_line": "6 private suites · Suite 5 available",
        "intro": "Our flagship building on South Main Street, with a gold-and-plaster lobby, a second lounge and six private suites, each with its own sink.",
        "maps": "https://www.google.com/maps/search/?api=1&amp;query=15+South+Main+Street+Suite+1+Springboro+OH+45066",
        "hero_img": "spr-lobby-hero.jpg", "hero_w": 960, "hero_h": 1200, "hero_caption": "The Springboro lobby",
        "hero_alt": "The Cure's Springboro lobby: an arched gold mirror with The Cure logo, white armchairs, a gold candle stand and an olive tree",
        "band_title": "Suite 5 is open in Springboro",
        "band_text": "A private suite with its own sink for $160 a week, with Wi‑Fi and utilities included.<span class=\"promo-inline\" data-until=\"2027-01-31\" hidden> Move-in special: your first 2 weeks free when you sign by January 31.</span>",
        "band_href": "/lease/#suite-5", "band_cta": "See Suite 5",
    },
    "waynesville": {
        "key": "waynesville", "town": "Waynesville", "street": "273 Miami Street", "zip": "45068",
        "suites": 4, "suites_line": "4 private suites · fully leased",
        "intro": "A sunny, plant-filled building on Miami Street with a bright client lounge and four private suites, each with its own sink.",
        "maps": "https://www.google.com/maps/search/?api=1&amp;query=273+Miami+Street+Waynesville+OH+45068",
        "hero_img": "wv-lounge-wide.jpg", "hero_w": 1100, "hero_h": 1100, "hero_caption": "The Waynesville client lounge",
        "hero_alt": "The sunlit Waynesville client lounge with cream armchairs, a brass and glass coffee table and tall windows",
        "band_title": "Want a suite in Waynesville?",
        "band_text": "Every Waynesville suite is leased right now. Join the waitlist and we'll reach out first when one opens.",
        "band_href": "/lease/#tour", "band_cta": "Join the waitlist",
    },
}

PAGES = [
    # path, body file, nav key, title, description, extra context
    ("/", "home.html", None,
     "The Cure Salon Suites | Private Salon Suites in Springboro &amp; Waynesville, OH",
     "Private salon suites for independent beauty pros in Springboro and Waynesville, Ohio. Lease a suite, or find and book your nail tech, esthetician or stylist.", {}),
    ("/lease/", "lease.html", "lease",
     "Lease a Salon Suite in Springboro &amp; Waynesville, OH | The Cure Salon Suites",
     "Private salon suites for licensed beauty pros with a sink in every suite, 24/7 access, Wi‑Fi and utilities included. Suite 5 in Springboro is open for $160/week.", {}),
    ("/find-a-pro/", "find-a-pro.html", "find",
     "Find a Beauty Pro | The Cure Salon Suites",
     "Find and book the nail techs, estheticians, lash and brow artists, stylists and tattoo artist at The Cure Salon Suites in Springboro and Waynesville, Ohio.", {}),
    ("/springboro/", "location.html", "springboro",
     "Salon Suites in Springboro, OH | The Cure Salon Suites",
     "The Cure Salon Suites at 15 South Main Street, Springboro, Ohio: six private salon suites and the independent beauty pros who work there.", {"loc": "springboro"}),
    ("/waynesville/", "location.html", "waynesville",
     "Salon Suites in Waynesville, OH | The Cure Salon Suites",
     "The Cure Salon Suites at 273 Miami Street, Waynesville, Ohio: four private salon suites and the independent beauty pros who work there.", {"loc": "waynesville"}),
    ("/thanks.html", "thanks.html", None, "Thank you | The Cure Salon Suites", "Your tour request was received.", {"noindex": True}),
    ("/404.html", "404.html", None, "Page not found | The Cure Salon Suites", "This page couldn't be found.", {"noindex": True}),
]

ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M7 17L17 7M9 7h8v8"/></svg>'
MENU_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>'


def directory_group(key):
    loc = LOCATIONS[key]
    rows = []
    for n, name, what, tags, url, label in TENANTS[key]:
        if name is None:
            rows.append(f'            <li class="dir-row open" data-tags="open"><span class="suite"><small>Suite</small>{n}</span>'
                        f'<span class="who">Available now</span><span class="what">{what}</span>'
                        f'<a class="book book-solid" href="{url}" aria-label="See {loc["town"]} Suite {n}">{label}</a></li>')
            continue
        plain = html.unescape(name)
        verb = "Send a request to" if label == "Request" else ("See on Instagram:" if label == "Instagram" else "Book with")
        rows.append(f'            <li class="dir-row" data-tags="{tags}"><span class="suite"><small>Suite</small>{n}</span>'
                    f'<span class="who">{name}</span><span class="what">{what}</span>'
                    f'<a class="book" href="{url}" target="_blank" rel="noopener" aria-label="{verb} {plain} (opens in a new tab)">{label}{ARROW}</a></li>')
    return (f'        <div class="dir-group" data-town="{loc["town"]}">\n'
            f'          <div class="dir-head"><h3><a href="/{key}/">{loc["town"]}</a></h3><span>{loc["street"]} · {loc["suites"]} suites</span></div>\n'
            f'          <ul class="dir" role="list">\n' + "\n".join(rows) + "\n          </ul>\n        </div>\n")


def pro_count(key=None):
    keys = [key] if key else list(TENANTS)
    return sum(1 for k in keys for t in TENANTS[k] if t[1] is not None)


def render_body(text, ctx):
    loc = LOCATIONS.get(ctx.get("loc", ""), {})
    text = re.sub(r"\{\{loc:(\w+)\}\}", lambda m: str(loc[m.group(1)]), text)
    text = re.sub(r"\{\{partial:([\w-]+)\}\}", lambda m: (SRC / "partials" / f"{m.group(1)}.html").read_text(), text)
    text = re.sub(r"\{\{gallery:(\w+)\}\}", lambda m: (SRC / "partials" / f"gallery-{m.group(1)}.html").read_text(), text)
    text = re.sub(r"\{\{directory:(\w+)\}\}", lambda m: directory_group(m.group(1)), text)
    text = re.sub(r"\{\{count:(\w+)\}\}", lambda m: str(pro_count(None if m.group(1) == "all" else m.group(1))), text)
    leftover = re.findall(r"\{\{[^}]*\}\}", text)
    if leftover:
        raise SystemExit(f"unfilled placeholders: {leftover}")
    return text


def place(key):
    loc = LOCATIONS[key]
    return {"@type": "PostalAddress", "streetAddress": loc["street"], "addressLocality": loc["town"],
            "addressRegion": "OH", "postalCode": loc["zip"], "addressCountry": "US"}


def structured_data(path, ctx):
    base = {"@context": "https://schema.org", "@type": "LocalBusiness", "name": "The Cure Salon Suites",
            "telephone": "+1-513-402-2368", "email": EMAIL, "image": f"{SITE}/images/og-lobby.jpg",
            "sameAs": [INSTAGRAM]}
    if "loc" in ctx:
        base.update({"name": f"The Cure Salon Suites {LOCATIONS[ctx['loc']]['town']}", "url": SITE + path,
                     "address": place(ctx["loc"]),
                     "description": f"Private salon suites for independent beauty professionals in {LOCATIONS[ctx['loc']]['town']}, Ohio."})
    elif path == "/":
        base.update({"url": SITE + "/", "description": "Private salon suites for licensed beauty and wellness professionals in Springboro and Waynesville, Ohio.",
                     "areaServed": ["Springboro, OH", "Waynesville, OH"],
                     "location": [{"@type": "Place", "name": f"The Cure Salon Suites {LOCATIONS[k]['town']}", "url": f"{SITE}/{k}/", "address": place(k)} for k in LOCATIONS]})
    else:
        return ""
    return '<script type="application/ld+json">\n' + json.dumps(base, indent=2, ensure_ascii=False) + "\n</script>\n"


PORTAL_SIGN_IN = "https://portal.thecuresalonsuites.com/sign-in"   # the tenant portal (separate app)


def header(nav_key):
    items = [("lease", "/lease/", "Lease a suite"), ("find", "/find-a-pro/", "Find a pro"),
             ("springboro", "/springboro/", "Springboro"), ("waynesville", "/waynesville/", "Waynesville"),
             ("portal", PORTAL_SIGN_IN, "Tenant login")]
    links = "\n".join(f'      <a href="{href}"' + (' aria-current="page"' if key == nav_key else "") + f">{label}</a>"
                      for key, href, label in items)
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap">
    <a class="logo" href="/" aria-label="The Cure Salon Suites, home"><img src="/images/the-cure-logo.png" alt="The Cure Salon Suites" width="640" height="373"></a>
    <nav class="nav" id="site-nav" aria-label="Main">
{links}
    </nav>
    <div class="header-actions">
      <a class="btn btn-primary btn-sm header-cta" href="/lease/#tour">Tour a suite</a>
      <button class="menu-btn" type="button" aria-expanded="false" aria-controls="site-nav">{MENU_ICON}Menu</button>
    </div>
  </div>
</header>
"""


def footer():
    locs = "\n".join(f'      <p><strong>{l["town"]}</strong><br>{l["street"]}<br>{l["town"]}, OH {l["zip"]}</p>' for l in LOCATIONS.values())
    return f"""<footer class="site-footer">
  <div class="wrap">
    <a class="logo lg" href="/" aria-label="The Cure Salon Suites, home"><img src="/images/the-cure-logo.png" alt="The Cure Salon Suites" width="640" height="373"></a>
    <nav class="foot-links" aria-label="Footer">
      <a href="/lease/">Lease a suite</a>
      <a href="/find-a-pro/">Find a pro</a>
      <a href="/springboro/">Springboro</a>
      <a href="/waynesville/">Waynesville</a>
      <a href="/lease/#tour">Tour a suite</a>
      <a href="{PORTAL_SIGN_IN}">Tenant login</a>
      <a href="{INSTAGRAM}" target="_blank" rel="noopener">Instagram</a>
    </nav>
    <div class="foot-locs">
{locs}
      <p><strong>Contact</strong><br><a href="tel:{PHONE_LINK}">{PHONE}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p>
    </div>
    <p>© 2026 The Cure Salon Suites LLC</p>
  </div>
</footer>
"""


def page(path, body_file, nav_key, title, desc, ctx, css_v, js_v):
    body = render_body((SRC / "pages" / body_file).read_text(), ctx)
    robots = '<meta name="robots" content="noindex">\n' if ctx.get("noindex") else f'<link rel="canonical" href="{SITE}{path}">\n'
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{SITE}/images/og-lobby.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:type" content="website">
{robots}<link rel="icon" href="/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#FFFDF8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,400..700;1,6..96,400..600&amp;family=Jost:wght@400;500;600&amp;family=Barlow+Condensed:wght@500;600&amp;display=swap">
<link rel="stylesheet" href="/styles.css?v={css_v}">
{structured_data(path, ctx)}</head>
<body>
{header(nav_key)}
<main id="main">
{body}</main>

{footer()}
<script src="/site.js?v={js_v}" defer></script>
</body>
</html>
"""


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SRC / "static", OUT)
    for name in ("styles.css", "site.js"):
        shutil.copy2(SRC / name, OUT / name)
    css_v = hashlib.sha1((SRC / "styles.css").read_bytes()).hexdigest()[:8]
    js_v = hashlib.sha1((SRC / "site.js").read_bytes()).hexdigest()[:8]
    for path, body_file, nav_key, title, desc, ctx in PAGES:
        target = OUT / (path.strip("/") + "/index.html" if path.endswith("/") and path != "/" else (path.strip("/") or "index.html"))
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(page(path, body_file, nav_key, title, desc, ctx, css_v, js_v))
        print("built", path, "->", target.relative_to(ROOT))
    urls = [p for p, *_rest in PAGES if not _rest[-1].get("noindex")]
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                     + "".join(f"  <url><loc>{SITE}{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    print("sitemap:", ", ".join(urls))


if __name__ == "__main__":
    main()

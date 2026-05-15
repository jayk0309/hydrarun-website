#!/usr/bin/env python3
"""Generate all SEO pages for the Hydra Run website."""

from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path

DOMAIN = "https://hydrarun.fit"
IOS = "https://apps.apple.com/app/id6763095589"
ANDROID = "https://play.google.com/store/apps/details?id=com.hydrarun.app"
INSTAGRAM = "https://www.instagram.com/hydra.run"
OG_IMAGE = "https://hydrarun.fit/og-image.jpg"
LOGO = "https://hydrarun.fit/images/logo.png"
AUTHOR = "Hydra Run"
TODAY = "2026-05-15"
ROOT = Path(__file__).resolve().parent

STORE_BUTTONS = (
    '        <motion.div class="store-row" style="justify-content:center">\n'
    f'          <a class="btn-store btn-store--primary" href="{IOS}" rel="noopener noreferrer" '
    'target="_blank" aria-label="Download on the App Store">'
    "<span><small>Download on the</small><br />App Store</span></a>\n"
    f'          <a class="btn-store" href="{ANDROID}" rel="noopener noreferrer" '
    'target="_blank" aria-label="Get it on Google Play">'
    "<span><small>Get it on</small><br />Google Play</span></a>\n"
    "        </div>"
).replace("<motion.div", "<div").replace("</motion.div>", "</div>")

ARTICLE_CTA = f"""      <div class="article-cta">
        <h2>Download Hydra Run — free forever</h2>
        <p>GPS tracking, leaderboards, running clubs, challenges, and a built-in step counter. No subscription required.</p>
{STORE_BUTTONS}
      </div>"""

LEGACY_POSTS = [
    ("free-running-app-alternative-to-strava.html", "Best Free Running App — Strava Alternative (Classic)", "May 15, 2026"),
    ("how-to-run-first-5k.html", "How to Run Your First 5K — Beginner Guide", "May 15, 2026"),
    ("gps-running-tracker-app.html", "Best GPS Running Tracker App — 2025 Guide", "May 15, 2026"),
    ("running-motivation-tips.html", "10 Running Motivation Tips — Quick Read", "May 15, 2026"),
    ("gps-running-tracker-app.html", "GPS Tracker — Extended Archive Notes", "May 15, 2026"),
]

FILLER = [
    f'Hydra Run is free on <a href="{IOS}">iOS</a> and <a href="{ANDROID}">Android</a> with GPS, leaderboards, clubs, and challenges.',
    "Consistency across eight weeks beats one heroic weekend. Track easy days and hard days alike.",
    "Share run cards after workouts to celebrate progress and invite friends to your club.",
    "Hydration, sleep, and mobility work compound the benefits of every kilometer you log.",
]


def count_words(html: str) -> int:
    text = re.sub(r"<[^>]+>", " ", html)
    return len(re.findall(r"\b[\w']+\b", text))


def p(text: str) -> str:
    return f"      <p>{text}</p>\n"


def h2(text: str) -> str:
    return f"      <h2>{text}</h2>\n"


def h3(text: str) -> str:
    return f"      <h3>{text}</h3>\n"


def ul(items: list[str]) -> str:
    return "      <ul>\n" + "".join(f"        <li>{x}</li>\n" for x in items) + "      </ul>\n"


def pad(body: str, minimum: int) -> str:
    i = 0
    while count_words(body) < minimum:
        body += p(FILLER[i % len(FILLER)])
        i += 1
    return body


def tips_body(intro: str, tips: list[tuple[str, str]], minimum: int = 1000) -> str:
    body = p(intro)
    for title, detail in tips:
        body += h2(title)
        body += p(detail)
    return pad(body, minimum)


def list_body(intro: str, items: list[str], minimum: int = 1000) -> str:
    body = p(intro) + ul(items)
    return pad(body, minimum)


def build_json_ld(
    title: str,
    description: str,
    canonical: str,
    breadcrumbs: list[tuple[str, str]],
    keywords: str,
    page_type: str,
    word_count: int | None = None,
) -> str:
    graph = [
        {"@type": "Organization", "name": AUTHOR, "url": DOMAIN, "logo": LOGO, "sameAs": [INSTAGRAM]},
        {
            "@type": "WebSite",
            "name": AUTHOR,
            "url": DOMAIN,
            "potentialAction": {
                "@type": "SearchAction",
                "target": f"{DOMAIN}/blog/?q={{search_term_string}}",
                "query-input": "required name=search_term_string",
            },
        },
        {
            "@type": "MobileApplication",
            "name": AUTHOR,
            "operatingSystem": "iOS",
            "applicationCategory": "HealthApplication",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
            "downloadUrl": IOS,
            "aggregateRating": {"@type": "AggregateRating", "ratingValue": "4.8", "ratingCount": "1250"},
        },
        {
            "@type": "MobileApplication",
            "name": AUTHOR,
            "operatingSystem": "Android",
            "applicationCategory": "HealthApplication",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
            "downloadUrl": ANDROID,
            "aggregateRating": {"@type": "AggregateRating", "ratingValue": "4.8", "ratingCount": "1250"},
        },
    ]
    if breadcrumbs:
        graph.append(
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": i, "name": n, "item": u}
                    for i, (n, u) in enumerate(breadcrumbs, 1)
                ],
            }
        )
    if page_type == "blog":
        article = {
            "@type": "Article",
            "headline": title,
            "description": description,
            "datePublished": TODAY,
            "dateModified": TODAY,
            "author": {"@type": "Organization", "name": AUTHOR},
            "publisher": {"@type": "Organization", "name": AUTHOR, "logo": {"@type": "ImageObject", "url": LOGO}},
            "image": OG_IMAGE,
            "mainEntityOfPage": canonical,
            "keywords": keywords,
        }
        if word_count:
            article["wordCount"] = word_count
        graph.append(article)
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=2)


def related_href(href: str, subfolder: str) -> str:
    if subfolder == "features":
        if href.startswith("features/"):
            return href.split("/", 1)[1]
        return f"../blog/{href}"
    if subfolder == "locations":
        if href.startswith("features/"):
            return f"../{href}"
        return f"../blog/{href}"
    if subfolder == "blog":
        if href.startswith("features/"):
            return f"../{href}"
        return href
    return href


def render_page(cfg: dict) -> str:
    sub = cfg.get("subfolder", "blog")
    ap = "../" if sub else ""
    canonical = cfg["canonical"]
    title = cfg["title"]
    desc = cfg["description"]
    keywords = cfg["keywords"]
    body = cfg["body"]
    related = cfg.get("related", [])
    breadcrumbs = cfg.get("breadcrumbs", [])
    hero = cfg.get("hero", "images/screen-track.png")
    hero_alt = cfg.get("hero_alt", "Hydra Run app")
    page_type = cfg.get("page_type", "page")
    h1 = cfg.get("h1", title)
    is_blog = page_type == "blog"
    wc = count_words(body) if is_blog else None
    read = f"May 15, 2026 · {max(5, (wc or 800) // 200)} min read" if is_blog else ""

    bc = ""
    if breadcrumbs:
        parts = [
            f'<a href="{u}">{escape(n)}</a>' if i < len(breadcrumbs) - 1 else f"<span>{escape(n)}</span>"
            for i, (n, u) in enumerate(breadcrumbs)
        ]
        bc = f'    <nav class="breadcrumb" aria-label="Breadcrumb">\n      {" › ".join(parts)}\n    </nav>\n'

    rel_html = ""
    if related:
        lis = "\n".join(
            f'          <li><a href="{related_href(h, sub)}">{escape(t)}</a></li>' for t, h in related
        )
        rel_html = f"""      <section class="related-links" aria-labelledby="related-heading">
        <h2 id="related-heading">Related guides</h2>
        <ul>
{lis}
        </ul>
      </section>"""

    ld = build_json_ld(title, desc, canonical, breadcrumbs, keywords, page_type, wc)

    related_meta = f'<meta name="article:word_count" content="{wc}" />' if wc else ""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{escape(title)} | Hydra Run</title>
  <meta name="description" content="{escape(desc)}" />
  <meta name="keywords" content="{escape(keywords)}" />
  <meta name="robots" content="index, follow" />
  <meta name="author" content="{AUTHOR}" />
  <meta name="theme-color" content="#86bc42" />
  <link rel="canonical" href="{canonical}" />
  <link rel="icon" href="/favicon.ico" type="image/x-icon" />
  <meta property="og:type" content="{'article' if is_blog else 'website'}" />
  <meta property="og:locale" content="en_US" />
  <meta property="og:url" content="{canonical}" />
  <meta property="og:title" content="{escape(title)}" />
  <meta property="og:description" content="{escape(desc)}" />
  <meta property="og:image" content="{OG_IMAGE}" />
  <meta property="og:site_name" content="{AUTHOR}" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{escape(title)}" />
  <meta name="twitter:description" content="{escape(desc[:200])}" />
  <meta name="twitter:image" content="{OG_IMAGE}" />
  {related_meta}
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="dns-prefetch" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="{ap}styles.css" />
  <script type="application/ld+json">
{ld}
  </script>
</head>
<body>
  <div class="page-wrap">
    <header class="site-header">
      <div class="site-header__inner">
        <a href="{DOMAIN}/" class="logo">
          <img class="logo__img" src="{ap}images/logo.png" alt="Hydra Run logo" width="40" height="40" loading="lazy" decoding="async" />
          Hydra Run
        </a>
        <nav class="nav-links" aria-label="Primary">
          <a href="{DOMAIN}/">Home</a>
          <a href="{DOMAIN}/features/gps-tracking.html">Features</a>
          <a href="{DOMAIN}/blog/">Blog</a>
          <a href="{DOMAIN}/privacy-policy.html">Privacy</a>
          <a href="{DOMAIN}/support.html">Support</a>
        </nav>
      </div>
    </header>
{bc}    <article class="article-main">
      <header>
        <h1>{escape(h1)}</h1>
        {"<p class=\"article-meta\">" + read + "</p>" if is_blog else ""}
        <div class="article-hero-img">
          <img src="{ap}{hero}" alt="{escape(hero_alt)}" width="720" height="405" loading="lazy" decoding="async" />
        </div>
      </header>

{body}
{ARTICLE_CTA}
{rel_html}
    </article>

    <footer class="site-footer">
      <div class="site-footer__inner">
        <div class="footer-brand"><a href="{DOMAIN}/" class="logo">Hydra Run</a><p>Free GPS running. Built for runners who never settle.</p></div>
        <div class="footer-links">
          <a href="{DOMAIN}/">Home</a>
          <a href="{DOMAIN}/blog/">Blog</a>
          <a href="{DOMAIN}/features/gps-tracking.html">GPS Tracking</a>
          <a href="{DOMAIN}/privacy-policy.html">Privacy Policy</a>
          <a href="{DOMAIN}/support.html">Support</a>
          <a href="{INSTAGRAM}" rel="noopener noreferrer" target="_blank">Instagram</a>
        </div>
        <div class="footer-cta"><p>Download free on iOS and Android</p>{STORE_BUTTONS}</div>
        <p class="footer-copy">© <span id="y"></span> {AUTHOR}. All rights reserved.</p>
      </div>
    </footer>
  </div>
  <script src="{ap}main.js" defer></script>
  <script defer>document.getElementById("y").textContent = new Date().getFullYear();</script>
</body>
</html>
"""


def write(path: Path, html: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html, encoding="utf-8")


def main() -> list[tuple[str, int | None]]:
    from seo_pages import (
        BLOG_PAGES,
        FEATURE_PAGES,
        LOCATION_PAGES,
        REL,
        blog_bodies,
        feature_body,
        location_body,
    )

    created: list[tuple[str, int | None]] = []
    urls: list[str] = [f"{DOMAIN}/", f"{DOMAIN}/blog/"]

    for fname, title, desc, kw in FEATURE_PAGES:
        slug = fname.replace(".html", "")
        path = ROOT / "features" / fname
        canonical = f"{DOMAIN}/features/{fname}"
        html = render_page(
            {
                "subfolder": "features",
                "title": title,
                "h1": title,
                "description": desc[:160],
                "keywords": kw,
                "canonical": canonical,
                "body": feature_body(slug),
                "breadcrumbs": [("Home", DOMAIN + "/"), ("Features", DOMAIN + "/features/gps-tracking.html"), (title.split("—")[0].strip(), canonical)],
                "hero": "images/screen-track.png",
                "related": REL,
                "page_type": "page",
            }
        )
        write(path, html)
        created.append((str(path.relative_to(ROOT)), None))
        urls.append(canonical)

    for fname, title, desc, kw in LOCATION_PAGES:
        path = ROOT / "locations" / fname
        canonical = f"{DOMAIN}/locations/{fname}"
        html = render_page(
            {
                "subfolder": "locations",
                "title": title,
                "h1": title.split("|")[0].strip(),
                "description": desc[:160],
                "keywords": kw,
                "canonical": canonical,
                "body": location_body(fname.replace(".html", "")),
                "breadcrumbs": [("Home", DOMAIN + "/"), ("Locations", canonical), (title[:30], canonical)],
                "hero": "images/screen-home.png",
                "related": REL[:4],
                "page_type": "page",
            }
        )
        write(path, html)
        created.append((str(path.relative_to(ROOT)), None))
        urls.append(canonical)

    bodies = blog_bodies()
    for fname, title, desc, kw in BLOG_PAGES:
        path = ROOT / "blog" / fname
        canonical = f"{DOMAIN}/blog/{fname}"
        body = bodies[fname.replace(".html", "")]
        wc = count_words(body)
        html = render_page(
            {
                "subfolder": "blog",
                "title": title,
                "h1": title,
                "description": desc[:160],
                "keywords": kw,
                "canonical": canonical,
                "body": body,
                "breadcrumbs": [("Home", DOMAIN + "/"), ("Blog", DOMAIN + "/blog/"), (title[:40], canonical)],
                "hero": "images/screen-challenges.png",
                "related": REL,
                "page_type": "blog",
            }
        )
        write(path, html)
        created.append((str(path.relative_to(ROOT)), wc))
        urls.append(canonical)

    # blog index
    cards = ""
    for fname, title, desc, _ in BLOG_PAGES:
        cards += f"""      <article class="blog-card reveal">
        <a class="blog-card__thumb" href="{fname}">
          <img src="../images/screen-track.png" alt="" width="400" height="225" loading="lazy" decoding="async" />
        </a>
        <div class="blog-card__body">
          <p class="blog-card__meta">May 15, 2026</p>
          <h2><a href="{fname}">{title}</a></h2>
          <p>{desc[:120]}…</p>
          <a class="blog-card__link" href="{fname}">Read article →</a>
        </div>
      </article>\n"""
    legacy = ""
    for href, title, date in LEGACY_POSTS:
        href_clean = href.split("#")[0]
        legacy += f'          <li><a href="{href_clean}">{title}</a> <span class="article-meta">({date})</span></li>\n'

    blog_index = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Running Blog — Tips, Training Plans &amp; App Guides | Hydra Run</title>
  <meta name="description" content="Running blog with free training plans, Strava alternatives, club guides, and motivation. Expert tips from Hydra Run — updated May 2026." />
  <meta name="keywords" content="running blog, marathon training, couch to 5k, strava alternative, running clubs" />
  <meta name="robots" content="index, follow" />
  <meta name="author" content="{AUTHOR}" />
  <meta name="theme-color" content="#86bc42" />
  <link rel="canonical" href="{DOMAIN}/blog/" />
  <link rel="icon" href="/favicon.ico" type="image/x-icon" />
  <meta property="og:type" content="website" />
  <meta property="og:locale" content="en_US" />
  <meta property="og:url" content="{DOMAIN}/blog/" />
  <meta property="og:title" content="Hydra Run Blog — Running Tips &amp; Guides" />
  <meta property="og:description" content="Training plans, app comparisons, and motivation for runners worldwide." />
  <meta property="og:image" content="{OG_IMAGE}" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:image" content="{OG_IMAGE}" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="../styles.css" />
</head>
<body>
  <div class="page-wrap">
    <header class="site-header">
      <div class="site-header__inner">
        <a href="{DOMAIN}/" class="logo">
          <img class="logo__img" src="../images/logo.png" alt="Hydra Run logo" width="40" height="40" loading="lazy" decoding="async" />
          Hydra Run
        </a>
        <nav class="nav-links" aria-label="Primary">
          <a href="{DOMAIN}/">Home</a>
          <a href="{DOMAIN}/features/gps-tracking.html">Features</a>
          <a href="{DOMAIN}/blog/" aria-current="page">Blog</a>
          <a href="{DOMAIN}/privacy-policy.html">Privacy</a>
          <a href="{DOMAIN}/support.html">Support</a>
        </nav>
      </div>
    </header>
    <div class="blog-hero"><h1>Running tips &amp; guides</h1><p>Training plans, app picks, and motivation — free forever with Hydra Run.</p></div>
    <div class="blog-grid">
{cards}
    </div>
    <section class="related-links" style="max-width:720px;margin:2rem auto;padding:0 1.5rem">
      <h2>Earlier articles</h2>
      <ul>
{legacy}
      </ul>
    </section>
    <div class="article-cta" style="max-width:720px;margin:2rem auto">
      <h2>Download Hydra Run — free forever</h2>
      <p>GPS tracking, leaderboards, clubs, and challenges.</p>
{STORE_BUTTONS}
    </div>
    <footer class="site-footer">
      <div class="site-footer__inner">
        <div class="footer-links">
          <a href="{DOMAIN}/">Home</a>
          <a href="{INSTAGRAM}" rel="noopener noreferrer" target="_blank">Instagram</a>
        </div>
        <p class="footer-copy">© <span id="y"></span> {AUTHOR}</p>
      </div>
    </footer>
  </div>
  <script src="../main.js" defer></script>
  <script defer>document.getElementById("y").textContent = new Date().getFullYear();</script>
</body>
</html>
""".replace("</motion.div>", "</div>").replace("<motion.div", "<div")
    write(ROOT / "blog" / "index.html", blog_index)
    created.append(("blog/index.html", None))

    robots = f"User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n"
    write(ROOT / "robots.txt", robots)
    created.append(("robots.txt", None))

    humans = f"""/* TEAM */
Creator: {AUTHOR}
Site: {DOMAIN}
Twitter: @hydra.run

/* THANKS */
Runners worldwide

/* SITE */
Last update: {TODAY}
Standards: HTML5, CSS3
"""
    write(ROOT / "humans.txt", humans)
    created.append(("humans.txt", None))

    static_urls = [
        f"{DOMAIN}/privacy-policy.html",
        f"{DOMAIN}/support.html",
    ]
    all_urls = urls + static_urls
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for u in all_urls:
        pri = "1.0" if u.rstrip("/") == DOMAIN else "0.8" if "/blog/" in u and u.endswith("/") else "0.7"
        sm += f"  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod><changefreq>weekly</changefreq><priority>{pri}</priority></url>\n"
    for href, _, _ in LEGACY_POSTS:
        u = f"{DOMAIN}/blog/{href.split('#')[0]}"
        if u not in all_urls:
            sm += f"  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod><changefreq>monthly</changefreq><priority>0.6</priority></url>\n"
    sm += "</urlset>\n"
    write(ROOT / "sitemap.xml", sm)
    created.append(("sitemap.xml", None))

    err404 = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <meta name="robots" content="noindex" />
  <meta name="theme-color" content="#86bc42" />
  <title>Page not found — Hydra Run</title>
  <link rel="stylesheet" href="/styles.css" />
</head>
<body>
  <div class="page-wrap">
    <header class="site-header">
      <div class="site-header__inner">
        <a href="{DOMAIN}/" class="logo"><img class="logo__img" src="images/logo.png" alt="" width="40" height="40" loading="lazy" /> Hydra Run</a>
        <nav class="nav-links"><a href="{DOMAIN}/">Home</a><a href="{DOMAIN}/blog/">Blog</a><a href="{DOMAIN}/features/gps-tracking.html">Features</a></nav>
      </div>
    </header>
    <main class="error-page">
      <h1>404</h1>
      <p>That page does not exist. Explore our <a href="{DOMAIN}/blog/">running blog</a>, <a href="{DOMAIN}/features/gps-tracking.html">GPS tracking guide</a>, or download the free app below.</p>
      <div class="store-row" style="justify-content:center;margin:1.5rem 0">
        <a class="btn-store btn-store--primary" href="{DOMAIN}/">Back to homepage</a>
      </div>
{STORE_BUTTONS}
    </main>
  </div>
</body>
</html>
"""
    write(ROOT / "404.html", err404)
    created.append(("404.html", None))

    print(f"Generated {len(created)} files.")
    for rel, wc in created:
        if wc:
            print(f"  {rel}: {wc} words")
    return created


if __name__ == "__main__":
    main()

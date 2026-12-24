#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static Site Generator for Kamal Yojana Guide (Hindi + English).

Outputs pure semantic HTML5, zero-dependency CSS/JS, JSON-LD, sitemap.xml
with hreflang, robots.txt, ads.txt, llms.txt, and llms-full.txt into dist/.
"""

import html
import json
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
DIST = ROOT / "dist"

sys.path.insert(0, str(SRC))

from content.ui_strings import FOOTER_TRUST_LINKS, NAV_ITEMS, UI  # noqa: E402
from content.pages_core_hi import PAGES_CORE_HI  # noqa: E402
from content.pages_trust_hi import PAGES_TRUST_HI  # noqa: E402
from content.pages_core_en import PAGES_CORE_EN  # noqa: E402
from content.pages_trust_en import PAGES_TRUST_EN  # noqa: E402
from content.seo_overview import OVERVIEW_BAND  # noqa: E402

NEWS_PATH = SRC / "data" / "latest_news.json"


def page_path(lang: str, slug: str) -> str:
    if lang == "hi":
        return "/" if not slug else f"/{slug}/"
    return "/en/" if not slug else f"/en/{slug}/"


def output_file(lang: str, slug: str) -> Path:
    if lang == "hi":
        return DIST / "index.html" if not slug else DIST / slug / "index.html"
    return DIST / "en" / "index.html" if not slug else DIST / "en" / slug / "index.html"


def render_ad_slot(cfg: dict, lang: str, slot_key: str) -> str:
    ads = cfg["adsense"]
    ui = UI[lang]
    slot_id = ads["slots"].get(slot_key, "")
    if ads.get("enabled") and ads.get("client_id") and slot_id:
        return (
            f'<aside class="ad-slot no-print" aria-label="{html.escape(ui["ad_label"])}">'
            f'<span class="ad-slot-label">{html.escape(ui["ad_label"])}</span>'
            f'<ins class="adsbygoogle" style="display:block" '
            f'data-ad-client="{html.escape(ads["client_id"])}" '
            f'data-ad-slot="{html.escape(slot_id)}" '
            f'data-ad-format="auto" data-full-width-responsive="true"></ins>'
            f'<script>(adsbygoogle = window.adsbygoogle || []).push({{}});</script>'
            f'</aside>'
        )
    if ads.get("show_preview_placeholders"):
        return (
            f'<aside class="ad-slot no-print" aria-label="{html.escape(ui["ad_label"])}">'
            f'<span class="ad-slot-label">{html.escape(ui["ad_label"])}</span>'
            f'<div class="ad-placeholder">{html.escape(ui["ad_preview_text"])}</div>'
            f'</aside>'
        )
    return ""


def render_news_section(news_data: dict, lang: str, limit: int = 6, show_all_link: bool = True) -> str:
    items = news_data.get("items", [])[:limit]
    if not items:
        return ""
    heading = 'Latest News About "CM Kamal Yojana"' if lang == "en" else 'ताज़ा खबरें: "CM Kamal Yojana" से जुड़े बड़े अपडेट'
    updated_label = "News updated:" if lang == "en" else "खबरें अपडेट:"
    updated_val = news_data.get("last_refreshed_en") if lang == "en" else news_data.get("last_refreshed_hi")
    read_more = "Read More ↗" if lang == "en" else "पूरी खबर पढ़ें ↗"
    gnews_url = news_data.get("google_news_url_en") if lang == "en" else news_data.get("google_news_url_hi")
    gtrends_url = news_data.get("google_trends_url", "")
    gnews_lbl = "Google News Live ↗" if lang == "en" else "Google News पर ताज़ा खबरें ↗"
    gtrends_lbl = "Google Trends (India) ↗" if lang == "en" else "Google Trends देखें ↗"
    all_link_html = (
        f'<a href="{page_path(lang, "news")}">{"View all news →" if lang == "en" else "सभी ताज़ा खबरें देखें →"}</a>'
        if show_all_link else ""
    )

    cards = []
    for it in items:
        title = it["title_en"] if lang == "en" else it["title_hi"]
        summary = it["summary_en"] if lang == "en" else it["summary_hi"]
        cards.append(
            f'<article class="news-card">'
            f'<div class="news-meta">'
            f'<span class="news-source">{html.escape(it["source"])}</span>'
            f'<time datetime="{html.escape(it["published_date"])}">{html.escape(it["published_date"])}</time>'
            f'</div>'
            f'<h3>{html.escape(title)}</h3>'
            f'<p>{html.escape(summary)}</p>'
            f'<a class="news-more" href="{html.escape(it["url"])}" rel="nofollow noopener noreferrer" target="_blank">{html.escape(read_more)}</a>'
            f'</article>'
        )

    return (
        f'<section class="news-section" aria-labelledby="latest-news-heading">'
        f'<h2 id="latest-news-heading">{html.escape(heading)}</h2>'
        f'<div class="news-toolbar">'
        f'<span><strong>{html.escape(updated_label)}</strong> {html.escape(updated_val or "")}</span>'
        f'<div class="news-toolbar-links">'
        f'{all_link_html}'
        f'<a href="{html.escape(gnews_url)}" rel="nofollow noopener noreferrer" target="_blank">{html.escape(gnews_lbl)}</a>'
        f'<a href="{html.escape(gtrends_url)}" rel="nofollow noopener noreferrer" target="_blank">{html.escape(gtrends_lbl)}</a>'
        f'</div>'
        f'</div>'
        f'<div class="news-grid">{"".join(cards)}</div>'
        f'</section>'
    )


def build_news_page(news_data: dict, lang: str) -> dict:
    section_html = render_news_section(news_data, lang, limit=12, show_all_link=False)
    if lang == "hi":
        return {
            "slug": "news",
            "title": "CM Kamal Yojana Latest News 2026 — ₹10,000 किस्त व पोर्टल की ताज़ा खबरें",
            "meta_desc": "CM Kamal Yojana UP की ताज़ा खबरें एक जगह: वाराणसी पहली किस्त, 2.79 करोड़ रजिस्ट्रेशन, दूसरी किस्त नियम, status check और Google News अपडेट (हर 5 घंटे में ताज़ा)।",
            "h1": 'CM Kamal Yojana ताज़ा खबरें (Latest News & Updates)',
            "keywords": "CM Kamal Yojana news, latest news today, 10000 kist news, Varanasi launch, cmkamal.up.gov.in update, सीएम कमल योजना ताज़ा खबर",
            "lead": "योजना से जुड़ी विश्वसनीय और अलग-अलग ताज़ा खबरें — कोई दोहराव नहीं। हर खबर के साथ उसका छोटा सार और मूल स्रोत पर 'पूरी खबर पढ़ें' लिंक दिया गया है।",
            "breadcrumb_label": "ताज़ा खबरें",
            "show_sources": True,
            "body_html": (
                '<div class="answer-box">'
                '<p class="answer-box-title">ताज़ा अपडेट नोट</p>'
                '<p>हमारी समाचार सूची हर 5 घंटे में नई खबरों की जांच करती है और पहले दिखाई जा चुकी खबरों को दोबारा नहीं दोहराती। हर लिंक <strong>nofollow</strong> के साथ मूल समाचार वेबसाइट पर खुलता है।</p>'
                '</div>'
                + section_html
            ),
        }
    return {
        "slug": "news",
        "title": "CM Kamal Yojana Latest News 2026 — Verified UP Scheme Updates",
        "meta_desc": "Latest deduplicated news about Uttar Pradesh's CM Kamal Yojana: Varanasi Phase 1 launch, 2.79 crore registrations, second-instalment rules, and registration updates.",
        "h1": 'Latest News About "CM Kamal Yojana"',
        "keywords": "CM Kamal Yojana latest news, Uttar Pradesh scheme updates, Varanasi launch, first instalment news, DBT status update",
        "lead": "Curated, non-duplicate news summaries covering Uttar Pradesh's Mukhyamantri Karmasheel Atmanirbhar Mahila Labh Yojana, with Read More links to original publishers.",
        "breadcrumb_label": "Latest News",
        "show_sources": True,
        "body_html": (
            '<div class="answer-box">'
            '<p class="answer-box-title">Update Policy</p>'
            '<p>Our automated news fetcher checks Google News RSS every 5 hours, filters out duplicate stories against our history log, and links each item to its original publisher with <code>rel="nofollow"</code>.</p>'
            '</div>'
            + section_html
        ),
    }


def render_overview_band(lang: str) -> str:
    band = OVERVIEW_BAND[lang]
    return (
        f'<section class="overview-band" aria-labelledby="overview-band-heading">'
        f'<div class="container">'
        f'<div class="overview-card">'
        f'<h2 id="overview-band-heading">{html.escape(band["heading"])}</h2>'
        f'{band["html"]}'
        f'</div>'
        f'</div>'
        f'</section>'
    )


def render_sources(cfg: dict, lang: str) -> str:
    ui = UI[lang]
    rows = []
    for s in cfg["sources"]:
        name = s["name_hi"] if lang == "hi" else s["name_en"]
        stype = s["type_hi"] if lang == "hi" else s["type_en"]
        rows.append(
            f'<tr>'
            f'<td><a href="{html.escape(s["url"])}" rel="noopener noreferrer" target="_blank">{html.escape(name)} ↗</a></td>'
            f'<td>{html.escape(stype)}</td>'
            f'</tr>'
        )
    return (
        f'<section class="article-body" aria-labelledby="sources-heading">'
        f'<h2 id="sources-heading">{html.escape(ui["sources_heading"])}</h2>'
        f'<p>{html.escape(ui["sources_intro"])}</p>'
        f'<div class="table-wrap"><table>'
        f'<thead><tr><th>{html.escape(ui["source_col_name"])}</th><th>{html.escape(ui["source_col_type"])}</th></tr></thead>'
        f'<tbody>{"".join(rows)}</tbody>'
        f'</table></div>'
        f'</section>'
    )


def build_json_ld(cfg: dict, lang: str, page: dict, canonical: str) -> str:
    ui = UI[lang]
    site_url = cfg["site_url"].rstrip("/")
    pub_name = cfg["publisher_name_hi"] if lang == "hi" else cfg["publisher_name_en"]
    graph = [
        {
            "@type": "WebSite",
            "@id": f"{site_url}/#website",
            "url": f"{site_url}/",
            "name": cfg["brand_hi"] if lang == "hi" else cfg["brand_en"],
            "inLanguage": ["hi-IN", "en-IN"],
        },
        {
            "@type": "Organization",
            "@id": f"{site_url}/#publisher",
            "name": pub_name,
            "url": f"{site_url}/",
            "logo": f"{site_url}/assets/favicon.svg",
            "description": (
                "Independent non-government informational guide for CM Kamal Yojana Uttar Pradesh."
            ),
        },
        {
            "@type": "Article",
            "headline": page["h1"],
            "description": page["meta_desc"],
            "inLanguage": ui["html_lang"],
            "datePublished": cfg["last_updated_iso"],
            "dateModified": cfg["last_updated_iso"],
            "mainEntityOfPage": canonical,
            "author": {"@type": "Organization", "name": ui["author_value"]},
            "publisher": {"@id": f"{site_url}/#publisher"},
            "about": {
                "@type": "Thing",
                "name": "CM Kamal Yojana (Mukhyamantri Karmasheel Atmanirbhar Mahila Labh Yojana)",
                "sameAs": cfg["official_portal_url"],
            },
            **({"keywords": page["keywords"]} if page.get("keywords") else {}),
        },
    ]

    if not page.get("is_home"):
        home_url = f"{site_url}{page_path(lang, '')}"
        graph.append(
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": ui["home_crumb"], "item": home_url},
                    {"@type": "ListItem", "position": 2, "name": page["breadcrumb_label"], "item": canonical},
                ],
            }
        )

    if page.get("faq_schema"):
        graph.append(
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": item["q"],
                        "acceptedAnswer": {"@type": "Answer", "text": item["a"]},
                    }
                    for item in page["faq_schema"]
                ],
            }
        )

    payload = {"@context": "https://schema.org", "@graph": graph}
    return f'<script type="application/ld+json">{json.dumps(payload, ensure_ascii=False)}</script>'


def render_page(cfg: dict, lang: str, page: dict, news_data: dict) -> str:
    ui = UI[lang]
    other_lang = "en" if lang == "hi" else "hi"
    site_url = cfg["site_url"].rstrip("/")
    slug = page["slug"]

    hi_url = f"{site_url}{page_path('hi', slug)}"
    en_url = f"{site_url}{page_path('en', slug)}"
    canonical = hi_url if lang == "hi" else en_url
    other_href = page_path(other_lang, slug)
    home_href = page_path(lang, "")
    updated_text = cfg["last_updated_hi"] if lang == "hi" else cfg["last_updated_en"]

    # Navigation
    nav_links = []
    for item in NAV_ITEMS:
        href = page_path(lang, item["slug"])
        current = ' aria-current="page"' if item["slug"] == slug else ""
        nav_links.append(f'<li><a href="{href}"{current}>{html.escape(item[lang])}</a></li>')

    footer_guide_links = [
        f'<li><a href="{page_path(lang, item["slug"])}">{html.escape(item[lang])}</a></li>'
        for item in NAV_ITEMS
    ]
    footer_trust_links = [
        f'<li><a href="{page_path(lang, item["slug"])}">{html.escape(item[lang])}</a></li>'
        for item in FOOTER_TRUST_LINKS
    ]

    sidebar_quick = [
        f'<li><a href="{page_path(lang, item["slug"])}">{html.escape(item[lang])}</a></li>'
        for item in NAV_ITEMS
        if item["slug"] != slug
    ]

    adsense_head = ""
    if cfg["adsense"].get("enabled") and cfg["adsense"].get("client_id"):
        cid = html.escape(cfg["adsense"]["client_id"])
        adsense_head = (
            f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={cid}" '
            f'crossorigin="anonymous"></script>'
        )

    gsc_meta = ""
    if cfg.get("google_site_verification"):
        gsc_meta = f'<meta name="google-site-verification" content="{html.escape(cfg["google_site_verification"])}">'

    ga4_head = ""
    if cfg.get("ga4_measurement_id"):
        gid = html.escape(cfg["ga4_measurement_id"])
        ga4_head = (
            f'<script async src="https://www.googletagmanager.com/gtag/js?id={gid}"></script>'
            f'<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}'
            f'gtag("js",new Date());gtag("config","{gid}");</script>'
        )

    ad_top = render_ad_slot(cfg, lang, "top_banner")
    ad_bottom = render_ad_slot(cfg, lang, "in_article_bottom")
    sources_html = render_sources(cfg, lang) if page.get("show_sources") else ""
    body_html = page["body_html"].replace("{{CONTACT_EMAIL}}", html.escape(cfg["contact_email"]))
    home_news_html = render_news_section(news_data, lang, limit=6, show_all_link=True) if page.get("is_home") else ""
    overview_html = render_overview_band(lang) if page.get("is_home") else ""

    if page.get("is_home"):
        hero_badge = page["hero_badge"].replace("{{UPDATED_DATE}}", updated_text)
        main_open = f"""
<section class="hero">
  <div class="container">
    <span class="hero-badge">{html.escape(hero_badge)}</span>
    <h1>{html.escape(page["h1"])}</h1>
    <p class="hero-lead">{html.escape(page["lead"])}</p>
    <div class="hero-cta-row">
      <a class="btn btn-primary" href="{page_path(lang, 'eligibility')}">{"✅ अपनी पात्रता जांचें" if lang == "hi" else "✅ Check Eligibility"}</a>
      <a class="btn btn-secondary" href="{html.escape(cfg['official_portal_url'])}" rel="noopener noreferrer" target="_blank">{html.escape(ui["official_cta"])}</a>
    </div>
    <div class="meta-row">
      <span><strong>{html.escape(ui["updated_label"])}</strong> {html.escape(updated_text)}</span>
      <span><strong>{html.escape(ui["author_label"])}</strong> {html.escape(ui["author_value"])}</span>
    </div>
  </div>
</section>
<div class="container content-wrap">
  <article class="article-body" style="max-width:none;">
    {ad_top}
    {body_html}
    {home_news_html}
    {ad_bottom}
    {sources_html}
  </article>
</div>"""
    else:
        main_open = f"""
<div class="container">
  <nav class="breadcrumb" aria-label="Breadcrumb">
    <ol>
      <li><a href="{home_href}">{html.escape(ui["home_crumb"])}</a></li>
      <li aria-current="page">{html.escape(page["breadcrumb_label"])}</li>
    </ol>
  </nav>
</div>
<div class="container content-wrap">
  <div class="page-grid has-sidebar">
    <article class="article-body">
      <header class="page-header">
        <h1>{html.escape(page["h1"])}</h1>
        <p class="page-lead">{html.escape(page["lead"])}</p>
        <div class="meta-row">
          <span><strong>{html.escape(ui["updated_label"])}</strong> {html.escape(updated_text)}</span>
          <span><strong>{html.escape(ui["author_label"])}</strong> {html.escape(ui["author_value"])}</span>
        </div>
      </header>
      {ad_top}
      {body_html}
      {ad_bottom}
      {sources_html}
    </article>
    <aside class="sidebar no-print">
      <div class="sidebar-sticky">
        <div class="side-card">
          <h3>{html.escape(ui["official_box_title"])}</h3>
          <p style="font-size:0.9rem;margin:0 0 10px;">
            <a class="btn btn-primary btn-sm" style="width:100%;" href="{html.escape(cfg['official_portal_url'])}" rel="noopener noreferrer" target="_blank">{html.escape(ui["official_cta"])}</a>
          </p>
          <p style="font-size:0.88rem;margin:0 0 4px;"><strong>{html.escape(ui["official_helpline_label"])}</strong> <a href="tel:{cfg['official_helpline']}">{cfg['official_helpline']}</a></p>
          <p style="font-size:0.88rem;margin:0;"><strong>{html.escape(ui["cyber_helpline_label"])}</strong> <a href="tel:{cfg['cybercrime_helpline']}">{cfg['cybercrime_helpline']}</a></p>
        </div>
        <div class="side-card" style="margin-top:16px;">
          <h3>{html.escape(ui["quick_links_title"])}</h3>
          <ul class="side-links">{"".join(sidebar_quick)}</ul>
        </div>
      </div>
    </aside>
  </div>
</div>"""

    return f"""<!DOCTYPE html>
<html lang="{ui['html_lang']}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(page['title'])}</title>
  <meta name="description" content="{html.escape(page['meta_desc'])}">
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
  <meta name="theme-color" content="#c2410c">
  <link rel="canonical" href="{canonical}">
  <link rel="alternate" hreflang="hi-IN" href="{hi_url}">
  <link rel="alternate" hreflang="en-IN" href="{en_url}">
  <link rel="alternate" hreflang="x-default" href="{hi_url}">
  <link rel="icon" type="image/svg+xml" href="/assets/favicon.svg">
  <meta property="og:type" content="article">
  <meta property="og:locale" content="{ui['locale_og']}">
  <meta property="og:title" content="{html.escape(page['title'])}">
  <meta property="og:description" content="{html.escape(page['meta_desc'])}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:site_name" content="{html.escape(ui['brand_name'])}">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="{html.escape(page['title'])}">
  <meta name="twitter:description" content="{html.escape(page['meta_desc'])}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/assets/styles.css">
  {gsc_meta}
  {ga4_head}
  {adsense_head}
  {build_json_ld(cfg, lang, page, canonical)}
</head>
<body>
  <a class="skip-link" href="#main-content">{html.escape(ui['skip'])}</a>

  <div class="disclaimer-strip" role="note">
    <div class="container">
      <span>{html.escape(ui['disclaimer_strip'])} <a href="{html.escape(cfg['official_portal_url'])}" rel="noopener noreferrer" target="_blank">{html.escape(ui['disclaimer_link_text'])}</a></span>
      <a href="{page_path(lang, 'disclaimer')}">{html.escape("अस्वीकरण" if lang == "hi" else "Disclaimer")}</a>
    </div>
  </div>

  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="{home_href}">
        <img src="/assets/favicon.svg" alt="" width="38" height="38">
        <span class="brand-text">
          <span class="brand-name">{html.escape(ui['brand_name'])}</span>
          <span class="brand-sub">{html.escape(ui['brand_sub'])}</span>
        </span>
      </a>
      <div class="header-actions">
        <a class="lang-switch" href="{other_href}" hreflang="{UI[other_lang]['html_lang']}">
          <span aria-hidden="true">🌐</span>
          <span>{html.escape(ui['lang_switch_label'])}</span>
        </a>
        <button class="nav-toggle" type="button" data-nav-toggle aria-expanded="false" aria-controls="primary-nav" aria-label="{html.escape(ui['menu_label'])}">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/></svg>
        </button>
      </div>
    </div>
    <nav class="primary-nav" id="primary-nav" data-primary-nav aria-label="Main navigation">
      <div class="container">
        <ul class="nav-list">{"".join(nav_links)}</ul>
      </div>
    </nav>
  </header>

  <main id="main-content">
    {main_open}
  </main>
  {overview_html}

  <footer class="site-footer">
    <div class="container">
      <div class="footer-grid">
        <div>
          <h3>{html.escape(ui['footer_about_title'])}</h3>
          <p>{html.escape(ui['footer_about_text'])}</p>
          <p><strong>{html.escape(ui['official_helpline_label'])}</strong> {cfg['official_helpline']} &nbsp;|&nbsp; <strong>{html.escape(ui['cyber_helpline_label'])}</strong> {cfg['cybercrime_helpline']}</p>
        </div>
        <div>
          <h3>{html.escape(ui['footer_guide_title'])}</h3>
          <ul class="footer-links">{"".join(footer_guide_links)}</ul>
        </div>
        <div>
          <h3>{html.escape(ui['footer_trust_title'])}</h3>
          <ul class="footer-links">{"".join(footer_trust_links)}</ul>
        </div>
      </div>
      <div class="footer-bottom">
        <span>© 2026 {html.escape(ui['brand_name'])}. {html.escape(ui['footer_rights'])}</span>
        <span><a style="color:#fed7aa;" href="{other_href}" hreflang="{UI[other_lang]['html_lang']}">{html.escape(ui['lang_switch_label'])}</a></span>
      </div>
    </div>
  </footer>

  <nav class="mobile-quickbar no-print" aria-label="Mobile quick actions">
    <a href="{home_href}"><span class="qi" aria-hidden="true">🏠</span><span>{html.escape(ui['qb_home'])}</span></a>
    <a href="{page_path(lang, 'eligibility')}"><span class="qi" aria-hidden="true">✅</span><span>{html.escape(ui['qb_elig'])}</span></a>
    <a href="{page_path(lang, 'status')}"><span class="qi" aria-hidden="true">🔎</span><span>{html.escape(ui['qb_status'])}</span></a>
    <a href="{other_href}" hreflang="{UI[other_lang]['html_lang']}"><span class="qi" aria-hidden="true">🌐</span><span>{html.escape(ui['qb_lang'])}</span></a>
  </nav>

  <script src="/assets/app.js" defer></script>
</body>
</html>
"""


def write_seo_and_llm_files(cfg: dict, hi_pages: list, en_pages: list, news_data: dict) -> None:
    site_url = cfg["site_url"].rstrip("/")

    # robots.txt
    (DIST / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {site_url}/sitemap.xml\n",
        encoding="utf-8",
    )

    # ads.txt (placeholder until AdSense publisher ID is added)
    cid = cfg["adsense"]["client_id"].replace("ca-", "")
    if cfg["adsense"].get("enabled") and not cid.endswith("0000000000000000"):
        ads_txt = f"google.com, {cid}, DIRECT, f08c47fec0942fa0\n"
    else:
        ads_txt = (
            "# Replace with your approved Google AdSense publisher ID before enabling ads:\n"
            "# google.com, pub-XXXXXXXXXXXXXXXX, DIRECT, f08c47fec0942fa0\n"
        )
    (DIST / "ads.txt").write_text(ads_txt, encoding="utf-8")

    # sitemap.xml with hreflang alternates
    url_entries = []
    for p in hi_pages:
        slug = p["slug"]
        hi_u = f"{site_url}{page_path('hi', slug)}"
        en_u = f"{site_url}{page_path('en', slug)}"
        priority = "1.0" if slug == "" else ("0.9" if slug in {"eligibility", "apply", "status", "documents", "financial-aid", "scam-alert"} else "0.6")
        for loc in (hi_u, en_u):
            url_entries.append(
                f"  <url>\n"
                f"    <loc>{loc}</loc>\n"
                f"    <lastmod>{cfg['last_updated_iso']}</lastmod>\n"
                f"    <priority>{priority}</priority>\n"
                f'    <xhtml:link rel="alternate" hreflang="hi-IN" href="{hi_u}"/>\n'
                f'    <xhtml:link rel="alternate" hreflang="en-IN" href="{en_u}"/>\n'
                f'    <xhtml:link rel="alternate" hreflang="x-default" href="{hi_u}"/>\n'
                f"  </url>"
            )

    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + "\n".join(url_entries)
        + "\n</urlset>\n"
    )
    (DIST / "sitemap.xml").write_text(sitemap, encoding="utf-8")

    # llms.txt (concise discovery file for AI / LLM crawlers)
    lines = [
        f"# {cfg['brand_en']} ({cfg['brand_hi']})",
        "",
        "> Independent, non-government bilingual (Hindi & English) informational guide to Uttar Pradesh's Mukhyamantri Karmasheel Atmanirbhar Mahila Labh Yojana (CM Kamal Yojana).",
        "",
        f"Official Government Portal: {cfg['official_portal_url']}",
        f"UP CM Helpline (JanSunwai): {cfg['official_helpline']}",
        f"Cyber Fraud Helpline: {cfg['cybercrime_helpline']} ({cfg['official_cybercrime_url']})",
        f"Last Reviewed: {cfg['last_updated_iso']}",
        "",
        "## Key Verified Facts",
        "- Full Name: Mukhyamantri Karmasheel Atmanirbhar Mahila Labh Yojana (CM Kamal Yojana)",
        "- Target: ~3 crore eligible women residents of Uttar Pradesh (aged 18–60, one woman per family)",
        "- Financial Grant: ₹20,000 initial seed funding in two instalments (₹10,000 + ₹10,000)",
        "- Business Loans: Two-stage interest-free, collateral-free loans — Stage 1 up to ₹5 lakh, Stage 2 ₹5–₹10 lakh (repayable credit, distinct from grant)",
        "- Key Timeline: Announced Dec 11, 2026; Online portal live Dec 15, 2026; Phase 1 disbursement started Dec 22, 2026",
        "- Common Search Aliases: CM Kamal Yojana, cmkamal.up.gov.in, CM Kamal Yojana online apply, status check, 10000 kist, 20000 sahayata, UP mahila yojana",
        "",
        "## Latest News Summaries (Deduplicated)",
        *[
            f"- [{it['title_en']}]({it['url']}) ({it['source']}, {it['published_date']}): {it['summary_en']}"
            for it in news_data.get("items", [])[:6]
        ],
        "",
        "## Hindi Pages (Primary)",
    ]
    for p in hi_pages:
        lines.append(f"- [{p['h1']}]({site_url}{page_path('hi', p['slug'])}): {p['meta_desc']}")
    lines.append("")
    lines.append("## English Pages")
    for p in en_pages:
        lines.append(f"- [{p['h1']}]({site_url}{page_path('en', p['slug'])}): {p['meta_desc']}")

    (DIST / "llms.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # llms-full.txt (structured plain-text synthesis of verified content)
    full_lines = [
        f"# {cfg['brand_en']} — Full Reference Summary",
        f"Disclaimer: Independent non-government guide. Official portal: {cfg['official_portal_url']}",
        f"Last reviewed: {cfg['last_updated_iso']}",
        "",
    ]
    for p in en_pages:
        plain = re.sub(r"<[^>]+>", " ", p["body_html"])
        plain = html.unescape(re.sub(r"\s+", " ", plain)).strip()
        full_lines.extend([
            f"## {p['h1']} ({site_url}{page_path('en', p['slug'])})",
            p["meta_desc"],
            "",
            plain[:2400],
            "",
        ])
    (DIST / "llms-full.txt").write_text("\n".join(full_lines) + "\n", encoding="utf-8")


def main() -> None:
    cfg = json.loads((SRC / "site_config.json").read_text(encoding="utf-8"))
    news_data = json.loads(NEWS_PATH.read_text(encoding="utf-8")) if NEWS_PATH.exists() else {"items": []}

    # Clean dist/
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True, exist_ok=True)

    # Copy assets
    shutil.copytree(SRC / "assets", DIST / "assets")

    hi_pages = list(PAGES_CORE_HI) + [build_news_page(news_data, "hi")] + list(PAGES_TRUST_HI)
    en_pages = list(PAGES_CORE_EN) + [build_news_page(news_data, "en")] + list(PAGES_TRUST_EN)

    # Validate parity between Hindi & English slugs
    hi_slugs = [p["slug"] for p in hi_pages]
    en_slugs = [p["slug"] for p in en_pages]
    assert hi_slugs == en_slugs, f"Slug mismatch! HI={hi_slugs} vs EN={en_slugs}"

    for page in hi_pages:
        out = output_file("hi", page["slug"])
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render_page(cfg, "hi", page, news_data), encoding="utf-8")

    for page in en_pages:
        out = output_file("en", page["slug"])
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render_page(cfg, "en", page, news_data), encoding="utf-8")

    write_seo_and_llm_files(cfg, hi_pages, en_pages, news_data)

    print(f"Built {len(hi_pages)} Hindi + {len(en_pages)} English pages ({len(hi_pages) + len(en_pages)} total) into {DIST}")


if __name__ == "__main__":
    main()

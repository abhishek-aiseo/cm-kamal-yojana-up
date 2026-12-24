#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fetch & deduplicate CM Kamal Yojana news from Google News RSS every 5 hours.

Usage:
    python3 scripts/fetch_news.py

Deduplicates against src/data/news_history.json using canonical URLs and
normalized token overlap (Jaccard >= 0.55) so the same news is never repeated.
"""

import datetime as dt
import hashlib
import html
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "src" / "data"
NEWS_FILE = DATA_DIR / "latest_news.json"
HISTORY_FILE = DATA_DIR / "news_history.json"

RSS_HI = "https://news.google.com/rss/search?q=cm+kamal+yojana&hl=hi&gl=IN&ceid=IN:hi"
RSS_EN = "https://news.google.com/rss/search?q=cm+kamal+yojana+uttar+pradesh&hl=en-IN&gl=IN&ceid=IN:en"
MAX_ITEMS = 8


def norm_tokens(text: str) -> set[str]:
    clean = re.sub(r"[^\w\u0900-\u097F\s]", " ", text.lower())
    return {t for t in clean.split() if len(t) > 2}


def is_similar(title: str, seen_titles: list[str], threshold: float = 0.55) -> bool:
    t_set = norm_tokens(title)
    if not t_set:
        return True
    for old in seen_titles:
        o_set = norm_tokens(old)
        if not o_set:
            continue
        inter = len(t_set & o_set)
        union = len(t_set | o_set)
        if union and (inter / union) >= threshold:
            return True
    return False


def strip_html(raw: str) -> str:
    txt = re.sub(r"<[^>]+>", " ", raw or "")
    return re.sub(r"\s+", " ", html.unescape(txt)).strip()


def fetch_rss(url: str) -> list[dict]:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; KamalYojanaGuideBot/1.0)"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        xml_bytes = resp.read()
    root = ET.fromstring(xml_bytes)
    out = []
    for item in root.findall("./channel/item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        pub_raw = (item.findtext("pubDate") or "").strip()
        desc_raw = (item.findtext("description") or "").strip()
        src_el = item.find("source")
        source = src_el.text.strip() if src_el is not None and src_el.text else "Google News"

        # Strip trailing " - Source" from Google News titles
        if " - " in title:
            title = title.rsplit(" - ", 1)[0].strip()

        try:
            pub_date = parsedate_to_datetime(pub_raw).strftime("%Y-%m-%d")
        except Exception:
            pub_date = dt.date.today().isoformat()

        summary = strip_html(desc_raw)
        if source and summary.endswith(source):
            summary = summary[: -len(source)].strip(" -|")
        # If Google News RSS just repeats the headline verbatim, avoid redundant card copy
        if not summary or is_similar(summary, [title], threshold=0.6) or len(summary) < 35:
            summary = f"{source} पर प्रकाशित CM Kamal Yojana से जुड़ी यह ताज़ा रिपोर्ट पढ़ें।"
        elif len(summary) > 190:
            summary = summary[:187].rsplit(" ", 1)[0] + "..."

        if title and link:
            out.append({
                "title": title,
                "url": link,
                "source": source,
                "published_date": pub_date,
                "summary": summary,
            })
    return out


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    current = json.loads(NEWS_FILE.read_text(encoding="utf-8")) if NEWS_FILE.exists() else {"items": []}
    history = json.loads(HISTORY_FILE.read_text(encoding="utf-8")) if HISTORY_FILE.exists() else {
        "seen_ids": [], "seen_urls": [], "seen_titles": []
    }

    seen_urls = set(history.get("seen_urls", []))
    seen_titles = list(history.get("seen_titles", []))
    new_items = []

    hi_feed = fetch_rss(RSS_HI)
    en_feed = fetch_rss(RSS_EN)

    for idx, entry in enumerate(hi_feed):
        if entry["url"] in seen_urls or is_similar(entry["title"], seen_titles):
            continue
        item_id = hashlib.sha1((entry["url"] + entry["title"]).encode("utf-8")).hexdigest()[:12]
        # Pair best-effort English headline if available, else keep clean English reference
        en_match = en_feed[idx] if idx < len(en_feed) else None
        new_items.append({
            "id": item_id,
            "published_date": entry["published_date"],
            "source": entry["source"],
            "url": entry["url"],
            "title_hi": entry["title"],
            "summary_hi": entry["summary"],
            "title_en": en_match["title"] if en_match else entry["title"],
            "summary_en": (
                en_match["summary"] if en_match
                else f"Latest update published by {entry['source']} covering CM Kamal Yojana in Uttar Pradesh."
            ),
        })
        seen_urls.add(entry["url"])
        seen_titles.append(entry["title"])
        history["seen_ids"].append(item_id)
        if len(new_items) >= 4:
            break

    if not new_items:
        print("No new unique news stories found; keeping existing feed.")
        return

    now_ist = dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30)))
    current["last_refreshed_iso"] = now_ist.isoformat(timespec="seconds")
    current["last_refreshed_hi"] = now_ist.strftime("%d %b %Y, %I:%M %p IST")
    current["last_refreshed_en"] = now_ist.strftime("%B %d, %Y, %I:%M %p IST")
    current["items"] = (new_items + current.get("items", []))[:MAX_ITEMS]

    history["seen_urls"] = sorted(seen_urls)[-200:]
    history["seen_titles"] = seen_titles[-200:]
    history["seen_ids"] = history["seen_ids"][-200:]

    NEWS_FILE.write_text(json.dumps(current, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    HISTORY_FILE.write_text(json.dumps(history, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Added {len(new_items)} unique news item(s). Total retained: {len(current['items'])}")


if __name__ == "__main__":
    main()

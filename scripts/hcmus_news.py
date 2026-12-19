"""Build a static news snapshot. Retain the last good items for failed sources."""
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from html import unescape
from http.client import IncompleteRead
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from xml.etree import ElementTree

# Several HCMUS feeds reject the default Python-urllib user agent with HTTP 403.
USER_AGENT = "HCMUS-News/1.0 (+https://itsccao.pages.dev/project/toolbox/hcmus-news/)"
VIETNAM = timezone(timedelta(hours=7))

FEEDS = [
    ("rss/hcmus-nguoi-hoc", "Thông tin người học",
     "wp_json", "https://hcmus.edu.vn/wp-json/wp/v2/posts?categories=3&per_page=10"),
    ("api/ctsv-hcmus", "Cộng Tác Sinh Viên",
     "ctsv_json", "https://ctsv.hcmus.edu.vn/api/news/latest?limit=100"),
    ("rss/fit-hcmus", "fit@hcmus",
     "rss", "https://www.fit.hcmus.edu.vn/vn/feed.aspx"),
    ("rss/ktdbcl-lich-thi", "Phòng Khảo thí & Đảm bảo chất lượng - Lịch thi",
     "rss", "https://ktdbcl.hcmus.edu.vn/index.php/cong-tac-kh-o-thi/l-ch-thi-h-c-ky?format=feed&type=rss"),
    ("rss/ktdbcl-thong-bao", "Phòng Khảo thí & Đảm bảo chất lượng - Thông báo",
     "rss", "https://ktdbcl.hcmus.edu.vn/index.php/thong-bao?format=feed&type=rss"),
]


def download(url, kind):
    request = Request(url, headers={
        "User-Agent": USER_AGENT,
        "Accept": "application/rss+xml, application/xml, text/xml" if kind == "rss" else "application/json",
        "Accept-Language": "vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7",
    })
    delays = iter((2, 4))
    while True:
        try:
            with urlopen(request, timeout=30) as response:
                return response.read()
        except (OSError, IncompleteRead) as error:
            if isinstance(error, HTTPError):
                error.close()
                if error.code not in (408, 500, 502, 503, 504):
                    raise
            delay = next(delays, None)
            if delay is None:
                raise
            time.sleep(delay)


def parse_date(value, default_zone=timezone.utc):
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        date = datetime.fromisoformat(value.strip())
    except ValueError:
        try:
            date = parsedate_to_datetime(value)
        except (TypeError, ValueError, OverflowError):
            return None
    return date if date.tzinfo else date.replace(tzinfo=default_zone)


def parse(kind, raw):
    if kind == "wp_json":
        for p in json.loads(raw):
            date = parse_date(p.get("date_gmt")) or parse_date(p.get("date"), VIETNAM)
            yield (p.get("title") or {}).get("rendered"), p.get("link"), date
    elif kind == "ctsv_json":
        for p in json.loads(raw)["data"]:
            slug = p.get("slug") or p.get("idCode")
            if slug:
                date = parse_date(p.get("createdAt")) or parse_date(p.get("updatedAt"))
                yield p.get("title"), f"https://ctsv.hcmus.edu.vn/news/{slug}", date
    else:
        for p in ElementTree.fromstring(raw).iter("item"):
            date = parse_date(p.findtext("pubDate")) or parse_date(p.findtext("{*}updated"))
            yield p.findtext("title"), p.findtext("link"), date


def fetch(feed):
    key, _, kind, url = feed
    try:
        raw = download(url, kind)
        posts = {}
        for title, link, date in parse(kind, raw):
            if not link or not date:
                continue
            link = link.strip()
            title = unescape(title or "").strip() or "Thông báo mới"
            parts = urlsplit(link)
            host = parts.hostname or ""
            if parts.scheme not in ("http", "https") or not (host == "hcmus.edu.vn" or host.endswith(".hcmus.edu.vn")):
                continue
            posts[link] = dict(title=title, link=link, date=date.astimezone(timezone.utc).isoformat())
        if not posts:
            raise ValueError("Empty feed")
        return sorted(posts.values(), key=lambda p: p["date"], reverse=True)
    except Exception as error:
        print(f"::warning::{key} failed: {error}")
        return None


def build(path):
    previous = json.loads(path.read_text(encoding="utf8")) if path.exists() else []
    old = {f["key"]: f["posts"] for f in previous}
    result = []
    with ThreadPoolExecutor(max_workers=5) as pool:
        for (key, name, *_), posts in zip(FEEDS, pool.map(fetch, FEEDS)):
            result.append(dict(key=key, name=name, stale=posts is None, posts=posts or old.get(key, [])))
    if all(f["stale"] for f in result):
        sys.exit("All feeds failed")
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    build(Path(sys.argv[1]))

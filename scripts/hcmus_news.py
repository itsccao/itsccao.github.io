"""Build a static news snapshot. Retain the last good items for failed sources."""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html import unescape
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen
from xml.etree import ElementTree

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


def parse(kind, raw):
    if kind == "wp_json":
        for p in json.loads(raw):
            yield unescape(p["title"]["rendered"]), p["link"], datetime.fromisoformat(p["date_gmt"] + "+00:00")
    elif kind == "ctsv_json":
        for p in json.loads(raw)["data"]:
            slug = p["slug"] or p["idCode"]
            yield p["title"], f"https://ctsv.hcmus.edu.vn/news/{slug}", datetime.fromisoformat(p["createdAt"])
    else:
        for p in ElementTree.fromstring(raw).iter("item"):
            yield p.findtext("title"), p.findtext("link"), parsedate_to_datetime(p.findtext("pubDate"))


def fetch(feed):
    key, name, kind, url = feed
    try:
        with urlopen(url, timeout=25) as response:
            raw = response.read()
        posts = {}
        for title, link, date in parse(kind, raw):
            parts = urlsplit(link)
            host = parts.hostname or ""
            if parts.scheme not in ("http", "https") or not (host == "hcmus.edu.vn" or host.endswith(".hcmus.edu.vn")):
                continue
            posts[link] = dict(title=title.strip(), link=link, date=date.astimezone(timezone.utc).isoformat())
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

#!/usr/bin/env python3
"""Tell IndexNow (Bing, Yandex, Seznam, Naver) which hylexenergy.com URLs changed.

Why this exists: the key file has been live since the site was built, but nothing ever submitted,
so Bing learned about a change only when it next chose to crawl. Added 2026-11-13.

Usage:
  python3 scripts/indexnow.py <url> [<url> ...]     submit these URLs
  python3 scripts/indexnow.py --all                 submit every URL in sitemap.txt
  python3 scripts/indexnow.py --changed             submit what the last build changed (needs manifest)

Response codes IndexNow documents: 200 accepted, 202 accepted and pending, 400 bad request,
403 key not valid, 422 URL does not match the key's host, 429 too many requests.
Every run appends one line to indexnow.log.
"""
import json, sys, os, datetime, urllib.request, urllib.error

HOST = "www.hylexenergy.com"
KEY = "e1c5cf0b6fd88ae46c6f05277ecd5f8a"
KEY_LOCATION = f"https://{HOST}/{KEY}.txt"
ENDPOINT = "https://api.indexnow.org/indexnow"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(ROOT, "indexnow.log")
MANIFEST = os.path.join(ROOT, ".build-manifest.json")
MAX = 10000   # IndexNow's documented ceiling per request


def log(line):
    with open(LOG, "a") as f:
        f.write(f"{datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')} {line}\n")
    print(line)


def from_sitemap():
    with open(os.path.join(ROOT, "sitemap.txt")) as f:
        return [u.strip() for u in f if u.strip()]


def changed():
    """URLs whose built file differs from the manifest written by the previous deploy."""
    if not os.path.exists(MANIFEST):
        return from_sitemap()
    old = json.load(open(MANIFEST))
    new = json.load(open(MANIFEST + ".new")) if os.path.exists(MANIFEST + ".new") else {}
    if not new:
        return from_sitemap()
    return sorted(u for u, h in new.items() if old.get(u) != h)


def submit(urls):
    urls = [u for u in urls if u.startswith(f"https://{HOST}/") or u == f"https://{HOST}/"][:MAX]
    if not urls:
        log("skip: no URLs to submit")
        return 0
    body = json.dumps({"host": HOST, "key": KEY, "keyLocation": KEY_LOCATION,
                       "urlList": urls}).encode()
    req = urllib.request.Request(ENDPOINT, data=body,
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            log(f"HTTP {r.status} for {len(urls)} url(s): {', '.join(urls[:6])}"
                + (f" and {len(urls) - 6} more" if len(urls) > 6 else ""))
            return 0 if r.status in (200, 202) else 1
    except urllib.error.HTTPError as ex:
        log(f"HTTP {ex.code} for {len(urls)} url(s): {ex.read()[:200].decode('utf8', 'replace')}")
        return 1
    except Exception as ex:
        log(f"FAILED {type(ex).__name__}: {ex}")
        return 1


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        print(__doc__)
        sys.exit(2)
    urls = from_sitemap() if a[0] == "--all" else changed() if a[0] == "--changed" else a
    sys.exit(submit(urls))

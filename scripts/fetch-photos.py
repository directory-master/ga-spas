#!/usr/bin/env python3
"""Download every Bing "Featured image" in the spa store and save it locally as
WebP, so cards serve /images/spas/<hash>.webp instead of hotlinking bing.com.

    python3 scripts/fetch-photos.py          # then: node scripts/import-csv.mjs && npm run build:pages

- File name = first 16 hex chars of sha1(<original Bing URL>) — the importer
  (scripts/import-csv.mjs → localPhoto) computes the same hash, and uses the
  local file only if it exists (else keeps the Bing URL as a fallback).
- Idempotent: files already on disk are skipped, so re-running after an import
  only fetches the new spas.
- Images are re-encoded as WebP (quality 78), capped at 640px wide.
"""
import glob
import hashlib
import io
import json
import os
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OUT = os.path.join(ROOT, 'images', 'spas')
MAX_W = 640
QUALITY = 78
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15'


def photo_name(url):
    return hashlib.sha1(url.encode('utf-8')).hexdigest()[:16] + '.webp'


def is_bing(url):
    return isinstance(url, str) and '.bing.com/' in url


def fetch(url):
    dest = os.path.join(OUT, photo_name(url))
    if os.path.exists(dest):
        return 'skip', url
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=20) as r:
                data = r.read()
            im = Image.open(io.BytesIO(data))
            im = im.convert('RGB')
            if im.width > MAX_W:
                im = im.resize((MAX_W, round(im.height * MAX_W / im.width)), Image.LANCZOS)
            tmp = dest + '.tmp'
            im.save(tmp, 'WEBP', quality=QUALITY, method=6)
            os.replace(tmp, dest)
            return 'ok', url
        except Exception as e:  # noqa: BLE001 — report and move on
            err = e
            time.sleep(1 + attempt * 2)
    return f'fail ({err})', url


def main():
    os.makedirs(OUT, exist_ok=True)
    urls = set()
    for f in glob.glob(os.path.join(ROOT, 'data', 'cities', '*.json')):
        for row in json.load(open(f, encoding='utf-8')):
            u = row.get('Featured image')
            if is_bing(u):
                urls.add(u)
    urls = sorted(urls)
    print(f'{len(urls)} unique Bing photos in the store')
    counts = {'ok': 0, 'skip': 0, 'fail': 0}
    fails = []
    with ThreadPoolExecutor(max_workers=6) as pool:
        for i, (status, url) in enumerate(pool.map(fetch, urls), 1):
            key = 'fail' if status.startswith('fail') else status
            counts[key] += 1
            if key == 'fail':
                fails.append((status, url))
            if i % 200 == 0:
                print(f'  {i}/{len(urls)} …', counts)
    print('done:', counts)
    for status, url in fails[:20]:
        print('  ', status, url)
    total = sum(os.path.getsize(p) for p in glob.glob(os.path.join(OUT, '*.webp')))
    print(f'images/spas/: {len(glob.glob(os.path.join(OUT, "*.webp")))} files, {total / 1e6:.1f} MB')
    return 1 if fails and not counts['ok'] and not counts['skip'] else 0


if __name__ == '__main__':
    sys.exit(main())

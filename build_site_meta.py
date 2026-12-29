#!/usr/bin/env python3
"""يضبط روابط الميتا (og:image, twitter:image, og:url, canonical) على دومين النشر.

لا يوجد اسم دومين مكتوب في الملفات: السكربت يقرأه من أول متغيّر متاح:
  SITE_URL → URL (Netlify) → DEPLOY_PRIME_URL (Netlify) → RENDER_EXTERNAL_URL (Render)

عند شراء نطاق جديد يكفي تحديث نطاق النشر (أو SITE_URL) — لا حاجة لتعديل الميتا.
وإن لم يتوفر أي متغيّر تُترك الروابط نسبية (تعمل في معظم المنصات).
"""
import os
import pathlib
import re
from urllib.parse import urlparse

ROOT = pathlib.Path(__file__).resolve().parent
OLD_DOMAINS = ('https://althenayanfarms.app', 'http://althenayanfarms.app')


def site_base():
    for name in ('SITE_URL', 'URL', 'DEPLOY_PRIME_URL', 'RENDER_EXTERNAL_URL'):
        value = os.environ.get(name, '').strip()
        if value.startswith(('http://', 'https://')):
            return value.rstrip('/')
    return ''


BASE = site_base()


def to_path(value):
    value = value.strip()
    if value.startswith(('http://', 'https://', '//')):
        value = urlparse(value if not value.startswith('//') else 'https:' + value).path or '/'
    if not value.startswith('/'):
        value = '/' + value
    return value


def absolutize(value):
    path = to_path(value)
    return BASE + path if BASE else path


PATTERNS = (
    re.compile(r'(<meta\s+property="og:image"\s+content=")([^"]*)(")'),
    re.compile(r'(<meta\s+name="twitter:image"\s+content=")([^"]*)(")'),
    re.compile(r'(<meta\s+property="og:url"\s+content=")([^"]*)(")'),
    re.compile(r'(<link\s+rel="canonical"\s+href=")([^"]*)(")'),
    re.compile(r'(<link\s+rel="alternate"\s+hreflang="[^"]*"\s+href=")([^"]*)(")'),
)


def fix_file(path):
    text = path.read_text(encoding='utf-8')
    original = text
    for domain in OLD_DOMAINS:
        text = text.replace(domain, BASE)
    for pattern in PATTERNS:
        text = pattern.sub(lambda m: m.group(1) + absolutize(m.group(2)) + m.group(3), text)
    if text != original:
        path.write_text(text, encoding='utf-8')
        return True
    return False


def main():
    changed = 0
    for path in ROOT.rglob('*.html'):
        if '.git' in path.parts:
            continue
        if fix_file(path):
            changed += 1
    print('build_site_meta: base=%s | ملفات معدّلة: %d' % (BASE or '(نسبي)', changed))


if __name__ == '__main__':
    main()

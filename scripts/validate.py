#!/usr/bin/env python3
"""Validate public catalog invariants, generated detail pages, and README links."""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
ALLOWED_HOSTS = {
    'beatapi.io',
    'deepmind.google',
    'storage.googleapis.com',
    'lh3.googleusercontent.com',
}
ALLOWED_BEATAPI_PATHS = {
    '/docs/quick-guide',
    '/gallery',
    '/zh/gallery',
    '/pricing',
    '/zh/pricing',
}


def slugify(title: str) -> str:
    return re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')


def validate(items):
    if not isinstance(items, list):
        return ['catalog must be a list']
    errors, seen_ids, seen_hashes = [], set(), set()
    for index, item in enumerate(items, 1):
        if not isinstance(item, dict):
            errors.append(f'{index}: record must be an object')
            continue
        for field in ('id', 'title', 'prompt', 'source_url', 'video_url', 'video_sha256', 'source_type'):
            if not isinstance(item.get(field), str) or not item[field].strip():
                errors.append(f'{index}: missing {field}')
        if item.get('model') != 'Genie 4':
            errors.append(f'{index}: model must be Genie 4')
        if item.get('rights') != 'approved' and item.get('media_mode') != 'link-only':
            errors.append(f'{index}: rehosting rights not approved')
        for field in ('source_url', 'video_url'):
            parsed = urlparse(str(item.get(field, '')))
            if parsed.scheme != 'https' or not parsed.netloc:
                errors.append(f'{index}: invalid {field}')
        digest = item.get('video_sha256', '')
        if not isinstance(digest, str) or not re.fullmatch(r'[0-9a-f]{64}', digest):
            errors.append(f'{index}: invalid video hash')
        for name, value, seen in (('id', item.get('id'), seen_ids), ('video hash', digest, seen_hashes)):
            if value in seen:
                errors.append(f'{index}: duplicate {name}')
            seen.add(value)
    return errors


def validate_repo_files(items):
    errors = []
    hero = ROOT / 'assets/readme-hero.png'
    if not hero.exists():
        errors.append('missing assets/readme-hero.png')
    expected_pages = {f'{slugify(item["title"])}.md' for item in items}
    actual_pages = {p.name for p in (ROOT / 'prompts').glob('*.md')}
    if actual_pages != expected_pages:
        errors.append(f'prompts/*.md mismatch: missing={sorted(expected_pages - actual_pages)} extra={sorted(actual_pages - expected_pages)}')

    files_to_scan = [ROOT / 'README.md', ROOT / 'README.zh-CN.md'] + sorted((ROOT / 'prompts').glob('*.md'))
    for path in files_to_scan:
        text = path.read_text(encoding='utf-8')
        rel = path.relative_to(ROOT)
        for url in re.findall(r'https://[^\s"\'<>)\]]+', text):
            parsed = urlparse(url)
            if parsed.netloc not in ALLOWED_HOSTS:
                errors.append(f'disallowed external host {parsed.netloc} in {rel}')
            if parsed.netloc == 'beatapi.io' and parsed.path not in ALLOWED_BEATAPI_PATHS:
                errors.append(f'unverified beatapi.io route {parsed.path} in {rel}')
        # Verify all local relative links resolve
        for href in re.findall(r'(?:href|src)="(\./[^"]+)"', text):
            target = (path.parent / href).resolve()
            if not target.exists():
                errors.append(f'broken local link {href} in {rel}')
        for href in re.findall(r'\]\((\.\.?/[^)#]+)\)', text):
            target = (path.parent / href).resolve()
            if not target.exists():
                errors.append(f'broken markdown link {href} in {rel}')

    visual_count = sum(1 for item in items if item.get('poster_url'))
    for readme_name in ('README.md', 'README.zh-CN.md'):
        text = (ROOT / readme_name).read_text(encoding='utf-8')
        if './assets/readme-hero.png' not in text:
            errors.append(f'{readme_name}: missing hero image')
        if '<table>' not in text or '<td width="33%" valign="top">' not in text:
            errors.append(f'{readme_name}: missing 3-column visual grid')
        if 'https://beatapi.io/gallery' not in text and 'https://beatapi.io/zh/gallery' not in text:
            errors.append(f'{readme_name}: missing BeatAPI gallery link')
        tds = re.findall(r'<td width="33%" valign="top">(.*?)</td>', text, flags=re.S)
        non_empty_tds = [td for td in tds if td.strip()]
        if len(non_empty_tds) != visual_count:
            errors.append(f'{readme_name}: expected {visual_count} visual cards, got {len(non_empty_tds)}')
        for idx, td in enumerate(non_empty_tds, 1):
            if '<img src="' not in td:
                errors.append(f'{readme_name}: visual card #{idx} is missing <img>')
        for item in items:
            slug = slugify(item['title'])
            if f'./prompts/{slug}.md' not in text:
                errors.append(f'{readme_name}: missing link to ./prompts/{slug}.md')

    return errors


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--target', type=int, default=0)
    args = parser.parse_args()
    if args.target < 0:
        parser.error('target must be nonnegative')
    items = json.loads((ROOT / 'prompts/catalog.json').read_text(encoding='utf-8'))
    errors = validate(items) + validate_repo_files(items)
    if len(items) < args.target:
        errors.append(f'target unmet: {len(items)}/{args.target}')
    for error in errors:
        print(error)
    if not errors:
        print(f'Catalog & repo valid: {len(items)} cases, {len(items)} detail pages, 0 broken links')
    return bool(errors)


if __name__ == '__main__':
    raise SystemExit(main())

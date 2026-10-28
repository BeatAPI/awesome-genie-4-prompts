#!/usr/bin/env python3
"""Validate public catalog invariants; review evidence and rights separately."""
import argparse, json, re
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]

def validate(items):
    if not isinstance(items, list): return ['catalog must be a list']
    errors, seen_ids, seen_hashes = [], set(), set()
    for index, item in enumerate(items, 1):
        if not isinstance(item, dict):
            errors.append(f'{index}: record must be an object'); continue
        for field in ('id','title','prompt','source_url','video_url','video_sha256','source_type'):
            if not isinstance(item.get(field), str) or not item[field].strip(): errors.append(f'{index}: missing {field}')
        if item.get('model') != 'Genie 4': errors.append(f'{index}: model must be Genie 4')
        if item.get('rights') != 'approved' and item.get('media_mode') != 'link-only': errors.append(f'{index}: rehosting rights not approved')
        for field in ('source_url','video_url'):
            parsed = urlparse(str(item.get(field,'')))
            if parsed.scheme != 'https' or not parsed.netloc: errors.append(f'{index}: invalid {field}')
        digest=item.get('video_sha256','')
        if not isinstance(digest,str) or not re.fullmatch(r'[0-9a-f]{64}',digest): errors.append(f'{index}: invalid video hash')
        for name, value, seen in (('id',item.get('id'),seen_ids),('video hash',digest,seen_hashes)):
            if value in seen: errors.append(f'{index}: duplicate {name}')
            seen.add(value)
    return errors

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--target',type=int,default=0);args=parser.parse_args()
    if args.target<0: parser.error('target must be nonnegative')
    items=json.loads((ROOT/'prompts/catalog.json').read_text())
    errors=validate(items)
    if len(items)<args.target: errors.append(f'target unmet: {len(items)}/{args.target}')
    for error in errors: print(error)
    if not errors: print(f'Catalog valid: {len(items)} cases')
    return bool(errors)
if __name__=='__main__': raise SystemExit(main())

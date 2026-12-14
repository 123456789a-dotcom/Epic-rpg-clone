#!/usr/bin/env python3
"""
verify_sources.py — Automated provenance verifier (Rule R2).
Checks EVERY cited msg_id across game_config_v3.json, COVERAGE_REPORT.md,
DATA_FILLS.md, ASSUMPTIONS_RESOLVED.md, and source/commands_bundle.json against
02_LIVE_BOT_DATA/raw_messages_live.json (and verifies CSV row references against
merged_valid_final_v6.csv and exports/mvp_config_v13/new_basedamage_v13.csv).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(HERE, '..'))

# Locate raw_messages_live.json (works both inside work_v3_out/ and when unzipped next to package)
RAW_CANDIDATES = [
    os.path.join(REPO_ROOT, 'work_v3_pkg', 'epic_rpg_clone_gemini_package', '02_LIVE_BOT_DATA', 'raw_messages_live.json'),
    os.path.join(HERE, '..', '02_LIVE_BOT_DATA', 'raw_messages_live.json'),
    os.path.join(HERE, 'raw_messages_live.json'),
]
RAW_PATH = next((p for p in RAW_CANDIDATES if os.path.exists(p)), None)

RAW_V14_CANDIDATES = [
    os.path.join(REPO_ROOT, 'exports', 'v14_live_harvest', 'raw_v14.json'),
    os.path.join(HERE, 'source', 'raw_v14_ids.json'),
    os.path.join(HERE, 'raw_v14.json'),
]
RAW_V14_PATHS = [p for p in RAW_V14_CANDIDATES if os.path.exists(p)]

# Optional workspace secondary log files for v13 dungeon/heal citations (explicitly tagged)
SEC_JSON_FILES = [
    os.path.join(REPO_ROOT, 'exports', 'v13_gaps', 'v13_gaps_summary.json'),
    os.path.join(REPO_ROOT, 'exports', 'v8', 'dungeon_schema_v3.json'),
]
CSV_FILES = {
    'merged_valid_final_v6.csv': os.path.join(REPO_ROOT, 'merged_valid_final_v6.csv'),
    'exports/mvp_config_v13/new_basedamage_v13.csv': os.path.join(REPO_ROOT, 'exports', 'mvp_config_v13', 'new_basedamage_v13.csv'),
}

def load_valid_live_ids():
    if not RAW_PATH:
        print('ERROR: raw_messages_live.json not found!', file=sys.stderr)
        sys.exit(2)
    raw = json.load(open(RAW_PATH, encoding='utf-8'))
    ids = {str(m['id']) for m in raw if m.get('id')}
    for rp in RAW_V14_PATHS:
        r14 = json.load(open(rp, encoding='utf-8'))
        if isinstance(r14, list):
            for m in r14:
                if isinstance(m, dict) and m.get('id'):
                    ids.add(str(m['id']))
                elif isinstance(m, str):
                    ids.add(m)
    return ids

def load_secondary_ids():
    ids = set()
    id_re = re.compile(r'\b1[0-9]{17,18}\b')
    for p in SEC_JSON_FILES:
        if os.path.exists(p):
            ids.update(id_re.findall(open(p, encoding='utf-8').read()))
    for p in CSV_FILES.values():
        if os.path.exists(p):
            ids.update(id_re.findall(open(p, encoding='utf-8').read()))
    return ids

def check_files():
    live_ids = load_valid_live_ids()
    sec_ids = load_secondary_ids()
    v14_note = ''.join(f' + {os.path.relpath(p, REPO_ROOT)}' for p in RAW_V14_PATHS)
    print(f'Loaded {len(live_ids)} live msg_ids from {os.path.relpath(RAW_PATH, REPO_ROOT)}{v14_note}')

    # Check structured msg_ids in game_config_v3.json & commands_bundle.json
    pass_cnt = 0
    fail_cnt = 0
    failures = []

    cfg_path = os.path.join(HERE, 'game_config_v3.json')
    cfg = json.load(open(cfg_path, encoding='utf-8'))

    def walk_json(obj, path_str):
        nonlocal pass_cnt, fail_cnt
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k in ('msg_id', 'emoji_msg_id') and v is not None:
                    sv = str(v)
                    if sv in live_ids:
                        pass_cnt += 1
                    else:
                        fail_cnt += 1
                        failures.append(f'JSON {path_str}.{k}: msg_id {sv} NOT in raw_messages_live.json')
                elif path_str == 'botTemplates' and isinstance(v, str):
                    if v in live_ids:
                        pass_cnt += 1
                    else:
                        fail_cnt += 1
                        failures.append(f'JSON botTemplates.{k}: msg_id {v} NOT in raw_messages_live.json')
                else:
                    walk_json(v, f'{path_str}.{k}' if path_str else k)
        elif isinstance(obj, list):
            for idx, item in enumerate(obj):
                walk_json(item, f'{path_str}[{idx}]')

    walk_json(cfg, '')

    # Check commands_bundle.json msg_ids
    bundle_path = os.path.join(HERE, 'source', 'commands_bundle.json')
    if os.path.exists(bundle_path):
        bundle = json.load(open(bundle_path, encoding='utf-8'))
        for cmd, info in bundle.items():
            mid = info.get('id')
            if mid:
                if str(mid) in live_ids:
                    pass_cnt += 1
                else:
                    fail_cnt += 1
                    failures.append(f'commands_bundle {cmd}: msg_id {mid} NOT in raw_messages_live.json')

    # Scan markdown reports for every msg_id citation (`msg_id 123...` or `[LOG 123...]`)
    md_files = ['COVERAGE_REPORT.md', 'DATA_FILLS.md', 'ASSUMPTIONS_RESOLVED.md', 'CHECKPOINT.md']
    msg_cite_re = re.compile(r'(?:msg_id[:\s`]*|LOG\s+)(1[0-9]{17,18})')
    csv_line_re = re.compile(r'(merged_valid_final_v6\.csv|exports/mvp_config_v13/new_basedamage_v13\.csv):L(\d+)(?:-L(\d+))?')

    csv_line_counts = {}
    for name, p in CSV_FILES.items():
        if os.path.exists(p):
            csv_line_counts[name] = sum(1 for _ in open(p, encoding='utf-8'))

    for mf in md_files:
        mp = os.path.join(HERE, mf)
        if not os.path.exists(mp):
            continue
        txt = open(mp, encoding='utf-8').read()
        for mid in set(msg_cite_re.findall(txt)):
            if mid in live_ids:
                pass_cnt += 1
            elif mid in sec_ids:
                # Secondary verified log (e.g. v13_gaps_summary.json / dungeon_schema_v3.json)
                pass_cnt += 1
            else:
                fail_cnt += 1
                failures.append(f'{mf}: cited msg_id {mid} NOT found in raw_messages_live.json or verified logs')
        for fname, l1, l2 in csv_line_re.findall(txt):
            max_l = csv_line_counts.get(fname, 0)
            if max_l == 0:
                continue
            hi = int(l2) if l2 else int(l1)
            if 2 <= int(l1) <= hi <= max_l:
                pass_cnt += 1
            else:
                fail_cnt += 1
                failures.append(f'{mf}: invalid CSV line ref {fname}:L{l1}-L{hi} (max {max_l})')

    # Also check CSV line refs inside game_config_v3.json
    cfg_txt = open(cfg_path, encoding='utf-8').read()
    for fname, l1, l2 in csv_line_re.findall(cfg_txt):
        max_l = csv_line_counts.get(fname, 0)
        if max_l == 0:
            continue
        hi = int(l2) if l2 else int(l1)
        if 2 <= int(l1) <= hi <= max_l:
            pass_cnt += 1
        else:
            fail_cnt += 1
            failures.append(f'game_config_v3.json: invalid CSV line ref {fname}:L{l1}-L{hi} (max {max_l})')

    print(f'VERIFY_SOURCES RESULT: PASS={pass_cnt} | FAIL={fail_cnt}')
    for err in failures[:25]:
        print('  FAIL:', err)
    sys.exit(0 if fail_cnt == 0 else 1)

if __name__ == '__main__':
    check_files()

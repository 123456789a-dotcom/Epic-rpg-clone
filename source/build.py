#!/usr/bin/env python3
"""
Build epic_rpg_clone_v3.html from source/template.html + game_config_v3.json + live 185-command bundle.
Run from repo root or inside unzipped epic_rpg_clone_final/:
    python3 source/build.py
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.abspath(os.path.join(HERE, '..'))
CFG_PATH = os.path.join(OUT_DIR, 'game_config_v3.json')
BUNDLE_PATH = os.path.join(HERE, 'commands_bundle.json')
TPL_PATH = os.path.join(HERE, 'template.html')
HTML_OUT = os.path.join(OUT_DIR, 'epic_rpg_clone_v3.html')

LIVE_SCHEMAS = os.path.abspath(os.path.join(OUT_DIR, '..', 'work_v3_pkg', 'epic_rpg_clone_gemini_package', '02_LIVE_BOT_DATA', 'command_schemas_live.json'))

def trim_embed(e):
    o = {k: e[k] for k in ('title', 'description', 'color', 'fields') if k in e and e[k] is not None}
    if e.get('author') and e['author'].get('name'):
        o['author'] = {'name': e['author']['name']}
    if e.get('footer') and e['footer'].get('text'):
        o['footer'] = {'text': e['footer']['text']}
    if o.get('fields'):
        o['fields'] = [{k: x.get(k) for k in ('name', 'value', 'inline')} for x in o['fields']]
    return o

def trim_components(rows):
    out = []
    for row in rows or []:
        cs = []
        for c in row.get('components', []):
            x = {k: c[k] for k in ('type', 'label', 'style', 'placeholder', 'custom_id') if k in c and c[k] is not None}
            if c.get('emoji'):
                x['emoji'] = {'name': c['emoji'].get('name'), 'id': c['emoji'].get('id')}
            if c.get('options'):
                x['options'] = [{'label': o.get('label'), 'value': o.get('value'), 'emoji': o.get('emoji')} for o in c['options'][:12]]
            cs.append(x)
        if cs:
            out.append({'components': cs})
    return out

def load_or_build_commands():
    if os.path.exists(LIVE_SCHEMAS):
        src = json.load(open(LIVE_SCHEMAS, encoding='utf-8'))['commands']
        C = {}
        for name, v in src.items():
            o = {
                'd': v.get('input_schema', {}).get('description', ''),
                'o': [{'n': x['name'], 't': x['type'], 'r': bool(x.get('required'))} for x in v.get('input_schema', {}).get('options', [])],
                'st': v.get('status', 'NOT_FOUND'),
                'n': len(v.get('samples', []))
            }
            samples = v.get('samples', [])
            good = [s for s in samples if not s.get('is_cooldown_or_error_reply')]
            pick = good if good else samples
            if pick:
                s = min(pick, key=lambda x: len(json.dumps(x['raw_message'])))
                rm = s['raw_message']
                o['id'] = str(s['msg_id'])
                o['m'] = {
                    'content': rm.get('content', ''),
                    'embeds': [trim_embed(e) for e in rm.get('embeds', [])],
                    'components': trim_components(rm.get('components'))
                }
            C[name] = o
        with open(BUNDLE_PATH, 'w', encoding='utf-8') as f:
            json.dump(C, f, ensure_ascii=False, separators=(',', ':'))
        return C
    elif os.path.exists(BUNDLE_PATH):
        return json.load(open(BUNDLE_PATH, encoding='utf-8'))
    else:
        raise FileNotFoundError('Neither command_schemas_live.json nor source/commands_bundle.json found')

def collect_used_emoji_ids(tpl, cfg):
    import re
    emo_re = re.compile(r'<a?:([A-Za-z0-9_~]+):(\d{15,22})>')
    used = set()
    cfg_no_emo = {k: v for k, v in cfg.items() if k != 'emojis'}
    cfg_str = json.dumps(cfg_no_emo, ensure_ascii=False)
    for txt in (tpl, cfg_str):
        for _, eid in emo_re.findall(txt):
            used.add(eid)
    em_dict = cfg.get('emojis', {})
    names = set(re.findall(r"\bem\(['\"]([A-Za-z0-9_]+)['\"]", tpl))
    for s in ('C', 'D', 'H', 'S'):
        for r in ('A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K'):
            names.add(s + r)
    for w in set(re.findall(r"['\"]([A-Za-z0-9_]+)['\"]", tpl)) | set(re.findall(r"['\"]([A-Za-z0-9_]+)['\"]", cfg_str)) | names:
        if w in em_dict:
            used.add(str(em_dict[w]))
    return used

def main():
    cfg = json.load(open(CFG_PATH, encoding='utf-8'))
    cmds = load_or_build_commands()
    # Keep lightweight command metadata in HTML (all 185 commands have live ENGINE handlers)
    slim_cmds = {
        k: {fk: fv for fk, fv in v.items() if fk in ('d', 'o', 'st', 'n', 'id')}
        for k, v in cmds.items()
    }
    tpl = open(TPL_PATH, encoding='utf-8').read()
    eb_path = os.path.join(OUT_DIR, 'assets', 'emojis_b64.json')
    eb_all = json.load(open(eb_path, encoding='utf-8')) if os.path.exists(eb_path) else {}
    used_ids = collect_used_emoji_ids(tpl, cfg)
    eb = {k: v for k, v in eb_all.items() if k in used_ids}
    # Trim unused community-only meme emojis from cfg['emojis'] inside HTML to save size
    used_names = {n: eid for n, eid in cfg.get('emojis', {}).items() if str(eid) in eb}
    cfg_out = dict(cfg)
    cfg_out['emojis'] = used_names
    payload = json.dumps({'c': slim_cmds, 'cfg': cfg_out, 'eb': eb}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    assert '/*DATA*/null' in tpl, 'Placeholder /*DATA*/null not found in template.html'
    html = tpl.replace('/*DATA*/null', payload, 1)
    with open(HTML_OUT, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f'Built {HTML_OUT} ({len(html):,} bytes, {len(slim_cmds)} commands, {len(used_names)} emojis, {len(eb)} tree-shaken offline base64 icons)')

if __name__ == '__main__':
    main()

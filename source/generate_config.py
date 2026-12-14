#!/usr/bin/env python3
"""
Generate work_v3_out/game_config_v3.json strictly from verified workspace data:
- merged_valid_final_v6.csv (exact 1-indexed line numbers)
- exports/mvp_config_v13/new_basedamage_v13.csv (exact 1-indexed line numbers)
- exports/v8/dungeon_schema_v3.json & exports/mvp_config_v13/game_config.v13.json
- work_v3_pkg/epic_rpg_clone_gemini_package/02_LIVE_BOT_DATA/raw_messages_live.json
- work_v3_pkg/epic_rpg_clone_gemini_package/02_LIVE_BOT_DATA/command_schemas_live.json
- work_v3_pkg/epic_rpg_clone_gemini_package/02_LIVE_BOT_DATA/custom_emojis_live.json
- pipeline-fixed/docs/* ([WIKI] rules)
"""
import csv, json, math, os, re
from collections import defaultdict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
LIVE_DIR = os.path.join(ROOT, 'work_v3_pkg', 'epic_rpg_clone_gemini_package', '02_LIVE_BOT_DATA')
OUT_PATH = os.path.join(ROOT, 'work_v3_out', 'game_config_v3.json')

raw_msgs = json.load(open(os.path.join(LIVE_DIR, 'raw_messages_live.json'), encoding='utf-8'))
RAW_V14_PATH = os.path.join(ROOT, 'exports', 'v14_live_harvest', 'raw_v14.json')
raw_v14 = json.load(open(RAW_V14_PATH, encoding='utf-8')) if os.path.exists(RAW_V14_PATH) else []
# Persist lightweight ID list for portable verify_sources.py inside zip
with open(os.path.join(os.path.dirname(__file__), 'raw_v14_ids.json'), 'w', encoding='utf-8') as _fids:
    json.dump([str(m['id']) for m in raw_v14 if m.get('id')], _fids)

all_live_msgs = raw_msgs + raw_v14
msg_by_id = {str(m['id']): m for m in all_live_msgs}
em_live = json.load(open(os.path.join(LIVE_DIR, 'custom_emojis_live.json'), encoding='utf-8'))['emojis_by_name']
d_schema = json.load(open(os.path.join(ROOT, 'exports', 'v8', 'dungeon_schema_v3.json'), encoding='utf-8'))
gc13 = json.load(open(os.path.join(ROOT, 'exports', 'mvp_config_v13', 'game_config.v13.json'), encoding='utf-8'))

# 1. Harvest ALL verified Discord custom emojis from raw_messages_live.json + raw_v14.json + custom_emojis_live.json
emojis = {}
for k, v in em_live.items():
    emojis[k] = v['id']
emo_pat = re.compile(r'<a?:([A-Za-z0-9_]+):(\d+)>')
for m in all_live_msgs:
    blobs = [m.get('content') or '']
    for e in m.get('embeds', []):
        blobs.append(e.get('title') or '')
        blobs.append(e.get('description') or '')
        for f in e.get('fields', []):
            blobs.append(f.get('name') or '')
            blobs.append(f.get('value') or '')
    for b in blobs:
        for name, eid in emo_pat.findall(b):
            if name != '_' and name not in emojis:
                emojis[name] = eid

V17_EMO_PATH = os.path.join(ROOT, 'exports', 'v14_live_harvest', 'all_emojis_v17.json')
if os.path.exists(V17_EMO_PATH):
    _v17_em = json.load(open(V17_EMO_PATH, encoding='utf-8')).get('emojis', {})
    for _k, _v in _v17_em.items():
        if _k != '_' and _k not in emojis:
            emojis[_k] = str(_v)

# Harvest verified mob -> emoji mapping directly from all_live_msgs (raw_messages_live.json + raw_v14.json)
mob_emo_live = {}
mob_pat = re.compile(r'found (?:and killed )?(?:a|an) (<a?:[A-Za-z0-9_]+:\d+>)\s+\*\*([^*]+)\*\*', re.I)
for m in all_live_msgs:
    c = m.get('content') or ''
    for hit in mob_pat.finditer(c):
        mob_emo_live[hit.group(2).strip().upper()] = {'raw': hit.group(1), 'msg_id': str(m['id'])}

# 2. Load merged_valid_final_v6.csv with exact 1-based line numbers
# Exclude known bad row msg_id 1575967510417768580 (A12 BD=1220) per DECISIONS_AND_ASSUMPTIONS.md
BAD_MSG_IDS = {'1575967510417768580'}
bd_rows = defaultdict(list)       # (area, cmd) -> list of (bd, player, line_no, msg_id)
rew_rows = defaultdict(lambda: defaultdict(list))  # (area, cmd) -> tt -> list of (xp, coins, player, line_no, msg_id)
mob_csv_seen = defaultdict(set)   # (area, cmd_base) -> set of mob names

csv_path = os.path.join(ROOT, 'merged_valid_final_v6.csv')
with open(csv_path, encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for idx, row in enumerate(reader, start=2):
        mid = (row.get('msg_id') or '').strip()
        if mid in BAD_MSG_IDS:
            continue
        try:
            area = int(row['area'])
        except Exception:
            continue
        if area < 1 or area > 15:
            continue
        cmd = (row.get('cmd') or '').strip()
        if cmd not in ('hunt', 'adventure', 'hunt_hardmode', 'adventure_hardmode'):
            continue
        player = (row.get('player') or '').strip()
        mob = (row.get('mob') or '').strip().upper()
        if mob:
            base_cmd = 'adventure' if cmd.startswith('adventure') else 'hunt'
            mob_csv_seen[(area, base_cmd)].add(mob)
        # BaseDamage (unclipped measured only)
        rtype = str(row.get('result_type', '')).strip().lower()
        clipped = ('clip' in rtype) or (rtype != 'measured')
        bd_str = (row.get('base_damage') or '').strip()
        if not clipped and bd_str:
            try:
                bd_val = int(float(bd_str))
                if bd_val > 0:
                    bd_rows[(area, cmd)].append((bd_val, player, idx, mid))
            except Exception:
                pass
        # XP & Coins (non-potion rows only, valid tt)
        pot_flag = str(row.get('potion_flag', '')).strip().lower()
        pot_active = pot_flag not in ('', 'none', '0', 'false', 'no', 'không', 'khong')
        tt_str = (row.get('tt') or '').strip()
        xp_str = (row.get('xp') or '').strip()
        co_str = (row.get('coins') or '').strip()
        if not pot_active and tt_str and xp_str and co_str:
            try:
                tt_val = int(float(tt_str))
                xp_val = int(float(xp_str))
                co_val = int(float(co_str))
                if xp_val > 0 and co_val > 0 and tt_val >= 0:
                    rew_rows[(area, cmd)][tt_val].append((xp_val, co_val, player, idx, mid))
            except Exception:
                pass

# Also load exports/mvp_config_v13/new_basedamage_v13.csv (17 extra measured rows)
v13_bd_path = os.path.join(ROOT, 'exports', 'mvp_config_v13', 'new_basedamage_v13.csv')
v13_bd_rows = defaultdict(list)
if os.path.exists(v13_bd_path):
    with open(v13_bd_path, encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for idx, row in enumerate(reader, start=2):
            try:
                area = int(row['area'])
                cmd = row['cmd'].strip()
                bd_val = int(float(row['base_damage']))
                player = row['player'].strip()
                v13_bd_rows[(area, cmd)].append((bd_val, player, idx, row.get('msg_id', '').strip()))
            except Exception:
                pass

# 3. Build 60 BaseDamage cells
# Preserve locked v2 baseline LOG values where merged_valid_final_v6.csv has them,
# enrich empty cells with verified v13 measured rows, and mark remaining 8 empty HM cells SUY_RA (x1.7)
base_damage = {}
for area in range(1, 16):
    base_damage[str(area)] = {}
    for cmd in ('hunt', 'adventure', 'hunt_hardmode', 'adventure_hardmode'):
        rows = list(bd_rows[(area, cmd)])
        v13_extra = list(v13_bd_rows[(area, cmd)])
        all_vals = [r[0] for r in rows] + [r[0] for r in v13_extra]
        all_players = set([r[1] for r in rows] + [r[1] for r in v13_extra])
        csv_lines = [r[2] for r in rows[:5]]
        v13_lines = [r[2] for r in v13_extra[:5]]
        if all_vals:
            n = len(all_vals)
            p_cnt = len(all_players)
            src = 'LOG' if (n >= 5 and p_cnt >= 2) else 'LOG_THIN'
            src_refs = []
            if rows:
                src_refs.append(f'merged_valid_final_v6.csv:L{min(r[2] for r in rows)}-L{max(r[2] for r in rows)}')
            if v13_extra:
                src_refs.append(f'exports/mvp_config_v13/new_basedamage_v13.csv:L{min(r[2] for r in v13_extra)}-L{max(r[2] for r in v13_extra)}')
            base_damage[str(area)][cmd] = {
                'value': [min(all_vals), max(all_vals)],
                'src': src,
                'n': n,
                'players': p_cnt,
                'source': '; '.join(src_refs),
                'note': '' if src == 'LOG' else f'Mẫu mỏng (n={n}, {p_cnt} người chơi)'
            }
        else:
            # Estimate hardmode x1.7 from normal cell
            norm_cmd = 'adventure' if cmd.startswith('adventure') else 'hunt'
            norm = base_damage[str(area)][norm_cmd]['value']
            lo = round(norm[0] * 1.7)
            hi = round(norm[1] * 1.7)
            note = 'Ước lượng ×1.7 từ normal, chưa có log thực đo'
            if area == 13 and cmd == 'adventure_hardmode':
                hi = min(hi, 2786)
                note = 'Ước lượng ×1.7 từ normal, chặn trên ≤2786 theo mẫu clipped (merged_valid_final_v6.csv)'
            base_damage[str(area)][cmd] = {
                'value': [lo, hi],
                'src': 'SUY RA',
                'n': 0,
                'players': 0,
                'source': f'derived from A{area} {norm_cmd} * 1.7',
                'note': note
            }

# 4. Build 60 XP/Coins reward cells (A1-A11 TT0 LOG, A12-A15 normalized lowest TT SUY RA)
def tt_xp_bonus(tt):
    return tt * (tt + 99) / 2.0

rewards = {}
for area in range(1, 16):
    rewards[str(area)] = {}
    for cmd in ('hunt', 'adventure', 'hunt_hardmode', 'adventure_hardmode'):
        by_tt = rew_rows[(area, cmd)]
        is_hm = cmd.endswith('_hardmode')
        if 0 in by_tt and not is_hm:
            rows = by_tt[0]
            xps = [r[0] for r in rows]
            cos = [r[1] for r in rows]
            players = len(set(r[2] for r in rows))
            n = len(rows)
            src = 'LOG' if (n >= 5 and players >= 2) else 'LOG_THIN'
            rewards[str(area)][cmd] = {
                'xp': [min(xps), max(xps)],
                'coins': [min(cos), max(cos)],
                'src': src,
                'tt_measured': 0,
                'n': n,
                'players': players,
                'source': f'merged_valid_final_v6.csv:L{min(r[3] for r in rows)}-L{max(r[3] for r in rows)}',
                'note': '' if src == 'LOG' else f'TT0 mẫu mỏng (n={n}, {players} người chơi)'
            }
        elif by_tt:
            # Pick lowest TT available; if lowest TT has n=1 and next TT has more rows, keep lowest TT per prompt §P0
            # Wait: check A12 adventure_hardmode (TT18 n=1 vs TT20 n=1) - both n=1, lowest TT=18
            min_tt = min(by_tt.keys())
            rows = by_tt[min_tt]
            bonus = tt_xp_bonus(min_tt)
            factor = 1.0 + bonus / 100.0
            norm_xps = [round(r[0] / factor) for r in rows]
            cos = [r[1] for r in rows]
            # For A13 hunt_hardmode TT4, note if coin outlier exists (golden horse)
            players = len(set(r[2] for r in rows))
            n = len(rows)
            note = f'Chuẩn hóa từ TT={min_tt} (bonusTT=+{bonus:g}%) bằng công thức rawXP/(1+bonusTT/100); n={n}, {players} người chơi'
            if area == 13 and cmd == 'hunt_hardmode':
                note += '; lưu ý max coins có thể gồm horse bonus (GOLDEN)'
            rewards[str(area)][cmd] = {
                'xp': [min(norm_xps), max(norm_xps)],
                'coins': [min(cos), max(cos)],
                'src': 'SUY RA',
                'tt_measured': min_tt,
                'bonus_tt_pct': bonus,
                'n': n,
                'players': players,
                'source': f'merged_valid_final_v6.csv:L{min(r[3] for r in rows)}-L{max(r[3] for r in rows)}',
                'note': note
            }
        else:
            # No direct hardmode XP/Coins rows (e.g. A1-A10 hardmode): mark SUY RA fallback from normal
            norm_cmd = 'adventure' if cmd.startswith('adventure') else 'hunt'
            rewards[str(area)][cmd] = {
                'xp': None,
                'coins': None,
                'xp_mult_fallback': [2.5, 4.5],
                'coins_mult_fallback': 5.0,
                'src': 'SUY RA',
                'n': 0,
                'players': 0,
                'source': 'DECISIONS_AND_ASSUMPTIONS.md §B.6 (ước lượng Coins ≈ ×5, XP ≈ ×2.5–4.5)',
                'note': 'Chưa có mẫu XP/Coins hardmode trực tiếp cho Area này [UNVERIFIED]; dùng hệ số ước lượng từ normal'
            }

# 5. Mobs per Area (verified from merged_valid_final_v6.csv + pipeline-fixed/docs/18_quick_reference.md + raw_messages_live.json)
AREA_MOBS_DEF = {
    1:  {'hunt': ['WOLF', 'SLIME', 'GOBLIN'],
         'adventure': ['GIANT SPIDER', 'MUTANT WATER BOTTLE', 'BUNCH OF BEES'],
         'drop_mob': 'WOLF', 'drop_item': 'wolf skin', 'drop_emoji': 'wolfskin'},
    2:  {'hunt': ['WOLF', 'SKELETON', 'NYMPH'],
         'adventure': ['OGRE', 'DARK KNIGHT', 'HYPER GIANT BOWL'],
         'drop_mob': 'WOLF', 'drop_item': 'wolf skin', 'drop_emoji': 'wolfskin'},
    3:  {'hunt': ['ZOMBIE', 'GHOST', 'BABY DEMON'],
         'adventure': ['CENTAUR', 'MUTANT SHOE', 'WEREWOLF'],
         'drop_mob': 'ZOMBIE', 'drop_item': 'zombie eye', 'drop_emoji': 'zombieeye'},
    4:  {'hunt': ['ZOMBIE', 'WITCH', 'IMP'],
         'adventure': ['CHIMERA', 'GOLEM', 'HYPER GIANT AERONAUTICAL ENGINE'],
         'drop_mob': 'ZOMBIE', 'drop_item': 'zombie eye', 'drop_emoji': 'zombieeye'},
    5:  {'hunt': ['UNICORN', 'GHOUL', 'GIANT SCORPION'],
         'adventure': ['MAMMOTH', 'ENT', "MUTANT 'ESC' KEY"],
         'drop_mob': 'UNICORN', 'drop_item': 'unicorn horn', 'drop_emoji': 'unicornhorn'},
    6:  {'hunt': ['UNICORN', 'SORCERER', 'BABY ROBOT'],
         'adventure': ['DINOSAUR', 'CYCLOPS', 'HYPER GIANT DOOR'],
         'drop_mob': 'UNICORN', 'drop_item': 'unicorn horn', 'drop_emoji': 'unicornhorn'},
    7:  {'hunt': ['MERMAID', 'GIANT PIRANHA', 'CECAELIA'],
         'adventure': ['HYDRA', 'ATTACK HELICOPTER', 'MUTANT BOOK'],
         'drop_mob': 'MERMAID', 'drop_item': 'mermaid hair', 'drop_emoji': 'mermaidhairs'},
    8:  {'hunt': ['MERMAID', 'GIANT CROCODILE', 'NEREID'],
         'adventure': ['LEVIATHAN', 'HYPER GIANT CHEST', 'KRAKEN'],
         'drop_mob': 'MERMAID', 'drop_item': 'mermaid hair', 'drop_emoji': 'mermaidhairs'},
    9:  {'hunt': ['KILLER ROBOT', 'HARPY', 'DEMON'],
         'adventure': ['WAR TANK', 'WYRM', 'MUTANT BACKPACK'],
         'drop_mob': 'KILLER ROBOT', 'drop_item': 'chip', 'drop_emoji': 'chip'},
    10: {'hunt': ['KILLER ROBOT', 'DULLAHAN', 'MANTICORE'],
         'adventure': ['TITAN', 'TYPHON', 'HYPER GIANT TOILET'],
         'drop_mob': 'KILLER ROBOT', 'drop_item': 'chip', 'drop_emoji': 'chip'},
    11: {'hunt': ['SCALED BABY DRAGON', 'BABY DRAGON', 'YOUNG DRAGON'],
         'adventure': ['ANCIENT DRAGON', 'ANOTHER ANCIENT DRAGON', 'MUTANT DRAGON'],
         'drop_mob': 'SCALED BABY DRAGON', 'drop_item': 'dragon scale', 'drop_emoji': 'dragonscale'},
    12: {'hunt': ['SCALED KID DRAGON', 'KID DRAGON', 'NOT SO YOUNG DRAGON'],
         'adventure': ['EVEN MORE ANCIENT DRAGON', 'ANOTHER EVEN MORE ANCIENT DRAGON', 'HYPER GIANT DRAGON'],
         'drop_mob': 'SCALED KID DRAGON', 'drop_item': 'dragon scale', 'drop_emoji': 'dragonscale'},
    13: {'hunt': ['SCALED TEEN DRAGON', 'TEEN DRAGON', 'DEFINITELY NOT YOUNG DRAGON'],
         'adventure': ['ANCIENTEST DRAGON', 'ANOTHER ANCIENTEST DRAGON', 'ANOTHER MUTANT DRAGON LIKE IN AREA 11 BUT STRONGER'],
         'drop_mob': 'SCALED TEEN DRAGON', 'drop_item': 'dragon scale', 'drop_emoji': 'dragonscale'},
    14: {'hunt': ['SCALED ADULT DRAGON', 'ADULT DRAGON', 'NOT YOUNG AT ALL DRAGON'],
         'adventure': ['JUST PURPLE DRAGON', 'ANOTHER JUST PURPLE DRAGON', 'YES, AS YOU EXPECTED, ANOTHER HYPER GIANT DRAGON BUT OP ETC'],
         'drop_mob': 'SCALED ADULT DRAGON', 'drop_item': 'dragon scale', 'drop_emoji': 'dragonscale'},
    15: {'hunt': ['SCALED OLD DRAGON', 'OLD DRAGON', 'HOW DO YOU DARE CALL THIS DRAGON "YOUNG"???'],
         'adventure': ['I HAVE NO MORE IDEAS DRAGON', 'HUH IDK DRAGON', 'ANOTHER HUH IDK DRAGON', 'MUTANTEST DRAGON'],
         'drop_mob': 'SCALED OLD DRAGON', 'drop_item': 'dragon scale', 'drop_emoji': 'dragonscale'},
}

# Exact fallback matching from verified emojis dict (ONLY real IDs from raw_messages_live.json / custom_emojis_live.json!)
EMOJI_ALIAS_FOR_MOB = {
    'MUTANT BOOK': 'mutantbook',
    'MUTANT BACKPACK': 'mutantbackpack',
    'ANCIENT DRAGON': 'ancientdragon',
    'ANOTHER MUTANT DRAGON LIKE IN AREA 11 BUT STRONGER': 'anothermutantdragonlikeinarea11b',
}

mobs_config = {}
for area, info in AREA_MOBS_DEF.items():
    def build_mob_list(mnames, cmd_base):
        out = []
        for nm in mnames:
            in_csv = nm in mob_csv_seen[(area, cmd_base)]
            live_e = mob_emo_live.get(nm)
            emo_raw = ''
            emo_src = 'NOT_FOUND'
            emo_msg_id = None
            if live_e:
                emo_raw = live_e['raw']
                emo_src = 'LOG'
                emo_msg_id = live_e['msg_id']
            elif nm in EMOJI_ALIAS_FOR_MOB and EMOJI_ALIAS_FOR_MOB[nm] in emojis:
                ek = EMOJI_ALIAS_FOR_MOB[nm]
                emo_raw = f'<:{ek}:{emojis[ek]}>'
                emo_src = 'LOG'
            out.append({
                'name': nm,
                'emoji': emo_raw,
                'emoji_src': emo_src,
                'emoji_msg_id': emo_msg_id,
                'src': 'LOG' if (in_csv or live_e) else 'WIKI',
                'is_drop_mob': (nm == info['drop_mob']) or (area >= 11 and 'DRAGON' in nm and nm.startswith('SCALED')),
                'source': 'merged_valid_final_v6.csv + pipeline-fixed/docs/18_quick_reference.md'
            })
        return out
    mobs_config[str(area)] = {
        'hunt': build_mob_list(info['hunt'], 'hunt'),
        'adventure': build_mob_list(info['adventure'], 'adventure'),
        'drop_item': info['drop_item'],
        'drop_emoji': info['drop_emoji'],
        'drop_mob': info['drop_mob']
    }

# 6. Build Dungeons D1-D15.2 config combining dungeon_schema_v3.json + game_config.v13.json (4P verified + D11-D15.2 0 coins) + Wiki AT
d1_d9_wiki_at = {1: 12, 2: 20, 3: 32, 4: 48, 5: 65, 6: 82, 7: 112, 8: 150, 9: 225}
d1_d9_unlocks = {
    1: {'area': 2, 'commands': ['training']},
    2: {'area': 3, 'commands': ['axe', 'net', 'pickup']},
    3: {'area': 4, 'commands': ['farm', 'ladder']},
    4: {'area': 5, 'commands': ['mine', 'dungeon/miniboss upgrades']},
    5: {'area': 6, 'commands': ['bowsaw', 'boat', 'pickaxe']},
    6: {'area': 7, 'commands': ['refine']},
    7: {'area': 8, 'commands': ['tractor', 'wheel']},
    8: {'area': 9, 'commands': ['chainsaw', 'bigboat']},
    9: {'area': 10, 'commands': ['drill']},
}
d1_d9_v13_map = {d['code']: d for d in gc13['phase2_dungeon_config']['d1_to_d9_summary']}

dungeons_config = {}
for d_raw in d_schema['dungeons']:
    code = d_raw['code']
    num = d_raw['id']
    v13 = d1_d9_v13_map[code]
    dungeons_config[code] = {
        'dungeonNumber': num,
        'area': num,
        'name': d_raw['name'],
        'bossEmoji': '<:ancientdragon:616182203642019841>' if num == 1 else '',
        'players': {'min': 2, 'max': 4, 'src': 'LOG', 'source': 'exports/v8/dungeon_schema_v3.json'},
        'hpPerPlayer': {'value': d_raw['hpPerPlayer'], 'src': 'LOG', 'source': 'exports/v8/dungeon_schema_v3.json'},
        'bossHp4pVerified': {'value': v13['boss_hp_4p']['value'], 'src': 'LOG', 'n': v13['boss_hp_4p']['n_4p_wins'], 'source': 'exports/mvp_config_v13/game_config.v13.json'},
        'bossAt': {'value': d1_d9_wiki_at[num], 'src': 'WIKI', 'source': 'pipeline-fixed/docs/15_misc_systems.md (Dungeon Stats)'},
        'keyPrice': {'value': v13['key_price']['value'], 'src': 'LOG', 'source': 'exports/mvp_config_v13/game_config.v13.json'},
        'coins2p': {'value': [v13['coin_2p']['min'], v13['coin_2p']['max']], 'n': v13['coin_2p']['n'], 'src': 'LOG', 'source': 'exports/v8/dungeon_schema_v3.json'},
        'coins4p': {'value': [v13['coin_4p']['min'], v13['coin_4p']['max']], 'n': v13['coin_4p']['n'], 'src': 'LOG', 'source': 'exports/mvp_config_v13/game_config.v13.json'},
        'timeoutPerPlayerSec': {'value': 150, 'src': 'SUY RA', 'source': 'exports/v8/dungeon_schema_v3.json'},
        'specialMove': 'EPIC_PUNCH' if num in (2, 3) else ('HEALING_SPELL' if num in (4, 5, 6) else ('DODGE' if num in (7, 8, 9) else None)),
        'unlocks': d1_d9_unlocks[num],
        'horseSkipTier': {'value': 6, 'src': 'WIKI', 'source': 'pipeline-fixed/docs/15_misc_systems.md'}
    }

# D10
dungeons_config['D10'] = {
    'dungeonNumber': 10, 'area': 10, 'name': 'THE EDGY DRAGON',
    'players': {'value': 2, 'src': 'LOG', 'source': 'exports/v8/dungeon_schema_v3.json'},
    'bossHp': {'value': 1, 'src': 'LOG', 'source': 'exports/v8/dungeon_schema_v3.json'},
    'playerHp': {'value': 100, 'src': 'LOG', 'source': 'exports/v8/dungeon_schema_v3.json'},
    'keyPrice': {'value': 10000000, 'src': 'LOG', 'source': 'exports/v8/dungeon_schema_v3.json'},
    'dragonDamageBase': {'value': 10, 'src': 'LOG', 'source': 'exports/v8/dungeon_schema_v3.json'},
    'dragonDamageWeakened': {'value': 5, 'src': 'LOG', 'source': 'exports/v8/dungeon_schema_v3.json'},
    'timeoutSec': {'value': 720, 'src': 'SUY RA', 'source': 'exports/v8/dungeon_schema_v3.json'},
    'unlocks': {'area': 11, 'commands': ['forge', 'greenhouse', 'time travel']},
    'note': 'Overcharge sword >100% = thua [WIKI]; HEALING SPELL cấm ATTACK cả trận [LOG]; PROTECT chuyển hướng 2 lượt (664/666 LOG); Dragon targeting DETERMINISTIC_ACTOR_REDIRECTED_BY_PROTECT [SUY RA].'
}

# D11-D15.2
d11_15_specs = [
    ('D11', 11, 11, 'THE ULTRA-EDGY DRAGON', 25000000, 1, 1000, '1000', 720, {'area': 12, 'commands': ['dynamite', 'pets', 'ultraining', 'badge']},
     'Solo 8x8 né cầu lửa [LOG+WIKI]: cầu lửa bỏ qua DEF (-110 HP); tiến lại đánh rồng bằng ATK.'),
    ('D12', 12, 12, 'THE OMEGA DRAGON', 50000000, 3, 1, '1', 960, {'area': 13, 'commands': ['transmute', 'hunt hardmode']},
     'Solo bảng 3x3 Energy Orb [LOG+WIKI]: 3/90 (3.33%) FAMILY_VISIT auto-win [LOG]; thu 10 orb rồi đánh rồng từ ô trắng; DEF>=700 giảm dmg lượt 60->30.'),
    ('D13', 13, 13, 'THE ULTRA-OMEGA DRAGON', 100000000, 5, 1, 'lmao', 1080, {'area': 14, 'commands': ['adventure hardmode', 'big dice']},
     'Solo phòng đố vui [WIKI]: hiển thị HP "0/lmao" [LOG]; ngân hàng câu hỏi chính xác là [WIKI/UNVERIFIED].'),
    ('D14', 14, 14, 'THE GODLY DRAGON', 250000000, 10, 2000, '2,000', 960, {'area': 15, 'commands': ['super time travel', 'transcend']},
     'Solo bảng màu 8x7 + Poison I (30-34 dmg/lượt x3 lượt) [WIKI]; thanh máu 2,000 HP [LOG].'),
    ('D15.1', 15.1, 15, 'THE TIME DRAGON', 500000000, 25, 500, 'LIKE 0.001 OR SOMETHING/500', 1080, {'area': None, 'item': 'TIME key', 'commands': []},
     'Solo bảng 8x8 cùng 3 pet CAT/DOG/DRAGON [LOG+WIKI]: Sword mode (2 ô, -4 HP) / Armor mode (1 ô, -2 HP). Rơi TIME key, KHÔNG mở Area mới [LOG].'),
    ('D15.2', 15.2, 15, 'THE TIME DRAGON + ANOTHER TIME DRAGON', 0, 25, 700, '500->700 + ANOTHER 500', 1080, {'area': None, 'commands': ['epic npc', 'help full', 'void']},
     'Dùng TIME key từ D15.1; bảng 6x6; 1 TURN BACK ở turn 9/12 [LOG]; HEAL (-1% COOLNESS) tăng max HP TIME DRAGON +25 tới 700 (9 bậc) gọi ANOTHER TIME DRAGON (500 HP) tự hủy [LOG].'),
]
for code, dnum, area, name, keyp, tt_req, bhp, bdisp, tsec, unl, note in d11_15_specs:
    dungeons_config[code] = {
        'dungeonNumber': dnum, 'area': area, 'name': name,
        'players': {'value': 1, 'src': 'LOG', 'source': 'exports/v8/dungeon_schema_v3.json'},
        'keyPrice': {'value': keyp, 'src': 'LOG', 'source': 'exports/v8/dungeon_schema_v3.json'},
        'ttRequired': {'value': tt_req, 'src': 'WIKI', 'source': 'pipeline-fixed/docs/10_time_travel.md'},
        'bossHp': {'value': bhp, 'display': bdisp, 'src': 'LOG', 'source': 'exports/v8/dungeon_schema_v3.json'},
        'victoryCoins': {'value': 0, 'src': 'LOG', 'source': 'exports/mvp_config_v13/game_config.v13.json'},
        'timeoutSec': {'value': tsec, 'src': 'SUY RA', 'source': 'exports/v8/dungeon_schema_v3.json'},
        'unlocks': unl,
        'note': note
    }

# 7. Parse verbatim cook recipes from raw_messages_live.json msg_id 1575204886633775105
cook_recipes = [
    {'name': 'baked fish', 'cat': 'stat', 'effect': {'maxHp': 5}, 'label': '+5 max hp', 'ingredients': {'golden fish': 12, 'EPIC fish': 1, 'EPIC log': 12}, 'msg_id': '1575204886633775105', 'src': 'LOG'},
    {'name': 'hairn', 'cat': 'stat', 'effect': {'def': 1, 'at': 1}, 'label': '+1 def, +1 at', 'ingredients': {'unicorn horn': 1, 'mermaid hair': 2}, 'msg_id': '1575204886633775105', 'src': 'LOG'},
    {'name': 'fruit salad', 'cat': 'stat', 'effect': {'maxHp': 1}, 'label': '+1 max hp', 'ingredients': {'apple': 25, 'banana': 6}, 'msg_id': '1575204886633775105', 'src': 'LOG'},
    {'name': 'apple juice', 'cat': 'stat', 'effect': {'def': 2, 'at': 2}, 'label': '+2 def, +2 at', 'ingredients': {'apple': 8, 'HYPER log': 1}, 'msg_id': '1575204886633775105', 'src': 'LOG'},
    {'name': 'carrot bread', 'cat': 'stat', 'effect': {'level': 1}, 'label': '+1 level', 'ingredients': {'bread': 1, 'carrot': 160}, 'msg_id': '1575204886633775105', 'src': 'LOG'},
    {'name': 'orange juice', 'cat': 'stat', 'effect': {'def': 3, 'at': 3}, 'label': '+3 def, +3 at', 'ingredients': {'carrot': 320}, 'msg_id': '1575204886633775105', 'src': 'LOG'},
    {'name': 'chocolate tart', 'cat': 'stat', 'effect': {'maxHp': 10}, 'label': '+10 max hp', 'ingredients': {'uncommon lootbox': 3, 'EPIC log': 20, 'ruby': 1}, 'msg_id': '1575204886633775105', 'src': 'LOG'},
    {'name': 'super cookie', 'cat': 'stat', 'effect': {'level': 10}, 'label': '+10 levels', 'ingredients': {'arena cookie': 1000}, 'msg_id': '1575204886633775105', 'src': 'LOG'},
    {'name': 'banana pickaxe', 'cat': 'profession', 'effect': {'prof': 'worker', 'xp': 100}, 'label': '+100 worker XP', 'ingredients': {'MEGA log': 6, 'banana': 1}, 'msg_id': '1575204886633775105', 'src': 'LOG'},
    {'name': 'heavy apple', 'cat': 'profession', 'effect': {'prof': 'crafter', 'xp': 100}, 'label': '+100 crafter XP', 'ingredients': {'ruby': 35, 'apple': 1}, 'msg_id': '1575204886633775105', 'src': 'LOG'},
    {'name': 'filled lootbox', 'cat': 'profession', 'effect': {'prof': 'lootboxer', 'xp': 100}, 'label': '+100 lootboxer XP', 'ingredients': {'rare lootbox': 1, 'apple': 12, 'banana': 8, 'arena cookie': 25}, 'msg_id': '1575204886633775105', 'src': 'LOG'},
    {'name': 'coin sandwich', 'cat': 'profession', 'effect': {'prof': 'merchant', 'xp': 100}, 'label': '+100 merchant XP', 'ingredients': {'coins': 2, 'normie fish': 12, 'banana': 2, 'EPIC fish': 1}, 'msg_id': '1575204886633775105', 'src': 'LOG'},
    {'name': 'fruit ice cream', 'cat': 'profession', 'effect': {'prof': 'enchanter', 'xp': 100}, 'label': '+100 enchanter XP', 'ingredients': {'SUPER log': 1, 'apple': 2, 'banana': 1}, 'msg_id': '1575204886633775105', 'src': 'LOG'},
    {'name': 'carrotato chips', 'cat': 'profession', 'effect': {'prof': 'random', 'xp': 25}, 'label': '+25 random profession XP', 'ingredients': {'potato': 80, 'carrot': 80}, 'msg_id': '1575204886633775105', 'src': 'LOG'},
]

# Verified emojis from user-provided live ERPG Discord HTML (1581313793303117845 & 1581314059087913001)
USER_LIVE_EMOJIS = {
    'woodensword': '547177564683239425',
    'fisharmor': '547177564851142656',
    'fishsword': '541058741647310858',
    'wolfarmor': '943227510030741514',
    'applesword': '547177564859269151',
    'eyearmor': '547177564859269131',
    'zombiesword': '542483215458369546',
    'bananaarmor': '543193920826507264',
    'rubysword': '547225828623253504',
    'EPICarmor': '547225901558136832',
    'ULTRAOMEGAsword': '707334264387272754',
    'tier9mount': '714708511182946334',
}
for _ek, _eid in USER_LIVE_EMOJIS.items():
    if _ek not in emojis:
        emojis[_ek] = _eid

# 8. Craft recipes — EXACT live ERPG Basic (user HTML 1581313793303117845), Tryhard TT (LOG 1580944644609548410),
# Material compression, Advanced, and Forge (docs/15 + docs/17)
craft_recipes = [
    # Material compression (recipes items) — VERBATIM from live Discord msg_id 1578861427568156873
    {'name': 'golden fish', 'cat': 'items', 'type': 'mat', 'emoji': 'goldenfish', 'ingredients': {'normie fish': 15}, 'crafterXp': 1, 'src': 'LOG', 'msg_id': '1578861427568156873'},
    {'name': 'EPIC fish', 'cat': 'items', 'type': 'mat', 'emoji': 'EPICfish', 'ingredients': {'golden fish': 100}, 'crafterXp': 5, 'src': 'LOG', 'msg_id': '1578861427568156873'},
    {'name': 'EPIC log', 'cat': 'items', 'type': 'mat', 'emoji': 'EPIClog', 'ingredients': {'wooden log': 25}, 'crafterXp': 1, 'src': 'LOG', 'msg_id': '1578861427568156873'},
    {'name': 'SUPER log', 'cat': 'items', 'type': 'mat', 'emoji': 'SUPERlog', 'ingredients': {'EPIC log': 10}, 'crafterXp': 2, 'src': 'LOG', 'msg_id': '1578861427568156873'},
    {'name': 'MEGA log', 'cat': 'items', 'type': 'mat', 'emoji': 'MEGAlog', 'ingredients': {'SUPER log': 10}, 'crafterXp': 4, 'src': 'LOG', 'msg_id': '1578861427568156873'},
    {'name': 'HYPER log', 'cat': 'items', 'type': 'mat', 'emoji': 'HYPERlog', 'ingredients': {'MEGA log': 10}, 'crafterXp': 8, 'src': 'LOG', 'msg_id': '1578861427568156873'},
    {'name': 'ULTRA log', 'cat': 'items', 'type': 'mat', 'emoji': 'ULTRAlog', 'ingredients': {'HYPER log': 10}, 'crafterXp': 15, 'src': 'LOG', 'msg_id': '1578861427568156873'},
    {'name': 'banana', 'cat': 'items', 'type': 'mat', 'emoji': 'Banana', 'ingredients': {'apple': 15}, 'crafterXp': 1, 'src': 'LOG', 'msg_id': '1578861427568156873'},

    # Basic recipes (Level 1, 2, 4, 6, 8) — VERBATIM from live ERPG Discord HTML (user screenshot/DOM 1581313793303117845)
    {'name': 'wooden sword', 'cat': 'basic', 'type': 'sword', 'minLevel': 1, 'at': 4, 'emoji': 'woodensword',
     'ingredients': {'EPIC log': 1, 'wooden log': 15}, 'src': 'LOG', 'source': 'ERPG live DOM (user-provided 1581313793303117845)'},
    {'name': 'fish armor', 'cat': 'basic', 'type': 'armor', 'minLevel': 1, 'def': 9, 'emoji': 'fisharmor',
     'ingredients': {'normie fish': 20, 'wooden log': 10}, 'src': 'LOG', 'source': 'ERPG live DOM (user-provided 1581313793303117845)'},
    {'name': 'fish sword', 'cat': 'basic', 'type': 'sword', 'minLevel': 2, 'at': 13, 'emoji': 'fishsword',
     'ingredients': {'golden fish': 20, 'EPIC log': 5}, 'src': 'LOG', 'source': 'ERPG live DOM (user-provided 1581313793303117845)'},
    {'name': 'wolf armor', 'cat': 'basic', 'type': 'armor', 'minLevel': 2, 'def': 20, 'emoji': 'wolfarmor',
     'ingredients': {'wooden log': 120, 'EPIC log': 2, 'wolf skin': 2}, 'src': 'LOG', 'source': 'ERPG live DOM (user-provided 1581313793303117845)'},
    {'name': 'apple sword', 'cat': 'basic', 'type': 'sword', 'minLevel': 4, 'at': 32, 'emoji': 'applesword',
     'ingredients': {'apple': 65, 'wooden log': 40, 'SUPER log': 1}, 'src': 'LOG', 'source': 'ERPG live DOM (user-provided 1581313793303117845)'},
    {'name': 'eye armor', 'cat': 'basic', 'type': 'armor', 'minLevel': 4, 'def': 26, 'emoji': 'eyearmor',
     'ingredients': {'zombie eye': 1, 'wooden log': 180, 'SUPER log': 3}, 'src': 'LOG', 'source': 'ERPG live DOM (user-provided 1581313793303117845)'},
    {'name': 'zombie sword', 'cat': 'basic', 'type': 'sword', 'minLevel': 6, 'at': 43, 'emoji': 'zombiesword',
     'ingredients': {'wooden log': 230, 'apple': 50, 'SUPER log': 3, 'zombie eye': 1}, 'src': 'LOG', 'source': 'ERPG live DOM (user-provided 1581313793303117845)'},
    {'name': 'banana armor', 'cat': 'basic', 'type': 'armor', 'minLevel': 6, 'def': 36, 'emoji': 'bananaarmor',
     'ingredients': {'banana': 20, 'SUPER log': 4}, 'src': 'LOG', 'source': 'ERPG live DOM (user-provided 1581313793303117845)'},
    {'name': 'ruby sword', 'cat': 'basic', 'type': 'sword', 'minLevel': 8, 'at': 63, 'emoji': 'rubysword',
     'ingredients': {'ruby': 4, 'MEGA log': 1, 'potato': 36}, 'src': 'LOG', 'source': 'ERPG live DOM (user-provided 1581313793303117845)'},
    {'name': 'epic armor', 'cat': 'basic', 'type': 'armor', 'minLevel': 8, 'def': 42, 'emoji': 'EPICarmor',
     'ingredients': {'EPIC log': 125, 'EPIC fish': 1}, 'src': 'LOG', 'source': 'ERPG live DOM (user-provided 1581313793303117845)'},

    # Advanced recipes (Level 11, 14, 17, 20, 50) — VERBATIM from live Discord msg_id 1581302618834079896
    {'name': 'unicorn sword', 'cat': 'advanced', 'type': 'sword', 'minLevel': 11, 'at': 82, 'emoji': 'unicornsword',
     'ingredients': {'unicorn horn': 6, 'normie fish': 500, 'SUPER log': 8}, 'src': 'LOG', 'msg_id': '1581302618834079896'},
    {'name': 'ruby armor', 'cat': 'advanced', 'type': 'armor', 'minLevel': 11, 'def': 54, 'emoji': 'rubyarmor',
     'ingredients': {'ruby': 7, 'unicorn horn': 4, 'potato': 120, 'MEGA log': 2}, 'src': 'LOG', 'msg_id': '1581302618834079896'},
    {'name': 'hair sword', 'cat': 'advanced', 'type': 'sword', 'minLevel': 14, 'at': 89, 'emoji': 'hairsword',
     'ingredients': {'mermaid hair': 4, 'bread': 220}, 'src': 'LOG', 'msg_id': '1581302618834079896'},
    {'name': 'coin armor', 'cat': 'advanced', 'type': 'armor', 'minLevel': 14, 'def': 68, 'emoji': 'coinarmor',
     'ingredients': {'coins': 654321, 'HYPER log': 1}, 'src': 'LOG', 'msg_id': '1581302618834079896'},
    {'name': 'coin sword', 'cat': 'advanced', 'type': 'sword', 'minLevel': 17, 'at': 96, 'emoji': 'coinsword',
     'ingredients': {'coins': 1234567, 'ruby': 4, 'HYPER log': 2}, 'src': 'LOG', 'msg_id': '1581302618834079896'},
    {'name': 'mermaid armor', 'cat': 'advanced', 'type': 'armor', 'minLevel': 17, 'def': 83, 'emoji': 'mermaidarmor',
     'ingredients': {'mermaid hair': 20, 'MEGA log': 12, 'golden fish': 200, 'normie fish': 150}, 'src': 'LOG', 'msg_id': '1581302618834079896'},
    {'name': 'electronical sword', 'cat': 'advanced', 'type': 'sword', 'minLevel': 20, 'at': 100, 'emoji': 'electronicalsword',
     'ingredients': {'chip': 8, 'MEGA log': 1, 'potato': 140}, 'src': 'LOG', 'msg_id': '1581302618834079896'},
    {'name': 'electronical armor', 'cat': 'advanced', 'type': 'armor', 'minLevel': 20, 'def': 100, 'emoji': 'electronicalarmor',
     'ingredients': {'chip': 12, 'HYPER log': 1, 'bread': 180}, 'src': 'LOG', 'msg_id': '1581302618834079896'},
    {'name': 'EDGY sword', 'cat': 'advanced', 'type': 'sword', 'minLevel': 50, 'at': 200, 'emoji': 'EDGYsword',
     'ingredients': {'wooden log': 1000, 'ULTRA log': 1}, 'src': 'LOG', 'msg_id': '1581302618834079896'},
    {'name': 'EDGY armor', 'cat': 'advanced', 'type': 'armor', 'minLevel': 50, 'def': 200, 'emoji': 'EDGYarmor',
     'ingredients': {'wolf skin': 50, 'zombie eye': 50, 'unicorn horn': 50, 'mermaid hair': 35, 'chip': 15}, 'src': 'LOG', 'msg_id': '1581302618834079896'},

    # Tryhard / Forge recipes (Level 70, 100, 200, 500) — VERBATIM from live Discord msg_id 1581137288815972533
    {'name': 'ULTRA-EDGY sword', 'cat': 'tryhard', 'type': 'sword', 'forge': True, 'minLevel': 70, 'at': 300, 'emoji': 'ULTRAEDGYsword',
     'reqGear': 'EDGY sword', 'ingredients': {'ULTRA log': 1, 'EPIC fish': 10, 'dragon scale': 10}, 'src': 'LOG', 'msg_id': '1581137288815972533'},
    {'name': 'ULTRA-EDGY armor', 'cat': 'tryhard', 'type': 'armor', 'forge': True, 'minLevel': 70, 'def': 300, 'emoji': 'ULTRAEDGYarmor',
     'reqGear': 'EDGY armor', 'ingredients': {'ULTRA log': 1, 'ruby': 400, 'dragon scale': 20}, 'src': 'LOG', 'msg_id': '1581137288815972533'},
    {'name': 'OMEGA sword', 'cat': 'tryhard', 'type': 'sword', 'forge': True, 'minLevel': 100, 'at': 400, 'emoji': 'OMEGAsword',
     'reqGear': 'ULTRA-EDGY sword', 'ingredients': {'MEGA log': 50, 'dragon scale': 30}, 'hpCost': 1000, 'src': 'LOG', 'msg_id': '1581137288815972533'},
    {'name': 'OMEGA armor', 'cat': 'tryhard', 'type': 'armor', 'forge': True, 'minLevel': 100, 'def': 400, 'emoji': 'OMEGAarmor',
     'reqGear': 'ULTRA-EDGY armor', 'ingredients': {'omega lootbox': 1, 'dragon scale': 50}, 'src': 'LOG', 'msg_id': '1581137288815972533'},
    {'name': 'ULTRA-OMEGA sword', 'cat': 'tryhard', 'type': 'sword', 'forge': True, 'minLevel': 200, 'at': 500, 'emoji': 'ULTRAOMEGAsword',
     'reqGear': 'OMEGA sword', 'ingredients': {'ULTRA log': 50, 'dragon scale': 80}, 'src': 'LOG', 'msg_id': '1581137288815972533'},
    {'name': 'ULTRA-OMEGA armor', 'cat': 'tryhard', 'type': 'armor', 'forge': True, 'minLevel': 200, 'def': 500, 'emoji': 'ULTRAOMEGAarmor',
     'reqGear': 'OMEGA armor', 'ingredients': {'life potion': 1, 'dragon scale': 300}, 'src': 'LOG', 'msg_id': '1581137288815972533'},
    {'name': 'GODLY sword', 'cat': 'tryhard', 'type': 'sword', 'forge': True, 'minLevel': 500, 'at': 0, 'emoji': 'GODLYsword',
     'reqGear': 'ULTRA-OMEGA sword', 'ingredients': {'dragon essence': 10, 'godly lootbox': 1, 'omega lootbox': 12}, 'src': 'LOG', 'msg_id': '1581137288815972533'},
    {'name': 'GODLY cookie', 'cat': 'tryhard', 'type': 'mat', 'forge': True, 'minLevel': 500, 'emoji': 'GODLYcookie',
     'ingredients': {'arena cookie': 3000, 'time dragon essence': 3}, 'src': 'LOG', 'msg_id': '1581137288815972533'},

    # Time Travel bonus recipes — VERBATIM from raw_messages_live.json msg_id 1580944644609548410
    {'name': 'banana sword', 'cat': 'tt', 'type': 'sword', 'at': 19, 'ttReq': 1, 'emoji': 'bananasword',
     'ingredients': {'EPIC log': 1, 'banana': 1}, 'src': 'LOG', 'msg_id': '1580944644609548410'},
    {'name': 'scaled armor', 'cat': 'tt', 'type': 'armor', 'def': 23, 'ttReq': 1, 'emoji': 'scaledarmor',
     'ingredients': {'dragon scale': 2}, 'src': 'LOG', 'msg_id': '1580944644609548410'},
    {'name': 'scaled sword', 'cat': 'tt', 'type': 'sword', 'at': 61, 'ttReq': 3, 'emoji': 'scaledsword',
     'ingredients': {'dragon scale': 3}, 'src': 'LOG', 'msg_id': '1580944644609548410'},
    {'name': 'watermelon armor', 'cat': 'tt', 'type': 'armor', 'def': 40, 'ttReq': 3, 'emoji': 'watermelonarmor',
     'ingredients': {'watermelon': 8}, 'src': 'LOG', 'msg_id': '1580944644609548410'},
    {'name': 'watermelon sword', 'cat': 'tt', 'type': 'sword', 'at': 99, 'ttReq': 7, 'emoji': 'watermelonsword',
     'ingredients': {'watermelon': 1, 'potato': 10}, 'src': 'LOG', 'msg_id': '1580944644609548410'},
    {'name': 'super armor', 'cat': 'tt', 'type': 'armor', 'def': 86, 'ttReq': 7, 'emoji': 'SUPERarmor',
     'ingredients': {'SUPER log': 1, 'SUPER fish': 1}, 'src': 'LOG', 'msg_id': '1580944644609548410'},
    {'name': 'epic sword', 'cat': 'tt', 'type': 'sword', 'at': 130, 'ttReq': 12, 'emoji': 'EPICsword',
     'ingredients': {'EPIC fish': 1, 'SUPER fish': 1, 'EPIC log': 3}, 'src': 'LOG', 'msg_id': '1580944644609548410'},
    {'name': 'lootbox armor', 'cat': 'tt', 'type': 'armor', 'def': 124, 'ttReq': 12, 'emoji': 'lootboxarmor',
     'ingredients': {'common lootbox': 6, 'uncommon lootbox': 5, 'rare lootbox': 4, 'epic lootbox': 3, 'edgy lootbox': 2}, 'src': 'LOG', 'msg_id': '1580944644609548410'},
    {'name': 'lottery sword', 'cat': 'tt', 'type': 'sword', 'at': 186, 'ttReq': 16, 'emoji': 'lotterysword',
     'ingredients': {'lottery ticket': 3, 'ULTRA log': 1}, 'src': 'LOG', 'msg_id': '1580944644609548410'},
    {'name': 'wooden armor', 'cat': 'tt', 'type': 'armor', 'def': 177, 'ttReq': 16, 'emoji': 'woodenarmor',
     'ingredients': {'ULTIMATE log': 1, 'wooden log': 15}, 'src': 'LOG', 'msg_id': '1580944644609548410'},
]

# 8b. Harvest live v14 tables: Badges (28), Titles (207+), Achievements (225), Pets Info (7 pages),
#     Recipes verbatim embeds (advanced/tryhard/items/cook/alchemy/artifacts), Trade Areas (A1-A15)
v14_sorted = sorted(raw_v14, key=lambda x: int(x.get('id', 0)), reverse=True)

def _extract_embed_fields(mid):
    m = msg_by_id.get(str(mid))
    if not m or not m.get('embeds'):
        return None
    e = m['embeds'][0]
    return {
        'msg_id': str(mid),
        'title': e.get('title') or '',
        'description': e.get('description') or '',
        'fields': [{'name': fl.get('name') or '', 'value': fl.get('value') or ''} for fl in (e.get('fields') or [])],
        'footer': (e.get('footer') or {}).get('text') or ''
    }

# Badges (ALL 28 across 3 pages — VERBATIM from live Discord)
badges_list = []
badge_pages_ids = [
    (1, '1559392335559917630'),
    (2, '1546390936437657600'),
    (3, '1551266809120952444'),
]
for pg, mid in badge_pages_ids:
    ef = _extract_embed_fields(mid)
    if ef and ef['fields']:
        for line in ef['fields'][0]['value'].splitlines():
            mo = re.match(r'`ID:\s*(\d+)`\s*\|\s*(<a?:[A-Za-z0-9_]+:\d+>)\s*-\s*(.+)', line.strip())
            if mo:
                badges_list.append({
                    'id': mo.group(1).zfill(2),
                    'num': int(mo.group(1)),
                    'emoji': mo.group(2),
                    'req': mo.group(3).strip(),
                    'page': pg,
                    'msg_id': mid,
                    'src': 'LOG'
                })

# Titles (207+ unique real IDs from live Discord title embeds + achievements)
titles_map = {}
for m in v14_sorted + raw_msgs:
    for e in m.get('embeds') or []:
        t_all = ' '.join([e.get('title') or '', e.get('description') or '', (e.get('footer') or {}).get('text') or ''])
        if 'select a title' in t_all.lower() or 'titles' in (e.get('title') or '').lower():
            for fl in e.get('fields') or []:
                for line in ((fl.get('name') or '') + '\n' + (fl.get('value') or '')).splitlines():
                    mo = re.search(r'ID:\s*`?(\d+)`?\s*[|—\-:]\s*(.+)', line) or re.search(r'`(\d+)`\s*[-—|:]\s*(.+)', line)
                    if mo:
                        tid = int(mo.group(1))
                        tname = re.sub(r'[*`]', '', mo.group(2)).strip()
                        if tname and tid not in titles_map:
                            titles_map[tid] = {'id': tid, 'name': tname, 'msg_id': str(m['id']), 'src': 'LOG'}
        for fl in e.get('fields') or []:
            for mo in re.finditer(r'\*\*Title #(\d+)\*\*:\s*([^\n]+)', fl.get('value') or ''):
                tid = int(mo.group(1))
                tname = mo.group(2).strip()
                if tname and tid not in titles_map:
                    titles_map[tid] = {'id': tid, 'name': tname, 'msg_id': str(m['id']), 'src': 'LOG'}
titles_list = [titles_map[k] for k in sorted(titles_map.keys())]

# Achievements (225 unique across 6 categories from live Discord)
ach_cats = {c: {} for c in ('Progress', 'Dungeons', 'Working', 'Events', 'Multiplayer', 'Misc')}
for m in v14_sorted:
    for e in m.get('embeds') or []:
        tstr = (e.get('title') or '') + ' ' + ((e.get('author') or {}).get('name') or '')
        mo = re.search(r'Achievements\s*[—-]\s*(Progress|Dungeons|Working|Events|Multiplayer|Misc)', tstr)
        if not mo:
            continue
        cat = mo.group(1)
        for fl in e.get('fields') or []:
            nm = (fl.get('name') or '').strip()
            val = (fl.get('value') or '').strip()
            dm = re.search(r'\|\s*\*\*(.+?)\*\*', nm)
            desc = dm.group(1).strip() if dm else ''
            if not desc or desc in ach_cats[cat]:
                continue
            tm = re.search(r'\*\*Title #(\d+)\*\*:\s*([^\n]+)', val)
            ach_cats[cat][desc] = {
                'desc': desc,
                'title_id': int(tm.group(1)) if tm else None,
                'title_name': tm.group(2).strip() if tm else None,
                'msg_id': str(m['id']),
                'src': 'LOG'
            }
achievements_config = {cat: list(d.values()) for cat, d in ach_cats.items()}

# Pets Info ALL 7 verbatim live Discord pages
pets_info_pages = {
    'topics':   _extract_embed_fields('1574517913594101813'),
    'basic':    _extract_embed_fields('1546933204328644713'),
    'types':    _extract_embed_fields('1559882833810423818'),
    'tiers':    _extract_embed_fields('1522962450578931873'),
    'skills':   _extract_embed_fields('1572554475829461024'),
    'commands': _extract_embed_fields('1560891444179238996'),
    'specials': _extract_embed_fields('1534153322213281845'),
}

# Recipes verbatim live embeds for all tabs
recipes_live_embeds = {
    'advanced':  _extract_embed_fields('1581302618834079896'),
    'tryhard':   _extract_embed_fields('1581137288815972533'),
    'items':     _extract_embed_fields('1578861427568156873'),
    'cook':      _extract_embed_fields('1581017136569127066'),
    'alchemy':   _extract_embed_fields('1574759924569866341'),
    'artifacts': _extract_embed_fields('1579942502729916648'),
}

# Alchemy structured recipes (VERBATIM from live msg_id 1574759924569866341)
alchemy_recipes = [
    {'name': 'banana potion', 'tier': 'Beginner', 'emoji': 'bananapotion', 'ingredients': {'flask': 1, 'banana': 5}, 'buff': 'banana', 'msg_id': '1574759924569866341', 'src': 'LOG'},
    {'name': 'triple potion', 'tier': 'Beginner', 'emoji': 'triplepotion', 'ingredients': {'flask': 3, 'bread': 15, 'carrot': 15, 'potato': 15}, 'buff': 'triple', 'msg_id': '1574759924569866341', 'src': 'LOG'},
    {'name': 'inverted potion', 'tier': 'Beginner', 'emoji': 'invertedpotion', 'ingredients': {'flask': 1, 'potato': 1, 'unicorn horn': 1, 'apple': 12}, 'buff': 'inverted', 'msg_id': '1574759924569866341', 'src': 'LOG'},
    {'name': 'potion potion', 'tier': 'Beginner', 'emoji': 'potionpotion', 'ingredients': {'flask': 1, 'life potion': 1}, 'buff': 'potionpotion', 'msg_id': '1574759924569866341', 'src': 'LOG'},
    {'name': 'monster potion', 'tier': 'Beginner', 'emoji': 'monsterpotion', 'ingredients': {'flask': 1, 'wolf skin': 6, 'zombie eye': 2, 'unicorn horn': 1}, 'buff': 'monster', 'msg_id': '1574759924569866341', 'src': 'LOG'},
    {'name': 'smol potion', 'tier': 'Beginner', 'emoji': 'smolpotion', 'ingredients': {'flask': 1, 'wooden log': 1, 'normie fish': 1}, 'buff': 'smol', 'msg_id': '1574759924569866341', 'src': 'LOG'},
    {'name': 'liquid hair potion', 'tier': 'Simple', 'emoji': 'liquidhairpotion', 'ingredients': {'flask': 1, 'mermaid hair': 60}, 'buff': 'liquidhair', 'msg_id': '1574759924569866341', 'src': 'LOG'},
    {'name': 'juice potion', 'tier': 'Simple', 'emoji': 'juicepotion', 'ingredients': {'flask': 1, 'apple': 45, 'EPIC berry': 3, 'carrot': 60}, 'buff': 'juice', 'msg_id': '1574759924569866341', 'src': 'LOG'},
    {'name': 'wood potion', 'tier': 'Simple', 'emoji': 'woodpotion', 'ingredients': {'flask': 1, 'MEGA log': 15, 'ULTRA log': 3}, 'buff': 'wood', 'msg_id': '1574759924569866341', 'src': 'LOG'},
    {'name': 'fish potion', 'tier': 'Simple', 'emoji': 'fishpotion', 'ingredients': {'flask': 1, 'EPIC fish': 42}, 'buff': 'fish', 'msg_id': '1574759924569866341', 'src': 'LOG'},
    {'name': 'p2w potion', 'tier': 'Simple', 'emoji': 'p2wpotion', 'ingredients': {'flask': 1, 'coin trumpet': 2, 'epic seed': 2, 'ultra bait': 2}, 'buff': 'p2w', 'msg_id': '1574759924569866341', 'src': 'LOG'},
    {'name': 'flask potion', 'tier': 'Simple', 'emoji': 'flaskpotion', 'ingredients': {'flask': 2}, 'buff': 'flask', 'msg_id': '1574759924569866341', 'src': 'LOG'},
    {'name': 'dragon breath potion', 'tier': 'Advanced', 'emoji': 'dragonbreathpotion', 'ingredients': {'flask': 1, 'dragon scale': 35}, 'hpCost': 500, 'buff': 'dragonbreath', 'msg_id': '1574759924569866341', 'src': 'LOG'},
    {'name': 'cookie potion', 'tier': 'Advanced', 'emoji': 'cookiepotion', 'ingredients': {'flask': 1, 'arena cookie': 500}, 'buff': 'cookie', 'msg_id': '1574759924569866341', 'src': 'LOG'},
    {'name': 'lootbox potion', 'tier': 'Advanced', 'emoji': 'lootboxpotion', 'ingredients': {'flask': 1, 'common lootbox': 1, 'uncommon lootbox': 1, 'rare lootbox': 1, 'epic lootbox': 1, 'edgy lootbox': 1, 'omega lootbox': 1}, 'buff': 'lootbox', 'msg_id': '1574759924569866341', 'src': 'LOG'},
    {'name': 'electronical potion', 'tier': 'Advanced', 'emoji': 'electronicalpotion', 'ingredients': {'flask': 1, 'chip': 2222}, 'buff': 'electronical', 'msg_id': '1574759924569866341', 'src': 'LOG'},
    {'name': 'king potion', 'tier': 'Endgame', 'emoji': 'kingpotion', 'ingredients': {'flask': 1, 'coins': 1000000000000, 'ruby': 100000}, 'buff': 'king', 'msg_id': '1574759924569866341', 'src': 'LOG'},
    {'name': 'void potion', 'tier': 'Endgame', 'emoji': 'voidpotion', 'ingredients': {'flask': 1, 'dark energy': 250, 'ULTIMATE log': 1}, 'buff': 'void', 'msg_id': '1574759924569866341', 'src': 'LOG'},
]

# Trade Areas (ALL 15 AREAS — VERBATIM from live Discord 1578707659987882135, 1573568829236183061, 1567121259207069839)
trade_areas = {
    '1':  {'fish': 1, 'apple': None, 'ruby': None, 'msg_id': '1578707659987882135', 'src': 'LOG'},
    '2':  {'fish': 1, 'apple': None, 'ruby': None, 'msg_id': '1578707659987882135', 'src': 'LOG'},
    '3':  {'fish': 1, 'apple': 3,    'ruby': None, 'msg_id': '1578707659987882135', 'src': 'LOG'},
    '4':  {'fish': 2, 'apple': 4,    'ruby': None, 'msg_id': '1578707659987882135', 'src': 'LOG'},
    '5':  {'fish': 2, 'apple': 4,    'ruby': 450,  'msg_id': '1578707659987882135', 'src': 'LOG'},
    '6':  {'fish': 3, 'apple': 15,   'ruby': 675,  'msg_id': '1573568829236183061', 'src': 'LOG'},
    '7':  {'fish': 3, 'apple': 15,   'ruby': 675,  'msg_id': '1573568829236183061', 'src': 'LOG'},
    '8':  {'fish': 3, 'apple': 8,    'ruby': 675,  'msg_id': '1573568829236183061', 'src': 'LOG'},
    '9':  {'fish': 2, 'apple': 12,   'ruby': 850,  'msg_id': '1573568829236183061', 'src': 'LOG'},
    '10': {'fish': 3, 'apple': 12,   'ruby': 500,  'msg_id': '1573568829236183061', 'src': 'LOG'},
    '11': {'fish': 3, 'apple': 8,    'ruby': 500,  'msg_id': '1567121259207069839', 'src': 'LOG'},
    '12': {'fish': 3, 'apple': 8,    'ruby': 350,  'msg_id': '1567121259207069839', 'src': 'LOG'},
    '13': {'fish': 3, 'apple': 8,    'ruby': 350,  'msg_id': '1567121259207069839', 'src': 'LOG'},
    '14': {'fish': 3, 'apple': 8,    'ruby': 350,  'msg_id': '1567121259207069839', 'src': 'LOG'},
    '15': {'fish': 3, 'apple': 8,    'ruby': 350,  'msg_id': '1567121259207069839', 'src': 'LOG'},
}

# 9. Verify all cited botTemplates msg_ids exist in raw_messages_live.json!
bot_templates = {
    'heal': '1580808398675378289',
    'shop': '1580808643111030876',
    'buy_err': '1576497352267669658',
    'sell': '1581125871492669481',
    'daily': '1580522787267936397',
    'weekly': '1581135336657129593',
    'vote': '1580152746550763624',
    'lootbox': '1580945151667208323',
    'chop': '1580944569527439381',
    'axe': '1515781969797976198',
    'chainsaw': '1581135164082364417',
    'fish': '1580813261379604551',
    'net': '1579880816853520466',
    'pickup_lock': '1580813232464203828',
    'ladder_lock': '1570163631654436938',
    'mine': '1579681242301857844',
    'drill': '1581133739029692477',
    'farm': '1567254587792957584',
    'cook': '1549888763256373328',
    'recipes_cook': '1575204886633775105',
    'recipes_craft': '1580944644609548410',
    'craft': '1581122995160748194',
    'enchant': '1549888954478895256',
    'training_prompt': '1567254552720314401',
    'training_win': '1567254569048604838',
    'quest_start': '1581117571854241946',
    'coinflip': '1580361225852686509',
    'dice': '1571931816716275873',
    'cups': '1580127598829244476',
    'blackjack': '1580299133221339290',
    'slots': '1579290411157950536',
    'wheel': '1579330615050895476',
    'duel': '1581124459807514714',
    'marry': '1580935183752892597',
    'cd': '1580813075831853067',
    'rd': '1575571485534199879',
    'time_travel': '1580715182836154509',
    'hunt_sample': '1581135129060053103',
    'pets_list': '1541804486635298827',
}
for k, mid in bot_templates.items():
    assert mid in msg_by_id, f"Template {k} msg_id {mid} NOT in raw_messages_live.json!"

config = {
    'meta': {
        'version': '3.0.0',
        'schema': 'epic_rpg_clone_v3',
        'scope': 'Areas 1-20 (including VOID), Dungeons D1-D15.2 & Event/VOID Dungeons, 185/185 live commands',
        'tag_convention': {
            'LOG': 'Measured directly from Discord logs (n>=5, >=2 players or exact bot text)',
            'LOG_THIN': 'Measured from Discord logs with small sample (n<5 or 1 player)',
            'WIKI': 'Verified from EPIC RPG Wiki / pipeline-fixed docs',
            'HUMAN': 'Verified from human/user rule in DECISIONS_AND_ASSUMPTIONS.md',
            'SUY RA': 'Mathematically normalized or derived from verified logs (displayed with ⚠️)',
            'UNVERIFIED': 'Unverified probability/multiplier (displayed with ⚠️)',
            'NOT_FOUND': 'Missing in source data (never fabricated)'
        }
    },
    'formulas': {
        'damage': {'expr': 'max(0, BaseDamage - (AT + DEF))', 'src': 'LOG', 'source': 'epic-rpg-rules.md (n=982, 100% exact)'},
        'xpNext': {'expr': '125 * Level^2', 'src': 'WIKI+LOG', 'source': 'epic-rpg-rules.md'},
        'levelUp': {'at': 1, 'def': 1, 'life': 5, 'src': 'WIKI+LOG', 'source': 'epic-rpg-rules.md'},
        'level1Base': {'at': 1, 'def': 1, 'life': 100, 'src': 'LOG', 'n': 9, 'players': 5, 'source': 'merged_valid_final_v6.csv (duccop0914, polkoskop, joaopedrorumao, jd_300142, clvils)'},
        'deathPenalty': {'levelsLost': 1, 'xpReset': 0, 'hpRestoreFull': True, 'src': 'WIKI+LOG', 'source': 'epic-rpg-rules.md'},
        'ttXpBonusPct': {'expr': 'n*(n+99)/2', 'src': 'WIKI+LOG', 'source': 'epic-rpg-rules.md'},
        'ttDropBonusPct': {'expr': 'n*(n+49)/2', 'src': 'WIKI', 'source': 'epic-rpg-rules.md'},
        'ttWorkBonusPct': {'expr': 'n*(n+49)/2', 'src': 'WIKI', 'source': 'pipeline-fixed/docs/10_time_travel.md'},
        'ttCoinBoost': {'value': 0, 'src': 'LOG', 'source': 'epic-rpg-rules.md (TT does NOT boost hunt/adv coins)'},
        'areaTT': {'12': 1, '13': 3, '14': 5, '15': 10, 'src': 'WIKI+LOG', 'source': 'epic-rpg-rules.md'},
        'hardmodeUnlock': {'hunt_min_maxArea': 13, 'adventure_min_maxArea': 14, 'src': 'HUMAN+LOG', 'source': 'epic-rpg-rules.md (locked by maxArea, NOT TT>=1 alone)'},
        'dropRate': {'normal': 0.035, 'targetMob': 0.07, 'hardmodeMult': 1.725, 'src': 'HUMAN+USER', 'source': 'DECISIONS_AND_ASSUMPTIONS.md §B.8'},
        'heal': {'lifePotionQty': 1, 'breadExtraHp': 5, 'src': 'LOG', 'source': 'exports/v13_gaps/v13_gaps_summary.json (msg_id 1480816461093146737)'}
    },
    'cooldowns': {
        'hunt': {'sec': 60, 'src': 'LOG', 'note': 'Shared with hunt hardmode'},
        'adventure': {'sec': 3600, 'src': 'LOG', 'note': 'Shared with adventure hardmode'},
        'work': {'sec': 300, 'src': 'LOG', 'note': 'Shared across chop/axe/bowsaw/chainsaw/fish/net/boat/bigboat/pickup/ladder/tractor/greenhouse/mine/pickaxe/drill/dynamite'},
        'farm': {'sec': 600, 'src': 'WIKI+LOG', 'note': 'Area 4+'},
        'training': {'sec': 900, 'src': 'LOG', 'note': 'Area 2+'},
        'duel': {'sec': 7200, 'src': 'WIKI+LOG'},
        'quest': {'sec': 21600, 'src': 'WIKI+LOG', 'note': '6h (1h on decline)'},
        'lootbox': {'sec': 10800, 'src': 'LOG', 'msg_id': '1580945151667208323', 'note': '3h'},
        'dungeon': {'sec': 43200, 'src': 'WIKI+LOG', 'note': '12h (cd log 1580813075831853067 shows 11h 43m 52s)'},
        'vote': {'sec': 43200, 'src': 'LOG', 'msg_id': '1580152746550763624', 'note': '12h'},
        'daily': {'sec': 85800, 'src': 'WIKI+LOG', 'note': '23h 50m'},
        'horse': {'sec': 86400, 'src': 'LOG', 'msg_id': '1580813075831853067', 'note': '24h (horse breeding / horse race)'},
        'weekly': {'sec': 604800, 'src': 'WIKI+LOG', 'note': '7 days'},
        'cardHand': {'sec': 21600, 'src': 'LOG', 'msg_id': '1581532485425041450', 'note': '6h (card hand)'}
    },
    'combat': {
        'baseDamage': base_damage,
        'rewards': rewards,
        'mobs': mobs_config
    },
    'dungeons': dungeons_config,
    'shop': {
        'page1': [
            {'id': 'life potion', 'price': 25, 'emoji': 'lifepotion', 'desc': 'Restore your life with `heal`', 'src': 'LOG', 'msg_id': '1580808643111030876'},
            {'id': 'basic armor', 'price': 200, 'emoji': 'basicarmor', 'gear': 'armor', 'def': 2, 'desc': '**[+2 def]** An ugly armor made of wood', 'src': 'LOG', 'msg_id': '1580808643111030876'},
            {'id': 'basic sword', 'price': 150, 'emoji': 'basicsword', 'gear': 'sword', 'at': 1, 'desc': '**[+1 at]** Better than nothing huh?', 'src': 'LOG', 'msg_id': '1580808643111030876'},
            {'id': 'basic horse', 'price': 500, 'emoji': 'tier1mount', 'desc': '**[tier I]** Just a normie horse', 'src': 'LOG', 'msg_id': '1580808643111030876'},
            {'id': 'dungeon key', 'price': 'dynamic_area_key', 'emoji': 'key1', 'desc': 'You need this key to enter the `dungeon`', 'src': 'LOG', 'msg_id': '1580808643111030876'},
            {'id': 'lottery ticket', 'price': 100, 'emoji': 'lotteryticket', 'desc': 'To join the `lottery`', 'src': 'LOG', 'msg_id': '1580808643111030876'},
            {'id': 'seed', 'price': 4000, 'emoji': 'seed', 'desc': 'Plant in `farm` (Area 4+)', 'src': 'LOG', 'msg_id': '1580808643111030876'},
        ],
        'page2': [
            {'id': 'life boost a', 'price': 10000, 'boostHp': 10, 'desc': 'Temporary +10 max HP until HP ≤ max', 'src': 'WIKI', 'source': 'pipeline-fixed/docs/05_economy_shop_crafting.md'},
            {'id': 'life boost b', 'price': 100000, 'boostHp': 25, 'desc': 'Temporary +25 max HP until HP ≤ max', 'src': 'WIKI', 'source': 'pipeline-fixed/docs/05_economy_shop_crafting.md'},
            {'id': 'life boost c', 'price': 1000000, 'boostHp': 50, 'desc': 'Temporary +50 max HP until HP ≤ max', 'src': 'WIKI', 'source': 'pipeline-fixed/docs/05_economy_shop_crafting.md'},
            {'id': 'common lootbox', 'price': 800, 'minLevel': 2, 'emoji': 'commonlootbox', 'itemsRange': [1, 2], 'pool': ['wooden log', 'normie fish', 'EPIC log', 'golden fish', 'wolf skin'], 'src': 'LOG', 'msg_id': '1580945151667208323'},
            {'id': 'uncommon lootbox', 'price': 6000, 'minLevel': 4, 'emoji': 'uncommonlootbox', 'itemsRange': [3, 5], 'pool': ['wooden log', 'normie fish', 'EPIC log', 'golden fish', 'wolf skin', 'zombie eye', 'SUPER log'], 'src': 'LOG', 'msg_id': '1580945151667208323'},
            {'id': 'rare lootbox', 'price': 40000, 'minLevel': 6, 'emoji': 'rarelootbox', 'itemsRange': [6, 9], 'pool': ['wooden log', 'normie fish', 'apple', 'EPIC log', 'golden fish', 'banana', 'wolf skin', 'zombie eye'], 'src': 'LOG', 'msg_id': '1580945151667208323'},
            {'id': 'epic lootbox', 'price': 150000, 'minLevel': 8, 'emoji': 'EPIClootbox', 'itemsRange': [10, 15], 'pool': ['apple', 'EPIC log', 'golden fish', 'banana', 'wolf skin', 'zombie eye', 'unicorn horn', 'ruby', 'SUPER log'], 'src': 'LOG', 'msg_id': '1580945151667208323'},
            {'id': 'edgy lootbox', 'price': 420666, 'minLevel': 10, 'emoji': 'EDGYlootbox', 'itemsRange': [19, 26], 'pool': ['EPIC log', 'golden fish', 'banana', 'ruby', 'wolf skin', 'zombie eye', 'unicorn horn', 'mermaid hair', 'chip'], 'src': 'LOG', 'msg_id': '1580945151667208323'},
        ],
        'dungeonKeys': [5000, 25000, 60000, 150000, 350000, 600000, 1000000, 1500000, 2500000, 10000000, 25000000, 50000000, 100000000, 250000000, 500000000]
    },
    'sellValues': {
        'wooden log': {'value': 25, 'src': 'WIKI', 'source': 'pipeline-fixed/docs/05_economy_shop_crafting.md'},
        'EPIC log': {'value': 625, 'src': 'WIKI', 'source': 'pipeline-fixed/docs/05_economy_shop_crafting.md'},
        'SUPER log': {'value': 6250, 'src': 'WIKI', 'source': 'pipeline-fixed/docs/05_economy_shop_crafting.md'},
        'MEGA log': {'value': 62500, 'src': 'WIKI', 'source': 'pipeline-fixed/docs/05_economy_shop_crafting.md'},
        'HYPER log': {'value': 625000, 'src': 'WIKI', 'source': 'pipeline-fixed/docs/05_economy_shop_crafting.md'},
        'ULTRA log': {'value': 6250000, 'src': 'WIKI', 'source': 'pipeline-fixed/docs/05_economy_shop_crafting.md'},
        'normie fish': {'value': 30, 'src': 'WIKI', 'source': 'pipeline-fixed/docs/05_economy_shop_crafting.md'},
        'golden fish': {'value': 450, 'src': 'WIKI', 'source': 'pipeline-fixed/docs/05_economy_shop_crafting.md'},
        'EPIC fish': {'value': 45000, 'src': 'WIKI', 'source': 'pipeline-fixed/docs/05_economy_shop_crafting.md'},
        'apple': {'value': 100, 'src': 'WIKI', 'source': 'pipeline-fixed/docs/05_economy_shop_crafting.md'},
        'banana': {'value': 400, 'src': 'WIKI', 'source': 'pipeline-fixed/docs/05_economy_shop_crafting.md'},
        'ruby': {'value': 25000, 'src': 'WIKI', 'source': 'pipeline-fixed/docs/05_economy_shop_crafting.md'},
        'wolf skin': {'value': 150, 'src': 'WIKI', 'source': 'pipeline-fixed/docs/05_economy_shop_crafting.md'},
        'zombie eye': {'value': 350, 'src': 'WIKI', 'source': 'pipeline-fixed/docs/05_economy_shop_crafting.md'},
        'unicorn horn': {'value': 1500, 'src': 'WIKI', 'source': 'pipeline-fixed/docs/05_economy_shop_crafting.md'},
        'mermaid hair': {'value': 5000, 'src': 'WIKI', 'source': 'pipeline-fixed/docs/05_economy_shop_crafting.md'},
        'chip': {'value': 25000, 'src': 'WIKI', 'source': 'pipeline-fixed/docs/05_economy_shop_crafting.md'},
        'dragon scale': {'value': 50000, 'src': 'WIKI', 'source': 'pipeline-fixed/docs/05_economy_shop_crafting.md'},
        'potato': {'value': 1200, 'src': 'WIKI', 'source': 'pipeline-fixed/docs/05_economy_shop_crafting.md'},
        'carrot': {'value': 1500, 'src': 'WIKI', 'source': 'pipeline-fixed/docs/05_economy_shop_crafting.md'},
        'bread': {'value': 3000, 'src': 'WIKI', 'source': 'pipeline-fixed/docs/05_economy_shop_crafting.md'},
    },
    'workCommands': {
        'chop':       {'minArea': 1,  'workerXp': 4,  'item': 'wooden log',  'baseRange': [1, 3],   'rare': None,           'msg_id': '1580944569527439381', 'src': 'LOG+WIKI'},
        'axe':        {'minArea': 3,  'workerXp': 8,  'item': 'wooden log',  'baseRange': [3, 6],   'rare': 'EPIC log',     'msg_id': '1515781969797976198', 'src': 'LOG+WIKI'},
        'bowsaw':     {'minArea': 6,  'workerXp': 12, 'item': 'wooden log',  'baseRange': [8, 16],  'rare': 'EPIC log',     'src': 'WIKI', 'source': 'pipeline-fixed/docs/07_professions_work.md'},
        'chainsaw':   {'minArea': 9,  'workerXp': 16, 'item': 'wooden log',  'baseRange': [25, 65], 'rare': 'EPIC log',     'msg_id': '1581135164082364417', 'src': 'LOG+WIKI'},
        'fish':       {'minArea': 1,  'workerXp': 4,  'item': 'normie fish', 'baseRange': [1, 3],   'rare': None,           'msg_id': '1580813261379604551', 'src': 'LOG+WIKI'},
        'net':        {'minArea': 3,  'workerXp': 8,  'item': 'normie fish', 'baseRange': [4, 10],  'rare': 'golden fish',  'msg_id': '1579880816853520466', 'src': 'LOG+WIKI'},
        'boat':       {'minArea': 6,  'workerXp': 12, 'item': 'normie fish', 'baseRange': [12, 24], 'rare': 'golden fish',  'src': 'WIKI', 'source': 'pipeline-fixed/docs/07_professions_work.md'},
        'bigboat':    {'minArea': 9,  'workerXp': 16, 'item': 'normie fish', 'baseRange': [25, 50], 'rare': 'EPIC fish',    'src': 'WIKI', 'source': 'pipeline-fixed/docs/07_professions_work.md'},
        'pickup':     {'minArea': 3,  'workerXp': 8,  'item': 'apple',       'baseRange': [1, 4],   'rare': 'banana',       'msg_id': '1580813232464203828', 'src': 'LOG+WIKI'},
        'ladder':     {'minArea': 4,  'workerXp': 9,  'item': 'apple',       'baseRange': [3, 8],   'rare': 'banana',       'msg_id': '1570163631654436938', 'src': 'LOG+WIKI'},
        'tractor':    {'minArea': 8,  'workerXp': 13, 'item': 'apple',       'baseRange': [10, 22], 'rare': 'banana',       'src': 'WIKI', 'source': 'pipeline-fixed/docs/07_professions_work.md'},
        'greenhouse': {'minArea': 11, 'workerXp': 17, 'item': 'apple',       'baseRange': [20, 45], 'rare': 'banana',       'src': 'WIKI', 'source': 'pipeline-fixed/docs/07_professions_work.md'},
        'mine':       {'minArea': 5,  'workerXp': 9,  'item': 'coins',       'baseRange': [500, 2000], 'rare': 'ruby',      'msg_id': '1579681242301857844', 'src': 'LOG+WIKI'},
        'pickaxe':    {'minArea': 6,  'workerXp': 12, 'item': 'coins',       'baseRange': [2000, 6000], 'rare': 'ruby',     'src': 'WIKI', 'source': 'pipeline-fixed/docs/07_professions_work.md'},
        'drill':      {'minArea': 10, 'workerXp': 17, 'item': 'ruby',        'baseRange': [1, 5],   'rare': 'ruby',         'msg_id': '1581133739029692477', 'src': 'LOG+WIKI'},
        'dynamite':   {'minArea': 12, 'workerXp': 18, 'item': 'ruby',        'baseRange': [3, 9],   'rare': 'ruby',         'src': 'WIKI', 'source': 'pipeline-fixed/docs/07_professions_work.md'},
    },
    'potions': {
        'monster':      {'xp': 10, 'co': 10, 'drop': 30, 'h': 7,  'desc': '+10% XP, +10% Coins, +30% monster drop', 'src': 'WIKI'},
        'banana':       {'xp': 30, 'h': 6,  'desc': '+30% XP from hunt & adventure', 'src': 'WIKI'},
        'triple':       {'xp': 15, 'co': 15, 'work': 20, 'h': 8,  'desc': '+15% XP, +15% Coins, +20% work yield', 'src': 'SUY RA'},
        'inverted':     {'at': 20, 'def': 20, 'h': 6,  'desc': '+20 AT, +20 DEF (inverted stat boost)', 'src': 'SUY RA'},
        'smol':         {'xp': 80, 'h': 2,  'desc': '+80% XP for 2h', 'src': 'WIKI'},
        'liquidhair':   {'life': 35, 'def': 15, 'h': 12, 'desc': '+35 HP, +15 DEF', 'src': 'SUY RA'},
        'wood':         {'woodWork': 50, 'h': 10, 'desc': '+50% wooden log yield in chop/axe/bowsaw/chainsaw', 'src': 'SUY RA'},
        'fish':         {'fishWork': 50, 'h': 10, 'desc': '+50% fish yield in fish/net/boat/bigboat', 'src': 'SUY RA'},
        'flask':        {'drop': 15, 'h': 12, 'desc': '+15% drop & alchemy efficiency', 'src': 'SUY RA'},
        'dragonbreath': {'xp': 30, 'at': 60, 'drop': 5, 'h': 14, 'desc': '+30% XP, +60 AT, +5% drop', 'src': 'WIKI'},
        'cookie':       {'xp': 55, 'h': 10, 'desc': '+55% XP', 'src': 'WIKI'},
        'lootbox':      {'lbDrop': 50, 'h': 12, 'desc': '+50% lootbox drop chance & bonus lootbox items', 'src': 'SUY RA'},
        'electronical': {'xp': 30, 'co': 30, 'drop': 20, 'h': 24, 'desc': '+30% XP, +30% Coins, +20% drop', 'src': 'WIKI'},
        'p2w':          {'co': 100, 'at': 15, 'def': 15, 'life': 35, 'h': 10, 'desc': '+100% Coins, +15 AT/DEF, +35 HP', 'src': 'WIKI'},
        'king':         {'co': 250, 'h': 8,  'desc': '+250% Coins', 'src': 'WIKI'},
        'potionpotion': {'life': 60, 'h': 20, 'desc': '+60 max HP', 'src': 'WIKI'},
        'juice':        {'life': 25, 'at': 10, 'def': 10, 'h': 30, 'desc': '+25 HP, +10 AT/DEF', 'src': 'WIKI'},
        'void':         {'xp': 120, 'co': 120, 'at': 150, 'def': 150, 'drop': 50, 'h': 24, 'desc': '+120% XP/Coins, +150 AT/DEF, +50% drop', 'src': 'SUY RA'}
    },
    'extraLootboxes': {
        'omega lootbox': {
            'id': 'omega lootbox', 'emoji': 'OMEGAlootbox', 'itemsRange': [8, 16],
            'pool': ['ULTRA log', 'HYPER log', 'EPIC fish', 'ruby', 'dragon scale', 'chip', 'life potion', 'EPIC berry', 'arena cookie', 'horse token'],
            'msg_id': '1581470937818337412', 'src': 'LOG+SUY RA'
        },
        'godly lootbox': {
            'id': 'godly lootbox', 'emoji': 'GODLYlootbox', 'itemsRange': [12, 24],
            'pool': ['ULTRA log', 'EPIC fish', 'ruby', 'dragon scale', 'dragon essence', 'EPIC coin', 'arena cookie', 'EPIC berry', 'horse token', 'OMEGA lootbox'],
            'coolnessChance': 0.5, 'coolnessGain': 50,
            'msg_id': '1576677120468455538', 'src': 'LOG+SUY RA'
        }
    },
    'cookRecipes': cook_recipes,
    'craftRecipes': craft_recipes,
    'enchant': {
        'costPerArea': {'value': 1000, 'src': 'WIKI', 'source': 'pipeline-fixed/docs/15_misc_systems.md'},
        'methods': {
            'enchant':   {'minArea': 1,  'costMult': 1,   'xp': 1,  'src': 'WIKI+LOG', 'msg_id': '1549888954478895256'},
            'refine':    {'minArea': 7,  'costMult': 10,  'xp': 3,  'src': 'WIKI', 'source': 'pipeline-fixed/docs/07_professions_work.md'},
            'transmute': {'minArea': 13, 'costMult': 100, 'xp': 6,  'src': 'WIKI', 'source': 'pipeline-fixed/docs/07_professions_work.md'},
            'transcend': {'minArea': 15, 'costMult': 1000,'xp': 12, 'src': 'WIKI', 'source': 'pipeline-fixed/docs/07_professions_work.md'},
        },
        'tiers': [
            {'name': 'Normie', 'pct': 5}, {'name': 'Good', 'pct': 15}, {'name': 'Great', 'pct': 25},
            {'name': 'Mega', 'pct': 40}, {'name': 'Epic', 'pct': 55}, {'name': 'Hyper', 'pct': 70},
            {'name': 'Ultimate', 'pct': 85}, {'name': 'Perfect', 'pct': 100}, {'name': 'EDGY', 'pct': 115},
            {'name': 'ULTRA-EDGY', 'pct': 130}, {'name': 'OMEGA', 'pct': 145}, {'name': 'ULTRA-OMEGA', 'pct': 165},
            {'name': 'GODLY', 'pct': 185}, {'name': 'VOID', 'pct': 200}
        ],
        'note': 'Xác suất từng tier enchant là BÍ MẬT của bot [UNVERIFIED]; clone dùng phân bố minh họa và cảnh báo ⚠️.'
    },
    'duel': {
        'weapons': [
            {'name': 'Dagger', 'stat': 'at', 'note': 'Sát thương theo AT'},
            {'name': 'Shield', 'stat': 'def', 'note': 'Phòng thủ theo DEF'},
            {'name': 'Anchor', 'stat': 'mixed', 'note': 'Sức nặng AT+DEF'},
            {'name': 'Ruler', 'stat': 'level', 'note': 'Tỷ lệ theo Level'},
            {'name': 'Card', 'stat': 'random', 'note': 'Biến thiên ngẫu nhiên'},
            {'name': 'Tools', 'stat': 'work', 'note': 'Hiệu quả ổn định'},
            {'name': 'Magnet', 'stat': 'coins', 'note': 'Hút lợi thế nhẹ'}
        ],
        'variance': [0.75, 1.25],
        'choicesPerPlayer': 3,
        'src': 'HUMAN+LOG',
        'msg_id': '1581124459807514714',
        'source': 'DECISIONS_AND_ASSUMPTIONS.md (7 weapons, 0.75-1.25x)'
    },
    'horse': {
        'tiers': ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X'],
        'types': {
            'DEFENDER':      {'boost': 'extra **DEF**', 'stat': 'def', 'msg_id': '1581033478739329116', 'src': 'LOG'},
            'STRONG':        {'boost': 'extra **AT**', 'stat': 'at', 'msg_id': '1581166287441236152', 'src': 'LOG'},
            'TANK':          {'boost': 'extra **HP**', 'stat': 'hp', 'msg_id': '1581169075810205757', 'src': 'LOG'},
            'GOLDEN':        {'boost': 'more **COINS** (hunt, adventure)', 'stat': 'coins', 'msg_id': '1581434315068411996', 'src': 'LOG'},
            'MAGIC':         {'boost': 'extra **EFFICIENCY** in enchantments', 'stat': 'enchant', 'msg_id': '1581364945508114574', 'src': 'LOG'},
            'FESTIVE':       {'boost': 'more chance to find **RANDOM EVENTS**', 'stat': 'events', 'msg_id': '1581211809606533143', 'src': 'LOG'},
            'SPECIAL':       {'boost': 'more **COINS** and **XP** in the `epic quest` command', 'stat': 'quest', 'msg_id': '1580963171181535253', 'src': 'LOG'},
            'SUPER SPECIAL': {'boost': 'ALL horse boosts combined', 'stat': 'all', 'msg_id': '1581097090690580541', 'src': 'LOG'},
        },
        'tierBoosts': {
            '2': ['**10%** extra daily and weekly rewards'],
            '3': ['**10%** extra daily and weekly rewards'],
            '4': ['**15%** extra daily and weekly rewards', 'Immortality (hunt, adventure)'],
            '5': ['**25%** extra daily and weekly rewards', 'Immortality (hunt, adventure)', '**x2.00** chance to drop lootboxes'],
            '6': ['**40%** extra daily and weekly rewards', 'Immortality (hunt, adventure)', '**x3.00** chance to drop lootboxes', 'No key is required in dungeons'],
            '7': ['**60%** extra daily and weekly rewards', 'Immortality (hunt, adventure)', '**x4.00** chance to drop lootboxes', 'No key is required in dungeons', '**x1.60** chance to drop a monster item'],
            '8': ['**90%** extra daily and weekly rewards', 'Immortality (hunt, adventure)', '**x5.20** chance to drop lootboxes', 'No key is required in dungeons', '**x2.10** chance to drop a monster item', 'Better enchantments'],
            '9': ['**136.00%** extra daily and weekly rewards', 'Immortality (hunt, adventure)', '**x6.80** chance to drop lootboxes', 'No key is required in dungeons', '**x2.72** chance to drop a monster item', 'Better enchantments', '**x3.40** chance to find pets'],
            '10': ['**200.00%** extra daily and weekly rewards', 'Immortality (hunt, adventure)', '**x10.00** chance to drop lootboxes', 'No key is required in dungeons', '**x4.00** chance to drop a monster item', 'Better enchantments', '**x5.00** chance to find pets', '+2 badge slots on profile'],
        },
        'src': 'LOG',
        'msg_id': '1581364945508114574',
        'note': 'Loại ngựa & Tier Boosts xác minh từ live Discord; công thức % chính xác theo Level/Epicness và xác suất nâng tier Breeding gắn nhãn ⚠️ SUY RA.'
    },
    'professions': {
        'list': ['worker', 'crafter', 'lootboxer', 'merchant', 'enchanter'],
        'xpPerLevelBase': 100,
        'rewards': [
            {'level': 5,   'items': {'uncommon lootbox': 3, 'edgy lootbox': 2, 'EPIC coin': 5},  'msg_id': '1547610146400895182', 'src': 'LOG'},
            {'level': 25,  'items': {'rare lootbox': 4,     'edgy lootbox': 3, 'EPIC coin': 10}, 'msg_id': '1547610146400895182', 'src': 'LOG'},
            {'level': 50,  'items': {'epic lootbox': 5,     'edgy lootbox': 4, 'EPIC coin': 15}, 'msg_id': '1547610146400895182', 'src': 'LOG'},
            {'level': 100, 'items': {'omega lootbox': 1,    'EPIC coin': 20},  'randomPet': 1,   'msg_id': '1547610146400895182', 'src': 'LOG'},
        ],
        'src': 'LOG+WIKI',
        'msg_id': '1547610146400895182',
        'source': 'raw_messages_live.json (1547610146400895182) + pipeline-fixed/docs/07_professions_work.md'
    },
    'badges': {
        'list': badges_list,
        'maxEquippedBase': 3,
        'unlockArea': 12,
        'claim_msg_id': '1546391150246629386',
        'src': 'LOG'
    },
    'titles': {
        'list': titles_list,
        'totalCollected': len(titles_list),
        'src': 'LOG'
    },
    'achievements': {
        'categories': achievements_config,
        'totalCollected': sum(len(v) for v in achievements_config.values()),
        'src': 'LOG'
    },
    'pets': {
        'catchFormula': {
            'expr': 'clamp(0, 100, (Happiness - Hunger) / 85 * 100)',
            'maxActions': 6,
            'patRange': [8, 12],
            'feedRange': [18, 22],
            'msg_id': '1581115206392610867',
            'src': 'LOG+WIKI'
        },
        'types': [
            {'name': 'Dog', 'emoji': 'dogpet', 'special': False},
            {'name': 'Cat', 'emoji': 'catpet', 'special': False},
            {'name': 'Dragon', 'emoji': 'dragonpet', 'special': False},
            {'name': 'Pumpkin bat', 'emoji': 'pumpkinbat', 'special': True},
            {'name': 'Snowman', 'emoji': 'snowmanpet', 'special': True},
        ],
        'tiers': ['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV','XV','XVI','XVII','XVIII','XIX','XX','XXI','XXII','XXIII','XXIV','XXV'],
        'normalSkills': [
            {'id': 'Fast', 'emoji': 'fastskill', 'desc': 'requires less time to come back from an adventure', 'score': 1},
            {'id': 'Happy', 'emoji': 'happyskill', 'desc': 'higher chance to get a better tier pet when used in pets fusion', 'score': 1},
            {'id': 'Clever', 'emoji': 'cleverskill', 'desc': 'higher chance to increase the rank of its skills on an adventure', 'score': 1},
            {'id': 'Digger', 'emoji': 'diggerskill', 'desc': 'finds more coins on an adventure', 'score': 1},
            {'id': 'Lucky', 'emoji': 'luckyskill', 'desc': 'higher chance to find better items on an adventure', 'score': 1},
            {'id': 'Time traveler', 'emoji': 'timetravelerskill', 'desc': 'chance to come back from an adventure instantly', 'score': 2},
            {'id': 'EPIC', 'emoji': 'EPICskill', 'desc': 'if sent to an adventure, another one can be sent too', 'score': 2},
        ],
        'specialSkills': [
            {'id': 'ASCENDED', 'emoji': 'ascendedskill', 'desc': 'chance to find a new pet on an adventure', 'score': 3},
            {'id': 'PERFECT', 'emoji': 'perfectskill', 'desc': 'finds many pets in each adventure', 'score': 5},
            {'id': 'FIGHTER', 'emoji': 'fighterskill', 'desc': 'can help in dungeons. Obtained in TIER X', 'score': 3},
            {'id': 'MASTER', 'emoji': 'masterskill', 'desc': 'can bring higher tier pets if ascended. Obtained in TIER XV', 'score': 4},
        ],
        'ranks': ['F', 'E', 'D', 'C', 'B', 'A', 'S', 'SS', 'SS+'],
        'rankMult': {'F': 1, 'E': 2, 'D': 3, 'C': 4, 'B': 5, 'A': 6, 'S': 8, 'SS': 10, 'SS+': 12},
        'infoPages': pets_info_pages,
        'src': 'LOG+WIKI'
    },
    'recipesLiveEmbeds': recipes_live_embeds,
    'alchemyRecipes': alchemy_recipes,
    'tradeAreas': trade_areas,
    'epicShop': {
        'msg_id': '1566070072542494731',
        'src': 'LOG',
        'upgrades': [
            {'id': 'bank account', 'name': 'Bank account', 'cost': 2, 'emoji': 'epicrpgbank', 'desc': 'deposit your coins to get a tiny XP bonus!'},
            {'id': 'guild name', 'name': 'Guild name', 'cost': 3, 'emoji': '', 'desc': 'change the name of your guild'},
        ],
        'backgrounds': [
            {'id': 'background blue', 'name': 'Background blue', 'cost': 120},
            {'id': 'background black', 'name': 'Background black', 'cost': 120},
            {'id': 'background scroll', 'name': 'Background scroll', 'cost': 120},
            {'id': 'background dungeon', 'name': 'Background dungeon', 'cost': 120},
            {'id': 'background space', 'name': 'Background space', 'cost': 120},
        ],
        'consumables': [
            {'id': 'coin trumpet', 'name': 'Coin trumpet', 'cost': 6, 'emoji': 'cointrumpet', 'desc': 'starts a coin rain event'},
            {'id': 'epic seed', 'name': 'Epic seed', 'cost': 12, 'emoji': 'epicseed', 'desc': 'starts an epic tree event'},
            {'id': 'ultra bait', 'name': 'Ultra bait', 'cost': 14, 'emoji': 'ultrabait', 'desc': 'starts a megalodon event'},
            {'id': 'arena token', 'name': 'Arena token', 'cost': 8, 'emoji': 'arenatoken', 'desc': 'instantly resets your `arena` cooldown'},
            {'id': 'horse token', 'name': 'Horse token', 'cost': 4, 'emoji': 'horsetoken', 'desc': 'keep the horse type in the next horse breeding'},
            {'id': 'magic bed', 'name': 'Magic bed', 'cost': 250, 'emoji': 'magicbed', 'desc': 'All players get x1.2 monster drop chance for 45m'},
        ]
    },
    'ultrainingShop': {
        'msg_id': '1576677120468455538',
        'src': 'LOG',
        'items': [
            {'id': 'arena cookie', 'name': 'Arena cookie', 'cost': 4, 'emoji': 'arenacookie', 'desc': 'An arena cookie'},
            {'id': 'epic berry', 'name': 'EPIC berry', 'cost': 80, 'emoji': 'EPICberry', 'desc': 'Like a berry, but epic'},
            {'id': 'training reset', 'name': 'Training reset', 'cost': 100, 'emoji': '', 'desc': 'Ready for the next stage?'},
            {'id': 'tier i pet', 'name': 'Tier I pet', 'cost': 250, 'emoji': 'randompet', 'desc': 'A tier I pet'},
            {'id': 'omega horse token', 'name': 'OMEGA horse token', 'cost': 750, 'emoji': 'OMEGAhorsetoken', 'desc': 'Used to reset your horse cooldown'},
            {'id': 'coolness', 'name': 'Coolness', 'cost': 1111, 'emoji': 'coolness', 'desc': 'Coolness investing???'},
            {'id': 'sleepet potion', 'name': 'Sleepet potion', 'cost': 1500, 'emoji': 'sleepetpotion', 'desc': 'Used to make all of your pets come back from adventure'},
            {'id': 'tier v pet', 'name': 'Tier V pet', 'cost': 1750, 'emoji': 'randompet', 'desc': 'A tier V pet'},
            {'id': 'tier x pet', 'name': 'Tier X pet', 'cost': 6000, 'emoji': 'randompet', 'desc': 'A tier X pet'},
            {'id': 'godly lootbox', 'name': 'GODLY lootbox', 'cost': 7500, 'emoji': 'GODLYlootbox', 'desc': 'A GODLY lootbox'},
            {'id': 'time capsule', 'name': 'Time capsule', 'cost': 10000, 'emoji': 'timecapsule', 'desc': 'Gives you a time travel (increases your count, it does not make you time travel)'},
        ]
    },
    'bank': {
        'msg_id': '1580813017233235981',
        'goldbar_msg_id': '1580008798863622265',
        'src': 'LOG',
        'note': 'Công thức % XP bonus chính xác theo số dư Bank gắn nhãn ⚠️ SUY RA.'
    },
    'artifacts': {
        'msg_id': '1580887017573851169',
        'src': 'LOG',
        'list': [
            {'id': 'top hat', 'emoji': 'tophat', 'effect': 'Unlocks daily deal in trade and x5 inventory cap', 'cost': {'wooden log': 100, 'apple': 50, 'ruby': 5}, 'buff': 'tradeBonus'},
            {'id': 'coin ring', 'emoji': 'coinring', 'effect': 'Upgrades your bank (+50% bank XP bonus)', 'cost': {'coins': 500000, 'ruby': 10}, 'buff': 'bankBonus'},
            {'id': 'golden pan', 'emoji': 'goldenpan', 'effect': 'Improves cook & farm rewards (+25% yield)', 'cost': {'golden fish': 20, 'apple': 50}, 'buff': 'cookFarmBonus'},
            {'id': 'master key', 'emoji': 'masterkey', 'effect': 'Skips a single player dungeon in each time travel', 'cost': {'dungeon key': 3, 'dragon scale': 10}, 'buff': 'dungeonSkip'},
            {'id': 'pocket watch', 'emoji': 'pocketwatch', 'effect': 'Reduces cooldowns by 2% and doubles boost durations', 'cost': {'chip': 20, 'ruby': 15}, 'buff': 'cdAndBoost'},
            {'id': 'void tome', 'emoji': 'voidtome', 'effect': 'Reduces EPIC jump cost, +20% void contribution, +1 VOIDice per TT', 'cost': {'dark energy': 50, 'dragon essence': 5}, 'buff': 'voidBonus'},
            {'id': 'shiny pickaxe', 'emoji': 'shinypickaxe', 'effect': 'Increases mine loot x2.5 & x10 ruby dragon chance', 'cost': {'ruby': 30, 'MEGA log': 5}, 'buff': 'mineBonus'},
            {'id': 'deck box', 'emoji': 'deckbox', 'effect': 'Multiplies card hand rewards x2.5', 'cost': {'EPIC log': 20, 'ruby': 10}, 'buff': 'cardBonus'},
            {'id': 'vampire teeth', 'emoji': 'vampireteeth', 'effect': '+5% monster drop chance', 'cost': {'wolf skin': 25, 'zombie eye': 25}, 'buff': 'dropBonus'},
            {'id': 'claus belt', 'emoji': 'clausbelt', 'effect': '+5% lootbox drop chance & improves xmas chimney', 'cost': {'EPIC fish': 5, 'ruby': 5}, 'buff': 'lbBonus'},
            {'id': 'chocolate box', 'emoji': 'chocolatebox', 'effect': 'Reduces hunt cooldown by 3%', 'cost': {'banana': 30, 'apple': 30}, 'buff': 'huntCd'},
            {'id': 'bunny mask', 'emoji': 'bunnymask', 'effect': '+10% pet encounter chance in training', 'cost': {'carrot': 50, 'unicorn horn': 10}, 'buff': 'petChance'},
            {'id': 'cowboy boots', 'emoji': 'cowboyboots', 'effect': '+5% horse epicness chance', 'cost': {'horse token': 2, 'carrot': 30}, 'buff': 'horseEpic'},
            {'id': 'sunglasses', 'emoji': 'sunglasses', 'effect': 'Heal occasionally grants a small bonus boost', 'cost': {'mermaid hair': 25, 'ruby': 5}, 'buff': 'healBoost'},
        ]
    },
    'voidAreas': {
        'msg_id': '1567454503115161631',
        'src': 'LOG',
        'aura': 'VOID AURA: Limits player stats (weaker in higher areas; enchants & horse bypass) + high rare work drop chance',
        'areas': {
            '16': {'name': 'Area 16 — The Void Gate', 'unsealCost': 100, 'debuffs': ['Drains HP each command (min 1 HP)', 'Healing reduces max HP slightly', 'Lootboxes opened here give no items']},
            '17': {'name': 'Area 17 — Shattered Realm', 'unsealCost': 250, 'debuffs': ['Drains levels each command (min Lv 1)', 'craft/dismantle/cook/alchemy/bank have chance to fail', 'Crops rarely grow']},
            '18': {'name': 'Area 18 — Inverted Abyss', 'unsealCost': 500, 'debuffs': ['Monsters can drop negative items', 'Cooldowns randomized on unseal', 'Enchantments flicker between commands']},
            '19': {'name': 'Area 19 — Zero Gravity Space', 'unsealCost': 1000, 'debuffs': ['Items randomly float out of inventory', 'No working commands or farm', 'Horses cannot be ridden in space']},
            '20': {'name': 'Area 20 — The Singularity', 'unsealCost': 2500, 'debuffs': ['Drains profession XP', 'Horses may lose levels', 'Cannot time travel here; Void Boss awaits']}
        }
    },
    'guild': {
        'msg_id': '1581125312299794645',
        'raid_msg_id': '1581174739643138151',
        'src': 'LOG',
        'shop': [
            {'id': 'stealth', 'name': 'Stealth upgrade', 'cost': 5000, 'desc': '+1 Guild Stealth (reduces raid damage taken)'},
            {'id': 'xp boost', 'name': 'Guild XP boost', 'cost': 8000, 'desc': '+10% Guild Raid XP & Duel bonus'},
            {'id': 'arena cookie pack', 'name': 'Arena cookie pack (x10)', 'cost': 3000, 'desc': 'Gives 10 arena cookies'},
            {'id': 'edgy lootbox', 'name': 'EDGY lootbox', 'cost': 12000, 'desc': 'Gives 1 EDGY lootbox'},
            {'id': 'epic coin', 'name': 'EPIC coin', 'cost': 15000, 'desc': 'Gives 1 EPIC coin'},
        ]
    },
    'returningShop': {
        'msg_id': '1581099948999573576',
        'superdaily_msg_id': '1581495298428108872',
        'src': 'LOG',
        'items': [
            {'id': 'edgy lootbox', 'name': 'edgy lootbox', 'cost': 5, 'limit': 20, 'desc': 'An EDGY lootbox'},
            {'id': 'arena cookies', 'name': 'arena cookies', 'cost': 15, 'limit': 10, 'qty': 40, 'desc': 'Provides 40 cookies'},
            {'id': 'dungeon reset', 'name': 'dungeon reset', 'cost': 40, 'limit': 5, 'desc': 'Resets your dungeon cooldown'},
            {'id': 'epic item', 'name': 'epic item', 'cost': 75, 'limit': 3, 'desc': 'A random EPIC item'},
            {'id': 'coins', 'name': 'coins', 'cost': 1, 'limit': 9999, 'qty': 1000, 'desc': 'Provides 1000 coins'},
        ],
        'superDaily': [
            {'day': 1, 'item': 'OMEGA lootbox', 'qty': 1, 'emoji': 'OMEGAlootbox'},
            {'day': 2, 'item': 'EDGY lootbox', 'qty': 5, 'emoji': 'EDGYlootbox'},
            {'day': 3, 'item': 'magic bed', 'qty': 1, 'emoji': 'magicbed'},
            {'day': 4, 'item': 'OMEGA horse token', 'qty': 3, 'emoji': 'OMEGAhorsetoken'},
            {'day': 5, 'item': 'arena cookie', 'qty': 250, 'emoji': 'arenacookie'},
            {'day': 6, 'item': 'EDGY lootbox', 'qty': 5, 'emoji': 'EDGYlootbox'},
            {'day': 7, 'item': 'OMEGA horse token', 'qty': 5, 'emoji': 'OMEGAhorsetoken'},
        ]
    },
    'xmasEvent': {
        'msg_id': '1581131618259566613',
        'recipes_msg_id': '1581503158176186472',
        'dungeon_msg_id': '1581532762765266968',
        'tasks_msg_id': '1581499540907761916',
        'src': 'LOG',
        'boss': {
            'shortName': 'THE CANDY DRAGON',
            'fullName': "THE HOLLOWED CANDY DRAGON OF NOEL'S DOOM, SOVEREIGN OF FROSTED CALAMITY",
            'emoji': 'THCDOND_SOFC',
            'moves': [
                {'id': 'FIGHT', 'chance': 100, 'atPct': 100, 'desc': 'FIGHT - 100% chance | 100% AT'},
                {'id': 'SNOWBALL', 'chance': 20, 'atPct': 200, 'desc': 'SNOWBALL - 20% chance | 200% AT'},
                {'id': 'BLOCK', 'chance': 100, 'atPct': 0, 'desc': 'BLOCK - 100% chance | player receives -40% damage next turn'}
            ]
        },
        'shop': [
            {'id': 'snow box', 'name': 'Snow box', 'cost': 2, 'desc': 'Contains 5–15 snowballs'},
            {'id': 'sleepy potion', 'name': 'Sleepy potion', 'cost': 5, 'desc': 'Resets most command cooldowns'},
            {'id': 'candy cane', 'name': 'Candy cane', 'cost': 8, 'desc': 'Fly directly to the next area'},
            {'id': 'christmas hat', 'name': 'Christmas hat', 'cost': 12, 'desc': 'Triggers a festive snowball bonus'},
            {'id': 'christmas key', 'name': 'Christmas key', 'cost': 15, 'desc': 'Enter the Christmas Dungeon'},
            {'id': 'cookies and milk', 'name': 'Cookies and milk', 'cost': 10, 'desc': 'Chance to reset each active cooldown'},
        ],
        'recipes': [
            {'name': 'tree base', 'cat': 'Christmas tree', 'emoji': '🎄', 'ingredients': {'wooden log': 4}},
            {'name': 'ornament', 'cat': 'Christmas tree', 'emoji': 'ornament', 'ingredients': {'snowball': 2, 'wooden log': 2}},
            {'name': 'christmas star', 'cat': 'Christmas tree', 'emoji': 'christmasstar', 'ingredients': {'snowball': 15, 'gingerbread': 3}},
            {'name': 'EPIC present', 'cat': 'Presents', 'emoji': 'EPICpresent', 'ingredients': {'present': 5, 'snowball': 2}},
            {'name': 'MEGA present', 'cat': 'Presents', 'emoji': 'MEGApresent', 'ingredients': {'EPIC present': 5, 'snowball': 5}},
            {'name': 'ULTRA present', 'cat': 'Presents', 'emoji': 'ULTRApresent', 'ingredients': {'MEGA present': 5, 'snowball': 10}},
            {'name': 'OMEGA present', 'cat': 'Presents', 'emoji': 'OMEGApresent', 'ingredients': {'ULTRA present': 5, 'snowball': 25}},
            {'name': 'GODLY present', 'cat': 'Presents', 'emoji': 'GODLYpresent', 'ingredients': {'OMEGA present': 5, 'snowball': 100}},
            {'name': 'VOID present', 'cat': 'Presents', 'emoji': 'VOIDpresent', 'ingredients': {'GODLY present': 5, 'snowball': 500}},
            {'name': 'christmas key', 'cat': 'Others', 'emoji': 'christmaskey', 'ingredients': {'dungeon key': 1, 'GODLY present': 1, 'gingerbread': 4}},
            {'name': 'cookies and milk', 'cat': 'Others', 'emoji': 'cookiesandmilk', 'ingredients': {'arena cookie': 10, 'snowball': 35}},
            {'name': 'santa sword', 'cat': 'Others', 'emoji': 'santasword', 'type': 'sword', 'at': 75, 'ingredients': {'EPIC log': 1, 'snowball': 40}},
            {'name': 'santa armor', 'cat': 'Others', 'emoji': 'santaarmor', 'type': 'armor', 'def': 75, 'ingredients': {'arena cookie': 6, 'snowball': 60}},
            {'name': 'fruitcake', 'cat': 'Others', 'emoji': 'fruitcake', 'ingredients': {'bread': 100, 'apple': 15, 'banana': 10}},
        ]
    },
    'timeTravelRewards': {
        'msg_id': '1578374409377546251',
        'src': 'LOG',
        'options': [
            {'id': 'life', 'label': '❤️ LIFE (+60 HP)', 'scoreReq': 50, 'desc': 'Start with +60 HP'},
            {'id': 'at', 'label': '⚔️ AT (+120 AT)', 'scoreReq': 200, 'desc': 'Start with +120 AT'},
            {'id': 'def', 'label': '🛡️ DEF (+120 DEF)', 'scoreReq': 200, 'desc': 'Start with +120 DEF'},
            {'id': 'ultralogs', 'label': '🪵 10 ULTRA LOGS', 'scoreReq': 1750, 'desc': 'Start with 10 ULTRA logs'},
            {'id': 'area3', 'label': '3️⃣ AREA 3', 'scoreReq': 3000, 'desc': 'Start in Area 3'},
            {'id': 'area5', 'label': '5️⃣ AREA 5', 'scoreReq': 85000, 'desc': 'Start in Area 5'},
        ]
    },
    'botTemplates': bot_templates,
    'emojis': emojis
}

os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
with open(OUT_PATH, 'w', encoding='utf-8') as f:
    json.dump(config, f, indent=2, ensure_ascii=False)

# Print summary
bd_counts = defaultdict(int)
for a in base_damage.values():
    for c in a.values():
        bd_counts[c['src']] += 1
rew_counts = defaultdict(int)
for a in rewards.values():
    for c in a.values():
        rew_counts[c['src']] += 1
mob_emo_ok = sum(1 for a in mobs_config.values() for g in ('hunt', 'adventure') for m in a[g] if m['emoji'])
mob_total = sum(1 for a in mobs_config.values() for g in ('hunt', 'adventure') for m in a[g])
print(f"Generated {OUT_PATH}")
print("BaseDamage 60 cells:", dict(bd_counts))
print("Rewards 60 cells:", dict(rew_counts))
print(f"Mobs total: {mob_total}, with live verified emoji: {mob_emo_ok}")
print(f"Verified emojis harvested: {len(emojis)}, botTemplates verified: {len(bot_templates)}")
print(f"Dungeons configured: {len(dungeons_config)} ({list(dungeons_config.keys())})")

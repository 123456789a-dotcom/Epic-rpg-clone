# DATA FILLS — Các ô dữ liệu mới được điền & kiểm chứng trong v3

Mọi giá trị dưới đây được tính/trích tự động bằng `source/generate_config.py` vào `game_config_v3.json`, không bịa số, có nguồn và nhãn rõ ràng.

## 1. XP & Coins Area 11–15 (bao gồm Normal & Hardmode)
Công thức chuẩn hóa về TT0: `normXP = round(rawXP / (1 + bonusTT/100))`, với `bonusTT = tt * (tt + 99) / 2`. Coins không nhân theo TT (đã chốt trong `epic-rpg-rules.md`).

| Area | Lệnh | XP chuẩn hóa (TT0) | Coins | TT đo thấp nhất | n | Players | Nhãn | Nguồn |
|---:|---|---|---|---|---:|---:|---|---|
| A11 | `hunt` | `[1605, 2728]` | `[1524, 1750]` | TT0 | 5 | 2 | `LOG` | merged_valid_final_v6.csv:L921-L925 |
| A11 | `adventure` | `[21940, 21940]` | `[18519, 18519]` | TT0 | 1 | 1 | `LOG_THIN` | merged_valid_final_v6.csv:L926-L926 |
| A11 | `hunt_hardmode` | `[5012, 8587]` | `[8386, 11290]` | TT5 | 28 | 1 | `SUY RA` | merged_valid_final_v6.csv:L411-L740 |
| A11 | `adventure_hardmode` | `[47977, 64573]` | `[98508, 114907]` | TT7 | 4 | 1 | `SUY RA` | merged_valid_final_v6.csv:L635-L643 |
| A12 | `hunt` | `[1995, 5603]` | `[2135, 3119]` | TT1 | 24 | 6 | `SUY RA` | merged_valid_final_v6.csv:L927-L951 |
| A12 | `adventure` | `[24057, 44443]` | `[23256, 31623]` | TT1 | 4 | 4 | `SUY RA` | merged_valid_final_v6.csv:L952-L955 |
| A12 | `hunt_hardmode` | `[6445, 20645]` | `[12029, 16077]` | TT5 | 79 | 2 | `SUY RA` | merged_valid_final_v6.csv:L644-L750 |
| A12 | `adventure_hardmode` | `[225082, 225082]` | `[713514, 713514]` | TT18 | 1 | 1 | `SUY RA` | merged_valid_final_v6.csv:L433-L433 |
| A13 | `hunt` | `[3110, 10459]` | `[4404, 5044]` | TT4 | 4 | 2 | `SUY RA` | merged_valid_final_v6.csv:L462-L802 |
| A13 | `adventure` | `[27463, 80409]` | `[38650, 41289]` | TT4 | 3 | 3 | `SUY RA` | merged_valid_final_v6.csv:L455-L803 |
| A13 | `hunt_hardmode` | `[8177, 30823]` | `[18017, 74266]` | TT4 | 27 | 6 | `SUY RA` | merged_valid_final_v6.csv:L767-L804 |
| A13 | `adventure_hardmode` | `[207127, 232239]` | `[192302, 225072]` | TT29 | 2 | 1 | `SUY RA` | merged_valid_final_v6.csv:L460-L461 |
| A14 | `hunt` | `[3776, 17453]` | `[7604, 14343]` | TT5 | 15 | 5 | `SUY RA` | merged_valid_final_v6.csv:L956-L970 |
| A14 | `adventure` | `[46184, 54107]` | `[63388, 75346]` | TT5 | 2 | 2 | `SUY RA` | merged_valid_final_v6.csv:L971-L972 |
| A14 | `hunt_hardmode` | `[32179, 32179]` | `[37676, 37676]` | TT12 | 1 | 1 | `SUY RA` | merged_valid_final_v6.csv:L605-L605 |
| A14 | `adventure_hardmode` | `[316723, 316723]` | `[316327, 316327]` | TT12 | 1 | 1 | `SUY RA` | merged_valid_final_v6.csv:L594-L594 |
| A15 | `hunt` | `[6649, 15197]` | `[17813, 22523]` | TT10 | 4 | 3 | `SUY RA` | merged_valid_final_v6.csv:L973-L976 |
| A15 | `adventure` | `[95482, 95482]` | `[191491, 191491]` | TT10 | 1 | 1 | `SUY RA` | merged_valid_final_v6.csv:L977-L977 |
| A15 | `hunt_hardmode` | `[31318, 44994]` | `[101533, 105819]` | TT24 | 3 | 1 | `SUY RA` | merged_valid_final_v6.csv:L617-L619 |
| A15 | `adventure_hardmode` | `[546749, 546749]` | `[1044632, 1044632]` | TT27 | 1 | 1 | `SUY RA` | merged_valid_final_v6.csv:L824-L824 |

## 2. BaseDamage mới bổ sung (v13 measured & 8 ô SUY RA ×1.7)

| Area | Lệnh | BaseDamage | n | Players | Nhãn | Nguồn | Ghi chú |
|---:|---|---|---:|---:|---|---|---|
| A1 | `hunt_hardmode` | `[63, 63]` | 1 | 1 | `LOG_THIN` | exports/mvp_config_v13/new_basedamage_v13.csv:L2-L2 | Mẫu mỏng (n=1, 1 người chơi) |
| A1 | `adventure_hardmode` | `[107, 107]` | 1 | 1 | `LOG_THIN` | exports/mvp_config_v13/new_basedamage_v13.csv:L10-L10 | Mẫu mỏng (n=1, 1 người chơi) |
| A2 | `hunt` | `[76, 86]` | 42 | 11 | `LOG` | merged_valid_final_v6.csv:L64-L856; exports/mvp_config_v13/new_basedamage_v13.csv:L5-L18 |  |
| A2 | `hunt_hardmode` | `[129, 146]` | 0 | 0 | `SUY RA` | derived from A2 hunt * 1.7 | Ước lượng ×1.7 từ normal, chưa có log thực đo |
| A2 | `adventure_hardmode` | `[224, 224]` | 1 | 1 | `LOG_THIN` | exports/mvp_config_v13/new_basedamage_v13.csv:L11-L11 | Mẫu mỏng (n=1, 1 người chơi) |
| A3 | `hunt` | `[126, 141]` | 13 | 4 | `LOG` | merged_valid_final_v6.csv:L111-L895; exports/mvp_config_v13/new_basedamage_v13.csv:L3-L4 |  |
| A4 | `adventure_hardmode` | `[459, 471]` | 0 | 0 | `SUY RA` | derived from A4 adventure * 1.7 | Ước lượng ×1.7 từ normal, chưa có log thực đo |
| A5 | `adventure_hardmode` | `[595, 632]` | 0 | 0 | `SUY RA` | derived from A5 adventure * 1.7 | Ước lượng ×1.7 từ normal, chưa có log thực đo |
| A6 | `hunt_hardmode` | `[563, 600]` | 0 | 0 | `SUY RA` | derived from A6 hunt * 1.7 | Ước lượng ×1.7 từ normal, chưa có log thực đo |
| A7 | `hunt` | `[407, 440]` | 18 | 3 | `LOG` | merged_valid_final_v6.csv:L259-L274; exports/mvp_config_v13/new_basedamage_v13.csv:L12-L15 |  |
| A7 | `hunt_hardmode` | `[735, 735]` | 1 | 1 | `LOG_THIN` | exports/mvp_config_v13/new_basedamage_v13.csv:L8-L8 | Mẫu mỏng (n=1, 1 người chơi) |
| A7 | `adventure_hardmode` | `[918, 918]` | 1 | 1 | `LOG_THIN` | exports/mvp_config_v13/new_basedamage_v13.csv:L9-L9 | Mẫu mỏng (n=1, 1 người chơi) |
| A8 | `hunt_hardmode` | `[860, 911]` | 0 | 0 | `SUY RA` | derived from A8 hunt * 1.7 | Ước lượng ×1.7 từ normal, chưa có log thực đo |
| A8 | `adventure_hardmode` | `[1076, 1088]` | 0 | 0 | `SUY RA` | derived from A8 adventure * 1.7 | Ước lượng ×1.7 từ normal, chưa có log thực đo |
| A9 | `hunt_hardmode` | `[1056, 1059]` | 2 | 2 | `LOG_THIN` | merged_valid_final_v6.csv:L301-L301; exports/mvp_config_v13/new_basedamage_v13.csv:L17-L17 | Mẫu mỏng (n=2, 2 người chơi) |
| A9 | `adventure_hardmode` | `[1323, 1323]` | 1 | 1 | `LOG_THIN` | exports/mvp_config_v13/new_basedamage_v13.csv:L16-L16 | Mẫu mỏng (n=1, 1 người chơi) |
| A10 | `hunt_hardmode` | `[1207, 1323]` | 0 | 0 | `SUY RA` | derived from A10 hunt * 1.7 | Ước lượng ×1.7 từ normal, chưa có log thực đo |
| A13 | `adventure_hardmode` | `[2531, 2533]` | 0 | 0 | `SUY RA` | derived from A13 adventure * 1.7 | Ước lượng ×1.7 từ normal, chặn trên ≤2786 theo mẫu clipped (merged_valid_final_v6.csv) |

## 3. Danh sách Quái vật Area 1–15 (91 quái — 33 emoji live xác minh)
Nguồn tên quái: `merged_valid_final_v6.csv` + `pipeline-fixed/docs/18_quick_reference.md`. Emoji chỉ lấy ID thực từ `raw_messages_live.json` & `custom_emojis_live.json`; quái không có emoji trong log được đánh dấu `NOT_FOUND` (không chế ID).

| Area | Hunt Mobs | Adventure Mobs | Target Drop Mob (7%) | Drop Item |
|---:|---|---|---|---|
| A1 | WOLF ✓emo, SLIME, GOBLIN ✓emo | GIANT SPIDER, MUTANT WATER BOTTLE, BUNCH OF BEES | **WOLF** | `wolf skin` |
| A2 | WOLF ✓emo, SKELETON ✓emo, NYMPH ✓emo | OGRE, DARK KNIGHT, HYPER GIANT BOWL | **WOLF** | `wolf skin` |
| A3 | ZOMBIE ✓emo, GHOST, BABY DEMON | CENTAUR, MUTANT SHOE, WEREWOLF | **ZOMBIE** | `zombie eye` |
| A4 | ZOMBIE ✓emo, WITCH ✓emo, IMP | CHIMERA, GOLEM, HYPER GIANT AERONAUTICAL ENGINE | **ZOMBIE** | `zombie eye` |
| A5 | UNICORN ✓emo, GHOUL, GIANT SCORPION ✓emo | MAMMOTH, ENT, MUTANT 'ESC' KEY | **UNICORN** | `unicorn horn` |
| A6 | UNICORN ✓emo, SORCERER ✓emo, BABY ROBOT | DINOSAUR, CYCLOPS ✓emo, HYPER GIANT DOOR | **UNICORN** | `unicorn horn` |
| A7 | MERMAID ✓emo, GIANT PIRANHA, CECAELIA ✓emo | HYDRA, ATTACK HELICOPTER, MUTANT BOOK ✓emo | **MERMAID** | `mermaid hair` |
| A8 | MERMAID ✓emo, GIANT CROCODILE ✓emo, NEREID ✓emo | LEVIATHAN, HYPER GIANT CHEST, KRAKEN ✓emo | **MERMAID** | `mermaid hair` |
| A9 | KILLER ROBOT ✓emo, HARPY, DEMON ✓emo | WAR TANK, WYRM, MUTANT BACKPACK ✓emo | **KILLER ROBOT** | `chip` |
| A10 | KILLER ROBOT ✓emo, DULLAHAN, MANTICORE | TITAN, TYPHON, HYPER GIANT TOILET | **KILLER ROBOT** | `chip` |
| A11 | SCALED BABY DRAGON ✓emo, BABY DRAGON, YOUNG DRAGON | ANCIENT DRAGON ✓emo, ANOTHER ANCIENT DRAGON, MUTANT DRAGON | **SCALED BABY DRAGON** | `dragon scale` |
| A12 | SCALED KID DRAGON ✓emo, KID DRAGON ✓emo, NOT SO YOUNG DRAGON ✓emo | EVEN MORE ANCIENT DRAGON, ANOTHER EVEN MORE ANCIENT DRAGON ✓emo, HYPER GIANT DRAGON | **SCALED KID DRAGON** | `dragon scale` |
| A13 | SCALED TEEN DRAGON, TEEN DRAGON, DEFINITELY NOT YOUNG DRAGON | ANCIENTEST DRAGON, ANOTHER ANCIENTEST DRAGON, ANOTHER MUTANT DRAGON LIKE IN AREA 11 BUT STRONGER ✓emo | **SCALED TEEN DRAGON** | `dragon scale` |
| A14 | SCALED ADULT DRAGON ✓emo, ADULT DRAGON, NOT YOUNG AT ALL DRAGON | JUST PURPLE DRAGON, ANOTHER JUST PURPLE DRAGON, YES, AS YOU EXPECTED, ANOTHER HYPER GIANT DRAGON BUT OP ETC | **SCALED ADULT DRAGON** | `dragon scale` |
| A15 | SCALED OLD DRAGON, OLD DRAGON ✓emo, HOW DO YOU DARE CALL THIS DRAGON "YOUNG"??? | I HAVE NO MORE IDEAS DRAGON, HUH IDK DRAGON, ANOTHER HUH IDK DRAGON, MUTANTEST DRAGON | **SCALED OLD DRAGON** | `dragon scale` |

## 4. Dungeon D1–D15.2 (4P HP/Coins & D11–D15.2 Victory Coins)
Nguồn: `exports/v8/dungeon_schema_v3.json` + `exports/mvp_config_v13/game_config.v13.json`.

| Stage | Boss | Players | Boss HP | Key Price | Coins (2P / 4P) | Nhãn | Unlocks |
|---|---|---|---|---:|---|---|---|
| **D1** | THE ANCIENT DRAGON | 2–4P | `50/P (4P=200)` | 5,000 | 2P: [12549, 19891] / 4P: [14426, 18069] | `LOG` | Area 2, training |
| **D2** | THE TOO ANCIENT DRAGON | 2–4P | `225/P (4P=900)` | 25,000 | 2P: [30951, 47130] / 4P: [32528, 46241] | `LOG` | Area 3, axe, net, pickup |
| **D3** | THE ANCIENTEST DRAGON | 2–4P | `425/P (4P=1700)` | 60,000 | 2P: [49607, 78955] / 4P: [51230, 75213] | `LOG` | Area 4, farm, ladder |
| **D4** | THE JUST PURPLE DRAGON | 2–4P | `625/P (4P=2500)` | 150,000 | 2P: [71023, 112524] / 4P: [73655, 105059] | `LOG` | Area 5, mine, dungeon/miniboss upgrades |
| **D5** | THE HUH IDK DRAGON | 2–4P | `1500/P (4P=6000)` | 350,000 | 2P: [95275, 148348] / 4P: [97203, 143060] | `LOG` | Area 6, bowsaw, boat, pickaxe |
| **D6** | THE XD DRAGON | 2–4P | `2500/P (4P=10000)` | 600,000 | 2P: [117572, 187730] / 4P: [130350, 185789] | `LOG` | Area 7, refine |
| **D7** | THE 4NC13NT DRAGON | 2–4P | `4000/P (4P=16000)` | 1,000,000 | 2P: [148839, 220922] / 4P: [163321, 199347] | `LOG` | Area 8, tractor, wheel |
| **D8** | THE MEME DRAGON | 2–4P | `6000/P (4P=24000)` | 1,500,000 | 2P: [171126, 267141] / 4P: [191374, 260405] | `LOG` | Area 9, chainsaw, bigboat |
| **D9** | THE OWO DRAGON | 2–4P | `15000/P (4P=60000)` | 2,500,000 | 2P: [198548, 310358] / 4P: [223293, 308588] | `LOG` | Area 10, drill |
| **D10** | THE EDGY DRAGON | 2P | `1` | 10,000,000 | 0 coins [LOG] | `LOG` | Area 11, forge, greenhouse, time travel |
| **D11** | THE ULTRA-EDGY DRAGON | 1P | `1000` | 25,000,000 | 0 coins [LOG] | `LOG` | Area 12, dynamite, pets, ultraining, badge |
| **D12** | THE OMEGA DRAGON | 1P | `1` | 50,000,000 | 0 coins [LOG] | `LOG` | Area 13, transmute, hunt hardmode |
| **D13** | THE ULTRA-OMEGA DRAGON | 1P | `lmao` | 100,000,000 | 0 coins [LOG] | `LOG` | Area 14, adventure hardmode, big dice |
| **D14** | THE GODLY DRAGON | 1P | `2,000` | 250,000,000 | 0 coins [LOG] | `LOG` | Area 15, super time travel, transcend |
| **D15.1** | THE TIME DRAGON | 1P | `LIKE 0.001 OR SOMETHING/500` | 500,000,000 | 0 coins [LOG] | `LOG` | TIME key |
| **D15.2** | THE TIME DRAGON + ANOTHER TIME DRAGON | 1P | `500->700 + ANOTHER 500` | 0 | 0 coins [LOG] | `LOG` | epic npc, help full, void |

## 5. Các mẫu tin nhắn & công thức bổ sung từ `raw_messages_live.json`
- **Heal**: Tiêu 1 `life potion` hoặc 1 `bread` (+5 extra HP) — nguồn `exports/v13_gaps/v13_gaps_summary.json` (`msg_id 1480816461093146737`) & lời thoại hồi máu `msg_id 1580808398675378289` `[LOG]`.
- **Cook (14 công thức nguyên văn)**: `baked fish`, `hairn`, `fruit salad`, `apple juice`, `carrot bread`, `orange juice`, `chocolate tart`, `super cookie`, `banana pickaxe`, `heavy apple`, `filled lootbox`, `coin sandwich`, `fruit ice cream`, `carrotato chips` — nguồn `msg_id 1575204886633775105` & `msg_id 1549888763256373328` `[LOG]`.
- **Shop / Sell / Craft / Enchant / Lootbox / CD / RD / Gambling / Duel / Marry**: 39 mẫu nguyên văn đã xác minh tồn tại trong `raw_messages_live.json` (xem mục `botTemplates` trong `game_config_v3.json`).
- **Recipes (đủ 7/7 tab thật + `recipes tt`) & Alchemy (20 bình thuốc)**: Cập nhật nguyên văn từ Discord Live — `basic` (Lv 1–8), `advanced` (Lv 11/14/17/20/50), `tryhard` (Lv 70/100/200/500), `items`, `cook`, `alchemy` (`msg_id 1574759924569866341`), `artifacts`, cùng `recipes tt` (`msg_id 1580944644609548410`) `[LOG]`.
- **Profile (`rpg p`)**: Khớp nguyên văn bố cục ERPG live DOM & `msg_id 1581098281549692999` `[LOG]` — title (`/title use [ID|tên]`), tối đa 3 huy hiệu (`+2` ở Horse Tier X), `PROGRESS` (% level 2 chữ số thập phân, `Coolness` số nguyên), `STATS`, `EQUIPMENT` (emoji vũ khí/giáp/ngựa + `[Enchant]`/`[TYPE]`), `MONEY` (`Coins`, `EPIC coins`, `Bank`), footer `RANK:`.

## 6. Dữ liệu thu hoạch trực tiếp từ Discord Live (v14 — 1,242 tin nhắn mới)
Nguồn: `exports/v14_live_harvest/raw_v14.json` (tổng hợp vào `game_config_v3.json` qua `source/generate_config.py`, kiểm chứng `verify_sources.py` đạt `FAIL=0`).

- **Pets System & Công thức bắt Pet**: Xác minh chính xác công thức từ 8 log bắt Pet thật (`msg_id 1581115178123264152`, `msg_id 1581115206392610867`): `Chance = clamp(0, 100, floor((Happiness - Hunger) / 85 * 10000) / 100)` (`Hap=62, Hun=0 -> 72.94%`; `Hap=69, Hun=8 -> 71.76%`; `Hap=66, Hun=17 -> 57.64%`). Đủ 7/7 trang `pets info` (`topics`/`basic`/`types`/`tiers`/`skills`/`commands`/`specials`, `msg_id 1574517913594101813`), `pets summary` (`msg_id 1581378586173243563`), `pets adventure` (`msg_id 1581130793680638025`), `pets claim` (`msg_id 1581130765008109693`), `pets fusion` (`msg_id 1581420621164970155`), `pets tournament` (`msg_id 1575782483998277713`), `pets ascend` (`msg_id 1547687036130168926`).
- **Badges (28/28, 3 trang)**: Toàn bộ `ID: 01`–`28` kèm emoji thật (`msg_id 1559392335559917630`, `msg_id 1546391150246629386`, `msg_id 1546391607379497041`, `msg_id 1546391666829697035`).
- **Titles (209 ID thật) & Achievements (225 thành tích thật / 6 mục)**: Progress (48), Dungeons (25), Working (35), Events (39), Multiplayer (25), Misc (53) (`msg_id 1540827818722721842`, `msg_id 1539580343399747644`).
- **Trade (đủ 15 Area)**: Tỉ giá `ID: A`–`F` theo Area 1–15 nguyên văn (`msg_id 1578707659987882135`).
- **Professions Rewards & Ascend**: Mốc thưởng Lv 5/25/50/100 nguyên văn (`msg_id 1547610146400895182`, `msg_id 1566808580298899546`, `msg_id 1436670144452624436`).
- **Horse (8 hệ thật + Tier Boosts + Feed/Train)**: `DEFENDER`, `STRONG`, `TANK`, `GOLDEN`, `MAGIC`, `FESTIVE`, `SPECIAL`, `SUPER SPECIAL` (`msg_id 1581364945508114574`, `msg_id 1581065531744845928`, `msg_id 1581130648759046147`).
- **EPIC Shop, Ultraining Shop & Bank**: Danh mục nguyên văn + Bank XP bonus (`msg_id 1566070072542494731`, `msg_id 1576677120468455538`, `msg_id 1580813017233235981`, `msg_id 1580812990763110471`, `msg_id 1580813017233235981`).
- **Custom Emojis**: Nâng từ 431 lên **519** emoji CDN thật từ Discord Live (bổ sung `tier3mount`, đủ 28 badge, pet, potion, artifact, bank).

## 7. Bản cập nhật v15 — Thu hoạch thêm +467 tin nhắn Discord Live, sửa 11 lỗi logic & phủ 185/185 lệnh
Nguồn: `exports/v14_live_harvest/raw_v14.json` (tổng **1,709** tin nhắn v14+v15, **6,977** `msg_id` đã xác minh qua `verify_sources.py` đạt `FAIL=0`).

- **Sửa trọn bộ 11 lỗi logic & hệ thống dang dở**:
  1. Pet `FIGHTER` dùng cấu trúc `skills[]` mới vẫn rơi `dragon essence` khi thắng Dungeon D1–D9.
  2. Câu hỏi `training` `:four_leaf_clover: Is this a DIAMOND?` đáp án chuẩn `no` (không còn sai thành `yes`), mở rộng 12 câu hỏi + hạn 15s + trả lời trực tiếp bằng văn bản.
  3. Hỗ trợ mở `omega lootbox`/`godly lootbox`, số lượng & `all` (`open`, `craft`, `dismantle`, `buy`, `use arena cookie all`), bổ sung trọn bộ vật phẩm `use` (`sleepet potion`, `time capsule`, `omega horse token`, `training reset`, `arena token`, `dungeon reset`, `coin trumpet`, `epic seed`, `ultra bait`, `magic bed`, `sleepy potion`, `candy cane`, `cookies and milk`, `snow box`, sửa công thức `life boost a/b/c`).
  4. Kích hoạt bị động đủ 5 nghề (`Worker`, `Crafter`, `Lootboxer`, `Merchant`, `Enchanter`), 8 hệ Horse + Tier I–X Boosts (Immortality từ Tier IV+), kỹ năng Pet (`Fast`, `Time traveler`, `Fighter`).
  5. `time travel` giữ nguyên Bank, vật phẩm đặc biệt & `hardmodeUnlocked` (khóa R3 ở Area 1–12 trước khi lên A13/A14 vẫn nguyên vẹn), thưởng `VOIDice` khi có `void tome`, kèm nút nhận thưởng Time Travel Score.
  6. `alchemy info`/`alchemy make` đủ 18 bình thuốc riêng biệt (bao gồm `hpCost` của `dragon breath potion` & x2 thời lượng từ `pocket watch`).
  7. Hỗ trợ gõ trả lời trực tiếp (`pat`/`feed`/`catch`, `yes`/`no`, `1`/`2`/`3`, `hit`/`stay`, `attack`/`block`/`attlock`/`collect`).
  8. Mở khóa đầy đủ **28/28 Badges** offline và **65+ Achievements** tự động mở khóa theo gameplay trên cả 6 nhóm.
- **Triển khai toàn bộ các hệ thống còn lại (đạt 183 IMPLEMENTED + 2 PARTIAL / 185 lệnh)**:
  - **14 Artifacts** (`msg_id 1580887017573851169`), **Ultraining Combat** vs EPIC NPC (`msg_id 1581132505191419915`), **Arena / Big Arena / Miniboss / Minintboss / Multidice / Big Dice / Lottery / Divorce / Donate / Give**.
  - **Guild (16 lệnh)** (`msg_id 1581125312299794645`): `create`, `info`, `stats`, `list`, `invite`, `kick`, `kickid`, `leave`, `delete`, `changeowner`, `raid`, `upgrade`, `shop`, `buy`, `tasks`, `ranking`.
  - **VOID Area 16–20 & 6 lệnh** (`msg_id 1567454503115161631`): `info`, `areas`, `debuffs`, `contribute`, `unseal`, `dungeon`, kèm combat VOID & Dark Energy.
  - **Returning Event** (`msg_id 1581099948999573576`) & **Christmas Event** (`msg_id 1581131618259566613`) cùng các lệnh tiện ích (`equipment`, `eat`, `progress`, `stats`, `top`, `bg`, `code`, `config`, `epic npc`, `epic quest`, `time jump`, `world`, `coins`, `life`, `info`, `rules`, `start`, `jail`, `invite`).
- **Custom Emojis**: Nâng lên **530** emoji CDN thật từ Discord Live.

## 8. Bản cập nhật v16 — Thu hoạch đa máy chủ Discord Live (2,758 tin nhắn), căn chỉnh 1:1 toàn bộ Embed & Thứ tự hiển thị
Nguồn: `exports/v14_live_harvest/raw_v14.json` (thu hoạch thêm từ các máy chủ EPIC RPG Official `555971084415926272`, Oasis RPG `829503250100518962`, EPIC WONDERLAND `1113339391419625572` — nâng tổng cộng lên **2,758** tin nhắn v14–v16 và **8,008** `msg_id` sống đã xác minh qua `verify_sources.py` đạt `FAIL=0`).

- **Inventory & Thứ tự vật phẩm nguyên bản (`rpg i`)**: Dùng lưới inline 3 cột giống Discord ERPG (`Items` / `Consumables` / `Christmas event` / `More items`) với thứ tự cố định nguyên bản (cá → gỗ → trái cây/nông sản → vật phẩm sự kiện, không sắp xếp theo bảng chữ cái; `msg_id 1581996769451974737`), bổ sung đầy đủ tên chuẩn (`CANON_ITEMS`) và emoji cho toàn bộ vật phẩm sự kiện Giáng Sinh & VOID.
- **Profile, Cooldowns, Boosts, Professions, Bank, Help**:
  - `profile`: Thêm hàng emoji Artifacts đang sở hữu ngay dưới Badges (`msg_id 1581996457991340143`), dòng `Gold bars`, và emoji `epicrpgbankupgraded` khi sở hữu `coin ring`.
  - `cd` / `rd`: Bổ sung đầy đủ các mục thật gồm `Christmas chimney cooldown`, `card hand`, `quest | epic quest`, `arena`, `dungeon | miniboss`, và `guild raid | guild upgrade` (`msg_id 1581994204660240385`, `msg_id 1581996195344293959`).
  - `boosts`: Căn chỉnh theo định dạng gạch đầu dòng `Active items` + `Active boosts` + `Cooldown reduction` (`msg_id 1581991028729323531`).
  - `professions`: Bố cục 5 trường nguyên văn `Worker Lv X | <bar>` + kích hoạt đầy đủ bị động `Lootboxer` (giảm tối đa 50% chi phí train ngựa & tăng XP Bank; `msg_id 1581245269809307708`).
  - `bank`: Hiển thị `+X% XP and Y% chance of x2 drops for hunt and adventure` (`msg_id 1581992053850509394`) và kích hoạt thật tỷ lệ x2 rơi đồ trong `hunt`.
  - `help`: Khớp bố cục `Commands` nguyên bản + trang `help misc` (`msg_id 1581982834254553090`).
- **Artifacts (14/14 kích hoạt) & `/card hand`**:
  - `artifacts`: Căn chỉnh biểu tượng `✅`/`❎` nguyên văn (`msg_id 1580887017573851169`).
  - Triển khai đầy đủ minigame bài 3 lượt `rpg card hand` / `rpg chd` (`msg_id 1581996032185602179`) với 5 nút đổi lá, `Pass turn`, `Collect now`, nhập văn bản trực tiếp, hệ số `deck box` ×2.5 thưởng bài và +25% thưởng `blackjack`.
- **Guild, Duel & Lottery**:
  - `guild`: Khớp bố cục 2 cột `Progress` / `Stats` + `Guild commands` (`msg_id 1581952598875967509`), giới hạn `/20` thành viên, dùng chung cooldown 2 giờ giữa `guild raid` & `guild upgrade` (`msg_id 1581471474651234366`), cộng trực tiếp `Duel bonus` của Guild vào `duel`.
  - `lottery draw`: Khớp nguyên văn `<:coin> LOTTERY WINNER <:coin>` và footer `Total players` (`msg_id 1581823089166258299`).
- **VOID Areas 16–20 & Event Dungeons**:
  - Kích hoạt đầy đủ lời thoại nhập `VOID AURA` ở A16 (`msg_id 1578756735261216829`), tỷ lệ thất bại ở A17, nhấp nháy enchant & biến thiên cooldown ở A18, vô hiệu hóa horse boost ở A19, trừ XP nghề & trận đánh nhiều lượt **`THE VOID EMPEROR`** ở A20 (`void dungeon`).
  - **Christmas Event**: Shop 2 phần `Snowflake shop` + `Gingerbread shop` (`msg_id 1581995060990320773`), đủ 14 công thức `xmas recipes` / `xmas craft` (`msg_id 1581503158176186472`), trận Candy Dragon nhiều lượt `xmas dungeon` (`msg_id 1581532762765266968`), và bảng `xmas tasks` Daily/Weekly (`msg_id 1581499540907761916`).
  - **Returning Event**: Danh sách 7 ngày `returning superdaily` nguyên văn (`msg_id 1581495298428108872`) kèm phát đúng vật phẩm (`OMEGA lootbox`, `EDGY lootbox`, `OMEGA horse token`).
- **Custom Emojis**: Nâng lên **560** emoji CDN thật từ Discord Live.

## 9. Bản cập nhật v17 — Quét toàn bộ kênh của 8 máy chủ EPIC RPG & Tải toàn bộ 934 Emoji chạy 100% Offline
Nguồn: Quét toàn bộ **760 kênh** (đọc được **751/760 kênh**, trong đó **402 kênh** có bot ERPG hoạt động) trên cả **8 máy chủ EPIC RPG** mà tài khoản có quyền truy cập (`EPIC RPG Official Server`, `EPIC RPG Gladiators`, `Epic RPG Marketplace`, `Oasis RPG`, `EPIC WONDERLAND`, `Epic Park`, `RPG GIGACHAD`, `The Dueling Server`) — thu hoạch thêm **+12,716** tin nhắn ERPG mới, nâng tổng dữ liệu xác minh lên **20,724** `msg_id` (`verify_sources.py` đạt `FAIL=0`).

- **Thu hoạch & Tải toàn bộ Emoji chạy 100% Offline (không cần mạng)**:
  - Tổng số emoji đã thu hoạch: **941** tên emoji (**934** mã ID duy nhất, bao gồm trọn bộ **52/52 lá bài** `C2`–`SA` cho `/card hand`, trang bị `ABYSS`/`ETERNAL`, rồng sự kiện, cùng 225 emoji máy chủ Official).
  - Nâng số quái vật Area 1–15 có emoji live xác minh từ **33/91 → 85/91** quái vật.
  - Đã tải thành công **934/934 ảnh emoji (0 lỗi)** lưu trong `assets/emojis/` (sẵn sàng để dùng lại hoặc tải lên Discord Bot) và nhúng trực tiếp dưới dạng base64 vào file duy nhất `epic_rpg_clone_v3.html` (~4.13 MB).
  - Loại bỏ hoàn toàn mọi đường dẫn mạng ngoài (`0` tham chiếu `cdn.discordapp.com`, kiểm chứng bằng Chromium xác nhận **0 yêu cầu mạng ngoài** và **0 lỗi console**).

## 10. Bản cập nhật v18 — Tối ưu toàn diện dự án (-79% dung lượng), tắt Event tạm thời mặc định & bổ sung các lỗ hổng Core Game
- **Tắt các sự kiện thời vụ (`xmas` / `returning`) theo mặc định**:
  - Đặt `S.config.eventsEnabled = false` mặc định để tập trung hoàn toàn vào **Core Game** (ẩn Christmas chimney trong `cd`/`rd`, ẩn banner sự kiện trong `help`, không tự phát vật phẩm sự kiện khi tạo mới, lệnh `rpg xmas`/`rpg returning` hiện thẻ thông báo đang tắt; có thể bật lại bất kỳ lúc nào qua `rpg config update events on` hoặc `admin events on`).
- **Hoàn thiện các lỗ hổng Core Game còn sót**:
  - **`/daily` & `/weekly` chuẩn Discord Live**: Căn chỉnh bố cục & vật phẩm thưởng theo log live (`msg_id 1581370412359618776`, `msg_id 1581486004248780821`, `msg_id 1581372945215918111`, `msg_id 1581306118855200839`, `msg_id 1580244703666901124`) gồm coins, `life potion`, `EPIC coin`, `flask`, `rare lootbox`, `time cookie` (nâng độ phủ lên **185/185 IMPLEMENTED**).
  - **`/area` không tham số**: Hiển thị tổng quan Area hiện tại, Area cao nhất đã mở, TT và Dungeon/TT cần đạt tiếp theo.
  - **Tháo trang bị (`/dismantle`) & tracking `S.gear`**: Lưu lại trang bị đã chế tạo để có thể tháo vũ khí/giáp không sử dụng lấy lại 80% nguyên liệu gốc.
  - **`/training` đủ 5 cảnh chuẩn ERPG**: Casino, Forest (đếm ruby động), River (dùng emoji cá thật), Field (emoji táo/chuối thật), Mine, hỗ trợ nhập trực tiếp cụm từ nhiều chữ (`normie fish`, `golden fish`, `epic fish`).
  - **Random Chat Events chuẩn Core Game (không phải event mùa vụ)**: `EPIC TREE`, `MEGALODON`, `COIN RAIN`, `LOOTBOX SUMMONING` với nút bấm và gõ trực tiếp (`chop`/`fish`/`catch`/`summon`), kèm lệnh test `admin event [tree|mega|rain|summon]`.
- **Tối ưu dung lượng & hiệu năng chạy offline**:
  - Lọc bỏ **269** GIF meme cộng đồng không thuộc bot ERPG khỏi `assets/emojis/`, giữ lại **665** emoji ERPG chính chủ (`1.07 MB`).
  - Bổ sung tree-shaking emoji trực tiếp trong `source/build.py` (chỉ nhúng đúng **430** emoji base64 được giao diện/lệnh sử dụng) & cắt gọn mẫu payload dư thừa trong `commands_bundle` → giảm kích thước file offline duy nhất `epic_rpg_clone_v3.html` từ **4.14 MB → 865 KB (-79.1%)**, vẫn chạy 100% offline (`0` URL ngoài).
  - Tối ưu runtime: giới hạn DOM log (`MAX_LOG_ROWS = 150`) kèm dọn bộ nhớ `ACTIONS`, so khớp cache `_lastHudHtml` trong `renderHud()`, và tính trước danh sách khóa autocomplete `ALL_CMD_KEYS`.



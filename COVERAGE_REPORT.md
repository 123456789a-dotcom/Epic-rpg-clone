# COVERAGE REPORT — Epic RPG Clone v3 (Đủ 185 lệnh live — cập nhật v18)

## Tổng hợp độ phủ

| Trạng thái | Số lệnh | Tỷ lệ |
|---|---:|---:|
| **IMPLEMENTED** (cơ chế đầy đủ có nguồn) | **185** | 100.0% |
| **PARTIAL** (cơ chế + cảnh báo ⚠️ phần chưa xác minh) | **0** | 0.0% |
| **SAMPLE_ONLY** (mẫu tin nhắn thật từ log) | **0** | 0.0% |
| **NOT_FOUND** (chưa có mẫu log) | **0** | 0.0% |
| **TỔNG CỘNG** | **185** | **100.0%** |

> Kiểm chứng tự động bằng `verify_sources.py` (FAIL=0) & 52 bài test tự động (`test_smoke.js` 10/10 + `test_v3_mechanics.cjs` 42/42). Lưu ý: các lệnh sự kiện thời vụ (`/xmas *`, `/returning *`) được tắt mặc định trong v18 (`eventsEnabled = false`) để tập trung Core Game trước và có thể bật lại qua `/config update events on`.

## Bảng chi tiết toàn bộ 185 lệnh

| # | Lệnh | Trạng thái | Nhãn | Nguồn | Ghi chú / Lý do |
|---:|---|---|---|---|---|
| 1 | `/achievements dungeons` | **IMPLEMENTED** | `LOG` | msg_id 1539580343399747644 | Hệ thống Achievements 6 mục (225 thành tích live, 65+ auto-unlock theo gameplay) — achievements dungeons |
| 2 | `/achievements events` | **IMPLEMENTED** | `LOG` | msg_id 1539580343399747644 | Hệ thống Achievements 6 mục (225 thành tích live, 65+ auto-unlock theo gameplay) — achievements events |
| 3 | `/achievements misc` | **IMPLEMENTED** | `LOG` | msg_id 1539580343399747644 | Hệ thống Achievements 6 mục (225 thành tích live, 65+ auto-unlock theo gameplay) — achievements misc |
| 4 | `/achievements multiplayer` | **IMPLEMENTED** | `LOG` | msg_id 1539580343399747644 | Hệ thống Achievements 6 mục (225 thành tích live, 65+ auto-unlock theo gameplay) — achievements multiplayer |
| 5 | `/achievements progress` | **IMPLEMENTED** | `LOG` | msg_id 1539580343399747644 | Hệ thống Achievements 6 mục (225 thành tích live, 65+ auto-unlock theo gameplay) — achievements progress |
| 6 | `/achievements summary` | **IMPLEMENTED** | `LOG` | msg_id 1539580343399747644 | Hệ thống Achievements 6 mục (225 thành tích live, 65+ auto-unlock theo gameplay) — achievements summary |
| 7 | `/achievements working` | **IMPLEMENTED** | `LOG` | msg_id 1539580343399747644 | Hệ thống Achievements 6 mục (225 thành tích live, 65+ auto-unlock theo gameplay) — achievements working |
| 8 | `/adventure` | **IMPLEMENTED** | `LOG+WIKI+HUMAN` | merged_valid_final_v6.csv + epic-rpg-rules.md | Đủ Area 1–15 + VOID 16–20, hardmode (mở từ A14, giữ qua TT), shared 1h cd |
| 9 | `/alchemy info` | **IMPLEMENTED** | `LOG` | msg_id 1581135370857226251 | Tra cứu công thức, nguyên liệu & tác dụng 18 bình thuốc Alchemy |
| 10 | `/alchemy make` | **IMPLEMENTED** | `LOG` | msg_id 1419166776838717440 | Pha chế đủ 18 bình thuốc Alchemy + tiêu HP (dragon breath) + x2 thời lượng (pocket watch) |
| 11 | `/area` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/area`) |
| 12 | `/arena` | **IMPLEMENTED** | `LOG` | msg_id 1580899929944096830 | Đấu trường AI nhận arena cookie & XP |
| 13 | `/artifacts` | **IMPLEMENTED** | `LOG` | msg_id 1580887017573851169 | Đủ 14 Artifact thật (top hat, pocket watch, coin ring, vampire teeth, golden pan, shiny pickaxe, void tome, ...) + chế tạo & hiệu ứng bị động |
| 14 | `/axe` | **IMPLEMENTED** | `WIKI` | docs/07_professions_work.md | Shared work cd 5m, mở từ Area 1, +4 Worker XP, TT bonus + Potion + Shiny Pickaxe/Golden Pan |
| 15 | `/badge claim` | **IMPLEMENTED** | `LOG` | msg_id 1559392335559917630 | Hệ thống 28/28 Badges (3 trang, tất cả 28/28 claim được offline, gắn lên profile) — badge claim |
| 16 | `/badge list` | **IMPLEMENTED** | `LOG` | msg_id 1559392335559917630 | Hệ thống 28/28 Badges (3 trang, tất cả 28/28 claim được offline, gắn lên profile) — badge list |
| 17 | `/badge select` | **IMPLEMENTED** | `LOG` | msg_id 1559392335559917630 | Hệ thống 28/28 Badges (3 trang, tất cả 28/28 claim được offline, gắn lên profile) — badge select |
| 18 | `/badge unlocked` | **IMPLEMENTED** | `LOG` | msg_id 1559392335559917630 | Hệ thống 28/28 Badges (3 trang, tất cả 28/28 claim được offline, gắn lên profile) — badge unlocked |
| 19 | `/bank` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/bank`) |
| 20 | `/bg` | **IMPLEMENTED** | `LOG` | msg_id 1578080832504070297 | Mua & đổi Profile Background |
| 21 | `/big arena` | **IMPLEMENTED** | `LOG` | msg_id 1580776532710924298 | Big Arena nhiều đối thủ hơn, thưởng cookie & XP lớn hơn |
| 22 | `/big dice` | **IMPLEMENTED** | `LOG` | msg_id 1571931816716275873 | Big Dice cược lớn theo cơ chế xúc xắc |
| 23 | `/bigboat` | **IMPLEMENTED** | `WIKI` | docs/07_professions_work.md | Shared work cd 5m, mở từ Area 1, +4 Worker XP, TT bonus + Potion + Shiny Pickaxe/Golden Pan |
| 24 | `/blackjack` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/blackjack`) |
| 25 | `/boat` | **IMPLEMENTED** | `WIKI` | docs/07_professions_work.md | Shared work cd 5m, mở từ Area 1, +4 Worker XP, TT bonus + Potion + Shiny Pickaxe/Golden Pan |
| 26 | `/boosts` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/boosts`) |
| 27 | `/bowsaw` | **IMPLEMENTED** | `WIKI` | docs/07_professions_work.md | Shared work cd 5m, mở từ Area 1, +4 Worker XP, TT bonus + Potion + Shiny Pickaxe/Golden Pan |
| 28 | `/buy` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/buy`) |
| 29 | `/cd` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/cd`) |
| 30 | `/chainsaw` | **IMPLEMENTED** | `WIKI` | docs/07_professions_work.md | Shared work cd 5m, mở từ Area 1, +4 Worker XP, TT bonus + Potion + Shiny Pickaxe/Golden Pan |
| 31 | `/chop` | **IMPLEMENTED** | `WIKI` | docs/07_professions_work.md | Shared work cd 5m, mở từ Area 1, +4 Worker XP, TT bonus + Potion + Shiny Pickaxe/Golden Pan |
| 32 | `/code` | **IMPLEMENTED** | `LOG` | msg_id 1580968048578269384 | Nhập gift code nhận phần thưởng & mở khóa thành tích |
| 33 | `/coinflip` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/coinflip`) |
| 34 | `/coins` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md | Xem nhanh số dư coins, Bank & EPIC coins |
| 35 | `/config info` | **IMPLEMENTED** | `LOG` | msg_id 1458897013067350016 | Xem cấu hình người chơi |
| 36 | `/config update` | **IMPLEMENTED** | `LOG` | msg_id 1458896986890698875 | Cập nhật tùy chọn cấu hình |
| 37 | `/cook` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/cook`) |
| 38 | `/craft` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/craft`) |
| 39 | `/cups` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/cups`) |
| 40 | `/daily` | **IMPLEMENTED** | `LOG` | msg_id 1581370412359618776 | Chuẩn bố cục & vật phẩm live (coins, life potion, EPIC coin, flask), cooldown 23h50m & Horse Tier II–X boost |
| 41 | `/deposit` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/deposit`) |
| 42 | `/dice` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/dice`) |
| 43 | `/dismantle` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/dismantle`) |
| 44 | `/divorce` | **IMPLEMENTED** | `LOG` | msg_id 1580813075831853067 | Ly hôn, hủy trạng thái married & hunt together |
| 45 | `/donate` | **IMPLEMENTED** | `LOG` | msg_id 1580813075831853067 | Thông tin hỗ trợ & quyền lợi offline |
| 46 | `/drill` | **IMPLEMENTED** | `WIKI` | docs/07_professions_work.md | Shared work cd 5m, mở từ Area 1, +4 Worker XP, TT bonus + Potion + Shiny Pickaxe/Golden Pan |
| 47 | `/duel` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/duel`) |
| 48 | `/dungeon` | **IMPLEMENTED** | `LOG+WIKI` | dungeon_schema_v3.json + game_config_v3.json | Đầy đủ D1–D15.2 (2–4P AI/hotseat, D10 58 rules, D11–D15.2, FIGHTER pet dragon essence, Master Key skip) |
| 49 | `/dynamite` | **IMPLEMENTED** | `WIKI` | docs/07_professions_work.md | Shared work cd 5m, mở từ Area 1, +4 Worker XP, TT bonus + Potion + Shiny Pickaxe/Golden Pan |
| 50 | `/eat` | **IMPLEMENTED** | `LOG` | msg_id 1580808398675378289 | Ăn thực phẩm (apple, banana, bread, cookie, berry, candy cane) |
| 51 | `/enchant` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/enchant`) |
| 52 | `/epic npc` | **IMPLEMENTED** | `LOG` | msg_id 1581117571854241946 | Tương tác EPIC NPC & đối thoại mở khóa |
| 53 | `/epic quest` | **IMPLEMENTED** | `LOG` | msg_id 1581117571854241946 | Nhiệm vụ EPIC Quest chuỗi dài |
| 54 | `/epic shop buy` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/epic shop buy`) |
| 55 | `/epic shop list` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/epic shop list`) |
| 56 | `/equipment` | **IMPLEMENTED** | `LOG` | msg_id 1581098281549692999 | Hiển thị vũ khí, giáp, ngựa & Artifact đang sở hữu |
| 57 | `/farm` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/farm`) |
| 58 | `/fish` | **IMPLEMENTED** | `WIKI` | docs/07_professions_work.md | Shared work cd 5m, mở từ Area 1, +4 Worker XP, TT bonus + Potion + Shiny Pickaxe/Golden Pan |
| 59 | `/forge` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/forge`) |
| 60 | `/give` | **IMPLEMENTED** | `LOG` | msg_id 1580813075831853067 | Chuyển coins cho người chơi/AI |
| 61 | `/greenhouse` | **IMPLEMENTED** | `WIKI` | docs/07_professions_work.md | Shared work cd 5m, mở từ Area 1, +4 Worker XP, TT bonus + Potion + Shiny Pickaxe/Golden Pan |
| 62 | `/guild buy` | **IMPLEMENTED** | `LOG` | msg_id 1581125312299794645 | Hệ thống Guild đầy đủ 16 lệnh (guild buy) với Stealth/Energy/Raid/Upgrade/Shop/Tasks/Ranking |
| 63 | `/guild changeowner` | **IMPLEMENTED** | `LOG` | msg_id 1581125312299794645 | Hệ thống Guild đầy đủ 16 lệnh (guild changeowner) với Stealth/Energy/Raid/Upgrade/Shop/Tasks/Ranking |
| 64 | `/guild create` | **IMPLEMENTED** | `LOG` | msg_id 1581125312299794645 | Hệ thống Guild đầy đủ 16 lệnh (guild create) với Stealth/Energy/Raid/Upgrade/Shop/Tasks/Ranking |
| 65 | `/guild delete` | **IMPLEMENTED** | `LOG` | msg_id 1581125312299794645 | Hệ thống Guild đầy đủ 16 lệnh (guild delete) với Stealth/Energy/Raid/Upgrade/Shop/Tasks/Ranking |
| 66 | `/guild info` | **IMPLEMENTED** | `LOG` | msg_id 1581125312299794645 | Hệ thống Guild đầy đủ 16 lệnh (guild info) với Stealth/Energy/Raid/Upgrade/Shop/Tasks/Ranking |
| 67 | `/guild invite` | **IMPLEMENTED** | `LOG` | msg_id 1581125312299794645 | Hệ thống Guild đầy đủ 16 lệnh (guild invite) với Stealth/Energy/Raid/Upgrade/Shop/Tasks/Ranking |
| 68 | `/guild kick` | **IMPLEMENTED** | `LOG` | msg_id 1581125312299794645 | Hệ thống Guild đầy đủ 16 lệnh (guild kick) với Stealth/Energy/Raid/Upgrade/Shop/Tasks/Ranking |
| 69 | `/guild kickid` | **IMPLEMENTED** | `LOG` | msg_id 1581125312299794645 | Hệ thống Guild đầy đủ 16 lệnh (guild kickid) với Stealth/Energy/Raid/Upgrade/Shop/Tasks/Ranking |
| 70 | `/guild leave` | **IMPLEMENTED** | `LOG` | msg_id 1581125312299794645 | Hệ thống Guild đầy đủ 16 lệnh (guild leave) với Stealth/Energy/Raid/Upgrade/Shop/Tasks/Ranking |
| 71 | `/guild list` | **IMPLEMENTED** | `LOG` | msg_id 1581125312299794645 | Hệ thống Guild đầy đủ 16 lệnh (guild list) với Stealth/Energy/Raid/Upgrade/Shop/Tasks/Ranking |
| 72 | `/guild raid` | **IMPLEMENTED** | `LOG` | msg_id 1581125312299794645 | Hệ thống Guild đầy đủ 16 lệnh (guild raid) với Stealth/Energy/Raid/Upgrade/Shop/Tasks/Ranking |
| 73 | `/guild ranking` | **IMPLEMENTED** | `LOG` | msg_id 1581125312299794645 | Hệ thống Guild đầy đủ 16 lệnh (guild ranking) với Stealth/Energy/Raid/Upgrade/Shop/Tasks/Ranking |
| 74 | `/guild shop` | **IMPLEMENTED** | `LOG` | msg_id 1581125312299794645 | Hệ thống Guild đầy đủ 16 lệnh (guild shop) với Stealth/Energy/Raid/Upgrade/Shop/Tasks/Ranking |
| 75 | `/guild stats` | **IMPLEMENTED** | `LOG` | msg_id 1581125312299794645 | Hệ thống Guild đầy đủ 16 lệnh (guild stats) với Stealth/Energy/Raid/Upgrade/Shop/Tasks/Ranking |
| 76 | `/guild tasks` | **IMPLEMENTED** | `LOG` | msg_id 1581125312299794645 | Hệ thống Guild đầy đủ 16 lệnh (guild tasks) với Stealth/Energy/Raid/Upgrade/Shop/Tasks/Ranking |
| 77 | `/guild upgrade` | **IMPLEMENTED** | `LOG` | msg_id 1581125312299794645 | Hệ thống Guild đầy đủ 16 lệnh (guild upgrade) với Stealth/Energy/Raid/Upgrade/Shop/Tasks/Ranking |
| 78 | `/heal` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/heal`) |
| 79 | `/help` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/help`) |
| 80 | `/horse breeding` | **IMPLEMENTED** | `LOG` | msg_id 1581364945508114574 | Hệ thống Horse 8 hệ + Tier I–X Boosts + Feed/Training/Breeding/Race — horse breeding |
| 81 | `/horse feed` | **IMPLEMENTED** | `LOG` | msg_id 1581364945508114574 | Hệ thống Horse 8 hệ + Tier I–X Boosts + Feed/Training/Breeding/Race — horse feed |
| 82 | `/horse race` | **IMPLEMENTED** | `LOG` | msg_id 1581364945508114574 | Hệ thống Horse 8 hệ + Tier I–X Boosts + Feed/Training/Breeding/Race — horse race |
| 83 | `/horse stats` | **IMPLEMENTED** | `LOG` | msg_id 1581364945508114574 | Hệ thống Horse 8 hệ + Tier I–X Boosts + Feed/Training/Breeding/Race — horse stats |
| 84 | `/horse training` | **IMPLEMENTED** | `LOG` | msg_id 1581364945508114574 | Hệ thống Horse 8 hệ + Tier I–X Boosts + Feed/Training/Breeding/Race — horse training |
| 85 | `/hunt` | **IMPLEMENTED** | `LOG+WIKI+HUMAN` | merged_valid_final_v6.csv + epic-rpg-rules.md | Đủ Area 1–15 + VOID 16–20, hardmode (mở từ A13, giữ qua TT), together, Immortality, Artifacts |
| 86 | `/info` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md | Thông tin phiên bản & hướng dẫn cơ bản |
| 87 | `/inventory` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/inventory`) |
| 88 | `/invite` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md | Thông tin bản offline tự chứa |
| 89 | `/jail` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md | Kiểm tra trạng thái Guard/Jail (offline mode) |
| 90 | `/ladder` | **IMPLEMENTED** | `WIKI` | docs/07_professions_work.md | Shared work cd 5m, mở từ Area 1, +4 Worker XP, TT bonus + Potion + Shiny Pickaxe/Golden Pan |
| 91 | `/life` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md | Xem nhanh HP hiện tại, Max HP & Life Boost |
| 92 | `/lootbox` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/lootbox`) |
| 93 | `/lottery` | **IMPLEMENTED** | `LOG` | msg_id 1580813075831853067 | Mua vé số & quay thưởng jackpot offline |
| 94 | `/marry` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/marry`) |
| 95 | `/mine` | **IMPLEMENTED** | `WIKI` | docs/07_professions_work.md | Shared work cd 5m, mở từ Area 1, +4 Worker XP, TT bonus + Potion + Shiny Pickaxe/Golden Pan |
| 96 | `/miniboss` | **IMPLEMENTED** | `LOG` | epic-rpg-rules.md + game_config_v3.json | Đánh Miniboss tổ đội AI nhận coins lớn + tiến trình thành tích |
| 97 | `/minintboss` | **IMPLEMENTED** | `LOG` | epic-rpg-rules.md + game_config_v3.json | Minintboss tăng độ khó & thưởng cao hơn |
| 98 | `/multidice` | **IMPLEMENTED** | `LOG` | msg_id 1571931816716275873 | Đổ nhiều xúc xắc cùng AI, đặt cược k/m/b/all |
| 99 | `/net` | **IMPLEMENTED** | `WIKI` | docs/07_professions_work.md | Shared work cd 5m, mở từ Area 1, +4 Worker XP, TT bonus + Potion + Shiny Pickaxe/Golden Pan |
| 100 | `/open` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/open`) |
| 101 | `/pets adventure` | **IMPLEMENTED** | `LOG` | msg_id 1581378586173243563 | Hệ thống Pets đầy đủ (bắt Pat/Feed, adv/claim với Fast/Time traveler, fusion, 7 info pages, tournament, ascend) — pets adventure |
| 102 | `/pets ascend` | **IMPLEMENTED** | `LOG` | msg_id 1581378586173243563 | Hệ thống Pets đầy đủ (bắt Pat/Feed, adv/claim với Fast/Time traveler, fusion, 7 info pages, tournament, ascend) — pets ascend |
| 103 | `/pets claim` | **IMPLEMENTED** | `LOG` | msg_id 1581378586173243563 | Hệ thống Pets đầy đủ (bắt Pat/Feed, adv/claim với Fast/Time traveler, fusion, 7 info pages, tournament, ascend) — pets claim |
| 104 | `/pets fusion` | **IMPLEMENTED** | `LOG` | msg_id 1581378586173243563 | Hệ thống Pets đầy đủ (bắt Pat/Feed, adv/claim với Fast/Time traveler, fusion, 7 info pages, tournament, ascend) — pets fusion |
| 105 | `/pets info` | **IMPLEMENTED** | `LOG` | msg_id 1581378586173243563 | Hệ thống Pets đầy đủ (bắt Pat/Feed, adv/claim với Fast/Time traveler, fusion, 7 info pages, tournament, ascend) — pets info |
| 106 | `/pets list` | **IMPLEMENTED** | `LOG` | msg_id 1581378586173243563 | Hệ thống Pets đầy đủ (bắt Pat/Feed, adv/claim với Fast/Time traveler, fusion, 7 info pages, tournament, ascend) — pets list |
| 107 | `/pets summary` | **IMPLEMENTED** | `LOG` | msg_id 1581378586173243563 | Hệ thống Pets đầy đủ (bắt Pat/Feed, adv/claim với Fast/Time traveler, fusion, 7 info pages, tournament, ascend) — pets summary |
| 108 | `/pets tournament` | **IMPLEMENTED** | `LOG` | msg_id 1581378586173243563 | Hệ thống Pets đầy đủ (bắt Pat/Feed, adv/claim với Fast/Time traveler, fusion, 7 info pages, tournament, ascend) — pets tournament |
| 109 | `/pickaxe` | **IMPLEMENTED** | `WIKI` | docs/07_professions_work.md | Shared work cd 5m, mở từ Area 1, +4 Worker XP, TT bonus + Potion + Shiny Pickaxe/Golden Pan |
| 110 | `/pickup` | **IMPLEMENTED** | `WIKI` | docs/07_professions_work.md | Shared work cd 5m, mở từ Area 1, +4 Worker XP, TT bonus + Potion + Shiny Pickaxe/Golden Pan |
| 111 | `/professions ascend` | **IMPLEMENTED** | `LOG` | msg_id 1547610146400895182 | Bị động 5 nghề (Worker/Crafter/Lootboxer/Merchant/Enchanter) + Lv5/25/50/100 Claim & Ascend — professions ascend |
| 112 | `/professions crafter` | **IMPLEMENTED** | `LOG` | msg_id 1547610146400895182 | Bị động 5 nghề (Worker/Crafter/Lootboxer/Merchant/Enchanter) + Lv5/25/50/100 Claim & Ascend — professions crafter |
| 113 | `/professions enchanter` | **IMPLEMENTED** | `LOG` | msg_id 1547610146400895182 | Bị động 5 nghề (Worker/Crafter/Lootboxer/Merchant/Enchanter) + Lv5/25/50/100 Claim & Ascend — professions enchanter |
| 114 | `/professions lootboxer` | **IMPLEMENTED** | `LOG` | msg_id 1547610146400895182 | Bị động 5 nghề (Worker/Crafter/Lootboxer/Merchant/Enchanter) + Lv5/25/50/100 Claim & Ascend — professions lootboxer |
| 115 | `/professions merchant` | **IMPLEMENTED** | `LOG` | msg_id 1547610146400895182 | Bị động 5 nghề (Worker/Crafter/Lootboxer/Merchant/Enchanter) + Lv5/25/50/100 Claim & Ascend — professions merchant |
| 116 | `/professions reward` | **IMPLEMENTED** | `LOG` | msg_id 1547610146400895182 | Bị động 5 nghề (Worker/Crafter/Lootboxer/Merchant/Enchanter) + Lv5/25/50/100 Claim & Ascend — professions reward |
| 117 | `/professions stats` | **IMPLEMENTED** | `LOG` | msg_id 1547610146400895182 | Bị động 5 nghề (Worker/Crafter/Lootboxer/Merchant/Enchanter) + Lv5/25/50/100 Claim & Ascend — professions stats |
| 118 | `/professions worker` | **IMPLEMENTED** | `LOG` | msg_id 1547610146400895182 | Bị động 5 nghề (Worker/Crafter/Lootboxer/Merchant/Enchanter) + Lv5/25/50/100 Claim & Ascend — professions worker |
| 119 | `/profile` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/profile`) |
| 120 | `/progress` | **IMPLEMENTED** | `LOG` | msg_id 1581098281549692999 | Tổng hợp tiến độ Area, TT, Dungeon, Hardmode, Badge, Achievement, Artifact |
| 121 | `/quest progress` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/quest progress`) |
| 122 | `/quest quit` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/quest quit`) |
| 123 | `/quest start` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/quest start`) |
| 124 | `/rd` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/rd`) |
| 125 | `/recipes` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/recipes`) |
| 126 | `/refine` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/refine`) |
| 127 | `/returning buy` | **IMPLEMENTED** | `LOG` | msg_id 1581099948999573576 | Mua vật phẩm Returning Shop bằng smol coins |
| 128 | `/returning event` | **IMPLEMENTED** | `LOG` | msg_id 1581099948999573576 | Tổng quan sự kiện Returning Event |
| 129 | `/returning info` | **IMPLEMENTED** | `LOG` | msg_id 1581099948999573576 | Thông tin sự kiện Returning Player |
| 130 | `/returning quest` | **IMPLEMENTED** | `LOG` | msg_id 1581099948999573576 | Nhiệm vụ Returning Event nhận smol coins |
| 131 | `/returning shop` | **IMPLEMENTED** | `LOG` | msg_id 1581099948999573576 | Cửa hàng Returning Player dùng smol coins nguyên văn |
| 132 | `/returning superdaily` | **IMPLEMENTED** | `LOG` | msg_id 1581099948999573576 | Nhận thưởng Superdaily (+15 smol coins & coins) |
| 133 | `/rules` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md | Quy tắc chơi & các công thức chuẩn |
| 134 | `/sell` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/sell`) |
| 135 | `/shop` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/shop`) |
| 136 | `/slots` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/slots`) |
| 137 | `/start` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md | Khởi động hành trình người chơi mới |
| 138 | `/stats` | **IMPLEMENTED** | `LOG` | msg_id 1581098281549692999 | Thống kê chi tiết combat, kinh tế, guild, sự kiện |
| 139 | `/time jump` | **IMPLEMENTED** | `LOG` | msg_id 1580715182836154509 | Nhảy thời gian (TT25+) kèm thưởng điểm |
| 140 | `/time travel` | **IMPLEMENTED** | `LOG+WIKI` | msg_id 1580715182836154509 + epic-rpg-rules.md | Reset cấp/area/coins, giữ Bank/Special items/hardmodeUnlocked, VOIDice + TT Score reward buttons |
| 141 | `/title list` | **IMPLEMENTED** | `LOG` | msg_id 1540827818722721842 | Danh sách 209 Title thật phân trang & tìm kiếm |
| 142 | `/title use` | **IMPLEMENTED** | `LOG` | msg_id 1540827818722721842 | Gắn Title lên hồ sơ `rpg p` |
| 143 | `/top` | **IMPLEMENTED** | `LOG` | msg_id 1581098281549692999 | Bảng xếp hạng offline so sánh với đối thủ AI |
| 144 | `/tractor` | **IMPLEMENTED** | `WIKI` | docs/07_professions_work.md | Shared work cd 5m, mở từ Area 1, +4 Worker XP, TT bonus + Potion + Shiny Pickaxe/Golden Pan |
| 145 | `/trade items` | **IMPLEMENTED** | `LOG` | msg_id 1578707659987882135 | Giao dịch vật phẩm theo tỉ giá Area 1–15 + bonus Top Hat +10% |
| 146 | `/trade list` | **IMPLEMENTED** | `LOG` | msg_id 1578707659987882135 | Bảng tỉ giá Trade đủ 15 Area nguyên văn |
| 147 | `/training` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/training`) |
| 148 | `/transcend` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/transcend`) |
| 149 | `/transmute` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/transmute`) |
| 150 | `/ultraining buy` | **IMPLEMENTED** | `LOG` | msg_id 1576677120468455538 | Mua vật phẩm trong Ultraining Shop |
| 151 | `/ultraining progress` | **IMPLEMENTED** | `LOG` | msg_id 1581132505191419915 | Hiển thị tiến trình Ultraining & tổng Coolrency kiếm được |
| 152 | `/ultraining shop` | **IMPLEMENTED** | `LOG` | msg_id 1576677120468455538 | Cửa hàng Ultraining Shop tiêu Coolrency |
| 153 | `/ultraining start` | **IMPLEMENTED** | `LOG` | msg_id 1581132505191419915 | Chiến đấu 5 giai đoạn ATTACK/BLOCK/ATTLOCK/COLLECT vs EPIC NPC nhận Coolrency |
| 154 | `/use` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/use`) |
| 155 | `/void areas` | **IMPLEMENTED** | `LOG` | msg_id 1567454503115161631 | Hệ thống VOID Area 16–20 & 6 lệnh (void areas) với Debuffs/Contribute/Unseal/Void Dungeon |
| 156 | `/void contribute` | **IMPLEMENTED** | `LOG` | msg_id 1567454503115161631 | Hệ thống VOID Area 16–20 & 6 lệnh (void contribute) với Debuffs/Contribute/Unseal/Void Dungeon |
| 157 | `/void debuffs` | **IMPLEMENTED** | `LOG` | msg_id 1567454503115161631 | Hệ thống VOID Area 16–20 & 6 lệnh (void debuffs) với Debuffs/Contribute/Unseal/Void Dungeon |
| 158 | `/void dungeon` | **IMPLEMENTED** | `LOG` | msg_id 1567454503115161631 | Hệ thống VOID Area 16–20 & 6 lệnh (void dungeon) với Debuffs/Contribute/Unseal/Void Dungeon |
| 159 | `/void info` | **IMPLEMENTED** | `LOG` | msg_id 1567454503115161631 | Hệ thống VOID Area 16–20 & 6 lệnh (void info) với Debuffs/Contribute/Unseal/Void Dungeon |
| 160 | `/void unseal` | **IMPLEMENTED** | `LOG` | msg_id 1567454503115161631 | Hệ thống VOID Area 16–20 & 6 lệnh (void unseal) với Debuffs/Contribute/Unseal/Void Dungeon |
| 161 | `/vote` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/vote`) |
| 162 | `/weekly` | **IMPLEMENTED** | `LOG` | msg_id 1581306118855200839 | Chuẩn bố cục & vật phẩm live (coins, rare lootbox, flask, time cookie), cooldown 6d23h50m & Horse Tier II–X boost |
| 163 | `/wheel` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/wheel`) |
| 164 | `/withdraw` | **IMPLEMENTED** | `WIKI` | epic-rpg-rules.md + game_config_v3.json | Cơ chế đầy đủ trong ENGINE (`/withdraw`) |
| 165 | `/world info` | **IMPLEMENTED** | `LOG` | msg_id 1580813075831853067 | Xem trạng thái World Boost |
| 166 | `/world status` | **IMPLEMENTED** | `LOG` | msg_id 1580813075831853067 | Xem trạng thái & kích hoạt World Boost XP/Coins/Drops |
| 167 | `/xmas buy` | **IMPLEMENTED** | `LOG` | msg_id 1581131618259566613 | Sự kiện Christmas Event (xmas buy) với Gingerbread/Snowballs/Calendar/Chimney/Tree/Dungeon |
| 168 | `/xmas calendar` | **IMPLEMENTED** | `LOG` | msg_id 1581131618259566613 | Sự kiện Christmas Event (xmas calendar) với Gingerbread/Snowballs/Calendar/Chimney/Tree/Dungeon |
| 169 | `/xmas chimney` | **IMPLEMENTED** | `LOG` | msg_id 1581131618259566613 | Sự kiện Christmas Event (xmas chimney) với Gingerbread/Snowballs/Calendar/Chimney/Tree/Dungeon |
| 170 | `/xmas craft` | **IMPLEMENTED** | `LOG` | msg_id 1581131618259566613 | Sự kiện Christmas Event (xmas craft) với Gingerbread/Snowballs/Calendar/Chimney/Tree/Dungeon |
| 171 | `/xmas dungeon` | **IMPLEMENTED** | `LOG` | msg_id 1581131618259566613 | Sự kiện Christmas Event (xmas dungeon) với Gingerbread/Snowballs/Calendar/Chimney/Tree/Dungeon |
| 172 | `/xmas event` | **IMPLEMENTED** | `LOG` | msg_id 1581131618259566613 | Sự kiện Christmas Event (xmas event) với Gingerbread/Snowballs/Calendar/Chimney/Tree/Dungeon |
| 173 | `/xmas info` | **IMPLEMENTED** | `LOG` | msg_id 1581131618259566613 | Sự kiện Christmas Event (xmas info) với Gingerbread/Snowballs/Calendar/Chimney/Tree/Dungeon |
| 174 | `/xmas open` | **IMPLEMENTED** | `LOG` | msg_id 1581131618259566613 | Sự kiện Christmas Event (xmas open) với Gingerbread/Snowballs/Calendar/Chimney/Tree/Dungeon |
| 175 | `/xmas presents` | **IMPLEMENTED** | `LOG` | msg_id 1581131618259566613 | Sự kiện Christmas Event (xmas presents) với Gingerbread/Snowballs/Calendar/Chimney/Tree/Dungeon |
| 176 | `/xmas quest` | **IMPLEMENTED** | `LOG` | msg_id 1581131618259566613 | Sự kiện Christmas Event (xmas quest) với Gingerbread/Snowballs/Calendar/Chimney/Tree/Dungeon |
| 177 | `/xmas recipes` | **IMPLEMENTED** | `LOG` | msg_id 1581131618259566613 | Sự kiện Christmas Event (xmas recipes) với Gingerbread/Snowballs/Calendar/Chimney/Tree/Dungeon |
| 178 | `/xmas recycle` | **IMPLEMENTED** | `LOG` | msg_id 1581131618259566613 | Sự kiện Christmas Event (xmas recycle) với Gingerbread/Snowballs/Calendar/Chimney/Tree/Dungeon |
| 179 | `/xmas shop` | **IMPLEMENTED** | `LOG` | msg_id 1581131618259566613 | Sự kiện Christmas Event (xmas shop) với Gingerbread/Snowballs/Calendar/Chimney/Tree/Dungeon |
| 180 | `/xmas slots` | **IMPLEMENTED** | `LOG` | msg_id 1581131618259566613 | Sự kiện Christmas Event (xmas slots) với Gingerbread/Snowballs/Calendar/Chimney/Tree/Dungeon |
| 181 | `/xmas tasks` | **IMPLEMENTED** | `LOG` | msg_id 1581131618259566613 | Sự kiện Christmas Event (xmas tasks) với Gingerbread/Snowballs/Calendar/Chimney/Tree/Dungeon |
| 182 | `/xmas title` | **IMPLEMENTED** | `LOG` | msg_id 1581131618259566613 | Sự kiện Christmas Event (xmas title) với Gingerbread/Snowballs/Calendar/Chimney/Tree/Dungeon |
| 183 | `/xmas top` | **IMPLEMENTED** | `LOG` | msg_id 1581131618259566613 | Sự kiện Christmas Event (xmas top) với Gingerbread/Snowballs/Calendar/Chimney/Tree/Dungeon |
| 184 | `/xmas tree` | **IMPLEMENTED** | `LOG` | msg_id 1581131618259566613 | Sự kiện Christmas Event (xmas tree) với Gingerbread/Snowballs/Calendar/Chimney/Tree/Dungeon |
| 185 | `/xmas use` | **IMPLEMENTED** | `LOG` | msg_id 1581131618259566613 | Sự kiện Christmas Event (xmas use) với Gingerbread/Snowballs/Calendar/Chimney/Tree/Dungeon |

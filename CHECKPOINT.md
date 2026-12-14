# CHECKPOINT — Epic RPG Clone v3 (v18 Complete — Core-First & Optimized 100% Offline)

## Trạng thái hoàn thành
- **P0 (Dữ liệu thiếu & xác minh giả định)**: ✅ HOÀN TẤT (60/60 BaseDamage, 60/60 XP/Coins gồm A12–A15 chuẩn hóa `SUY RA`, 91 quái vật đủ 15 Area với **85/91** emoji live xác minh + VOID Area 16–20, 13/13 giả định đã xử lý trong `ASSUMPTIONS_RESOLVED.md`).
- **P1 (Dungeon D1–D15.2 & VOID Dungeon)**: ✅ HOÀN TẤT (D1–D9 2–4P + AI/hotseat + FIGHTER pet `dragon essence` + `master key` skip, D10 2P shared sword/armor + 58/58 LOG rules, D11 8×8 fireball, D12 3×3 orb + 3/90 FAMILY_VISIT, D13 `0/lmao` trivia, D14 2,000 HP Poison I, D15.1 3 pets + TIME key, D15.2 `1 TURN BACK` + overheal `ANOTHER TIME DRAGON`, VOID Dungeon đấu `THE VOID EMPEROR`).
- **P2 (Đủ 185/185 lệnh chuẩn Core Game & tắt Event mùa vụ mặc định)**: ✅ HOÀN TẤT (**185 IMPLEMENTED**, **0 PARTIAL**, **0 SAMPLE_ONLY**, **0 NOT_FOUND** — phủ 100% 185 lệnh live). Sự kiện mùa vụ (`xmas`/`returning`) được **tắt mặc định** (`eventsEnabled = false`, bật lại bất cứ lúc nào bằng `rpg config update events on` hoặc `admin events on`) để ưu tiên hoàn thiện Core Game trước: chuẩn hóa `/daily` & `/weekly` theo log live, `/area` tổng quan, tháo trang bị trong `/dismantle`, 5 cảnh `/training` dùng emoji thật, cùng 4 Random Chat Event cốt lõi (`EPIC TREE`, `MEGALODON`, `COIN RAIN`, `LOOTBOX SUMMONING`).
- **P3 (Tối ưu dự án & Giao diện Discord 100% Offline)**: ✅ HOÀN TẤT (lọc bỏ 269 GIF meme cộng đồng không phải của bot, tree-shaking emoji & rút gọn metadata trong `build.py` giảm file HTML từ **4.14 MB → 865 KB (-79%)**, nhúng sẵn **430** emoji base64 sử dụng thật, **0 yêu cầu mạng ngoài**, giữ lại **665** file emoji ERPG chính chủ trong `assets/emojis/`, giới hạn DOM log 150 dòng + cache HUD + autocomplete tính trước, kiểm chứng bằng Chromium ở 1440×900 với 0 lỗi console).
- **P4 (Kiểm thử & báo cáo)**: ✅ HOÀN TẤT (`test_smoke.js` **10/10 PASS**, `test_v3_mechanics.cjs` **42/42 PASS**, tổng **52/52 PASS**, `verify_sources.py` **FAIL=0**).

## Cách build lại file HTML bằng 1 lệnh
```bash
python3 source/build.py
```

## Danh mục file trong `epic_rpg_clone_final.zip`
- `epic_rpg_clone_v3.html` — Bản game offline tự chứa (~865 KB, 1 file HTML duy nhất, đã nhúng sẵn 430 emoji base64 qua tree-shaking, chạy 100% không cần mạng)
- `assets/emojis/` — Thư mục chứa 665 file ảnh emoji ERPG chính chủ (`.webp`/`.gif`) tải từ Discord (đã lọc bỏ meme cộng đồng, sẵn sàng để upload nếu sau này host bot Discord thật)
- `assets/emojis_b64.json` — Bảng tra cứu base64 dùng khi chạy `source/build.py`
- `game_config_v3.json` — Toàn bộ dữ liệu số có nhãn nguồn (`LOG`/`LOG_THIN`/`WIKI`/`HUMAN`/`SUY RA`/`UNVERIFIED`/`NOT_FOUND`)
- `COVERAGE_REPORT.md` — Bảng độ phủ đủ 185 lệnh live (185/185 IMPLEMENTED)
- `DATA_FILLS.md` — Danh mục mọi ô dữ liệu mới điền & dữ liệu Discord Live v14–v18
- `ASSUMPTIONS_RESOLVED.md` — Kết luận xác minh 13 giả định §B
- `verify_sources.py` — Script kiểm chứng tự động mọi `msg_id` & dòng CSV
- `CHECKPOINT.md` — File tóm tắt tiến độ & danh mục bàn giao
- `tests/` — `test_smoke.js`, `test_v3_mechanics.cjs`, `package.json`, `TEST_RESULTS.txt`
- `source/` — `template.html`, `build.py`, `generate_config.py`, `commands_bundle.json`, `raw_v14_ids.json`

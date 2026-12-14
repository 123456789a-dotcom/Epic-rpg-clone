// Comprehensive automated tests for Epic RPG Clone v3 (P0, P1, P2, P3, R3 locked formulas)
// Run: node tests/test_v3_mechanics.cjs epic_rpg_clone_v3.html
const { JSDOM } = require('jsdom');
const fs = require('fs');
const assert = require('assert');
const path = require('path');

const file = process.argv[2] || path.join(__dirname, '..', 'epic_rpg_clone_v3.html');

function boot() {
  const d = new JSDOM(fs.readFileSync(file, 'utf8'), { runScripts: 'dangerously', url: 'https://x.test/' });
  const w = d.window;
  w.errs = [];
  w.addEventListener('error', e => w.errs.push(e.message));
  w.sendCmd = c => {
    w.document.getElementById('in').value = c;
    w.document.getElementById('send').click();
  };
  w.lastRow = () => {
    const r = [...w.document.querySelectorAll('#log .row')];
    return r[r.length - 1];
  };
  w.lastMsg = () => w.lastRow().textContent.replace(/\s+/g, ' ').trim();
  w.clickBtn = labelSub => {
    const btns = [...w.lastRow().querySelectorAll('button.bt:not(:disabled)')];
    const b = btns.find(x => (x.textContent + ' ' + (x.getAttribute('aria-label') || '')).toLowerCase().includes(labelSub.toLowerCase()));
    assert(b, `Button "${labelSub}" not found in: ${btns.map(x => x.textContent || x.getAttribute('aria-label')).join(' | ')}`);
    b.click();
  };
  w.lastBtns = () => [...w.lastRow().querySelectorAll('button.bt:not(:disabled)')];
  return w;
}

let pass = 0, fail = 0;
function test(name, fn) {
  try {
    fn();
    pass++;
    console.log('PASS', name);
  } catch (e) {
    fail++;
    console.log('FAIL', name, '—', e.message);
    process.exitCode = 1;
  }
}

// 1. Config integrity & R3 locked formulas
test('R3: locked formulas exact (XP=125*L^2, TT bonus, damage>=0)', () => {
  const w = boot();
  const E = w.EpicRpgEngine;
  assert.strictEqual(E.need(1), 125);
  assert.strictEqual(E.need(10), 12500);
  assert.strictEqual(E.ttXp(0), 0);
  assert.strictEqual(E.ttXp(1), 50);
  assert.strictEqual(E.ttXp(10), 545);
  assert.strictEqual(E.ttDrop(1), 25);
  assert.strictEqual(E.areaTT(11), 0);
  assert.strictEqual(E.areaTT(12), 1);
  assert.strictEqual(E.areaTT(13), 3);
  assert.strictEqual(E.areaTT(14), 5);
  assert.strictEqual(E.areaTT(15), 10);
  assert.strictEqual(E.AT(), 1);
  assert.strictEqual(E.DF(), 1);
  assert.strictEqual(E.maxHp(), 100);
});

// 2. P0: Real Area mob names & Area 12-15 XP/Coins filled with SUY RA warning
test('P0: real Area 1 mob names (no "monster")', () => {
  const w = boot();
  w.sendCmd('admin cd off');
  w.sendCmd('admin set at 100');
  w.sendCmd('rpg hunt');
  const m = w.lastMsg();
  assert(!/\bmonster\b/i.test(m), 'Should not show generic "monster"');
  assert(/WOLF|SLIME|GOBLIN/.test(m), 'Expected A1 mob name, got: ' + m);
});

test('P0: Area 12-15 rewards populated & tagged [SUY RA]', () => {
  const w = boot();
  w.sendCmd('admin cd off');
  w.sendCmd('admin set tt 10');
  w.sendCmd('admin set at 5000');
  w.sendCmd('admin set def 5000');
  for (const a of [12, 13, 14, 15]) {
    w.sendCmd('admin set area ' + a);
    const prevCoins = w.EpicRpgEngine.getState().coins;
    w.sendCmd('rpg hunt');
    const m = w.lastMsg();
    assert(/SUY RA/.test(m), `A${a} should warn [SUY RA]: ${m}`);
    assert(w.EpicRpgEngine.getState().coins > prevCoins, `A${a} should award coins`);
  }
});

// 3. R3: Hardmode lock & shared cooldown & typo handling & marry hunt h t n
test('R3: hunt h shares cooldown with hunt & typos run normal', () => {
  const w = boot();
  w.sendCmd('admin set tt 3');
  w.sendCmd('admin set area 13');
  w.sendCmd('admin set at 5000');
  w.sendCmd('rpg hunt h');
  assert(/found and killed/.test(w.lastMsg()));
  w.sendCmd('rpg hunt');
  assert(/looked around/.test(w.lastMsg()), 'Normal hunt must share cooldown with hunt h');
  w.sendCmd('admin cd reset');
  w.sendCmd('rpg hunt hard');
  assert(!/\(but stronger\)/.test(w.lastMsg()), 'Typo "rpg hunt hard" must run normal hunt');
});

test('R3: marry unlocks hunt together and hunt h t n', () => {
  const w = boot();
  w.sendCmd('admin cd off');
  w.sendCmd('admin set tt 3');
  w.sendCmd('admin set area 13');
  w.sendCmd('admin set at 5000');
  w.sendCmd('rpg hunt h t n');
  assert(/married/i.test(w.lastMsg()));
  w.sendCmd('rpg marry Alice');
  w.clickBtn('yes');
  assert(/married/i.test(w.lastMsg()));
  w.sendCmd('rpg hunt h t n');
  assert(/Alice/.test(w.lastMsg()) && /but stronger/.test(w.lastMsg()));
});

test('R3: normal heal consumes 1 life potion & bread adds +5 extra HP', () => {
  const w = boot();
  w.sendCmd('admin set hp 50');
  w.sendCmd('rpg heal');
  assert(/don't have any/i.test(w.lastMsg()), 'Should require life potion in normal mode');
  w.sendCmd('admin give life potion 2');
  w.sendCmd('rpg heal');
  assert(/life has been restored/.test(w.lastMsg()));
  assert.strictEqual(w.EpicRpgEngine.getState().inv['life potion'], 1);
  w.sendCmd('admin give bread 1');
  w.sendCmd('rpg heal bread');
  assert.strictEqual(w.EpicRpgEngine.getState().hp, w.EpicRpgEngine.maxHp() + 5);
});

// 4. P1: Dungeons D1, D10, D11, D12, D13, D14, D15.1, D15.2
test('P1: Dungeon D1 2P victory awards coins and unlocks Area 2', () => {
  const w = boot();
  w.sendCmd('admin cd off');
  w.sendCmd('admin set at 500');
  w.sendCmd('admin set def 500');
  w.sendCmd('admin give dungeon key 1');
  w.sendCmd('rpg dungeon 2p');
  assert(/THE ANCIENT DRAGON/.test(w.lastMsg()));
  w.clickBtn('BITE');
  assert(/CLEARED/.test(w.lastMsg()), 'Expected D1 victory: ' + w.lastMsg());
  assert.strictEqual(w.EpicRpgEngine.getState().maxA, 2);
  assert(w.EpicRpgEngine.getState().coins >= 12549, 'D1 2P coins should match LOG range');
});

test('P1: Dungeon D10 HEAL bans ATTACK & 100% sword wins and unlocks Area 11', () => {
  const w = boot();
  w.sendCmd('admin cd off');
  w.sendCmd('admin set area 10');
  w.sendCmd('rpg dungeon d10');
  assert(/THE EDGY DRAGON/.test(w.lastMsg()));
  for (let i = 0; i < 20; i++) {
    const atkBtn = [...w.lastRow().querySelectorAll('button.bt:not(:disabled)')].find(b => b.textContent.includes('ATTACK'));
    if (atkBtn) break;
    w.clickBtn('CHARGE SWORD');
  }
  w.clickBtn('ATTACK');
  assert(/DUNGEON D10 CLEARED/.test(w.lastMsg()), 'Expected D10 clear: ' + w.lastMsg());
  assert.strictEqual(w.EpicRpgEngine.getState().maxA, 11);
});

test('P1: Dungeon D10 HEAL permanently disables ATTACK button', () => {
  const w = boot();
  w.sendCmd('admin cd off');
  w.sendCmd('admin set area 10');
  w.sendCmd('rpg dungeon d10');
  w.clickBtn('HEAL');
  assert(/No ATK/.test(w.lastMsg()), 'HEAL must ban ATTACK in D10');
});

test('P1: Dungeon D15.1 drops TIME key without unlocking area, D15.2 spawns ANOTHER TIME DRAGON', () => {
  const w = boot();
  w.sendCmd('admin cd off');
  w.sendCmd('admin set tt 25');
  w.sendCmd('admin set area 15');
  w.sendCmd('rpg dungeon d15.1');
  assert(/THE TIME DRAGON/.test(w.lastMsg()));
  w.clickBtn('Move & Strike');
  w.clickBtn('Move & Strike');
  w.clickBtn('Move & Strike');
  assert(/TIME key/.test(w.lastMsg()) && /not unlocked/.test(w.lastMsg()));
  assert.strictEqual(w.EpicRpgEngine.getState().inv['TIME key'], 1);
  // Now enter D15.2 using TIME key
  w.sendCmd('rpg dungeon');
  assert(/D15\.2/.test(w.lastMsg()));
  // 8 HEALs raise 500 -> 700 (step +25) and trigger ANOTHER TIME DRAGON
  for (let i = 0; i < 8; i++) {
    w.clickBtn('HEAL Dragon');
  }
  assert(/ANOTHER TIME DRAGON/.test(w.lastMsg()) && /DUNGEON D15\.2 CLEARED/.test(w.lastMsg()));
});

// 5. P2: Economy, Work, Farm, Cook, Craft, Enchant, Training, Quest, Gambling, Duel
test('P2: Work shared 5m cooldown & area lock + Farm + Sell', () => {
  const w = boot();
  w.sendCmd('rpg chop');
  assert(/wooden log/.test(w.lastMsg()));
  w.sendCmd('rpg fish');
  assert(/already got some resources/.test(w.lastMsg()), 'Work commands must share cooldown');
  w.sendCmd('rpg pickup');
  assert(/3rd area/.test(w.lastMsg()));
  w.sendCmd('admin cd off');
  w.sendCmd('rpg sell wooden log all');
  assert(/successfully sold/.test(w.lastMsg()));
  w.sendCmd('admin set area 4');
  w.sendCmd('admin give seed 1');
  w.sendCmd('rpg farm');
  assert(/plants a/.test(w.lastMsg()) && /grown from the seed/.test(w.lastMsg()));
});

test('P2: Cook (14 real recipes), Craft, Dismantle 80%, Enchant', () => {
  const w = boot();
  w.sendCmd('admin give SUPER log 1');
  w.sendCmd('admin give apple 2');
  w.sendCmd('admin give banana 1');
  w.sendCmd('rpg cook fruit ice cream');
  assert(/enchanter XP/.test(w.lastMsg()) && /life has been restored/.test(w.lastMsg()));
  w.sendCmd('admin give wooden log 25');
  w.sendCmd('rpg craft EPIC log');
  assert(/EPIC log.*successfully crafted/.test(w.lastMsg()));
  w.sendCmd('rpg dismantle EPIC log');
  assert(/20.*wooden log/.test(w.lastMsg()), 'Dismantle should return 80% (20 wooden log)');
  w.sendCmd('admin set coins 50000');
  w.sendCmd('rpg buy basic sword');
  w.sendCmd('rpg enchant sword');
  assert(/enchanted your sword for 1,000 coins/.test(w.lastMsg()));
});

test('P2: Gambling (coinflip, dice, cups, blackjack, slots) & Duel 7 weapons', () => {
  const w = boot();
  w.sendCmd('admin cd off');
  w.sendCmd('admin set coins 10000');
  w.sendCmd('rpg coinflip heads 100');
  assert(/it was/.test(w.lastMsg()));
  w.sendCmd('rpg dice 100');
  assert(/You (won|lost)/.test(w.lastMsg()));
  w.sendCmd('rpg cups 100');
  w.clickBtn('2');
  assert(/You picked 2/.test(w.lastMsg()));
  w.sendCmd('rpg blackjack 100');
  w.clickBtn('Stay');
  assert(/EPIC Dealer/.test(w.lastMsg()));
  w.sendCmd('rpg slots 100');
  assert(/◖/.test(w.lastMsg()));
  w.sendCmd('rpg duel RivalBot');
  const btns = [...w.lastRow().querySelectorAll('button.bt')];
  assert.strictEqual(btns.length, 3, 'Duel must offer 3 random weapon buttons');
  btns[0].click();
  assert(/won the duel|TIE/i.test(w.lastMsg()));
});

// 6. P3: Interactive Select Menu, Shop pagination, Theme toggle, Export/Import
test('P3: Select Menu executes command & Shop Page 1->2 & Theme toggle & Export/Import', () => {
  const w = boot();
  w.sendCmd('rpg profile');
  const sel = w.lastRow().querySelector('select.sel');
  assert(sel, 'Profile must render interactive select menu');
  sel.value = 'rpg cd';
  sel.dispatchEvent(new w.Event('change', { bubbles: true }));
  assert(/cooldowns/i.test(w.lastMsg()) && /Rewards/.test(w.lastMsg()));

  w.sendCmd('rpg shop');
  w.clickBtn('Next shop page');
  assert(/Shop - Page 2\/2/.test(w.lastMsg()));

  const themeBtn = w.document.getElementById('btn-theme');
  assert.strictEqual(w.document.documentElement.dataset.theme, 'dark');
  themeBtn.click();
  assert.strictEqual(w.document.documentElement.dataset.theme, 'light');

  w.sendCmd('admin set coins 77777');
  w.sendCmd('admin export');
  const exported = w.lastRow().querySelector('.txt').textContent.replace(/^🛠️\s*/, '').trim();
  w.sendCmd('admin reset');
  assert.strictEqual(w.EpicRpgEngine.getState().coins, 0);
  w.sendCmd('admin import ' + exported);
  assert.strictEqual(w.EpicRpgEngine.getState().coins, 77777);
  assert.deepStrictEqual(w.errs, [], 'Zero JS runtime errors');
});

// 7. Command abbreviations & item shorthands (real Discord ERPG shortcuts)
test('Aliases: rpg h, h h, adv, p, i, rec, b lp, u lp, ch, tr, q/qp/qq, cf, bj, sl, di, du, dung, pr, pet, hb, hr', () => {
  const w = boot();
  w.sendCmd('admin cd off');
  w.sendCmd('admin set coins 50000');
  w.sendCmd('admin set at 5000');
  w.sendCmd('admin set def 5000');
  w.sendCmd('admin set tt 5');
  w.sendCmd('admin set area 14');

  w.sendCmd('rpg h');
  assert(/found and killed/.test(w.lastMsg()), 'rpg h should hunt');
  w.sendCmd('rpg h h');
  assert(/but stronger/.test(w.lastMsg()), 'rpg h h should hunt hardmode');
  w.sendCmd('rpg h hard');
  assert(!/but stronger/.test(w.lastMsg()), 'R3: rpg h hard must run normal hunt');
  w.sendCmd('rpg adv h');
  assert(/but stronger/.test(w.lastMsg()), 'rpg adv h should adventure hardmode');

  w.sendCmd('rpg p');
  assert(/— profile/.test(w.lastMsg()), 'rpg p should open profile');
  w.sendCmd('rpg i');
  assert(/— inventory/.test(w.lastMsg()), 'rpg i should open inventory');
  w.sendCmd('rpg sh');
  assert(/Shop - Page 1\/2/.test(w.lastMsg()), 'rpg sh should open shop');
  w.sendCmd('rpg b lp 2');
  assert(/life potion.*successfully bought/.test(w.lastMsg()), 'rpg b lp 2 should buy 2 life potions');
  w.sendCmd('rpg u lp');
  assert(/life has been restored/.test(w.lastMsg()), 'rpg u lp should heal with life potion');
  w.sendCmd('rpg ch');
  assert(/wooden log/.test(w.lastMsg()), 'rpg ch should chop');
  w.sendCmd('rpg tr');
  assert(/is training/.test(w.lastMsg()), 'rpg tr should start training');
  w.sendCmd('rpg q');
  w.clickBtn('yes');
  w.sendCmd('rpg qp');
  assert(/Progress:/.test(w.lastMsg()), 'rpg qp should show quest progress');
  w.sendCmd('rpg qq');
  assert(/quit the active quest/.test(w.lastMsg()), 'rpg qq should quit quest');
  w.sendCmd('rpg cf h 10');
  assert(/it was/.test(w.lastMsg()), 'rpg cf h 10 should coinflip');
  w.sendCmd('rpg bj 10');
  w.clickBtn('Stay');
  assert(/EPIC Dealer/.test(w.lastMsg()), 'rpg bj 10 should play blackjack');
  w.sendCmd('rpg sl 10');
  assert(/◖/.test(w.lastMsg()), 'rpg sl 10 should play slots');
  w.sendCmd('rpg di 10');
  assert(/You (won|lost)/.test(w.lastMsg()), 'rpg di 10 should roll dice');
  w.sendCmd('rpg du Rival');
  assert(/sent a duel request/.test(w.lastMsg()), 'rpg du should start duel');
  w.sendCmd('rpg pr');
  assert(/Worker Lv/i.test(w.lastMsg()), 'rpg pr should show professions');
  w.sendCmd('rpg pet');
  assert(/— pets/.test(w.lastMsg()), 'rpg pet should show pets');
  w.sendCmd('rpg b bh');
  w.sendCmd('rpg ho');
  assert(/HORSE STATS/.test(w.lastMsg()), 'rpg ho should show horse info');
  w.sendCmd('rpg hb');
  assert(/Horse [Bb]reeding/.test(w.lastMsg()), 'rpg hb should run horse breeding');
  w.sendCmd('rpg hr');
  assert(/Horse Race/.test(w.lastMsg()), 'rpg hr should run horse race');
  w.sendCmd('rpg da');
  assert(/— daily/.test(w.lastMsg()), 'rpg da should claim daily');
  w.sendCmd('rpg w');
  assert(/— weekly/.test(w.lastMsg()), 'rpg w should claim weekly');
  w.sendCmd('rpg v');
  assert(/Vote for EPIC RPG/.test(w.lastMsg()), 'rpg v should vote');
  assert.deepStrictEqual(w.errs, [], 'Zero JS runtime errors');
});

// 8. Exact ERPG recipes: all 7 live tabs (basic, advanced, tryhard, items, cook, alchemy, artifacts) + recipes tt + lookup
test('Exact ERPG recipes: all 7 live tabs + 4 arrow buttons + specific lookup + recipes tt', () => {
  const w = boot();
  w.sendCmd('rpg recipes');
  const basicTxt = w.lastMsg();
  assert(/recipes \[basic, advanced, tryhard, items, cook, alchemy, artifacts\]/.test(basicTxt), 'Must show exact ERPG header');
  assert(/Level 1 recipes/.test(basicTxt) && /wooden sword/.test(basicTxt) && /fish armor/.test(basicTxt), 'Must show Lv1 recipes');
  assert(/Level 8 recipes/.test(basicTxt) && /ruby sword/.test(basicTxt) && /epic armor/.test(basicTxt), 'Must show Lv8 recipes');
  assert(/Make sure you meet the level requirement!/.test(basicTxt));
  const arrows = [...w.lastRow().querySelectorAll('button.bt')];
  assert.strictEqual(arrows.length, 4, 'Must render 4 real Discord arrow pagination buttons');

  w.clickBtn('Next recipes page'); // -> advanced
  assert(/Page 2\/7 — advanced/.test(w.lastMsg()) && /Level 11 recipes/.test(w.lastMsg()));
  w.clickBtn('Next recipes page'); // -> tryhard
  assert(/Page 3\/7 — tryhard/.test(w.lastMsg()) && /Level 70 recipes/.test(w.lastMsg()));
  w.clickBtn('Last recipes page'); // -> artifacts
  assert(/Page 7\/7 — artifacts/.test(w.lastMsg()) && /top hat/.test(w.lastMsg()));
  w.clickBtn('Previous recipes page'); // -> alchemy
  assert(/Page 6\/7 — alchemy/.test(w.lastMsg()) && /banana potion/.test(w.lastMsg()));
  w.clickBtn('First recipes page'); // -> basic
  assert(/Page 1\/7 — basic/.test(w.lastMsg()));

  w.sendCmd('rpg rec tt');
  assert(/Time travel 1 recipes/.test(w.lastMsg()) && /banana sword/.test(w.lastMsg()) && /Time travel 16 recipes/.test(w.lastMsg()));
  w.sendCmd('rpg rec wooden sword');
  assert(/Recipe — wooden sword/.test(w.lastMsg()) && /4 at/.test(w.lastMsg()));
  w.sendCmd('rpg rec baked fish');
  assert(/Cook recipe — baked fish/.test(w.lastMsg()));
  w.sendCmd('rpg rec alchemy');
  assert(/banana potion/.test(w.lastMsg()) && /void potion/.test(w.lastMsg()));
  assert.deepStrictEqual(w.errs, [], 'Zero JS runtime errors');
});

// 9. Exact ERPG profile layout matching live Discord DOM
test('Exact ERPG profile: 2-decimal %, integer Coolness, EQUIPMENT emoji+[Enchant], MONEY + EPIC coins, RANK footer', () => {
  const w = boot();
  w.sendCmd('admin set level 10');
  w.sendCmd('admin set xp 3632');
  w.sendCmd('admin set coins 123456');
  w.sendCmd('admin set epiccoins 42');
  w.sendCmd('admin set horse 9');
  w.sendCmd('rpg title use dragon slayer');
  w.sendCmd('rpg buy basic sword');
  w.sendCmd('rpg enchant sword');
  w.sendCmd('rpg p');
  const txt = w.lastMsg();
  const rowHtml = w.lastRow().innerHTML;
  assert(/player — profile/.test(txt));
  assert(/dragon slayer/.test(txt));
  assert(/Level: 10 \(29\.06%\)/.test(txt), 'Must format Level % with 2 decimals: ' + txt);
  assert(/Coolness: \d+(?!%)/.test(txt), 'Coolness must be plain integer without %: ' + txt);
  assert(/EPIC coins: 42/.test(txt), 'Must display EPIC coins in MONEY field');
  assert(/RANK:/.test(txt), 'Must display RANK in footer');
  assert(/tier9mount/.test(rowHtml), 'Must render real tier9mount emoji in EQUIPMENT');
  assert(/basicsword/.test(rowHtml), 'Must render real sword emoji in EQUIPMENT');
  assert.deepStrictEqual(w.errs, [], 'Zero JS runtime errors');
});

// 10. Live v14 Pets System: Catch formula, Pat/Feed encounter, Summary, Adventure, Claim, Fusion, Info (7 pages), Tournament, Ascend
test('v14 Pets: exact catch formula, Pat/Feed encounter, adv/claim, fusion, 7 info pages, tournament, ascend', () => {
  const w = boot();
  const E = w.EpicRpgEngine;
  assert.strictEqual(E.petCatchChance(62, 0), 72.94);
  assert.strictEqual(E.petCatchChance(69, 8), 71.76);
  assert.strictEqual(E.petCatchChance(66, 17), 57.64);
  assert.strictEqual(E.petCatchChance(85, 0), 100);
  assert.strictEqual(E.petCatchChance(10, 50), 0);

  w.sendCmd('admin cd off');
  w.sendCmd('admin spawn pet');
  assert(/APPROACHING/i.test(w.lastMsg()) && /Happiness:/.test(w.lastMsg()) && /Hunger:/.test(w.lastMsg()));
  w.clickBtn('Pat');
  assert(/Happiness:/.test(w.lastMsg()));
  w.clickBtn('Feed');
  assert(/Hunger:/.test(w.lastMsg()));
  w.clickBtn('Catch now');
  assert(/(tamed|got bored and left|joined your pets|CHANCE:)/i.test(w.lastMsg()));

  // Reset pets to test deterministic A & B pet workflows
  w.sendCmd('admin reset');
  w.sendCmd('admin cd off');
  w.sendCmd('admin give pet DOG');
  w.sendCmd('admin give pet CAT');
  w.sendCmd('rpg pet');
  const sum = w.lastMsg();
  assert(/ID: A/.test(sum) && /ID: B/.test(sum) && /Score:/.test(sum));

  w.sendCmd('rpg pet adv find A');
  assert(/adventure/i.test(w.lastMsg()));
  w.sendCmd('rpg pet claim');
  assert(/(claimed|returned|adventure)/i.test(w.lastMsg()));

  w.sendCmd('rpg pet tour A');
  assert(/TOURNAMENT/i.test(w.lastMsg()));

  w.sendCmd('admin set purrency 500');
  w.sendCmd('rpg pet ascend A');
  assert(/ascend/i.test(w.lastMsg()));

  w.sendCmd('rpg pet fus A B');
  assert(/FUSION/i.test(w.lastMsg()));

  for (const topic of ['topics', 'basic', 'types', 'tiers', 'skills', 'commands', 'specials']) {
    w.sendCmd('rpg pet info ' + topic);
    assert(w.lastMsg().length > 40, 'pets info ' + topic + ' should render content');
  }
  assert.deepStrictEqual(w.errs, [], 'Zero JS runtime errors');
});

// 11. Live v14 Badges (28/28 across 3 pages, claim, unlocked, select -> shown on profile)
test('v14 Badges: 28/28 list across 3 pages, claim, unlocked, select on profile', () => {
  const w = boot();
  w.sendCmd('rpg badge list 1');
  assert(/01/.test(w.lastMsg()) && /10/.test(w.lastMsg()));
  w.clickBtn('Next badge page');
  assert(/11/.test(w.lastMsg()) && /20/.test(w.lastMsg()));
  w.clickBtn('Next badge page');
  assert(/21/.test(w.lastMsg()) && /28/.test(w.lastMsg()));

  w.sendCmd('admin set level 25');
  w.sendCmd('rpg badge claim 01');
  assert(/claimed/i.test(w.lastMsg()));
  w.sendCmd('rpg badge unlocked');
  assert(/01/.test(w.lastMsg()));
  w.sendCmd('rpg badge select 01');
  assert(/Equipped badge/i.test(w.lastMsg()));
  w.sendCmd('rpg p');
  assert(/cool1badge/.test(w.lastRow().innerHTML), 'Equipped badge 01 emoji (:cool1badge:) must appear on profile');
  assert.deepStrictEqual(w.errs, [], 'Zero JS runtime errors');
});

// 12. Live v14 Titles (209 live IDs) & Achievements (225 live across 6 categories)
test('v14 Titles (209) & Achievements (225 across 6 categories)', () => {
  const w = boot();
  w.sendCmd('rpg titles 1');
  assert(/Achievement beginner/.test(w.lastMsg()) && /209/.test(w.lastMsg()));
  w.sendCmd('rpg title use 1');
  assert(/Achievement beginner/.test(w.lastMsg()));
  w.sendCmd('rpg p');
  assert(/Achievement beginner/.test(w.lastMsg()));

  w.sendCmd('rpg ach');
  const achSum = w.lastMsg();
  assert(/Progress/i.test(achSum) && /Dungeons/i.test(achSum) && /Working/i.test(achSum) && /Events/i.test(achSum) && /Multiplayer/i.test(achSum) && /Misc/i.test(achSum));
  assert(/225/.test(achSum));

  w.sendCmd('rpg ach progress');
  assert(/Achievements — Progress/i.test(w.lastMsg()) && /Title #/.test(w.lastMsg()));
  assert.deepStrictEqual(w.errs, [], 'Zero JS runtime errors');
});

// 13. Live v14 Trade across all 15 Areas
test('v14 Trade: all 15 area rates + dynamic trade list + trade A all', () => {
  const w = boot();
  w.sendCmd('rpg trade areas 1');
  assert(/Area 1/i.test(w.lastMsg()) && /Area 5/i.test(w.lastMsg()));
  w.sendCmd('rpg trade areas 3');
  assert(/Area 11/i.test(w.lastMsg()) && /Area 15/i.test(w.lastMsg()));

  w.sendCmd('admin give normie fish 10');
  w.sendCmd('rpg trade list');
  assert(/ID: A/.test(w.lastMsg()) && /ID: B/.test(w.lastMsg()));
  w.sendCmd('rpg trd A all');
  assert(/wooden log/.test(w.lastMsg()) && w.EpicRpgEngine.getState().inv['wooden log'] >= 10);

  w.sendCmd('admin set area 6');
  w.sendCmd('rpg trade list');
  assert(/ID: F/.test(w.lastMsg()));
  assert.deepStrictEqual(w.errs, [], 'Zero JS runtime errors');
});

// 14. Live v14 Professions: stats, Lv 5/25/50/100 Claim rewards, ascend
test('v14 Professions: stats, Lv 5 reward Claim button, ascend', () => {
  const w = boot();
  w.sendCmd('admin set prof worker 5');
  w.sendCmd('rpg pr stats');
  assert(/Worker: Level 5/i.test(w.lastMsg()) && /Crafter:/i.test(w.lastMsg()) && /Merchant:/i.test(w.lastMsg()));

  w.sendCmd('rpg pr rew');
  assert(/PROFESSION REWARDS/i.test(w.lastMsg()) || /Professions rewards/i.test(w.lastMsg()));
  const prevEc = w.EpicRpgEngine.getState().epicCoins;
  w.clickBtn('Claim');
  assert(/claimed/i.test(w.lastMsg()));
  assert(w.EpicRpgEngine.getState().epicCoins > prevEc, 'Claiming Lv 5 reward must award EPIC coins');

  w.sendCmd('admin set prof worker 100');
  w.sendCmd('rpg pr ascend worker');
  assert(/ascend/i.test(w.lastMsg()));
  assert.deepStrictEqual(w.errs, [], 'Zero JS runtime errors');
});

// 15. Live v14 Horse: 8 types, Tier Boosts, Feed rename, Training confirm, Breeding
test('v14 Horse: 8 types, Tier Boosts, feed rename, training confirm, breeding', () => {
  const w = boot();
  w.sendCmd('admin cd off');
  w.sendCmd('admin set coins 50000');
  w.sendCmd('rpg b bh');
  w.sendCmd('admin set horse 5');
  w.sendCmd('admin set horsetype GOLDEN');
  w.sendCmd('rpg ho stats');
  assert(/GOLDEN/.test(w.lastMsg()) && /Tier Boosts/i.test(w.lastMsg()));

  w.sendCmd('admin give carrot 2');
  const prevName = w.EpicRpgEngine.getState().horse.name;
  w.sendCmd('rpg ho feed');
  assert(w.EpicRpgEngine.getState().horse.name !== prevName, 'Horse feed must change name');
  assert(/carrot/.test(w.lastMsg()));

  w.sendCmd('rpg ho tr');
  assert(/train/i.test(w.lastMsg()));
  w.clickBtn('yes');
  assert(/reached.*Level 2/i.test(w.lastMsg()));

  w.sendCmd('admin give horse token 1');
  w.sendCmd('rpg hb');
  assert(/Horse [Bb]reeding/.test(w.lastMsg()));
  assert.deepStrictEqual(w.errs, [], 'Zero JS runtime errors');
});

// 16. Live v14 Alchemy, EPIC Shop, Ultraining Shop & Bank XP bonus
test('v14 Alchemy, EPIC Shop, Ultraining Shop & Bank XP bonus', () => {
  const w = boot();
  w.sendCmd('admin set area 7');
  w.sendCmd('admin give flask 2');
  w.sendCmd('admin give banana 5');
  w.sendCmd('rpg alchemy banana potion');
  assert(/banana potion/.test(w.lastMsg()) && w.EpicRpgEngine.getState().pots.banana > Date.now());

  w.sendCmd('admin set epiccoins 50');
  w.sendCmd('rpg eshop');
  assert(/EPIC SHOP/i.test(w.lastMsg()) && /bank account/i.test(w.lastMsg()));
  w.sendCmd('rpg eshop buy bank account');
  assert(w.EpicRpgEngine.getState().bank.unlocked === true);

  w.sendCmd('admin set coins 50000');
  w.sendCmd('rpg dep 10000');
  assert.strictEqual(w.EpicRpgEngine.getState().bank.coins, 10000);
  assert(w.EpicRpgEngine.bankXpBonus() > 0, 'Bank deposit must grant XP bonus');
  w.sendCmd('rpg wd 2500');
  assert.strictEqual(w.EpicRpgEngine.getState().bank.coins, 7500);
  w.sendCmd('rpg bank');
  assert(/7,500/.test(w.lastMsg()));
  w.sendCmd('rpg p');
  assert(/Bank:/i.test(w.lastMsg()));

  w.sendCmd('admin set coolrency 500');
  w.sendCmd('rpg ut shop');
  assert(/Coolrency: 500/.test(w.lastMsg()) && /EPIC berry/.test(w.lastMsg()));
  w.sendCmd('rpg ut buy epic berry');
  assert(/EPIC berry/i.test(w.lastMsg()));
  assert.deepStrictEqual(w.errs, [], 'Zero JS runtime errors');
});

// 17. Legacy v2/v3 Save Migration
test('v14 Migration: legacy save with old pet schema migrates cleanly', () => {
  const w = boot();
  const legacy = JSON.stringify({
    level: 12, xp: 100, coins: 9999, area: 3, maxA: 3, tt: 1,
    pets: [{ type: 'DRAGON', tier: 2, skill: 'FIGHTER' }],
    horse: { owned: true, tier: 4, level: 25, type: 'MAGIC' }
  });
  w.sendCmd('admin import ' + legacy);
  const st = w.EpicRpgEngine.getState();
  assert.strictEqual(st.level, 12);
  assert.strictEqual(st.coins, 9999);
  assert.strictEqual(st.pets[0].id, 'A');
  assert.strictEqual(st.pets[0].type, 'Dragon');
  assert(Array.isArray(st.pets[0].skills) && st.pets[0].skills[0].name === 'FIGHTER');
  assert(st.bank && typeof st.bank.coins === 'number');
  w.sendCmd('rpg pet');
  assert(/ID: A/.test(w.lastMsg()) && /Dragon/.test(w.lastMsg()));
  assert.deepStrictEqual(w.errs, [], 'Zero JS runtime errors');
});

// 18. v15 Bug #1 & #2: FIGHTER pet schema in D1 + training diamond prompt fix
test('v15 Bug #1 & #2: FIGHTER pet drops dragon essence in D1 & training diamond prompt uses no', () => {
  const w = boot();
  w.sendCmd('admin cd off');
  w.sendCmd('admin set at 500');
  w.sendCmd('admin set def 500');
  w.sendCmd('admin give dungeon key 1');
  const st = w.EpicRpgEngine.getState();
  st.pets = [{ id: 'A', type: 'Dragon', tier: 10, status: 'idle', skills: [{ name: 'FIGHTER', rank: 'F' }] }];
  w.sendCmd('rpg dungeon 2p');
  w.clickBtn('BITE');
  assert(/CLEARED/.test(w.lastMsg()), 'Expected D1 victory');
  assert((st.inv['dragon essence'] || 0) >= 1, 'FIGHTER pet in new skills[] schema must drop dragon essence');

  // Bug #2: verify training prompt works with plain text & clover diamond question expects no
  let foundCloverDiamond = false;
  for (let i = 0; i < 80 && !foundCloverDiamond; i++) {
    w.sendCmd('rpg tr');
    const txt = w.lastMsg();
    if (/Is this a DIAMOND\?/.test(txt) && !/💎/.test(txt)) {
      foundCloverDiamond = true;
      w.sendCmd('no');
      assert(/Well done/i.test(w.lastMsg()), 'Answering "no" to clover diamond prompt must succeed');
    } else if (/💎.*Is this a DIAMOND\?/.test(txt)) {
      w.sendCmd('yes');
    } else {
      const btn = w.lastBtns()[0];
      if (btn) btn.click();
    }
  }
  assert(foundCloverDiamond, 'Should encounter clover Is this a DIAMOND? prompt');
  assert.deepStrictEqual(w.errs, [], 'Zero JS runtime errors');
});

// 19. v15 Bug #3 & #4: Lootboxes (omega/godly/all), consumables, craft/dismantle/buy all, Merchant sell boost
test('v15 Bug #3 & #4: omega/godly lootboxes, consumables, craft/dismantle/buy all, Merchant boost', () => {
  const w = boot();
  w.sendCmd('admin cd off');
  w.sendCmd('admin set coins 500000');
  w.sendCmd('admin set area 10');
  w.sendCmd('admin give omega lootbox 2');
  w.sendCmd('admin give godly lootbox 1');
  w.sendCmd('rpg open omega lootbox 2');
  assert(/OMEGA lootbox/i.test(w.lastMsg()));
  w.sendCmd('rpg open godly lootbox');
  assert(/GODLY lootbox/i.test(w.lastMsg()));

  // Consumables: sleepet potion, time capsule, arena cookie all, life boost a
  w.sendCmd('admin give sleepet potion 1');
  w.sendCmd('admin give time capsule 1');
  w.sendCmd('admin give arena cookie 3');
  w.sendCmd('admin give life boost a 1');
  w.sendCmd('rpg use sleepet potion');
  assert(/sleepet potion/i.test(w.lastMsg()));
  w.sendCmd('rpg use time capsule');
  assert(/time capsule/i.test(w.lastMsg()));
  const cookiesBefore = w.EpicRpgEngine.getState().inv['arena cookie'] || 0;
  assert(cookiesBefore >= 3, 'Should have at least 3 arena cookies');
  w.sendCmd('rpg use arena cookie all');
  assert(new RegExp(cookiesBefore + '.*arena cookie', 'i').test(w.lastMsg()), 'use arena cookie all must consume all cookies');
  assert.strictEqual(w.EpicRpgEngine.getState().inv['arena cookie'] || 0, 0);
  const hpBefore = w.EpicRpgEngine.getState().hp;
  w.sendCmd('rpg use life boost a');
  assert(/life boost a/i.test(w.lastMsg()) && w.EpicRpgEngine.getState().hp >= hpBefore);

  // buy all, craft all, dismantle all
  w.sendCmd('rpg buy life potion 5');
  assert((w.EpicRpgEngine.getState().inv['life potion'] || 0) >= 5);
  w.sendCmd('admin give wooden log 100');
  w.sendCmd('rpg craft epic log all');
  assert((w.EpicRpgEngine.getState().inv['EPIC log'] || 0) >= 4);
  w.sendCmd('rpg dismantle epic log all');
  assert((w.EpicRpgEngine.getState().inv['EPIC log'] || 0) === 0 && (w.EpicRpgEngine.getState().inv['wooden log'] || 0) >= 80);

  // Merchant sell boost
  const st = w.EpicRpgEngine.getState();
  st.prof.merchant.lv = 0;
  w.sendCmd('admin give wooden log 10');
  const c0 = st.coins;
  w.sendCmd('rpg sell wooden log 10');
  const gain0 = st.coins - c0;
  st.prof.merchant.lv = 50; // +100%
  w.sendCmd('admin give wooden log 10');
  const c1 = st.coins;
  w.sendCmd('rpg sell wooden log 10');
  const gain1 = st.coins - c1;
  assert(gain1 > gain0, 'Merchant passive must boost sell payout');
  assert.deepStrictEqual(w.errs, [], 'Zero JS runtime errors');
});

// 20. v15 Bug #5 & #6: Time Travel persistence + Alchemy info/make/hpCost/pocket watch
test('v15 Bug #5 & #6: Time Travel preserves Bank & hardmodeUnlocked; Alchemy info/make/pocket watch', () => {
  const w = boot();
  w.sendCmd('admin cd off');
  w.sendCmd('admin set area 14');
  w.sendCmd('admin set maxA 14');
  w.sendCmd('admin set coins 50000');
  const st = w.EpicRpgEngine.getState();
  st.bank.unlocked = true;
  st.bank.coins = 12345;
  st.artifacts.push('void tome');
  // Unlock hardmode at Area 14
  w.sendCmd('rpg hunt h');
  assert.strictEqual(st.hardmodeUnlocked.hunt, true, 'Area 14 hunt h should persist hardmodeUnlocked.hunt');
  // Time Travel! (immediate execution + TT Score reward buttons)
  w.sendCmd('rpg time travel');
  assert.strictEqual(st.tt, 1);
  assert.strictEqual(st.coins, 0, 'Coins reset on TT');
  assert.strictEqual(st.bank.coins, 12345, 'Bank coins persist across TT');
  assert.strictEqual(st.hardmodeUnlocked.hunt, true, 'hardmodeUnlocked.hunt persists across TT');
  assert((st.voidState.voidice || 0) >= 1, 'void tome grants VOIDice on TT');
  assert(w.lastBtns().length >= 1, 'Time travel should show TT Score reward buttons');

  // Alchemy info & make & pocket watch 2x duration
  w.sendCmd('admin set area 7');
  w.sendCmd('rpg alchemy info banana');
  assert(/banana potion/i.test(w.lastMsg()));
  w.sendCmd('admin give flask 2');
  w.sendCmd('admin give banana 5');
  w.sendCmd('rpg alchemy make banana');
  assert(/banana potion/i.test(w.lastMsg()));
  const dur1 = st.pots.banana - Date.now();
  st.artifacts.push('pocket watch');
  w.sendCmd('admin give flask 2');
  w.sendCmd('admin give banana 5');
  w.sendCmd('rpg alchemy make banana');
  const dur2 = st.pots.banana - Date.now();
  assert(dur2 > dur1 * 1.5, 'pocket watch must double potion duration');
  assert.deepStrictEqual(w.errs, [], 'Zero JS runtime errors');
});

// 21. v15 Bug #7 & #8: Text-input replies + all 28 badges & expanded achievements
test('v15 Bug #7 & #8: plain-text replies (blackjack/marry/quest) + badges 23-27 + achievements', () => {
  const w = boot();
  w.sendCmd('admin cd off');
  w.sendCmd('admin set coins 50000');
  w.sendCmd('admin set area 5');
  // Blackjack plain text stay
  w.sendCmd('rpg bj 500');
  w.sendCmd('stay');
  assert(/Dealer|WIN|LOSE|DRAW/i.test(w.lastMsg()), 'Plain text "stay" must resolve blackjack');
  // Quest plain text yes
  w.sendCmd('rpg q');
  w.sendCmd('yes');
  assert(/accepted/i.test(w.lastMsg()), 'Plain text "yes" must accept quest');
  // Marry plain text yes
  w.sendCmd('rpg marry @Partner');
  w.sendCmd('yes');
  assert(w.EpicRpgEngine.getState().married === true, 'Plain text "yes" must accept marriage');

  // Check Badges 23-28 claimable offline by ID
  const st = w.EpicRpgEngine.getState();
  st.stats.works = 15;
  st.voidState.unsealed = [16];
  st.artifacts.push('shiny pickaxe', 'golden pan');
  st.guild = { name: 'Test', level: 2, raidWins: 3, members: ['Hero'], stealth: 10, energy: 10, rings: 0 };
  st.purrency = 150;
  for (const bid of ['23', '24', '25', '26', '27', '28']) {
    w.sendCmd('rpg badge claim ' + bid);
    assert(/badge successfully claimed/i.test(w.lastMsg()), 'Should claim badge ' + bid + ': ' + w.lastMsg());
  }
  assert(st.badges.unlocked.length >= 6, 'Should claim newly eligible badges 23-28');

  // Check Achievements route & subtabs
  w.sendCmd('rpg code EPICRPG');
  w.sendCmd('rpg achievements summary');
  assert(/ACHIEVEMENTS/i.test(w.lastMsg()));
  w.sendCmd('rpg achievements progress');
  assert(/Start playing/i.test(w.lastMsg()));
  assert.deepStrictEqual(w.errs, [], 'Zero JS runtime errors');
});

// 22. v15 Section C: Artifacts + Ultraining Combat
test('v15 Section C: Artifacts list/craft (+10% top hat trade) & Ultraining combat -> Coolrency', () => {
  const w = boot();
  w.sendCmd('admin cd off');
  w.sendCmd('admin set area 10');
  w.sendCmd('admin set level 30');
  w.sendCmd('rpg artifacts');
  assert(/artifacts/i.test(w.lastMsg()) && /top hat/i.test(w.lastMsg()));
  // Craft top hat (live cost: 100 wooden log, 50 apple, 5 ruby)
  w.sendCmd('admin give wooden log 100');
  w.sendCmd('admin give apple 50');
  w.sendCmd('admin give ruby 5');
  w.sendCmd('rpg craft top hat');
  assert(w.EpicRpgEngine.getState().artifacts.includes('top hat'), 'Must craft top hat artifact');
  assert(/top hat/i.test(w.lastMsg()));

  // Ultraining combat
  const st = w.EpicRpgEngine.getState();
  const coolBefore = st.coolrency || 0;
  w.sendCmd('rpg ut start');
  assert(/ULTRAINING/i.test(w.lastMsg()) && /EPIC NPC/i.test(w.lastMsg()));
  w.sendCmd('attack');
  w.sendCmd('block');
  w.sendCmd('collect');
  assert((st.coolrency || 0) > coolBefore, 'Collecting Ultraining must grant Coolrency');
  w.sendCmd('rpg ut progress');
  assert(/ULTRAINING PROGRESS/i.test(w.lastMsg()));
  assert.deepStrictEqual(w.errs, [], 'Zero JS runtime errors');
});

// 23. v15 Section C: Arena, Miniboss, Multidice, Lottery, Divorce, Donate, Give
test('v15 Section C: Arena, Big Arena, Miniboss, Minintboss, Multidice, Lottery, Divorce, Donate, Give', () => {
  const w = boot();
  w.sendCmd('admin cd off');
  w.sendCmd('admin set coins 200000');
  w.sendCmd('admin set area 5');
  w.sendCmd('admin set level 20');
  w.sendCmd('rpg arena');
  assert(/ARENA/i.test(w.lastMsg()));
  w.sendCmd('rpg big arena');
  assert(/BIG ARENA/i.test(w.lastMsg()));
  w.sendCmd('rpg miniboss');
  assert(/MINIBOSS/i.test(w.lastMsg()));
  w.sendCmd('rpg minintboss');
  assert(/MININTBOSS/i.test(w.lastMsg()));
  w.sendCmd('rpg multidice 1000');
  assert(/MULTIDICE/i.test(w.lastMsg()));
  w.sendCmd('rpg big dice 1000');
  assert(/BIG DICE/i.test(w.lastMsg()));
  w.sendCmd('rpg lottery 2');
  assert(/LOTTERY/i.test(w.lastMsg()));
  w.sendCmd('rpg donate');
  assert(/DONATE/i.test(w.lastMsg()));
  w.sendCmd('rpg give @Friend 500');
  assert(/500/.test(w.lastMsg()));
  w.sendCmd('rpg marry @Partner');
  w.sendCmd('yes');
  w.sendCmd('rpg divorce');
  assert(w.EpicRpgEngine.getState().married === false, 'Divorce must clear married flag');
  assert.deepStrictEqual(w.errs, [], 'Zero JS runtime errors');
});

// 24. v15 Section C: Guild System (16 commands)
test('v15 Section C: Guild create, info, stats, list, invite, kick, upgrade, raid, shop, buy, tasks, ranking', () => {
  const w = boot();
  w.sendCmd('admin cd off');
  w.sendCmd('admin set coins 500000');
  w.sendCmd('admin set level 25');
  w.sendCmd('rpg guild create DragonSlayers');
  assert(/DragonSlayers/.test(w.lastMsg()));
  w.sendCmd('rpg guild info');
  assert(/DragonSlayers/.test(w.lastMsg()));
  w.sendCmd('rpg guild stats');
  assert(/STEALTH|ENERGY/i.test(w.lastMsg()));
  w.sendCmd('rpg guild list');
  assert(/Members/i.test(w.lastMsg()));
  w.sendCmd('rpg guild invite @Alice');
  assert(/Alice/.test(w.lastMsg()));
  w.sendCmd('rpg guild upgrade');
  assert(/ENERGY|UPGRADE/i.test(w.lastMsg()));
  w.sendCmd('rpg guild raid');
  assert(/GUILD RAID/i.test(w.lastMsg()));
  w.sendCmd('rpg guild shop');
  assert(/GUILD SHOP/i.test(w.lastMsg()));
  w.sendCmd('rpg guild tasks');
  assert(/TASKS/i.test(w.lastMsg()));
  w.sendCmd('rpg guild ranking');
  assert(/RANKING/i.test(w.lastMsg()));
  w.sendCmd('rpg guild kick @Alice');
  assert(/kicked|removed/i.test(w.lastMsg()));
  assert.deepStrictEqual(w.errs, [], 'Zero JS runtime errors');
});

// 25. v15 Section C: VOID Areas 16-20 & 6 VOID commands
test('v15 Section C: VOID info, areas, debuffs, contribute, unseal 16, travel A16, void dungeon', () => {
  const w = boot();
  w.sendCmd('admin cd off');
  w.sendCmd('admin set level 80');
  w.sendCmd('admin set area 15');
  w.sendCmd('admin set maxA 15');
  w.sendCmd('admin set tt 25');
  w.sendCmd('admin give dark energy 100');
  w.sendCmd('rpg void info');
  assert(/VOID/i.test(w.lastMsg()));
  w.sendCmd('rpg void areas');
  assert(/Area 16|Area 20/i.test(w.lastMsg()));
  w.sendCmd('rpg void debuffs');
  assert(/DEBUFF/i.test(w.lastMsg()));
  w.sendCmd('rpg void contribute 10');
  assert(/contributed/i.test(w.lastMsg()));
  w.sendCmd('rpg void unseal 16');
  assert(/16/.test(w.lastMsg()));
  w.sendCmd('rpg area 16');
  assert.strictEqual(w.EpicRpgEngine.getState().area, 16, 'Must travel to unsealed VOID Area 16');
  w.sendCmd('rpg hunt');
  assert(/Area 16|VOID|dark energy|found and killed/i.test(w.lastMsg()));
  w.sendCmd('rpg void dungeon');
  assert(/VOID DUNGEON/i.test(w.lastMsg()));
  assert.deepStrictEqual(w.errs, [], 'Zero JS runtime errors');
});

// 26. v15 Section C: Returning Event, Christmas Event & Misc Utility Commands
test('v15 Section C: Returning Event, Christmas Event, World Boost, Code, Equipment, Eat, Progress, Stats, Top, BG, Config', () => {
  const w = boot();
  w.sendCmd('admin cd off');
  w.sendCmd('admin set coins 100000');
  w.sendCmd('admin set area 5');
  w.sendCmd('admin set tt 1');
  w.sendCmd('admin events on');

  // Returning event (when explicitly enabled)
  w.sendCmd('rpg returning info');
  assert(/RETURNING/i.test(w.lastMsg()));
  w.sendCmd('rpg returning superdaily');
  assert(/SUPERDAILY|returning coin/i.test(w.lastMsg()));
  w.sendCmd('rpg returning shop');
  assert(/Returning Player Shop/i.test(w.lastMsg()));
  w.sendCmd('rpg returning quest');
  assert(/RETURNING QUEST/i.test(w.lastMsg()));

  // Christmas event
  w.sendCmd('rpg xmas info');
  assert(/CHRISTMAS/i.test(w.lastMsg()));
  w.sendCmd('rpg xmas calendar');
  assert(/CALENDAR/i.test(w.lastMsg()));
  w.sendCmd('rpg xmas chimney');
  assert(/CHIMNEY/i.test(w.lastMsg()));
  w.sendCmd('rpg xmas shop');
  assert(/Christmas Event Shop/i.test(w.lastMsg()));
  w.sendCmd('admin give gingerbread 20');
  w.sendCmd('rpg xmas buy candy cane');
  assert(/candy cane/i.test(w.lastMsg()));
  w.sendCmd('rpg xmas use candy cane');
  assert(/candy cane/i.test(w.lastMsg()));
  w.sendCmd('rpg xmas tree');
  assert(/TREE/i.test(w.lastMsg()));
  w.sendCmd('rpg xmas dungeon');
  assert(/CHRISTMAS DUNGEON|KRAMPUS|SANTA/i.test(w.lastMsg()));

  // Misc commands
  w.sendCmd('rpg equipment');
  assert(/EQUIPMENT/i.test(w.lastMsg()));
  w.sendCmd('admin give apple 5');
  w.sendCmd('rpg eat apple');
  assert(/apple/i.test(w.lastMsg()));
  w.sendCmd('rpg progress');
  assert(/PROGRESS/i.test(w.lastMsg()));
  w.sendCmd('rpg stats');
  assert(/STATISTICS|STATS/i.test(w.lastMsg()));
  w.sendCmd('rpg top');
  assert(/LEADERBOARD|TOP/i.test(w.lastMsg()));
  w.sendCmd('rpg bg');
  assert(/BACKGROUND/i.test(w.lastMsg()));
  w.sendCmd('rpg world boost xp');
  assert(/WORLD BOOST/i.test(w.lastMsg()));
  w.sendCmd('rpg epic npc');
  assert(/EPIC NPC/i.test(w.lastMsg()));
  w.sendCmd('rpg epic quest');
  assert(/EPIC QUEST/i.test(w.lastMsg()));
  w.sendCmd('rpg config update');
  assert(/CONFIG/i.test(w.lastMsg()));
  w.sendCmd('rpg info');
  assert(/EPIC RPG/i.test(w.lastMsg()));
  w.sendCmd('rpg coins');
  assert(/coins/i.test(w.lastMsg()));
  w.sendCmd('rpg life');
  assert(/HP|LIFE/i.test(w.lastMsg()));
  assert.deepStrictEqual(w.errs, [], 'Zero JS runtime errors');
});

// 27. v16: /card hand 3-turn poker game + deck box Artifact x2.5 multiplier (14/14 artifacts active)
test('v16: /card hand 3-turn swap game, evalPokerHand & deck box x2.5 multiplier', () => {
  const w = boot();
  const E = w.EpicRpgEngine;
  assert.strictEqual(E.evalPokerHand([{r:'A',s:':spades:'},{r:'K',s:':spades:'},{r:'Q',s:':spades:'},{r:'J',s:':spades:'},{r:'10',s:':spades:'}]).name, 'Straight Flush');
  assert.strictEqual(E.evalPokerHand([{r:'9',s:':spades:'},{r:'9',s:':hearts:'},{r:'9',s:':diamonds:'},{r:'9',s:':clubs:'},{r:'2',s:':spades:'}]).name, 'Four of a Kind');
  assert.strictEqual(E.evalPokerHand([{r:'K',s:':spades:'},{r:'K',s:':hearts:'},{r:'K',s:':diamonds:'},{r:'5',s:':clubs:'},{r:'5',s:':spades:'}]).name, 'Full House');

  w.sendCmd('admin cd off');
  w.sendCmd('rpg card hand');
  assert(/card hand/.test(w.lastMsg()) && /Turn 1\/3/.test(w.lastMsg()));
  w.clickBtn('Swap #1');
  assert(/Turn 2\/3/.test(w.lastMsg()));
  w.sendCmd('pass');
  assert(/Turn 3\/3/.test(w.lastMsg()));
  w.clickBtn('Collect now');
  assert(/Rewards claimed/.test(w.lastMsg()) && /time cookie/.test(w.lastMsg()));
  const st = E.getState();
  assert((st.inv['time cookie'] || 0) >= 1 && (st.inv['guild ring'] || 0) >= 2, 'Must award time cookie & guild ring');

  // Equip deck box -> x2.5 indicator & multiplier
  st.artifacts.push('deck box');
  w.sendCmd('rpg chd');
  assert(/Deck Box/.test(w.lastMsg()), 'deck box must boost card hand rewards');
  w.sendCmd('collect');
  assert(/Deck Box ×2\.5/.test(w.lastMsg()));
  assert.deepStrictEqual(w.errs, [], 'Zero JS runtime errors');
});

// 28. v16: Live embed alignments (Profile artifacts row, Inventory 3-col order, CD, Boosts, Bank x2 drops, Lootboxer passive, Artifacts)
test('v16: Live embeds (Profile artifacts, Inventory 3-col live sort, CD, Boosts, Bank x2 drops, Lootboxer, Artifacts)', () => {
  const w = boot();
  const E = w.EpicRpgEngine;
  const st = E.getState();
  st.artifacts.push('top hat', 'coin ring');
  st.bank.unlocked = true;
  st.bank.coins = 500000;
  w.sendCmd('admin give wooden log 10');
  w.sendCmd('admin give normie fish 5');
  w.sendCmd('admin give life potion 3');
  w.sendCmd('admin give candy cane 2');
  w.sendCmd('admin give wolf skin 4');

  // Profile shows owned artifact emojis & upgraded bank icon
  w.sendCmd('rpg p');
  assert(/tophat/.test(w.lastRow().innerHTML) && /coinring/.test(w.lastRow().innerHTML), 'Profile must render owned artifact emojis');
  assert(/epicrpgbankupgraded/.test(w.lastRow().innerHTML), 'Profile must render upgraded bank emoji with coin ring');

  // Inventory uses exact live 3-col order: normie fish BEFORE wooden log, Christmas event & More items
  w.sendCmd('rpg i');
  const invTxt = w.lastMsg();
  assert(invTxt.indexOf('normie fish') < invTxt.indexOf('wooden log'), 'Inventory Items must follow live fish->log order, not alphabetical');
  assert(/Consumables/.test(invTxt) && /More items/.test(invTxt) && !/Christmas event/.test(invTxt), 'Core inventory hides Christmas event when seasonal events are OFF');
  assert(w.lastRow().querySelectorAll('.f.i3').length >= 3, 'Inventory must render 3-column inline fields');

  // CD includes card hand, quest | epic quest, arena, dungeon | miniboss (no Christmas chimney when events OFF)
  w.sendCmd('rpg cd');
  const cdTxt = w.lastMsg();
  assert(!/Christmas chimney cooldown/.test(cdTxt) && /card hand/.test(cdTxt) && /quest \| epic quest/.test(cdTxt) && /dungeon \| miniboss/.test(cdTxt));

  // Boosts shows Active items + Active boosts
  w.sendCmd('admin potion banana');
  w.sendCmd('rpg boosts');
  const bTxt = w.lastMsg();
  assert(/Active items/.test(bTxt) && /Active boosts/.test(bTxt) && /Cooldown reduction/.test(bTxt));

  // Bank shows x2 drop chance & Lootboxer passive reduces horse train cost and boosts bank bonus
  w.sendCmd('rpg bank');
  assert(/chance of x2 drops/.test(w.lastMsg()) && E.bankDoubleDropChance() > 0);
  w.sendCmd('admin set horse 3');
  const costLv1 = E.horseTrainCost();
  const bankLv1 = E.bankXpBonus();
  w.sendCmd('admin set prof lootboxer 25');
  assert(E.horseTrainCost() < costLv1, 'Lootboxer level must reduce horse training cost');
  assert(E.bankXpBonus() > bankLv1, 'Lootboxer level must buff bank XP bonus');

  // Artifacts embed uses live checkmark/cross format
  w.sendCmd('rpg artifacts');
  assert(/✅/.test(w.lastMsg()) && /❎/.test(w.lastMsg()) && /recipes artifacts/.test(w.lastMsg()));
  assert.deepStrictEqual(w.errs, [], 'Zero JS runtime errors');
});

// 29. v16: Guild live embed (/20, Progress/Stats inline, shared 2h raid/upgrade cd, Duel bonus) & Lottery live embed
test('v16: Guild live embed (/20, shared raid/upgrade cd, Duel bonus) & Lottery live winner embed', () => {
  const w = boot();
  w.sendCmd('admin set coins 500000');
  w.sendCmd('rpg guild create Valkyries');
  w.sendCmd('rpg g info');
  const gTxt = w.lastMsg();
  assert(/VALKYRIES/.test(gTxt) && /Progress/.test(gTxt) && /Stats/.test(gTxt) && /\/20/.test(gTxt) && /Duel bonus/.test(gTxt));

  // Shared 2h cooldown between guild raid and guild upgrade when cd is ON
  w.sendCmd('rpg g raid');
  assert(/GUILD RAID/.test(w.lastMsg()));
  w.sendCmd('rpg g upgrade');
  assert(/already raided or upgraded/i.test(w.lastMsg()), 'Guild upgrade must share 2h cooldown with guild raid');

  // Duel bonus applied in duel
  w.sendCmd('admin cd off');
  w.sendCmd('rpg du Rival');
  w.lastBtns()[0].click();
  assert(/Guild Duel bonus/.test(w.lastMsg()), 'Duel must apply Guild Duel bonus');

  // Lottery draw live format
  w.sendCmd('admin give lottery ticket 5');
  w.sendCmd('rpg lottery enter 3');
  w.sendCmd('rpg lottery draw');
  assert(/LOTTERY WINNER/.test(w.lastMsg()) && /Total players:/.test(w.lastMsg()));
  assert.deepStrictEqual(w.errs, [], 'Zero JS runtime errors');
});

// 30. v16: VOID Areas 16-20 debuffs (A16 VOID AURA, A18 enchant flicker, A19 horse 0%, A20 interactive VOID Dungeon boss)
test('v16: VOID Areas 16-20 active debuffs & interactive VOID Dungeon boss combat', () => {
  const w = boot();
  const E = w.EpicRpgEngine;
  const st = E.getState();
  st.voidState.unsealed = [16, 17, 18, 19, 20];
  st.horse = { owned: true, tier: 5, level: 20, type: 'STRONG', name: 'Roach', epicness: 5, fails: 0 };
  w.sendCmd('admin set coins 50000');
  w.sendCmd('rpg buy basic sword');
  st.sword = { name: 'dragon sword', at: 100, emoji: 'dragonsword' };
  st.swordEnchant = { name: 'EPIC', pct: 40 };

  // Area 16 verbatim VOID AURA
  w.sendCmd('rpg area 16');
  assert(/VOID AURA/.test(w.lastMsg()));

  // Area 18 enchant flicker cuts enchant bonus by 50% (140 -> 120)
  const atA16 = E.AT();
  w.sendCmd('rpg area 18');
  const atA18 = E.AT();
  assert(atA18 < atA16, `Area 18 enchant flicker must reduce AT (${atA18} < ${atA16})`);

  // Area 19 horse unusable (horseBoostPct === 0)
  w.sendCmd('rpg area 19');
  assert.strictEqual(E.horseBoostPct(), 0, 'Area 19 Zero Gravity must disable horse boost');

  // Area 20 interactive VOID Dungeon boss combat
  w.sendCmd('admin set at 5000');
  w.sendCmd('admin set def 5000');
  w.sendCmd('rpg area 20');
  w.sendCmd('rpg void dungeon');
  assert(/THE VOID EMPEROR/.test(w.lastMsg()));
  for (let i = 0; i < 15 && !/VOID DUNGEON CLEARED/.test(w.lastMsg()); i++) {
    w.sendCmd('strike');
  }
  assert(/VOID DUNGEON CLEARED/.test(w.lastMsg()) && st.voidState.bossCleared === true);
  assert.deepStrictEqual(w.errs, [], 'Zero JS runtime errors');
});

// 31. v16: Xmas 14 live recipes, Candy Dragon interactive dungeon, Xmas tasks, Returning 7-day superdaily
test('v16: Xmas 14 live recipes, Candy Dragon boss fight, Xmas tasks & Returning 7-day superdaily (when enabled)', () => {
  const w = boot();
  w.sendCmd('admin cd off');
  w.sendCmd('admin events on');
  w.sendCmd('admin set at 500');

  // Xmas shop 2 sections + 14 live recipes + craft EPIC present & santa sword
  w.sendCmd('rpg xmas shop');
  assert(/Snowflake shop/.test(w.lastMsg()) && /Gingerbread shop/.test(w.lastMsg()));
  w.sendCmd('rpg xmas recipes');
  assert(/Christmas tree/.test(w.lastMsg()) && /Presents/.test(w.lastMsg()) && /santa sword/.test(w.lastMsg()));
  w.sendCmd('admin give present 5');
  w.sendCmd('admin give snowball 2');
  w.sendCmd('rpg xmas craft EPIC present');
  assert(/Crafted 1.*EPIC present/i.test(w.lastMsg()));
  assert.strictEqual(w.EpicRpgEngine.getState().inv['EPIC present'], 1);

  // Xmas tasks (Daily + Weekly) auto-claims task #3 Haha funi
  w.sendCmd('rpg xmas tasks');
  assert(/Daily tasks/.test(w.lastMsg()) && /Weekly tasks/.test(w.lastMsg()) && /Haha funi/.test(w.lastMsg()));

  // Candy Dragon interactive boss fight (FIGHT / SNOWBALL / BLOCK)
  w.sendCmd('rpg xmas dungeon');
  assert(/THE CANDY DRAGON/.test(w.lastMsg()) && /FIGHT/.test(w.lastMsg()) && /SNOWBALL/.test(w.lastMsg()) && /BLOCK/.test(w.lastMsg()));
  w.clickBtn('BLOCK');
  for (let i = 0; i < 15 && !/DEFEATED/.test(w.lastMsg()); i++) {
    w.sendCmd('fight');
  }
  assert(/THE CANDY DRAGON.*DEFEATED/i.test(w.lastMsg()));

  // Returning 7-day superdaily grants Day 1 OMEGA lootbox & Day 2 EDGY lootbox x5
  w.sendCmd('rpg ret sd');
  assert(/OMEGA lootbox/.test(w.lastMsg()) && /Day 1\/7/.test(w.lastMsg()));
  assert((w.EpicRpgEngine.getState().inv['omega lootbox'] || 0) >= 1);
  w.sendCmd('rpg ret sd');
  assert(/Day 2\/7/.test(w.lastMsg()) && (w.EpicRpgEngine.getState().inv['edgy lootbox'] || 0) >= 5);
  assert.deepStrictEqual(w.errs, [], 'Zero JS runtime errors');
});

// 32. v16: Expanded shorthand aliases, help live layout + help misc, and clean reset()
test('v16: Shorthand aliases (ba, mnb, bd, vo, al, prg, st, hst, help misc) & clean reset()', () => {
  const w = boot();
  w.sendCmd('admin cd off');
  w.sendCmd('admin set coins 50000');
  w.sendCmd('rpg ba');
  assert(/BIG ARENA/i.test(w.lastMsg()));
  w.sendCmd('rpg mnb');
  assert(/MININTBOSS/i.test(w.lastMsg()));
  w.sendCmd('rpg bd 100');
  assert(/BIG DICE/i.test(w.lastMsg()));
  w.sendCmd('rpg vo a');
  assert(/VOID AREAS/i.test(w.lastMsg()));
  w.sendCmd('rpg al i banana');
  assert(/banana potion/i.test(w.lastMsg()));
  w.sendCmd('rpg prg');
  assert(/progress/i.test(w.lastMsg()));
  w.sendCmd('rpg st');
  assert(/stats/i.test(w.lastMsg()));
  w.sendCmd('rpg help');
  assert(/Progress commands/.test(w.lastMsg()) && /help misc/.test(w.lastMsg()));
  w.sendCmd('rpg help misc');
  assert(/Misc & Endgame Commands/.test(w.lastMsg()));
  w.EpicRpgEngine.reset();
  assert.strictEqual(w.EpicRpgEngine.getState().coins, 0);
  assert.deepStrictEqual(w.errs, [], 'Zero JS runtime errors');
});

// 33. v17: 100% offline embedded base64 emojis (zero cdn.discordapp.com URLs) + real 52 card hand emojis
test('v17: 100% offline base64 emojis, zero external CDN image URLs, & real card hand icons', () => {
  const w = boot();
  w.sendCmd('admin cd off');
  w.sendCmd('admin give wooden log 10');
  w.sendCmd('admin give normie fish 10');
  w.sendCmd('rpg p');
  w.sendCmd('rpg i');
  w.sendCmd('rpg recipes');
  w.sendCmd('rpg daily');
  w.sendCmd('rpg badge list');
  w.sendCmd('rpg artifacts');
  w.sendCmd('rpg chd');
  w.sendCmd('rpg hunt');
  const imgs = Array.from(w.document.querySelectorAll('#log img'));
  assert(imgs.length >= 25, `Expected >=25 rendered offline emoji images, got ${imgs.length}`);
  for (const img of imgs) {
    const src = img.getAttribute('src') || '';
    assert(src.startsWith('data:image/'), `Expected offline data:image/ URI, got: ${src.slice(0, 60)}`);
    assert(!src.includes('cdn.discordapp.com'), 'Must never reference cdn.discordapp.com');
  }
  const html = w.document.getElementById('log').innerHTML;
  assert(!html.includes('cdn.discordapp.com'), 'Rendered log must contain zero cdn.discordapp.com URLs');
  assert.deepStrictEqual(w.errs, [], 'Zero JS runtime errors');
});

// 34. v18: Core-first mode (seasonal events OFF by default), live daily/weekly rewards, area overview, gear dismantle, core random events
test('v18: Seasonal events OFF by default, live daily/weekly rewards, area overview, gear dismantle & core random events', () => {
  const w = boot();
  w.sendCmd('admin cd off');

  // Seasonal events OFF by default
  assert.strictEqual(w.EpicRpgEngine.getState().config.eventsEnabled, false);
  w.sendCmd('rpg xmas');
  assert(/Disabled|turned OFF/i.test(w.lastMsg()));
  w.sendCmd('rpg returning');
  assert(/Disabled|turned OFF/i.test(w.lastMsg()));
  w.sendCmd('rpg help');
  assert(!/CHRISTMAS EVENT/.test(w.lastMsg()), 'Core help must not show CHRISTMAS EVENT when events are OFF');

  // Live daily & weekly rewards at Area 5
  w.sendCmd('admin set area 5');
  w.sendCmd('rpg daily');
  const dTxt = w.lastMsg();
  assert(/daily reward/i.test(dTxt) && /EPIC coin/.test(dTxt) && /flask/.test(dTxt) && /life potion/.test(dTxt));
  assert((w.EpicRpgEngine.getState().inv.flask || 0) >= 1 && w.EpicRpgEngine.getState().epicCoins >= 1);

  w.sendCmd('rpg weekly');
  const wTxt = w.lastMsg();
  assert(/weekly reward/i.test(wTxt) && /rare lootbox/.test(wTxt) && /flask/.test(wTxt) && /time cookie/.test(wTxt));
  assert((w.EpicRpgEngine.getState().inv['time cookie'] || 0) >= 1);

  // Area overview without argument
  w.sendCmd('rpg area');
  assert(/Current Area.*#5/.test(w.lastMsg()) && /Dungeon D5/.test(w.lastMsg()));

  // Gear dismantle (craft wooden sword, then fish sword, then dismantle wooden sword for 80% logs)
  w.sendCmd('admin set level 3');
  w.sendCmd('admin give EPIC log 10');
  w.sendCmd('admin give wooden log 30');
  w.sendCmd('admin give golden fish 25');
  w.sendCmd('rpg craft wooden sword');
  w.sendCmd('rpg craft fish sword');
  const beforeLogs = w.EpicRpgEngine.getState().inv['wooden log'] || 0;
  w.sendCmd('rpg dismantle wooden sword');
  assert(/dismantled.*wooden sword/i.test(w.lastMsg()));
  assert((w.EpicRpgEngine.getState().inv['wooden log'] || 0) > beforeLogs, 'Dismantling spare gear must refund 80% logs');

  // Core random chat event (EPIC TREE -> plain-text reply "chop")
  w.sendCmd('admin event tree');
  assert(/EPIC TREE/.test(w.lastMsg()));
  const prevEv = w.EpicRpgEngine.getState().stats.randomEvents || 0;
  w.sendCmd('chop');
  assert(/joined the random event/i.test(w.lastMsg()));
  assert.strictEqual(w.EpicRpgEngine.getState().stats.randomEvents, prevEv + 1);

  // Config toggle events on/off works
  w.sendCmd('rpg config update events on');
  assert.strictEqual(w.EpicRpgEngine.getState().config.eventsEnabled, true);
  w.sendCmd('rpg config update events off');
  assert.strictEqual(w.EpicRpgEngine.getState().config.eventsEnabled, false);
  assert.deepStrictEqual(w.errs, [], 'Zero JS runtime errors');
});

console.log(`\nSummary: ${pass} passed, ${fail} failed`);

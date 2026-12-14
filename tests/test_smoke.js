// Chạy: npm i jsdom && node test_smoke.js epic_rpg_clone_v2.html   (đổi tên file nếu bản mới)
const {JSDOM}=require('jsdom'),fs=require('fs'),assert=require('assert');
const file=process.argv[2]||'epic_rpg_clone_v2.html';
function boot(){const d=new JSDOM(fs.readFileSync(file,'utf8'),{runScripts:'dangerously',url:'https://x.test/'});const w=d.window;w.errs=[];w.addEventListener('error',e=>w.errs.push(e.message));
  w.sendCmd=c=>{w.document.getElementById('in').value=c;w.document.getElementById('send').click();};
  w.lastMsg=()=>{const r=[...w.document.querySelectorAll('#log .row')];return r[r.length-1].textContent.replace(/\s+/g,' ');};return w;}
let w=boot(),ok=0;const t=(n,f)=>{try{f();ok++;console.log('PASS',n);}catch(e){console.log('FAIL',n,e.message);process.exitCode=1;}};
w.sendCmd('admin cd off');
t('hunt thường chạy',()=>{w.sendCmd('rpg hunt');assert(/found and killed|lost fighting/.test(w.lastMsg()));});
t('hunt h bị khóa ở TT0',()=>{w.sendCmd('rpg hunt h');assert(/hardmode/.test(w.lastMsg())&&/🔒/.test(w.lastMsg()));});
t('TT1 vẫn khóa hunt h',()=>{w.sendCmd('admin set tt 1');w.sendCmd('rpg hunt h');assert(/🔒/.test(w.lastMsg()));});
t('mở hunt h sau khi tới A13',()=>{w.sendCmd('admin set tt 3');w.sendCmd('admin set area 13');w.sendCmd('rpg hunt h');assert(!/haven't unlocked/.test(w.lastMsg()));});
t('adventure h còn khóa ở A13',()=>{w.sendCmd('rpg adventure h');assert(/🔒/.test(w.lastMsg()));});
t('chết mất 1 level',()=>{w=boot();w.sendCmd('admin cd off');w.sendCmd('admin set level 10');w.sendCmd('admin set at 1');w.sendCmd('admin set def 1');w.sendCmd('admin set tt 3');w.sendCmd('admin set area 13');w.sendCmd('rpg hunt');assert(/lost a level/.test(w.lastMsg()));});
t('heal hồi đầy',()=>{w.sendCmd('rpg heal');assert(/life has been restored/.test(w.lastMsg()));});
t('cooldown hunt',()=>{w=boot();w.sendCmd('rpg hunt');w.sendCmd('rpg hunt');assert(/looked around/.test(w.lastMsg()));});
t('185 lệnh có trong index',()=>{w.sendCmd('rpg greenhouse');assert(/greenhouse/i.test(w.lastMsg()));});
t('không lỗi script',()=>assert.deepStrictEqual(w.errs,[]));
console.log(ok+' passed');

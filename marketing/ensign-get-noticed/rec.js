const { chromium } = require('playwright'); const fs=require('fs');
(async()=>{const D='/tmp/claude-0/s/533708022613/scratchpad/ad2/';
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
// 1) hero still of the Ensign site on a phone
const h=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:2});
await h.goto('http://localhost:8765/index.html');await h.waitForTimeout(9000);await h.screenshot({path:D+'ph_hero.png'});
await h.screenshot({path:D+'ph_full.png',fullPage:true}).catch(()=>{});
// 2) form fill, recorded live (3D hero swapped out so the recording stays smooth)
const ctx=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:2,recordVideo:{dir:D+'vid/',size:{width:780,height:1688}}});
const p=await ctx.newPage();
await p.route('**/hero.js',r=>r.fulfill({contentType:'text/javascript',body:'export async function startHero(){}'}));
await p.route('https://api.web3forms.com/submit',async r=>{await new Promise(z=>setTimeout(z,1400));r.fulfill({status:200,contentType:'application/json',body:'{"success":true}'})});
await p.goto('http://localhost:8765/index.html#start');await p.waitForTimeout(1500);
await p.evaluate(()=>document.querySelector('#brief').scrollIntoView({block:'start'}));await p.evaluate(()=>scrollBy(0,-70));await p.waitForTimeout(800);
const t0=Date.now(); const mark=n=>console.log(n,(Date.now()-t0)/1000);
mark('start');
await p.click('#f-name');await p.keyboard.type('Thandi',{delay:110});
await p.click('#f-biz');await p.keyboard.type("Thandi's Coffee",{delay:80});
await p.click('#f-phone');await p.keyboard.type('082 555 0147',{delay:70});
await p.click('#f-what');await p.keyboard.type('Coffee shop, no one can find us online',{delay:45});
await p.evaluate(()=>document.querySelector('#needs').scrollIntoView({block:'center'}));await p.waitForTimeout(500);
for (const i of [1,2,5]) { await p.click(`label:has(#need-${i})`); await p.waitForTimeout(900); }
await p.evaluate(()=>document.querySelector('#sendBtn').scrollIntoView({block:'center'}));await p.waitForTimeout(600);
mark('send');await p.click('#sendBtn');await p.waitForTimeout(4200);mark('end');
await p.close();await ctx.close();
// 3) Thandi's new site
const ctx2=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:2});const q=await ctx2.newPage();
await q.goto('http://localhost:8790/thandi.html');await q.waitForTimeout(2500);await q.screenshot({path:D+'th_full.png',fullPage:true});
await b.close(); console.log(fs.readdirSync(D+'vid'));})();

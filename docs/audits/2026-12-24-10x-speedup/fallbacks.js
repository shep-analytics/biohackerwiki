// Checks missing files, slow responses and early input on the new page (:18092). Setup: ../2026-12-24-10x-speedup.md
const {chromium}=require('playwright-core');const B='http://localhost:18092';let bad=0;const ok=(n,c,x='')=>{if(!c)bad++;console.log(c?'ok  ':'FAIL',n,x)};
(async()=>{const b=await chromium.launch({executablePath:process.env.CHROME,args:['--headless=new']});
const go=async(path,block,delay)=>{const p=await(await b.newContext()).newPage();p.setDefaultTimeout(120000);p.errs=[];p.on('pageerror',e=>p.errs.push(e.message));await p.route('**/*',async r=>{const u=new URL(r.request().url());if(u.origin!=B||u.pathname.startsWith('/stats/'))return r.abort();if(block&&block.test(u.pathname))return r.fulfill({status:404,body:''});if(delay&&delay[0].test(u.pathname))await new Promise(s=>setTimeout(s,delay[1]));return r.continue()});await p.goto(B+'/studies/'+path,{waitUntil:'commit'});return p};
const meta=(p,s)=>p.waitForFunction(s=>document.getElementById('meta')?.textContent.startsWith(s),s,{timeout:120000}).then(()=>true,()=>false);
let p=await go('',/\/data\//);ok('no data/ -> studies.json fallback',await meta(p,'26,684 of 26,684'),p.errs);await p.selectOption('#topic','creatine');ok('  topic works in fallback',await meta(p,'479 of 26,684'),p.errs);
p=await go('?topic=creatine',/\/t\//);ok('missing shard -> all.json',await meta(p,'479 of 26,684'),p.errs);
p=await go('?q=sleep',/all\.json/);ok('missing all.json -> studies.json',await meta(p,'833 of 26,684'),p.errs);
p=await go('?q=sleep',/(all|studies)\.json/);ok('nothing available -> message',await meta(p,'Could not load'),p.errs);
p=await go('',null,[/first\.json/,3000]);await p.waitForSelector('#q');await p.fill('#q','sleep');ok('typing before first.json arrives',await meta(p,'833 of 26,684'),p.errs);ok('  no page errors',!p.errs.length,p.errs);
p=await go('',null,[/all\.json/,3000]);await meta(p,'26,684');await p.fill('#q','sleep');ok('typing before all.json shows loading',await meta(p,'Loading'));await p.selectOption('#topic','creatine');await p.fill('#q','');ok('  switch topic while loading',await meta(p,'479 of 26,684'));await p.waitForTimeout(4000);ok('  late response does not overwrite',await meta(p,'479 of 26,684'),p.errs);ok('  no page errors',!p.errs.length,p.errs);
p=await go('?topic=creatine');await meta(p,'479');await p.focus('#design');await p.keyboard.press('Tab');ok('tabbing to Finding does not build list',await p.evaluate(()=>document.activeElement.id=='finding'&&document.getElementById('finding').options.length==1));
p=await go('');await p.waitForFunction('all&&all.length');console.log('first open of Finding list, fill+layout ms:',await p.evaluate(async()=>{const t=performance.now();const e=document.getElementById('finding');e.dispatchEvent(new PointerEvent('pointerdown'));await findingsP;document.body.offsetHeight;return [Math.round(performance.now()-t),e.options.length]}));
await p.evaluate(()=>scrollTo(0,0));await p.setViewportSize({width:1280,height:800});
p=await go('?topic=creatine');await p.setViewportSize({width:390,height:800});await meta(p,'479');
await b.close();console.log(bad?'FAILURES '+bad:'ALL OK')})()

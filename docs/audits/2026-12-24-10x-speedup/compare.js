// Compares the old page (:18091) with the new page (:18092) over URLs and a click-through. Setup: ../2026-12-24-10x-speedup.md
const {chromium}=require('playwright-core');
const A='http://localhost:18091',B=process.argv[2]||'http://localhost:18092';
const urls=['','?topic=creatine','?topic=creatine&q=muscle%20strength','?topic=nope','?q=sleep','?q=zzzzqqq','?page=3','?page=9999','?sort=year','?sort=n&dir=1','?sort=title&topic=zinc','?min=5&from=2020&to=2024','?design=RCT&topic=cbd&page=2','?topic=saffron&dir=1','?dir=1','?design=bogus','?finding=__F__','?topic=probiotics&sort=n'];
const snap=p=>p.evaluate(()=>{const t=i=>document.getElementById(i);return{tb:t('tb').innerHTML,meta:t('meta').textContent,pi:t('pi').textContent,stats:t('stats').textContent,def:t('def').textContent,nt:t('ntopics').textContent,prev:t('prev').disabled,next:t('next').disabled,loc:location.search,vals:['q','topic','design','finding','min','from','to','sort'].map(k=>t(k).value).join('|'),topics:t('topic').innerHTML,designs:t('design').innerHTML}});
const ready=async p=>{await p.waitForFunction(()=>document.querySelectorAll('#tb tr').length&&/ of /.test(document.getElementById('meta').textContent),null,{timeout:120000});await p.waitForTimeout(250);await p.waitForFunction(()=>/ of /.test(document.getElementById('meta').textContent),null,{timeout:120000})};
const D=JSON.parse(require('fs').readFileSync(process.env.STUDIES));const F=encodeURIComponent(D.studies[5].finding);
const flow=[['next',p=>p.click('#next')],['next2',p=>p.click('#next')],['topic',p=>p.selectOption('#topic','melatonin')],['q',p=>p.fill('#q','jet lag')],['clear q',p=>p.fill('#q','')],['clear topic',p=>p.selectOption('#topic','')],['min',p=>p.selectOption('#min','4')],['th year',p=>p.click('th[data-k=year]')],['th year again',p=>p.click('th[data-k=year]')],['th finding',p=>p.click('th[data-k=finding]')],['prev',async p=>{await p.click('#next');await p.waitForTimeout(300);await p.click('#prev')}]];
let bad=0;const cmp=(n,a,b)=>{const d=Object.keys(a).filter(k=>a[k]!==b[k]);if(d.length){bad++;console.log('DIFF',n,d.map(k=>k+': '+String(a[k]).slice(0,120)+' <> '+String(b[k]).slice(0,120)))}else console.log('same',n,'|',a.meta,a.pi)};
(async()=>{const b=await chromium.launch({executablePath:process.env.CHROME,args:['--headless=new']});
const mk=async o=>{const c=await b.newContext();const p=await c.newPage();p.setDefaultTimeout(120000);p.on('pageerror',e=>{bad++;console.log('PAGEERROR',o,e.message)});await p.route(u=>!u.href.startsWith(o)||u.pathname.startsWith('/stats/'),r=>r.abort());return p};
const a=await mk(A),c=await mk(B);
for(const u of urls){const s='/studies/'+u.replace('__F__',F);const r=[];for(const [p,o] of[[a,A],[c,B]]){await p.goto(o+s);await ready(p);r.push(await snap(p))}cmp(u.slice(0,50)||'(default)',...r)}
await a.goto(A+'/studies/');await c.goto(B+'/studies/');await ready(a);await ready(c);
for(const [n,f] of flow){const r=[];for(const p of[a,c]){await f(p);await p.waitForTimeout(1200);await ready(p);r.push(await snap(p))}cmp('flow '+n,...r)}
// finding dropdown options after opening; from a topic view so all.json is not there yet
await c.goto(B+'/studies/?topic=creatine');await ready(c);const n0=await c.evaluate(()=>document.getElementById('finding').options.length);
await c.evaluate(()=>document.getElementById('finding').dispatchEvent(new PointerEvent('pointerdown')));await c.waitForFunction(()=>document.getElementById('finding').options.length>100);
await a.goto(A+'/studies/?topic=creatine');await ready(a);const op=p=>p.evaluate(()=>[...document.getElementById('finding').options].map(o=>o.value).join('\n'));const oa=await op(a),ob=await op(c);console.log('finding options before open',n0,'after open',ob.split('\n').length,'equal',oa===ob);if(oa!==ob)bad++;
await b.close();console.log(bad?'FAILURES '+bad:'ALL EQUAL');process.exit(bad?1:0)})().catch(e=>{console.error(e);process.exit(1)});

// Interleaved A/B page-load benchmark: node bench.js <fast4g|desktop> <runs> <path>. Setup: ../2026-12-24-10x-speedup.md
const {chromium}=require('playwright-core');const [,,prof,runs,path]=process.argv;
const P={fast4g:{cpu:4,lat:60,down:9e6/8,up:1.5e6/8},desktop:{cpu:1,lat:20,down:50e6/8,up:20e6/8}}[prof];
const med=a=>{a=a.filter(x=>x!=null).sort((x,y)=>x-y);return a.length?a[Math.floor(a.length/2)]:null};
const S={before:'http://localhost:18091',after:'http://localhost:18092'},R={before:[],after:[]};
(async()=>{const b=await chromium.launch({executablePath:process.env.CHROME,args:['--headless=new']});
for(let i=0;i<+runs;i++)for(const k of i%2?['after','before']:['before','after']){const base=S[k];const c=await b.newContext();const p=await c.newPage();p.setDefaultTimeout(180000);
 await p.route(u=>!u.href.startsWith(base)||u.pathname.startsWith('/stats/'),r=>r.abort());
 const s=await c.newCDPSession(p);await s.send('Network.enable');let bytes=0;s.on('Network.dataReceived',e=>bytes+=e.encodedDataLength);
 await s.send('Performance.enable',{timeDomain:'threadTicks'});const cpu=async()=>(await s.send('Performance.getMetrics')).metrics.find(m=>m.name=='TaskDuration').value*1000;
 await s.send('Network.emulateNetworkConditions',{offline:false,latency:P.lat,downloadThroughput:P.down,uploadThroughput:P.up});await s.send('Emulation.setCPUThrottlingRate',{rate:P.cpu});
 await p.addInitScript(()=>{const o=new MutationObserver(()=>{if(!window.__rows&&document.querySelectorAll('#tb tr').length){window.__rows=1;requestAnimationFrame(()=>setTimeout(()=>window.__paint=performance.now()))}if(window.__paint)o.disconnect()});o.observe(document,{childList:true,subtree:true});
  const iv=setInterval(()=>{try{if(all&&all.length){window.__all=performance.now();clearInterval(iv)}}catch{}},50)});
 await p.goto(base+path);await p.waitForFunction('window.__paint');const rb=bytes,cpu1=await cpu();
 const topic=path.includes('topic=');if(!topic)await p.waitForFunction('window.__all');await p.waitForTimeout(1000);
 const cpu2=await cpu();const m=await p.evaluate(()=>({paint:__paint,all:window.__all,nodes:document.getElementsByTagName('*').length}));
 R[k].push({...m,rb,bytes,cpu1,cpu2});await c.close()}
for(const k of['before','after']){const r=R[k],f=x=>Math.round(med(r.map(x)));console.log(JSON.stringify({v:k,prof,path,runs:r.length,firstRows_ms:f(x=>x.paint),range:Math.round(Math.min(...r.map(x=>x.paint)))+'-'+Math.round(Math.max(...r.map(x=>x.paint))),allDataReady_ms:path.includes('topic=')&&k=='after'?'n/a (not fetched)':f(x=>x.all),bytesAtFirstRows:f(x=>x.rb),bytesTotal:f(x=>x.bytes),mainThreadCPU_firstRows_ms:f(x=>x.cpu1),mainThreadCPU_total_ms:f(x=>x.cpu2),domNodes:r[0].nodes}))}
await b.close()})().catch(e=>{console.error(e);process.exit(1)});

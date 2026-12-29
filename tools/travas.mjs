// Rola a página inteira como uma pessoa, logo depois de abrir, e conta as engasgadas por parte.
// uso: node tools/travas.mjs <cel|pc> [freio]   (URL=... para outro endereço, REDE=1 para simular 4G)
import puppeteer from 'puppeteer-core';
const cel=process.argv[2]!=='pc',freio=+process.argv[3]||(cel?4:1);
const b=await puppeteer.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:'new',args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--hide-scrollbars','--mute-audio']});
const p=await b.newPage();await p.setViewport(cel?{width:390,height:844,deviceScaleFactor:3,isMobile:true,hasTouch:true}:{width:1440,height:860});const c=await p.createCDPSession();
await c.send('Emulation.setCPUThrottlingRate',{rate:freio});await c.send('Performance.enable');
if(process.env.REDE)await c.send('Network.emulateNetworkConditions',{offline:false,latency:70,downloadThroughput:9e6/8,uploadThroughput:3e6/8});
const t0=Date.now();await p.goto(process.env.URL||'http://localhost:5199/',{waitUntil:'domcontentloaded'});await p.waitForFunction(()=>!document.body.classList.contains('carregando'),{timeout:60000});const abriu=Date.now()-t0;await new Promise(r=>setTimeout(r,1200));
const met=async()=>Object.fromEntries((await c.send('Performance.getMetrics')).metrics.map(m=>[m.name,m.value]));const a=await met();
const r=await p.evaluate(async(vel)=>{const S=[...document.querySelectorAll('main>section,main>*,body>section,section')].filter((e,i,l)=>l.indexOf(e)===i),nome=()=>{for(const e of S){const q=e.getBoundingClientRect();if(q.top<=innerHeight*.5&&q.bottom>innerHeight*.5)return e.id||e.classList[0]}return '-'};
  const M=document.documentElement.scrollHeight-innerHeight,F=[];let y=0,ant=performance.now();await new Promise(ok=>{const k=t=>{const d=t-ant;ant=t;F.push([d,nome()]);y+=vel*Math.min(d,100)/1000;if(y>=M)return ok();window.scrollTo(0,y);requestAnimationFrame(k)};requestAnimationFrame(k)});
  F.shift();const G={};for(const [d,n] of F){const g=G[n]||={q:0,t:0,m34:0,m50:0,pior:0};g.q++;g.t+=d;if(d>34)g.m34++;if(d>50)g.m50++;g.pior=Math.max(g.pior,Math.round(d))}
  return {M,G,q:F.length,m34:F.filter(f=>f[0]>34).length,m50:F.filter(f=>f[0]>50).length,tempo:F.reduce((s,f)=>s+f[0],0)}},cel?1700:2200);
const z=await met();console.log(cel?'CELULAR':'PC','freio',freio+'x','| abriu em',abriu,'ms | altura',r.M,'px |',Math.round(r.q/r.tempo*1000),'fps | >34ms:',r.m34,'| >50ms:',r.m50,'| CPU',(z.TaskDuration-a.TaskDuration).toFixed(1)+'s script',(z.ScriptDuration-a.ScriptDuration).toFixed(1)+'s layout',(z.LayoutDuration-a.LayoutDuration).toFixed(1)+'s em',(r.tempo/1000).toFixed(0)+'s');
console.log(Object.entries(r.G).map(([n,g])=>`  ${n.padEnd(10)} ${String(Math.round(g.q/g.t*1000)).padStart(3)} fps  >34:${g.m34}  >50:${g.m50}  pior ${g.pior}ms`).join('\n'));await b.close();

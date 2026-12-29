// Compara dois endereços alternando A,B,A,B: custo de CPU por quadro (tempo de processador, não de relógio) e a pior engasgada (menor das rodadas).
// uso: node tools/custo.mjs <cel|pc> <urlA> <urlB> [rodadas]. Vale mesmo com o computador ocupado.
import puppeteer from 'puppeteer-core';
const cel=process.argv[2]!=='pc',U=process.argv.slice(3,5),N=+process.argv[5]||2,R=U.map(()=>[]);
for(let v=0;v<N;v++)for(const [k,u] of U.entries()){
  const b=await puppeteer.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:'new',args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--hide-scrollbars','--mute-audio']});
  const p=await b.newPage();await p.setViewport(cel?{width:390,height:844,deviceScaleFactor:3,isMobile:true,hasTouch:true}:{width:1440,height:860});const c=await p.createCDPSession();await c.send('Performance.setTimeDomain',{timeDomain:'threadTicks'}).catch(()=>{});await c.send('Performance.enable');
  await p.goto(u,{waitUntil:'domcontentloaded'});await p.waitForFunction(()=>!document.body.classList.contains('carregando'),{timeout:60000});await new Promise(r=>setTimeout(r,1500));
  const met=async()=>Object.fromEntries((await c.send('Performance.getMetrics')).metrics.map(m=>[m.name,m.value])),o={};
  const S=await p.evaluate(()=>['inicio','promessa','cresce','lanches','escolhe','chopp','sorvete','porcoes','entrega','insta','chegar'].filter(n=>document.getElementById(n)||document.querySelector('.'+n)));
  for(const n of S){const a=await met(),r=await p.evaluate(async(n)=>{const e=document.getElementById(n)||document.querySelector('.'+n),H=innerHeight,y0=scrollY,y1=Math.min(document.documentElement.scrollHeight-H,e.getBoundingClientRect().bottom+scrollY-H*.5),passo=22;let y=y0,ant=performance.now(),pior=0,q=0;if(y1<=y0)return{q:0,pior:0};await new Promise(ok=>{const k=t=>{const d=t-ant;ant=t;if(q)pior=Math.max(pior,d);q++;y+=passo;scrollTo(0,Math.min(y,y1));y<y1?requestAnimationFrame(k):ok()};requestAnimationFrame(k)});return{q,pior}},n),z=await met();o[n]={q:r.q,pior:r.pior,ms:r.q?(z.TaskDuration-a.TaskDuration)/r.q*1000:0}}
  R[k].push(o);await b.close()}
const f=(k,n,g)=>Math.min(...R[k].map(o=>o[n]?.[g]??NaN)).toFixed(1).padStart(7);console.log(cel?'CELULAR':'PC','| CPU por quadro (ms)  A → B | pior quadro (ms)  A → B');
for(const n of Object.keys(R[1][0]))console.log('  '+n.padEnd(9),f(0,n,'ms'),'→',f(1,n,'ms'),'   |',f(0,n,'pior'),'→',f(1,n,'pior'));

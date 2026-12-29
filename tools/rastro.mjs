// Descobre o que causa cada engasgo: grava o rastro do Chrome e lista as tarefas mais longas durante os quadros ruins. uso: URL=... node tools/rastro.mjs <cel|pc> parte,parte
import puppeteer from 'puppeteer-core';import fs from 'fs';
const cel=process.argv[2]!=='pc',P=process.argv[3].split(',');const b=await puppeteer.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:'new',args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--hide-scrollbars','--mute-audio']});
const p=await b.newPage();await p.setViewport(cel?{width:390,height:844,deviceScaleFactor:3,isMobile:true,hasTouch:true}:{width:1440,height:860});await p.goto(process.env.URL||'http://localhost:5198/',{waitUntil:'domcontentloaded'});await p.waitForFunction(()=>!document.body.classList.contains('carregando'),{timeout:60000});await new Promise(r=>setTimeout(r,2500));
const arq=`tools/shots/rastro-${process.argv[2]}.json`;
for(const n of P){
  await p.evaluate((n)=>{const e=document.getElementById(n)||document.querySelector('.'+n);window.__a=Math.max(0,e.getBoundingClientRect().top+scrollY-innerHeight*1.1);window.__b=Math.min(document.documentElement.scrollHeight-innerHeight,e.getBoundingClientRect().bottom+scrollY-innerHeight*.5);scrollTo(0,__a)},n);await new Promise(r=>setTimeout(r,500));
  await p.tracing.start({path:arq,categories:['devtools.timeline','blink','gpu','cc','media','toplevel','viz','blink.user_timing','v8.execute']});
  const ruins=await p.evaluate(async()=>{let y=__a,ant=performance.now();const R=[];await new Promise(ok=>{const k=t=>{const d=t-ant;ant=t;if(d>25){performance.measure('RUIM',{start:t-d,end:t});R.push(Math.round(d)+'ms@'+Math.round(y-__a))}y+=22;scrollTo(0,y);y<__b?requestAnimationFrame(k):ok()};requestAnimationFrame(k)});return R});
  await p.tracing.stop();const E=JSON.parse(fs.readFileSync(arq)).traceEvents,T={};for(const e of E)if(e.name==='thread_name')T[e.pid+':'+e.tid]=e.args.name;
  const M=E.filter(e=>e.name==='RUIM'&&(e.ph==='b'||e.ph==='X')).map(e=>e.ts),D=ruins.map(r=>parseInt(r)*1000);console.log(`== ${n}: quadros ruins ${ruins.join(' ')||'nenhum'}`);
  const pior=D.indexOf(Math.max(...D));if(pior<0||!M.length)continue;const t0=M[pior]??M[0],t1=t0+D[pior],G={};for(const e of E){if(e.ph!=='X'||!e.dur||e.dur<3000||e.ts>t1||e.ts+e.dur<t0)continue;const d=e.args?.data||{},k=(T[e.pid+':'+e.tid]||'?')+' > '+e.name+' '+(d.url||d.imageType||d.functionName||d.type||e.args?.src_func||e.args?.imageType||'').toString().slice(-60);G[k]=Math.max(G[k]||0,e.dur/1000)}
  console.log(Object.entries(G).sort((a,b)=>b[1]-a[1]).slice(0,14).map(([k,v])=>`   ${v.toFixed(0).padStart(4)}ms ${k}`).join('\n'))}
fs.rmSync(arq,{force:true});await b.close();

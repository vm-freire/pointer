// Toca nas setinhas do carrossel com o dedo (evento de toque real do Chrome) e confere se o lanche troca. uso: URL=... node tools/toque.mjs
import puppeteer from 'puppeteer-core';
const b=await puppeteer.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:'new',args:['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--hide-scrollbars','--mute-audio']});
const p=await b.newPage();const er=[];p.on('pageerror',e=>er.push(String(e)));await p.setViewport({width:390,height:844,deviceScaleFactor:3,isMobile:true,hasTouch:true});
await p.goto(process.env.URL||'http://localhost:5199/',{waitUntil:'domcontentloaded'});await p.waitForFunction(()=>!document.body.classList.contains('carregando'),{timeout:60000});
const c=await p.createCDPSession(),esp=ms=>new Promise(r=>setTimeout(r,ms)),nome=()=>p.$eval('.roda-info h3',e=>e.textContent);
await p.evaluate(()=>{const e=document.querySelector('.roda-info');const y=e.getBoundingClientRect().top+scrollY-innerHeight*.55;(window.lenis?lenis.scrollTo(y,{immediate:true,force:true}):scrollTo(0,y))});await esp(1500);
const onde=(d)=>p.evaluate((d)=>{const s=document.querySelector(`.seta[data-dir="${d}"]`),q=s.getBoundingClientRect(),x=q.left+q.width/2,y=q.top+q.height/2,e=document.elementFromPoint(x,y);return{x,y,w:q.width,h:q.height,quem:e&&(e.tagName+'.'+(e.className?.baseVal??e.className)),certo:!!e?.closest('.seta')}},d);
const tocar=async(q)=>{await c.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:q.x,y:q.y}]});await esp(60);await c.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});await esp(1100)};
const l=[await nome()];const d=await onde(1),e=await onde(-1);console.log('no ponto da setinha → está:',JSON.stringify(d),'| ← está:',JSON.stringify(e));
for(let i=0;i<3;i++){await tocar(d);l.push('→ '+await nome())}for(let i=0;i<2;i++){await tocar(e);l.push('← '+await nome())}console.log('toques:',l.join(' | '));
// e o deslize continua valendo
const r=await p.$eval('.roda',e=>{const q=e.getBoundingClientRect();return{x:q.left+q.width/2,y:q.top+q.height/2}});const a=await nome();await c.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:r.x+90,y:r.y}]});for(let i=1;i<=12;i++){await c.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:r.x+90-i*16,y:r.y}]});await esp(16)}await c.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});await esp(1200);console.log('deslize:',a,'→',await nome());
await p.screenshot({path:'tools/shots/toque.jpg',type:'jpeg',quality:80});console.log('erros',er.join('|')||'nenhum');await b.close();

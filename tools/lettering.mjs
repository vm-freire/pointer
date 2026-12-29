// Lettering próprio: pega os contornos da fonte e deforma com um envelope, letra por letra.
import opentype from 'opentype.js';import fs from 'fs';import wawoff from 'wawoff2';
const buf=Buffer.from(await wawoff.decompress(fs.readFileSync('node_modules/@fontsource/holtwood-one-sc/files/holtwood-one-sc-latin-400-normal.woff2')));
const font=opentype.parse(buf.buffer.slice(buf.byteOffset,buf.byteOffset+buf.byteLength));
const S=1000,cap=(()=>{const b=font.getPath('H',0,0,S).getBoundingBox();return -b.y1})();
const lerp=(a,b,t)=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t];
function cubics(p){const o=[];let c=[0,0],s=[0,0];for(const k of p.commands){
  if(k.type=='M'){c=s=[k.x,k.y];o.push(['M',c])}
  else if(k.type=='L'){const e=[k.x,k.y];o.push(['C',c,lerp(c,e,1/3),lerp(c,e,2/3),e]);c=e}
  else if(k.type=='Q'){const q=[k.x1,k.y1],e=[k.x,k.y];o.push(['C',c,lerp(c,q,2/3),lerp(e,q,2/3),e]);c=e}
  else if(k.type=='C'){const e=[k.x,k.y];o.push(['C',c,[k.x1,k.y1],[k.x2,k.y2],e]);c=e}
  else {if(Math.hypot(c[0]-s[0],c[1]-s[1])>.5)o.push(['C',c,lerp(c,s,1/3),lerp(c,s,2/3),s]);o.push(['Z']);c=s}}return o}
function split(b,n){const out=[];let [,p0,p1,p2,p3]=b;for(let i=n;i>1;i--){const t=1/i,a=lerp(p0,p1,t),q=lerp(p1,p2,t),c=lerp(p2,p3,t),d=lerp(a,q,t),e=lerp(q,c,t),f=lerp(d,e,t);out.push(['C',p0,a,d,f]);p0=f;p1=e;p2=c}out.push(['C',p0,p1,p2,p3]);return out}
// envelopes: devolvem topo e base (0..1) para cada x (0..1)
const E={
 arco:x=>[.24*(2*x-1)**2,1-.05*(1-(2*x-1)**2)],
 reto:x=>[0,1],
 onda:x=>[.10+.10*Math.sin(x*6.283+.4),.90+.10*Math.sin(x*6.283+.4)],
 barriga:x=>[.02,1-.2*(2*x-1)**2],
 subida:x=>[.2*(1-x),1-.12*(1-x)*0-.0],
 laco:x=>[.16*(1-(2*x-1)**2),1-.16*(1-(2*x-1)**2)],
 cheio:x=>[.13*(2*x-1)**2,1-.13*(2*x-1)**2]};
function block(lines,W,H,env,gap=.035){
  const out=[],n=lines.length,lh=(1-gap*(n-1))/n;
  const rows=lines.map((t,r)=>{let x=0;const g=[];for(const ch of t){if(ch==' '){x+=S*.26;continue}
    const gl=font.charToGlyph(ch),p=gl.getPath(x,0,S),b=p.getBoundingBox();const dx=x-b.x1;x+=0;
    g.push({ch,p,dx,w:b.x2-b.x1,x0:x});x+=b.x2-b.x1+S*.035}return {g,w:x-S*.035}});
  rows.forEach((row,r)=>{for(const g of row.g){const cs=cubics(g.p);let d='';
    const map=([px,py])=>{const u=(px+g.dx)/row.w,v=r*(lh+gap)+lh*(1+py/cap),[t,b]=env(Math.min(1,Math.max(0,u)));return [u*W,(t+(b-t)*v)*H]};
    const f=p=>{const q=map(p);return q[0].toFixed(1)+' '+q[1].toFixed(1)};
    for(const k of cs){if(k[0]=='M')d+='M'+f(k[1]);else if(k[0]=='Z')d+='Z';else{const L=Math.hypot(k[4][0]-k[1][0],k[4][1]-k[1][1]);for(const s of split(k,L>420?3:L>160?2:1))d+='C'+f(s[2])+' '+f(s[3])+' '+f(s[4])}}
    out.push({c:g.ch,r,d})}});
  return {w:W,h:H,l:out}}
const P={
 pointer:{wide:[['POINTER'],1000,300,'arco'],tall:[['POINTER'],1000,560,'arco']},
 tradicional:{wide:[['TRADICIONAL'],1000,240,'arco'],tall:[['TRADI','CIONAL'],1000,820,'cheio']},
 classico:{wide:[['CLÁSSICO'],1000,270,'laco'],tall:[['CLÁS','SICO'],1000,900,'arco']},
 bacon:{wide:[['BACON'],1000,340,'onda'],tall:[['BACON'],1000,640,'onda']},
 saladbacon:{wide:[['SALAD BACON'],1000,240,'onda'],tall:[['SALAD','BACON'],1000,960,'onda']},
 double:{wide:[['DOUBLE'],1000,320,'barriga'],tall:[['DOUBLE'],1000,620,'barriga']},
 chicken:{wide:[['CHICKEN'],1000,290,'cheio'],tall:[['CHICKEN'],1000,560,'cheio']},
 piscina:{wide:[['PISCINA DE','CHEDDAR'],1000,430,'onda'],tall:[['PISCINA','DE CHEDDAR'],1000,820,'onda']},
 chopp:{wide:[['CHOPP'],1000,360,'arco'],tall:[['CHOPP'],1000,680,'arco']},
};
const o={};for(const k in P){o[k]={};for(const v in P[k]){const [l,w,h,e]=P[k][v];o[k][v]=block(l,w,h,E[e])}}
fs.writeFileSync('src/lettering.json',JSON.stringify(o));
fs.mkdirSync('tools/blender/out',{recursive:true});
const svg=(b,fill,bg)=>`<svg xmlns="http://www.w3.org/2000/svg" viewBox="-30 -30 ${b.w+60} ${b.h+60}" width="1024">${bg?`<rect x="-30" y="-30" width="${b.w+60}" height="${b.h+60}" fill="${bg}"/>`:''}${b.l.map(l=>`<path fill="${fill}" d="${l.d}"/>`).join('')}</svg>`;
fs.writeFileSync('public/pointer.svg',svg(o.pointer.wide,'#F8E7C4'));
const sharp=(await import('sharp')).default;
await sharp(Buffer.from(svg(o.pointer.wide,'#F8E7C4','#E8681A'))).png().toFile('tools/blender/out/t_bau.png');
const pw=o.pointer.wide,rep=[0,1].map(i=>`<g transform="translate(${i*1024+112} 82) scale(.8)">${pw.l.map(l=>`<path fill="#F8E7C4" d="${l.d}"/>`).join('')}</g>`).join('');
await sharp(Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="2048" height="512"><rect width="2048" height="512" fill="#2B2623"/><rect y="0" width="2048" height="40" fill="#E8681A"/><rect y="372" width="2048" height="16" fill="#E8681A"/>${rep}</svg>`)).png().toFile('tools/blender/out/t_casquinha.png');
// folha de conferência
let y=0,g='';for(const k in o)for(const v of ['wide','tall']){const b=o[k][v];if(v=='tall'&&0)continue;g+=`<g transform="translate(${v=='wide'?20:660} ${y+20}) scale(${v=='wide'?.6:.28})">${b.l.map(l=>`<path fill="#F8E7C4" d="${l.d}"/>`).join('')}</g>`;if(v=='tall')y+=Math.max(o[k].wide.h*.6,b.h*.28)+26}
await sharp(Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="970" height="${y+20}"><rect width="970" height="${y+20}" fill="#E8681A"/>${g}</svg>`)).png().toFile('tools/blender/out/letras.png');
console.log('ok',fs.statSync('src/lettering.json').size);

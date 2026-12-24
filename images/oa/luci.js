/* opposites attract: due luci che si attraggono e suonano il catalogo.
   Luce chiara = play/pausa. Luce sfocata = il brano: tirandola via esce con il suo titolo
   mentre dal lato opposto entra il prossimo, con la sua luce, il suo titolo e la sua musica. */
{
const H=document.querySelector('.h'),C=H.querySelector('canvas'),L0=H.querySelector('#l0'),L1=H.querySelector('#l1'),PREV=H.querySelector('#ind'),NEXT=H.querySelector('#avn'),DITO=H.querySelector('#dito'),HINT=H.querySelector('#aiuto'),SP=H.querySelector('#sp');
const ART=JSON.parse(document.getElementById('brani').textContent),calm=matchMedia('(prefers-reduced-motion: reduce)');
const mix=(a,b,t)=>a+(b-a)*t,clamp=(x,a,b)=>Math.min(b,Math.max(a,x)),shuffle=v=>{v=[...v];for(let i=v.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[v[i],v[j]]=[v[j],v[i]]}return v};
let on=false,W=1,Hh=1,R=60,changed=false;

/* scaletta: a ogni giro tutti gli artisti in ordine casuale, ognuno con un brano non ancora passato */
let round=[],lastA=null; const bag=new Map();
function draw(){
  if(!round.length){ round=shuffle(ART); if(round[0]===lastA) round.push(round.shift()); }
  const x=round.shift(); lastA=x; if(!(bag.get(x)||[]).length) bag.set(x,shuffle(x.k));
  const [t,f,p]=bag.get(x).pop(); return {a:x.a,u:x.u,g:x.g,t,f,p:'https://open.spotify.com/track/'+p};
}
const hist=[],ahead=[],pull=()=>ahead.pop()||draw();
let cur=draw(),nxt=draw();

/* ---------- audio ---------- */
let ctx,out,an,bins,vc=null,vn=null,turn=0; const buf=new Map();
function setup(){ if(ctx) return;
  try{ if(navigator.audioSession) navigator.audioSession.type='playback'; }catch(e){}
  ctx=new (window.AudioContext||window.webkitAudioContext)(); out=ctx.createGain(); an=ctx.createAnalyser(); an.fftSize=1024; an.smoothingTimeConstant=.72; bins=new Uint8Array(an.frequencyBinCount); out.connect(an); an.connect(ctx.destination); }
/* gli estratti sul server sono mescolati: aperti da soli non suonano, si ricompongono solo qui */
const open_=a=>{ const v=new Uint8Array(a); let k=(v.length*2654435761)>>>0||1; for(let i=0;i<v.length;i++){ k^=k<<13; k^=k>>>17; k^=k<<5; k>>>=0; v[i]^=k&255; } return a; };
function load(x){ if(!buf.has(x.f)){
    const p=fetch(x.f).then(r=>{if(!r.ok)throw 0;return r.arrayBuffer()}).then(open_).then(a=>new Promise((ok,no)=>ctx.decodeAudioData(a,ok,no))).then(b=>x.b=b); p.catch(()=>buf.delete(x.f)); buf.set(x.f,p);
    for(const k of [...buf.keys()]) if(buf.size>3&&k!==cur.f&&k!==nxt.f) buf.delete(k); }
  return buf.get(x.f); }
function voice(x){ const s=ctx.createBufferSource(),f=ctx.createBiquadFilter(),g=ctx.createGain(); s.buffer=x.b; f.type='lowpass'; f.Q.value=.5; g.gain.value=0; s.connect(f); f.connect(g); g.connect(out); s.start(); return {s,f,g}; }
const set=(v,clear,vol,k=.06)=>{ const t=ctx.currentTime; v.f.frequency.setTargetAtTime(320*Math.pow(56,clear),t,k); v.g.gain.setTargetAtTime(vol,t,k); };
function drop(v,t=.18){ if(!v) return; v.s.onended=null; v.g.gain.setTargetAtTime(0,ctx.currentTime,t); try{v.s.stop(ctx.currentTime+t*6)}catch(e){} }
const lead=v=>{ vc=v; v.s.onended=()=>{ if(vc===v&&on) go(-1,0); }; };
async function begin(){ const me=++turn,x=cur;
  try{ await load(x); if(me!==turn||!on) return; if(!vc) lead(voice(x)); if(window.umami) umami.track('ascolto',{brano:x.a+' - '+x.t}); load(nxt).catch(()=>{}); }
  catch(e){ if(me===turn){ on=false; label(); HINT.lastElementChild.textContent='Non si è caricato, riprova'; } } }
function play(){ setup(); on=true; H.classList.add('gia'); ctx.resume(); label(); wait=0; due=used?25:2; demo=null; if(!vc) begin(); }
function pause(){ on=false; wait=0; due=8; demo=null; ctx&&ctx.suspend(); label(); }
document.addEventListener('visibilitychange',()=>{ if(ctx&&on) document.hidden?ctx.suspend():ctx.resume(); });

/* ---------- titoli: tre etichette che si danno il cambio ---------- */
let TC,TN,TO; [TC,TN,TO]=H.querySelectorAll('.t');
function write(el,x){ el.firstElementChild.textContent=x.a; el.firstElementChild.href=x.u; const l=el.lastElementChild; l.firstElementChild.textContent=x.t; l.href=x.p; l.setAttribute('aria-label',x.t+', apri su Spotify'); }
function label(){ H.classList.toggle('suona',on); L0.setAttribute('aria-label',on?'Metti in pausa':'Ascolta '+cur.a+', '+cur.t); SP.href=cur.p; HINT.lastElementChild.textContent=on?'Trascina la luce per cambiare brano':changed?'Riprendi':'Ascolta la musica'; HINT.tabIndex=on?-1:0;
  for(const e of [TN,TO]) e.inert=true; TC.inert=false; }
const place=(el,x,y,o)=>{ el.style.transform=`translate(${x}px,${y*.45}px)`; el.style.opacity=o; el.style.visibility=o<.02?'hidden':'visible'; };

/* ---------- posizioni ---------- */
const a={x:0,y:0,vx:0,vy:0,tx:0,ty:0},b={x:0,y:0,vx:0,vy:0,tx:0,ty:0,in:false},n={x:0,y:0,k:0,tx:0,ty:0},o={x:0,y:0,vx:0,vy:0,tx:0,ty:0,k:0}; let drag=null,shown=false,P=0,dx=1,dy=0;
const spot=(g,s)=>({x:W*.5+s*Math.cos(g)*R*1.02,y:(W<720)?Hh*.29+s*Math.sin(g)*R*1.02:Hh*.255+s*Math.sin(g)*R*.72});
function aim(){ const p=spot(cur.g,-1),q=spot(cur.g,1),r=spot(nxt.g,1); a.tx=p.x;a.ty=p.y;b.tx=q.x;b.ty=q.y;n.tx=r.x;n.ty=r.y; if(!shown){shown=true;a.x=a.tx;a.y=a.ty;b.x=b.tx;b.y=b.ty} }
function size(){ W=H.clientWidth; Hh=H.clientHeight; R=Math.min(W*.165,Hh*(W<720?.14:.132),115); C.width=W; C.height=Hh; for(const l of [L0,L1]) l.style.width=l.style.height=R*2+'px'; shown=shown&&!calm.matches&&!!C.dataset.s; C.dataset.s=1; aim(); }
const far=()=>W*.5+R*1.8;

/* cambio brano: quello che suona esce verso (ux,uy), l'altro entra dal lato opposto */
function go(ux,uy,back){
  demo=null; wait=0; if(!back) hist.push(cur);
  Object.assign(o,{x:b.x,y:b.y,vx:ux*W*1.9+b.vx,vy:uy*W*1.9+b.vy,tx:b.tx,ty:b.ty,k:1});
  if(n.k<.05){ n.x=n.tx-ux*far(); n.y=n.ty-uy*far()*.6; }
  const x=n.x,y=n.y; cur=nxt; nxt=pull(); changed=true; [TC,TN,TO]=[TN,TO,TC]; write(TN,nxt); aim(); Object.assign(b,{x,y,vx:0,vy:0,in:true}); n.k=0;
  if(ctx){ drop(vc,.14); vc=null; turn++; if(vn){ const v=vn; vn=null; lead(v); if(window.umami) umami.track('ascolto',{brano:cur.a+' - '+cur.t}); load(nxt).catch(()=>{}); if(!on) play(); } else on?begin():play(); } else play();
  label();
}

/* freccia indietro: torna davvero al brano di prima */
function indietro(){ if(hist.length){ if(vn){ drop(vn,.06); vn=null; } ahead.push(nxt,cur); nxt=hist.pop(); write(TN,nxt); aim(); n.k=0; go(1,0,true); } else go(1,0); }

/* ---------- dimostrazione: se nessuno tocca nulla, un dito mostra il gesto ---------- */
let demo=null,wait=0,due=1.5,used=false,heard=false; const ease=x=>x<0?0:x>1?1:x*x*(3-2*x);
function mostra(dt){
  if(!demo){ wait+=dt; if(wait>due&&!drag&&!b.in&&o.k<=0&&!calm.matches){ demo={t:0,on,d:Math.sign(b.tx-a.tx)||1,snd:!heard}; if(on) heard=true; wait=0; due=on?Math.min(40,used?40:Math.max(9,due*1.5)):Math.min(12,due+3); } }
  if(demo&&(demo.t+=dt)>(demo.on?3.1:1.7)) demo=null;
  H.classList.toggle('demo',!!demo);
  if(!demo){ DITO.style.opacity=0; return }
  const t=demo.t; let x,y,k,giu;
  if(demo.on){ const m=ease((t-.55)/.95)*(1-ease((t-2.05)/.55)),L=Math.min(R*1.75,(demo.d>0?W-b.tx:b.tx)-34),D=L*m; b.x=b.tx+demo.d*D; b.y=b.ty; b.vx=b.vy=0; x=t>2.05?b.tx+demo.d*L:b.x; y=b.y; k=ease(t/.35)*(1-ease((t-2.05)/.35)); giu=ease((t-.3)/.2)*(1-ease((t-2)/.15)); }
  else { x=a.x; y=a.y; k=ease(t/.35)*(1-ease((t-1.3)/.4)); giu=ease((t-.45)/.18)*(1-ease((t-.75)/.18)); }
  DITO.style.opacity=k; DITO.style.transform=`translate(${x-21}px,${y+R*.18}px) scale(${1.12-.17*giu})`; DITO.style.setProperty('--g',giu);
}

/* ---------- dita ---------- */
L0.addEventListener('click',()=>on?pause():play());
/* si può scorrere ovunque nella parte alta, non solo sulla luce */
let moved=false;
H.addEventListener('pointerdown',e=>{ moved=false; wait=0; if(demo) demo=null; if(e.button||drag||e.target.closest('.bs')) return;
  drag={id:e.pointerId,x:e.clientX,y:e.clientY,t:e.timeStamp,m:false}; });
H.addEventListener('pointermove',e=>{ if(!drag||e.pointerId!==drag.id) return;
  if(!drag.m&&Math.hypot(e.clientX-drag.x,e.clientY-drag.y)>7){ drag.m=true; drag.ox=b.x-drag.x; drag.oy=b.y-drag.y; b.in=false; o.k=0; H.classList.add('tira'); try{H.setPointerCapture(e.pointerId)}catch(_){} }
  if(drag.m){ b.x=clamp(e.clientX+drag.ox,-R*.4,W+R*.4); b.y=clamp(e.clientY+drag.oy,0,Hh); b.vx=b.vy=0; } });
const up=e=>{ if(!drag||e.pointerId!==drag.id) return; const g=drag; moved=g.m; drag=null; H.classList.remove('tira'); wait=0; if(e.type==='pointercancel'||!moved) return;
  const x=e.clientX-g.x,y=e.clientY-g.y,l=Math.hypot(x,y),svelto=l>54||l>28&&l/(e.timeStamp-g.t)>.3;
  if(P>.45||svelto){ used=true; due=25; svelto&&P<=.45?go(x/l,y/l):go(dx,dy); } else if(!on) play(); };
H.addEventListener('pointerup',up); H.addEventListener('pointercancel',up);
H.addEventListener('click',e=>{ if(moved){ moved=false; e.preventDefault(); e.stopPropagation(); } },true);
H.addEventListener('dragstart',e=>e.preventDefault());
L1.addEventListener('click',()=>on?go(Math.sign(b.tx-a.tx)||1,0):play());
HINT.addEventListener('click',()=>{ if(!on) play(); else { wait=due=0; } });
NEXT.addEventListener('click',()=>go(-1,0)); PREV.addEventListener('click',indietro);
/* chi va su Spotify trova il brano intero: qui la musica si ferma */
for(const l of [SP,...H.querySelectorAll('.t .s')]) l.addEventListener('click',()=>{ if(window.umami) umami.track('spotify',{brano:cur.a+' - '+cur.t}); if(on) pause(); });
H.addEventListener('keydown',e=>{ if(e.key==='ArrowRight'||e.key==='ArrowLeft') e.key==='ArrowRight'?go(-1,0):indietro(); });

/* ---------- immagine ---------- */
const gl=C.getContext('webgl',{alpha:false,antialias:false,powerPreference:'low-power'}); let U=null;
if(gl){
  const sh=(t,s)=>{const q=gl.createShader(t);gl.shaderSource(q,s);gl.compileShader(q);return q},G=gl.createProgram();
  gl.attachShader(G,sh(gl.VERTEX_SHADER,'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}'));
  gl.attachShader(G,sh(gl.FRAGMENT_SHADER,`precision highp float;
uniform vec2 r,a;uniform vec4 b,c;uniform float R,s,lo,hi;
float h(vec2 p){p=fract(p*vec2(.1031,.1030)+s);p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
vec3 ink(float v){
  vec3 q=mix(vec3(.043,.0235,.0196),vec3(.36,.07,.02),smoothstep(.02,.34,v));
  q=mix(q,vec3(.86,.33,.07),smoothstep(.30,.60,v));
  q=mix(q,vec3(1.,.72,.38),smoothstep(.56,.84,v));
  return mix(q,vec3(1.,.965,.90),smoothstep(.82,1.,v));}
vec2 lamp(vec2 p,vec4 l){  // xy posizione, z fuoco, w presenza -> macchia, alone
  float d=length(p-l.xy)/R,soft=mix(1.5,.95,l.z),rb=mix(.72,.86,l.z)+lo*.22;
  return l.w*vec2((1.-smoothstep(rb-soft*.75,rb+soft,d))*(mix(.40,.58,l.z)+lo*.16),(.15+lo*.16)*exp(-d*d*.20));}
void main(){
  vec2 p=vec2(gl_FragCoord.x,r.y-gl_FragCoord.y);
  float da=length(p-a)/R,ra=1.+lo*.07,disc=smoothstep(ra+.018,ra-.018,da);
  vec2 l=lamp(p,b),m=lamp(p,c); float blur=l.x+m.x,glow=.20*exp(-da*da*.24)+l.y+m.y;
  float base=.05+.05*exp(-pow((p.y/r.y-.3)*2.4,2.));
  float n=(.62*h(floor(p*.5))+.38*h(p+7.)-.5)*2.;
  float v=base+glow+blur+n*(.13+.20*blur+hi*.22*blur+.05*glow);
  float w=1.-blur*disc*.10+n*.035-step(.985,h(floor(p*.5)+3.))*.10;
  v=mix(v,w,disc); v*=mix(1.,smoothstep(1.,.45,p.y/r.y),(1.-disc)*.92);
  gl_FragColor=vec4(ink(v),1.);}`));
  gl.linkProgram(G);
  if(gl.getProgramParameter(G,gl.LINK_STATUS)){
    gl.useProgram(G); gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
    const q=gl.getAttribLocation(G,'p'); gl.enableVertexAttribArray(q); gl.vertexAttribPointer(q,2,gl.FLOAT,false,0,0);
    U={}; for(const k of ['r','a','b','c','R','s','lo','hi']) U[k]=gl.getUniformLocation(G,k); H.classList.add('viva');
  }
}
let lo=0,hi=0,last=0,seed=0,seen=true;
function frame(t){
  if(seen) requestAnimationFrame(frame); else {last=0;return}
  if(t-last<15) return; const dt=Math.min(.04,(t-last)/1000||.016),still=calm.matches; last=t;
  mostra(dt);
  for(const l of [a,b]){ if(l===b&&(drag&&drag.m||demo&&demo.on)) continue;
    const w=still?0:R*.06,ph=l===a?0:2.4,x=l.tx+Math.sin(t/2600+ph)*w,y=l.ty+Math.cos(t/3300+ph)*w;
    if(still){l.x=x;l.y=y;continue}
    l.vx+=((x-l.x)*44-l.vx*9)*dt; l.vy+=((y-l.y)*44-l.vy*9)*dt; l.x+=l.vx*dt; l.y+=l.vy*dt; }
  if(o.k>0){ o.x+=o.vx*dt; o.y+=o.vy*dt; o.k=still?0:Math.max(0,o.k-dt*1.5); }
  /* quanto e' stata tirata la luce: 0 a posto, 1 fuori */
  const px=b.x-b.tx,py=b.y-b.ty,d=Math.hypot(px,py); P=clamp((d-R*.3)/(R*2),0,1); if(b.in&&P<.02) b.in=false; if(d>R*.3&&!b.in){dx=px/d;dy=py/d}
  const q=b.in?0:P;
  if(!b.in){ n.k=q; const k=far()*(1-.95*q); n.x=n.tx-dx*k; n.y=n.ty-dy*k*.6; }
  if(ctx&&on){
    const muta=demo&&!demo.snd; if(vc) muta?set(vc,1,1):set(vc,(1-P)*(1-P),1-.45*q);
    if(!muta&&q>.06&&nxt.b&&!vn) vn=voice(nxt);
    if(vn) q>.02?set(vn,q*q*.8,q*.85):(drop(vn,.06),vn=null);
  }
  L0.style.transform=`translate(${a.x-R}px,${a.y-R}px)`; L1.style.transform=`translate(${b.x-R}px,${b.y-R}px)`;
  place(TC,px,py,b.in?clamp(1-P*.9,0,1):1-q*.7); place(TN,n.x-n.tx,n.y-n.ty,clamp(q*1.4,0,1)); place(TO,o.x-o.tx,o.y-o.ty,o.k*.8);
  let l=0,h=0; if(on&&vc){ an.getByteFrequencyData(bins); for(let k=1;k<7;k++) l+=bins[k]; l=clamp((l/6/255-.45)*2,0,1); for(let k=60;k<200;k++) h+=bins[k]; h=clamp(h/140/255*2,0,1); }
  if(still) l=h=0;
  lo+=(l-lo)*(l>lo?.4:.09); hi+=(h-hi)*.16;
  if(U){ if(!still&&t-seed>80) seed=t;
    gl.viewport(0,0,C.width,C.height); gl.uniform2f(U.r,C.width,C.height); gl.uniform2f(U.a,a.x,a.y); gl.uniform4f(U.b,b.x,b.y,1-P,1);
    o.k>0?gl.uniform4f(U.c,o.x,o.y,0,o.k):gl.uniform4f(U.c,n.x,n.y,q,q); gl.uniform1f(U.R,R); gl.uniform1f(U.s,(seed%977)/977); gl.uniform1f(U.lo,lo); gl.uniform1f(U.hi,hi); gl.drawArrays(gl.TRIANGLES,0,3); }
}
write(TC,cur); write(TN,nxt); new ResizeObserver(size).observe(H); size(); label();
new IntersectionObserver(e=>{ const s=e[0].isIntersecting; if(s&&!seen){seen=true;requestAnimationFrame(frame)} seen=s; }).observe(H);
requestAnimationFrame(frame);
/* parte da sola dove il browser lo permette, altrimenti al primo tocco sulla luce */
addEventListener('load',()=>{ setup(); load(cur).catch(()=>{}); if(ctx.state==='running') play(); });
}

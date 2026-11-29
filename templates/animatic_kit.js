/* animatic_kit.js · code-drawn storyboard animatics (动态分镜) for genres that need real footage, CG or AI shots.
   Load after brand.css. Sketch lines for people and sets (fig, desk, laptop, chair, clock, win, floor, plant),
   UI inserts drawn in the final brand style by you, a label bar per panel (shot, lens, length) and an ANIMATIC badge.
   Shared helpers: easing, ev() → window.__EVENTS (scripts/sfx_events.py), vo() → window.__VO (export_events.py --vo),
   typing engine compile/textAt, subtitles subs(), scenes(), endCard()/endAnim().
   See templates/animatic_template.html for a three-panel example. */
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),p=(t,a,b)=>cl((t-a)/(b-a)),lerp=(a,b,k)=>a+(b-a)*k;
const eo=x=>1-Math.pow(1-x,3),ei=x=>x*x*x,eio=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2,back=x=>{const c=1.7;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const bell=(t,a,b)=>t<a||t>b?0:Math.sin(Math.PI*(t-a)/(b-a));
const set=(el,o,tr)=>{el.style.opacity=o;if(tr!==undefined)el.style.transform=tr};
const pop=(t,t0,d=.24)=>{const u=p(t,t0,t0+d);return [cl(u*3),back(u)]};
const rnd=i=>{const s=Math.sin(i*12.9898+78.233)*43758.5453;return s-Math.floor(s)};
const EVENTS=[];const ev=(t,k)=>EVENTS.push({t:+(+t).toFixed(3),k});window.__EVENTS=EVENTS;
const VO=[];const vo=(id,t)=>{VO.push({file:`vo/${id}.wav`,t:+t.toFixed(3)})};window.__VO=VO;
/* typing */
function compile(steps,t0,seed=1){let t=t0,ops=[],i=seed*100;for(const st of steps){
 if(st[0]==='type'){for(const ch of Array.from(st[1])){const b=1/st[2];let dt=b*(.55+.9*rnd(i++));if(ch===' ')dt+=b*.25;if(/[.,!?—]/.test(ch))dt+=b*1.2;t+=dt;ops.push([t,'+',ch]);ev(t,'key')}}
 else if(st[0]==='wait')t+=st[1];else if(st[0]==='back')for(let k=0;k<st[1];k++){t+=1/st[2];ops.push([t,'-']);ev(t,'bksp')}}return {ops,end:t}}
function textAt(c,t){const o=[];for(const x of c.ops){if(x[0]>t)break;if(x[1]==='+')o.push(x[2]);else o.pop()}return o.join('')}
/* subtitles: [t0,t1,text,top?] */
let SUBS=[];function subs(t){const s=SUBS.find(x=>t>=x[0]-.05&&t<x[1]+.15);const el=$('#SUB');if(!el)return;if(!s){el.style.opacity=0;return}
 el.textContent=s[2];el.style.top=s[3]?'34px':'auto';el.style.bottom=s[3]?'auto':'34px';el.style.opacity=p(t,s[0],s[0]+.15)*(1-p(t,s[1],s[1]+.15))}
/* scenes: [id,t0,t1] → show layer */
function scenes(t,list){for(const [id,a,b] of list){const el=$('#'+id);if(el)el.style.display=(t>=a&&t<b)?'block':'none'}}
/* end card: l1 / l2 (gradient) / sub line / brand word. Uses brand.css --wash, --grad, --brand */
function endCard(id,t0,l1,l2,sub,brand){return `<div id="${id}" class="layer" style="background:var(--wash,#F5F6F8)">
 <div class="cap" id="${id}1" style="top:${l2?330:380}px;font-size:88px;font-weight:var(--w-max,700);letter-spacing:-2.5px">${l1}</div>
 ${l2?`<div class="cap" id="${id}2" style="top:444px;font-size:88px;font-weight:var(--w-max,700);letter-spacing:-2.5px"><span style="background:var(--grad,linear-gradient(90deg,#333,#777));-webkit-background-clip:text;background-clip:text;color:transparent;padding:0 6px 12px">${l2}</span></div>`:''}
 <div class="cap" id="${id}3" style="top:${l2?590:500}px;font-size:34px;color:var(--text-2,#4E5969)">${sub||''}</div><div class="cap" id="${id}4" style="top:690px;font-size:108px;font-weight:var(--w-max,700);letter-spacing:-3px">${brand||''}</div></div>`}
function endAnim(id,t,t0){[[1,0],[2,.75],[3,1.4],[4,2.1]].forEach(([k,d])=>{const el=$('#'+id+k);if(!el)return;const u=p(t,t0+d,t0+d+.22);set(el,u,`scale(${1.1-.1*eo(u)})`);el.style.filter=u<1?`blur(${(1-u)*6}px)`:'none'})}

/* Animatic kit: storyboard panels drawn in code. Sketch lines for people and sets, final-style UI for inserts. */
const INK='#4E5969',PAPER='#FFFFFF',TONE='#F3F4F6',SHADE='#E6E8EA';
const SK=`<svg width="0" height="0" style="position:absolute"><defs><filter id="sk" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="2" seed="4"/><feDisplacementMap in="SourceGraphic" scale="3.2"/></filter>
<pattern id="hatch" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><line x1="0" y1="0" x2="0" y2="14" stroke="#D9DCE1" stroke-width="2"/></pattern></defs></svg>`;
document.body.insertAdjacentHTML('afterbegin',SK);
const st=(w=3)=>`stroke="${INK}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"`;
/* person: x,y = feet (or seat) point; f = facing ±1; pose: stand|sit|type|phone|point|up|cross|hold|wave; face: '', o, smile, worry, closed */
function fig(o){const {x,y,s=1,f=1,pose='stand',acc='#8A929F',hair='short',face='',look=0,tone=TONE,bubble=''}=o;
 const sit=/sit|type/.test(pose)&&pose!=='stand';const hip=sit?-62:-98,sh=sit?-160:-196,hy=sh-30;
 let g='';
 // legs
 if(sit)g+=`<path d="M${-10} ${hip} L${f*58} ${hip} L${f*60} 0 M${10} ${hip} L${f*70} ${hip+4} L${f*72} 0" fill="none" ${st(5)}/>`;
 else g+=`<path d="M-8 ${hip} L-14 0 M8 ${hip} L14 0" fill="none" ${st(5)}/>`;
 // torso
 g+=`<path d="M-30 ${sh+8} Q-34 ${hip} -24 ${hip+4} L24 ${hip+4} Q34 ${hip} 30 ${sh+8} Q0 ${sh-6} -30 ${sh+8}Z" fill="${tone}" ${st(3)}/>`;
 g+=`<path d="M-14 ${sh+2} L0 ${sh+20} L14 ${sh+2}" fill="none" stroke="${acc}" stroke-width="6" stroke-linecap="round"/>`;
 // arms
 const S=[-26,sh+12],T=[26,sh+12];const A={
  stand:[[-30,hip-6],[30,hip-6]],sit:[[-30,hip-4],[30,hip-4]],type:[[f*52,sh+62],[f*70,sh+58]],phone:[[-28,hip-6],[f*14,hy+4]],
  point:[[-30,hip-6],[f*96,sh-14]],up:[[-52,sh-70],[52,sh-70]],cross:[[22,sh+44],[-22,sh+40]],hold:[[f*44,sh+50],[f*58,sh+46]],wave:[[-30,hip-6],[f*48,sh-66]]}[pose]||[[-30,hip-6],[30,hip-6]];
 const arm=(a,b)=>{const mx=(a[0]+b[0])/2+(b[0]>a[0]?8:-8),my=(a[1]+b[1])/2+10;return `<path d="M${a[0]} ${a[1]} Q${mx} ${my} ${b[0]} ${b[1]}" fill="none" ${st(5)}/><circle cx="${b[0]}" cy="${b[1]}" r="6" fill="${PAPER}" ${st(2.5)}/>`};
 g+=arm(S,A[0])+arm(T,A[1]);
 // head
 const hx=f*look*6;g+=`<circle cx="${hx}" cy="${hy}" r="25" fill="${PAPER}" ${st(3)}/>`;
 if(hair==='short')g+=`<path d="M${hx-24} ${hy-4} Q${hx-20} ${hy-34} ${hx+4} ${hy-30} Q${hx+26} ${hy-26} ${hx+24} ${hy-6}" fill="${INK}" opacity=".85"/>`;
 if(hair==='long')g+=`<path d="M${hx-25} ${hy+18} Q${hx-32} ${hy-36} ${hx} ${hy-30} Q${hx+32} ${hy-36} ${hx+25} ${hy+18} L${hx+20} ${hy-6} Q${hx} ${hy-22} ${hx-20} ${hy-6}Z" fill="${INK}" opacity=".85"/>`;
 if(hair==='bun')g+=`<circle cx="${hx-f*4}" cy="${hy-34}" r="11" fill="${INK}" opacity=".85"/><path d="M${hx-24} ${hy-2} Q${hx} ${hy-36} ${hx+24} ${hy-2}" fill="${INK}" opacity=".85"/>`;
 const ex=hx+f*7;g+=`<circle cx="${ex-8}" cy="${hy+2}" r="2.8" fill="${INK}"/><circle cx="${ex+8}" cy="${hy+2}" r="2.8" fill="${INK}"/>`;
 if(face==='o')g+=`<circle cx="${ex}" cy="${hy+14}" r="4.5" fill="none" ${st(2.5)}/>`;
 else if(face==='smile')g+=`<path d="M${ex-8} ${hy+11} Q${ex} ${hy+19} ${ex+8} ${hy+11}" fill="none" ${st(2.5)}/>`;
 else if(face==='worry')g+=`<path d="M${ex-7} ${hy+15} Q${ex} ${hy+10} ${ex+7} ${hy+15}" fill="none" ${st(2.5)}/><path d="M${ex-14} ${hy-9} L${ex-4} ${hy-6} M${ex+14} ${hy-9} L${ex+4} ${hy-6}" ${st(2)}/>`;
 else g+=`<path d="M${ex-6} ${hy+13} L${ex+6} ${hy+13}" ${st(2.5)}/>`;
 if(face==='sweat')g+=`<path d="M${hx-f*30} ${hy-18} q-6 10 0 14 q6 -4 0 -14Z" fill="#87DBFF"/>`;
 if(pose==='phone')g+=`<rect x="${f*6}" y="${hy-14}" width="12" height="26" rx="3" fill="${INK}"/>`;
 if(bubble)g+=`<g transform="translate(${hx+f*40},${hy-70})"><rect x="${f>0?0:-150}" y="-28" width="150" height="46" rx="14" fill="#fff" ${st(2.5)}/><text x="${f>0?75:-75}" y="4" text-anchor="middle" font-size="22" font-weight="600" fill="${INK}">${bubble}</text></g>`;
 return `<g transform="translate(${x},${y}) scale(${s})" filter="url(#sk)">${g}</g>`}
/* props */
const desk=(x,y,w=360)=>`<g filter="url(#sk)"><rect x="${x}" y="${y}" width="${w}" height="18" rx="4" fill="${SHADE}" ${st(3)}/><path d="M${x+20} ${y+18} L${x+20} ${y+140} M${x+w-20} ${y+18} L${x+w-20} ${y+140}" ${st(4)}/></g>`;
const laptop=(x,y,s=1,f=1)=>`<g transform="translate(${x},${y}) scale(${s*f},${s})" filter="url(#sk)"><path d="M-70 0 L70 0 L84 8 L-84 8Z" fill="${SHADE}" ${st(3)}/><path d="M-58 0 L-70 -92 L58 -92 L70 0" fill="${TONE}" ${st(3)}/></g>`;
const chair=(x,y,f=1)=>`<g filter="url(#sk)"><path d="M${x-36} ${y-62} L${x+36} ${y-62} M${x-f*36} ${y-62} L${x-f*40} ${y-170} M${x-30} ${y-62} L${x-34} ${y} M${x+30} ${y-62} L${x+34} ${y}" fill="none" ${st(4)}/></g>`;
const clock=(x,y,r,h,m)=>{const ah=(h%12+m/60)/12*2*Math.PI,am=m/60*2*Math.PI;return `<g filter="url(#sk)"><circle cx="${x}" cy="${y}" r="${r}" fill="#fff" ${st(4)}/><path d="M${x} ${y} L${x+Math.sin(ah)*r*.5} ${y-Math.cos(ah)*r*.5} M${x} ${y} L${x+Math.sin(am)*r*.8} ${y-Math.cos(am)*r*.8}" ${st(5)}/></g>`};
const win=(x,y,w,h)=>`<g filter="url(#sk)"><rect x="${x}" y="${y}" width="${w}" height="${h}" fill="url(#hatch)" ${st(3)}/><path d="M${x+w/2} ${y} L${x+w/2} ${y+h} M${x} ${y+h/2} L${x+w} ${y+h/2}" ${st(3)}/></g>`;
const floor=(y)=>`<path d="M0 ${y} L1920 ${y}" ${st(3)} filter="url(#sk)"/>`;
const plant=(x,y)=>`<g filter="url(#sk)"><path d="M${x-26} ${y} L${x+26} ${y} L${x+20} ${y-50} L${x-20} ${y-50}Z" fill="${SHADE}" ${st(3)}/><path d="M${x} ${y-50} Q${x-40} ${y-120} ${x-10} ${y-150} M${x} ${y-50} Q${x+44} ${y-110} ${x+20} ${y-160} M${x} ${y-50} Q${x} ${y-120} ${x+2} ${y-170}" fill="none" ${st(3)}/></g>`;
/* panel frame: label bar + animatic badge */
function panelHTML(id,svg,label,extra=''){return `<div id="${id}" class="layer" style="background:${PAPER}"><div class="pcam" style="position:absolute;inset:0;transform-origin:50% 50%"><svg width="1920" height="1080" style="position:absolute;left:0;top:0">${svg}</svg>${extra}</div>
 <div class="a" style="left:28px;top:24px;height:40px;padding:0 16px;border-radius:10px;background:rgba(29,35,46,.78);color:#fff;font-size:18px;font-weight:500;display:flex;align-items:center;gap:10px">${label}</div></div>`}
const BADGE=`<div class="a" id="BADGE" style="right:28px;top:24px;height:40px;padding:0 16px;border-radius:10px;background:#fff;border:1.5px solid var(--line,#E6E8EA);font-size:17px;font-weight:600;color:var(--text-2,#4E5969);display:flex;align-items:center;gap:8px;z-index:70"><i style="width:10px;height:10px;border-radius:5px;background:var(--brand,#333);display:inline-block"></i>ANIMATIC · 预演 · scratch voices</div>`;
function pcam(id,t,a,b,s0=1,s1=1.05,ox=50,oy=50){const el=$('#'+id+' .pcam');if(!el)return;el.style.transformOrigin=`${ox}% ${oy}%`;el.style.transform=`scale(${lerp(s0,s1,eio(p(t,a,b)))})`}

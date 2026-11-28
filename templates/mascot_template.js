// Generic jelly mascot. Same interface as any mascot used by film_template.html:
//   el.innerHTML = mascotSVG('ma');  setMascot(el, state)  — call setMascot every frame.
// Anchor = feet at local (100,200). Colours come from brand.css variables (--brand, --brand-soft, --grad-*).
// Replace the body path with your own character; keep the class names so setMascot keeps working.
// state: {x,y,k,sx,sy,rot,op, lookX,lookY, closed,happy,blush,wide,mouth,ex,spark,
//         hands:{L:[x,y,rot,s],R:[x,y,rot,s]}, prop:{type:'card'|'note'|'sign'|'hat',x,y,s,r,op}, hat,hatY,hatRot}
function mascotSVG(pre) {
  const P = pre || 'm';
  return `<svg width="200" height="210" viewBox="0 0 200 210" style="overflow:visible;display:block">
 <defs>
  <linearGradient id="${P}Body" x1="0" y1="0" x2="0" y2="1"><stop offset="0" style="stop-color:#ffffff"/><stop offset=".35" style="stop-color:var(--brand-soft,#EEF2FF)"/><stop offset="1" style="stop-color:var(--brand,#4F46E5)"/></linearGradient>
  <radialGradient id="${P}Shine" cx=".35" cy=".25" r=".5"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
 </defs>
 <ellipse class="m-shadow" cx="100" cy="203" rx="58" ry="8" fill="#000" opacity=".16"/>
 <g class="m-body">
  <path d="M100 30 C150 30 176 72 176 122 C176 170 146 200 100 200 C54 200 24 170 24 122 C24 72 50 30 100 30 Z" fill="url(#${P}Body)" style="stroke:var(--brand,#4F46E5);stroke-opacity:.25" stroke-width="2"/>
  <ellipse cx="78" cy="70" rx="34" ry="22" fill="url(#${P}Shine)"/>
  <g class="m-face">
   <g class="m-eyeL"><ellipse cx="78" cy="112" rx="9" ry="12" style="fill:var(--text-1,#111827)"/><circle cx="81" cy="107" r="3" fill="#fff"/></g>
   <g class="m-eyeR"><ellipse cx="122" cy="112" rx="9" ry="12" style="fill:var(--text-1,#111827)"/><circle cx="125" cy="107" r="3" fill="#fff"/></g>
   <path class="m-lidL" d="M68 112 Q78 120 88 112" fill="none" style="stroke:var(--text-1,#111827)" stroke-width="4" stroke-linecap="round" opacity="0"/>
   <path class="m-lidR" d="M112 112 Q122 120 132 112" fill="none" style="stroke:var(--text-1,#111827)" stroke-width="4" stroke-linecap="round" opacity="0"/>
   <path class="m-happyL" d="M68 116 Q78 104 88 116" fill="none" style="stroke:var(--text-1,#111827)" stroke-width="4.5" stroke-linecap="round" opacity="0"/>
   <path class="m-happyR" d="M112 116 Q122 104 132 116" fill="none" style="stroke:var(--text-1,#111827)" stroke-width="4.5" stroke-linecap="round" opacity="0"/>
   <ellipse class="m-blushL" cx="64" cy="132" rx="10" ry="6" fill="#FF8FA3" opacity="0"/>
   <ellipse class="m-blushR" cx="136" cy="132" rx="10" ry="6" fill="#FF8FA3" opacity="0"/>
   <path class="m-smile" d="M90 136 Q100 144 110 136" fill="none" style="stroke:var(--text-1,#111827)" stroke-width="4" stroke-linecap="round"/>
   <ellipse class="m-mouth" cx="100" cy="140" rx="8" ry="10" style="fill:var(--text-1,#111827)" opacity="0"/>
  </g>
  <g class="m-hat" opacity="0"><path d="M50 52 C52 10 148 10 150 52 Z" style="fill:var(--brand,#4F46E5)"/><rect x="38" y="46" width="124" height="12" rx="6" style="fill:var(--text-1,#111827)" opacity=".85"/></g>
 </g>
 <g class="m-props">
  <g class="pp-card" opacity="0"><rect x="-58" y="-38" width="116" height="76" rx="12" fill="#fff" style="stroke:var(--brand,#4F46E5)" stroke-width="4"/><rect x="-40" y="-18" width="62" height="9" rx="4.5" style="fill:var(--text-1,#111827)"/><rect x="-40" y="0" width="44" height="8" rx="4" style="fill:var(--line,#E5E7EB)"/><circle cx="34" cy="16" r="10" style="fill:var(--brand,#4F46E5)"/></g>
  <g class="pp-note" opacity="0"><ellipse cx="-12" cy="22" rx="17" ry="12" transform="rotate(-20 -12 22)" style="fill:var(--brand,#4F46E5)"/><rect x="2" y="-40" width="7" height="62" rx="3" style="fill:var(--brand,#4F46E5)"/><path d="M8 -40 C30 -30 34 -14 22 0 C28 -16 20 -22 8 -24 Z" style="fill:var(--brand,#4F46E5)"/></g>
  <g class="pp-sign" opacity="0"><rect x="-5" y="10" width="10" height="70" rx="5" style="fill:var(--line,#E5E7EB)"/><circle cx="0" cy="-10" r="46" fill="#fff" style="stroke:var(--brand,#4F46E5)" stroke-width="6"/><text class="pp-signtext" x="0" y="0" text-anchor="middle" font-size="28" style="font-weight:var(--w-max,700);fill:var(--text-1,#111827)" font-family="Inter,sans-serif">Shh</text></g>
  <g class="pp-hat" opacity="0"><path d="M-50 12 C-48 -30 48 -30 50 12 Z" style="fill:var(--brand,#4F46E5)"/><rect x="-62" y="6" width="124" height="12" rx="6" style="fill:var(--text-1,#111827)" opacity=".85"/></g>
 </g>
 <g class="m-handL"><ellipse cx="0" cy="0" rx="15" ry="13" fill="#fff" style="stroke:var(--brand,#4F46E5)" stroke-width="3"/></g>
 <g class="m-handR"><ellipse cx="0" cy="0" rx="15" ry="13" fill="#fff" style="stroke:var(--brand,#4F46E5)" stroke-width="3"/></g>
 <g class="m-ex" opacity="0"><rect x="186" y="10" width="14" height="48" rx="7" style="fill:var(--brand,#4F46E5)"/><circle cx="193" cy="74" r="8" style="fill:var(--brand,#4F46E5)"/></g>
 <g class="m-spark" opacity="0"><path d="M176 40 l6 -16 l6 16 l16 6 l-16 6 l-6 16 l-6 -16 l-16 -6 Z" style="fill:var(--warn,#D97706)"/></g>
</svg>`;
}
function setMascot(el, s) {
  const q = c => el.querySelector(c), op = (c, v) => q(c).setAttribute('opacity', v);
  const k = s.k ?? 1, sx = (s.sx ?? 1) * k, sy = (s.sy ?? 1) * k;
  el.style.opacity = s.op ?? 1;
  el.style.transform = `translate(${s.x ?? 0}px,${s.y ?? 0}px) rotate(${s.rot ?? 0}deg) scale(${sx},${sy}) translate(-100px,-200px)`;
  const lx = s.lookX ?? 0, ly = s.lookY ?? 0;
  q('.m-face').setAttribute('transform', `translate(${lx * 1.4} ${ly * 1.2})`);
  const closed = s.closed ?? 0, happy = s.happy ?? 0, wide = s.wide ?? 0;
  const eyeS = (1 - Math.max(closed, happy)) * (1 + .25 * wide);
  ['.m-eyeL', '.m-eyeR'].forEach((c, i) => { const cx = i ? 122 : 78; q(c).setAttribute('transform', `translate(${cx} 112) scale(${1 + .2 * wide} ${Math.max(.02, eyeS)}) translate(${-cx} -112)`) });
  op('.m-lidL', closed > .5 && happy < .5 ? 1 : 0); op('.m-lidR', closed > .5 && happy < .5 ? 1 : 0);
  op('.m-happyL', happy); op('.m-happyR', happy);
  op('.m-blushL', s.blush ?? 0); op('.m-blushR', s.blush ?? 0);
  const m = s.mouth ?? 0; op('.m-mouth', m); q('.m-mouth').setAttribute('ry', 2 + 10 * m); op('.m-smile', 1 - m);
  op('.m-hat', s.hat ?? 0); q('.m-hat').setAttribute('transform', `translate(0 ${s.hatY ?? 0}) rotate(${s.hatRot ?? 0} 100 50)`);
  op('.m-ex', s.ex ?? 0); op('.m-spark', s.spark ?? 0);
  const H = s.hands || {}, L = H.L || [22, 150, 0, 1], R = H.R || [178, 150, 0, 1];
  q('.m-handL').setAttribute('transform', `translate(${L[0]} ${L[1]}) rotate(${L[2] || 0}) scale(${L[3] ?? 1})`);
  q('.m-handR').setAttribute('transform', `translate(${R[0]} ${R[1]}) rotate(${R[2] || 0}) scale(${R[3] ?? 1})`);
  ['card', 'note', 'sign', 'hat'].forEach(t => op('.pp-' + t, 0));
  if (s.prop && s.prop.type) {
    const p = s.prop, g = q('.pp-' + p.type);
    if (g) { g.setAttribute('opacity', p.op ?? 1); g.setAttribute('transform', `translate(${p.x ?? 100} ${p.y ?? 120}) rotate(${p.r ?? 0}) scale(${p.s ?? 1})`) }
    if (p.type === 'sign' && p.text) q('.pp-signtext').textContent = p.text;
  }
}

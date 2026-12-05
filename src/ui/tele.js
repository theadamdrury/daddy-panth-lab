/* ===== v2 telemetry engine: Overview tab, combo-lab burn-down gauge, shortcuts. Every number comes from the lab's own sim via window.V2A. ===== */
(function(){
const A=window.V2A;if(!A)return;
const $=s=>document.querySelector(s),esc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
const fmt=n=>Math.round(n).toLocaleString('en-US'),f1=n=>(Math.round(n*10)/10).toFixed(1);
const mmss=m=>{const t=Math.round(m*60);return Math.floor(t/60)+':'+String(t%60).padStart(2,'0')};
const NS='http://www.w3.org/2000/svg';
const CAT={ability:['Abilities','#f2f3f5'],auto:['Autos','#5b9dff'],keystone:['Keystone','#ff5c35'],rune:['Minor runes','#8d9198'],item:['Item procs','#4a6fa5'],spell:['Ignite','#ffb347']};
const CATK=Object.keys(CAT);
const SER=['#f2f3f5','#5b9dff','#ff5c35','#8d9198'];
const DDV='16.23.1',DD='https://ddragon.leagueoflegends.com/cdn/'+DDV+'/img/',CDR='https://raw.communitydragon.org/latest/plugins/rcp-be-lol-game-data/global/default/';
const cid=n=>(A.champEx[n]||String(n).replace(/[^A-Za-z]/g,''));
const champImg=n=>DD+'champion/'+cid(n)+'.png';
const store={get(k,d){try{const v=localStorage.getItem('v2t:'+A.id+':'+k);return v==null?d:JSON.parse(v)}catch(e){return d}},set(k,v){try{localStorage.setItem('v2t:'+A.id+':'+k,JSON.stringify(v))}catch(e){}}};
const S={lane:store.get('lane',A.lane()),t:store.get('t',null),L:store.get('L',null),scLane:null};
if(!A.lanes.some(l=>l[0]===S.lane))S.lane=A.lanes[0][0];
/* ---------- tooltip ---------- */
const tip=document.createElement('div');tip.className='v2tip';tip.hidden=true;document.body.appendChild(tip);
function showTip(html,x,y){tip.innerHTML=html;tip.hidden=false;const r=tip.getBoundingClientRect();let L=x+18,T=y+18;if(L+r.width>innerWidth-10)L=x-r.width-18;if(T+r.height>innerHeight-10)T=Math.max(8,y-r.height-18);tip.style.left=L+'px';tip.style.top=T+'px'}
function hideTip(){tip.hidden=true}
/* ---------- core math adapters ---------- */
function minuteFor(L,lane){for(let m=0;m<=45;m+=0.25){if(A.levelAt(m,lane)>=L)return m}return null}
const CACHE=new Map();
function run(o){const k=JSON.stringify(o)+'|'+A.sig();if(CACHE.has(k))return CACHE.get(k);const r=A.run(o);CACHE.set(k,r);if(CACHE.size>4000)CACHE.clear();return r}
function levelSeries(lane,t,combo){const cap=A.cap(lane),pts=[];for(let L=1;L<=cap;L++){const m=minuteFor(L,lane);if(m==null)continue;const r=run({lane,L,m,combo,t});pts.push({x:L,y:r.pct,m,r})}return pts}
function catSum(r){const o={};CATK.forEach(k=>o[k]=0);r.hits.forEach(h=>{o[h.cat]=(o[h.cat]||0)+h.d});return o}
function mathLines(r){const t=r.tgt;const ph=t.arEff!=null?100/(100+t.arEff):null,mg=t.mrEff!=null?100/(100+t.mrEff):null;
  return `<div class="m">Target: <b>${fmt(t.hp)}</b> HP · armor <b>${fmt(t.ar)}</b>${t.arEff!=null&&Math.round(t.arEff)!==Math.round(t.ar)?` → <b>${fmt(t.arEff)}</b> after your pen`:''} · MR <b>${fmt(t.mr)}</b>${t.mrEff!=null&&Math.round(t.mrEff)!==Math.round(t.mr)?` → <b>${fmt(t.mrEff)}</b>`:''}<br>${ph!=null?`Physical × 100/(100+${fmt(t.arEff)}) = <b>×${ph.toFixed(3)}</b>`:''}${ph!=null&&mg!=null?' · ':''}${mg!=null?`Magic × 100/(100+${fmt(t.mrEff)}) = <b>×${mg.toFixed(3)}</b>`:''}<br>You: ${r.you}</div>`}
function hitTable(r,n){const hs=r.hitsAgg.slice(0,n||7);return `<table>${hs.map(h=>`<tr><td><i class="sw" style="background:${CAT[h.cat][1]}"></i>${esc(h.n)}</td><td class="n">${fmt(h.d)}</td></tr>`).join('')}</table>`}
/* ---------- generic XY chart ---------- */
function niceMax(v){const p=Math.pow(10,Math.floor(Math.log10(Math.max(v,1))));for(const k of [1,1.2,1.5,2,2.5,3,4,5,6,8,10])if(k*p>=v)return k*p;return 10*p}
function el(tag,attrs,parent){const e=document.createElementNS(NS,tag);for(const k in attrs)e.setAttribute(k,attrs[k]);if(parent)parent.appendChild(e);return e}
function xy(host,C){
  const W=Math.max(320,host.clientWidth),H=C.h||340,M={l:52,r:C.right?52:22,t:22,b:34},iw=W-M.l-M.r,ih=H-M.t-M.b;
  let svg=host.querySelector('svg.v2svg');const first=!svg;
  if(first){svg=el('svg',{class:'v2svg'+(RM?'':' draw')},host);svg._g={grid:el('g',{class:'grid'},svg),band:el('g',{},svg),ax:el('g',{class:'ax'},svg),area:el('g',{},svg),lines:el('g',{},svg),vl:el('g',{},svg),pts:el('g',{},svg),cur:el('g',{},svg),hov:el('g',{},svg)};}
  svg.setAttribute('viewBox',`0 0 ${W} ${H}`);svg.setAttribute('height',H);
  const g=svg._g,X=v=>M.l+(v-C.x[0])/(C.x[1]-C.x[0])*iw,Y=v=>M.t+ih-(v-C.y[0])/(C.y[1]-C.y[0])*ih,Y2=C.right?v=>M.t+ih-(v-C.right.y[0])/(C.right.y[1]-C.right.y[0])*ih:null;
  g.grid.innerHTML='';g.band.innerHTML='';g.ax.innerHTML='';g.vl.innerHTML='';g.cur.innerHTML='';
  (C.yTicks||[]).forEach(v=>{el('line',{x1:M.l,x2:W-M.r,y1:Y(v),y2:Y(v),class:v===C.zero?'z':''},g.grid);const t=el('text',{x:M.l-10,y:Y(v)+3.5,'text-anchor':'end'},g.ax);t.textContent=C.yFmt?C.yFmt(v):v});
  (C.xTicks||[]).forEach(v=>{el('line',{x1:X(v),x2:X(v),y1:M.t+ih,y2:M.t+ih+5},g.ax);const t=el('text',{x:X(v),y:M.t+ih+19,'text-anchor':'middle'},g.ax);t.textContent=C.xFmt?C.xFmt(v):v});
  if(C.right)(C.right.ticks||[]).forEach(v=>{const t=el('text',{x:W-M.r+10,y:Y2(v)+3.5,'text-anchor':'start'},g.ax);t.textContent=C.right.fmt?C.right.fmt(v):v});
  el('line',{x1:M.l,x2:W-M.r,y1:M.t+ih,y2:M.t+ih},g.ax);
  if(C.xLabel){const t=el('text',{x:W-M.r,y:H-2,'text-anchor':'end'},g.ax);t.textContent=C.xLabel}
  if(C.yLabel){const t=el('text',{x:M.l-10,y:M.t-9,'text-anchor':'end'},g.ax);t.textContent=C.yLabel}
  (C.bands||[]).forEach(b=>{el('rect',{x:X(b.x0),y:M.t,width:Math.max(0,X(b.x1)-X(b.x0)),height:ih,class:'band'},g.band);const t=el('text',{x:X(b.x0)+8,y:M.t+14,class:'band-t'},g.band);t.textContent=b.label});
  (C.vlines||[]).forEach(v=>{el('line',{x1:X(v.x),x2:X(v.x),y1:M.t,y2:M.t+ih,class:'vl',stroke:v.color||'#5b9dff'},g.vl);const t=el('text',{x:X(v.x)+(v.anchor==='end'?-6:6),y:M.t+(v.dy||28),'text-anchor':v.anchor||'start',fill:v.color||'#5b9dff'},g.vl);t.textContent=v.label});
  (C.hlines||[]).forEach(v=>{el('line',{x1:M.l,x2:W-M.r,y1:Y(v.y),y2:Y(v.y),class:'vl',stroke:v.color||'#ff5c35'},g.vl);const t=el('text',{x:W-M.r-4,y:Y(v.y)+14,'text-anchor':'end',fill:v.color||'#ff5c35'},g.vl);t.textContent=v.label});
  const keep=new Set();
  C.series.forEach(s=>{const YY=s.axis==='right'?Y2:Y;const P=s.pts.filter(p=>p.y!=null);if(!P.length)return;
    let d='';P.forEach((p,i)=>{const x=X(p.x),y=YY(p.y);if(s.step&&i){d+=`H${x.toFixed(1)}V${y.toFixed(1)}`}else d+=(i?'L':'M')+x.toFixed(1)+','+y.toFixed(1)});
    let path=g.lines.querySelector(`[data-s="${s.id}"]`);
    if(!path){path=el('path',{class:'ln','data-s':s.id},g.lines);path.setAttribute('d',d);path.style.d=`path("${d}")`;try{const L=path.getTotalLength();path.style.setProperty('--len',L)}catch(e){}}
    else path.style.d=`path("${d}")`;
    path.setAttribute('stroke',s.color);path.style.strokeWidth=s.w||2;path.style.strokeDasharray=s.dash||'';if(s.dash)path.style.animation='none';path.style.opacity=s.op==null?1:s.op;keep.add('l'+s.id);
    if(s.area){const ad=d+`L${X(P[P.length-1].x).toFixed(1)},${(M.t+ih).toFixed(1)}L${X(P[0].x).toFixed(1)},${(M.t+ih).toFixed(1)}Z`;let a=g.area.querySelector(`[data-s="${s.id}"]`);if(!a){a=el('path',{class:'ar','data-s':s.id},g.area);a.setAttribute('d',ad)}a.style.d=`path("${ad}")`;a.setAttribute('fill',s.color);keep.add('a'+s.id)}
    if(s.dots){P.forEach(p=>{const id=s.id+'-'+p.x;let c=g.pts.querySelector(`[data-p="${id}"]`);if(!c){c=el('circle',{class:'pt','data-p':id,r:0},g.pts);c.style.cx=X(p.x)+'px';c.style.cy=YY(p.y)+'px'}c.style.cx=X(p.x)+'px';c.style.cy=YY(p.y)+'px';c.setAttribute('r',p.rad||3);c.setAttribute('fill',s.color);c.dataset.v=p.y;c.dataset.x=p.x;c.dataset.sid=s.id;keep.add('p'+id)})}
  });
  g.lines.querySelectorAll('path').forEach(p=>{if(!keep.has('l'+p.dataset.s))p.remove()});g.area.querySelectorAll('path').forEach(p=>{if(!keep.has('a'+p.dataset.s))p.remove()});g.pts.querySelectorAll('circle').forEach(p=>{if(!keep.has('p'+p.dataset.p))p.remove()});
  if(C.cursor!=null){const x=X(C.cursor);el('line',{x1:x,x2:x,y1:M.t,y2:M.t+ih,class:'cur'},g.cur);const r=el('rect',{x:x-15,y:M.t+ih+6,width:30,height:16,fill:'#f2f3f5'},g.cur);const t=el('text',{x,y:M.t+ih+17.5,'text-anchor':'middle',class:'curlbl'},g.cur);t.textContent=(C.curFmt||(v=>v))(C.cursor)}
  // hover layer
  g.hov.innerHTML='';const hl=el('line',{class:'hov',y1:M.t,y2:M.t+ih,x1:-9,x2:-9},g.hov);const ov=el('rect',{x:M.l,y:M.t,width:iw,height:ih,fill:'transparent',style:'cursor:crosshair'},g.hov);
  const xs=[...new Set(C.series.flatMap(s=>s.pts.map(p=>p.x)))].sort((a,b)=>a-b);
  const near=e=>{const b=svg.getBoundingClientRect(),vx=(e.clientX-b.left)*W/b.width,xv=C.x[0]+(vx-M.l)/iw*(C.x[1]-C.x[0]);let best=xs[0];xs.forEach(v=>{if(Math.abs(v-xv)<Math.abs(best-xv))best=v});return best};
  ov.onmousemove=e=>{const v=near(e);hl.setAttribute('x1',X(v));hl.setAttribute('x2',X(v));if(C.tip)showTip(C.tip(v),e.clientX,e.clientY)};
  ov.onmouseleave=()=>{hl.setAttribute('x1',-9);hl.setAttribute('x2',-9);hideTip()};
  ov.onclick=e=>{if(C.onPick)C.onPick(near(e))};
  if(first&&!RM)setTimeout(()=>svg.classList.remove('draw'),1500);
  return svg;
}
function seg(host,opts,val,cb){host.innerHTML=opts.map(([v,l])=>`<button type="button" data-v="${esc(v)}" aria-pressed="${String(v)===String(val)}">${esc(l)}</button>`).join('');host.querySelectorAll('button').forEach(b=>b.onclick=()=>{host.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',x===b));cb(b.dataset.v)})}
function countUp(elm,to,dec,suffix){if(RM||!elm){if(elm)elm.innerHTML=(dec?to.toFixed(dec):fmt(to))+(suffix||'');return}const t0=performance.now(),D=900;const step=t=>{const k=Math.min(1,(t-t0)/D),e=1-Math.pow(1-k,3),v=to*e;elm.innerHTML=(dec?v.toFixed(dec):fmt(v))+(suffix||'');if(k<1)requestAnimationFrame(step)};requestAnimationFrame(step)}
/* ---------- Overview tab ---------- */
const sec=document.getElementById('v2tele');
function targetOpts(){return A.targets}
function curT(){if(!S.t||!A.targets.some(t=>t[0]===S.t))S.t=A.target0(S.lane);return S.t}
function draw(first){
  if(!sec||sec.hidden)return;
  const lane=S.lane,snap=A.snap[lane]||{},cap=A.cap(lane),t=curT();
  if(S.L==null||S.L>cap)S.L=cap;
  // hero
  const ro=$('#v2ro');
  const main=A.combos[A.mainCombo][0];
  const capM=minuteFor(cap,lane),capR=capM!=null?run({lane,L:cap,m:capM,combo:main,t}):null;
  const qm=A.questMin(lane);
  const cells=[['Win rate',snap.wr,2,'%',`Emerald+ · ${A.laneName(lane)}`,'acc'],['Games',snap.n,0,'','lolalytics · 26.23'],['Pick rate',snap.pr,2,'%','share of games'],['Ban rate',snap.br,2,'%','all lanes'],['Tier',null,0,'',`rank ${snap.rank||'—'}`,'',snap.t||'—'],['Your record',null,0,'',A.recordNote,'',A.record],['Level cap',cap,0,'',qm!=null?(lane==='top'?`20 after quest ${mmss(qm)}`:`quest ${mmss(qm)} · +8%`):'support pace'],[`${A.combos[A.mainCombo][1]} @ ${cap}`,capR?capR.pct:null,1,'%',`vs ${A.targetName(t)}`,'hot']];
  ro.innerHTML=cells.map(c=>`<div class="${c[5]||''}"><span>${esc(c[0])}</span><b data-to="${c[1]==null?'':c[1]}" data-dec="${c[2]}" data-suf="${c[3]}">${c[6]!=null?esc(c[6]):'—'}</b><em>${esc(c[4]||'')}</em></div>`).join('');
  ro.querySelectorAll('b[data-to]').forEach(b=>{if(b.dataset.to==='')return;const v=+b.dataset.to;if(first)countUp(b,v,+b.dataset.dec,b.dataset.suf?`<small>${b.dataset.suf}</small>`:'');else b.innerHTML=(+b.dataset.dec?v.toFixed(+b.dataset.dec):fmt(v))+(b.dataset.suf?`<small>${b.dataset.suf}</small>`:'')});
  seg($('#v2laneSeg'),A.lanes,lane,v=>{S.lane=v;store.set('lane',v);S.L=null;draw(false)});
  seg($('#v2tSeg'),targetOpts().map(x=>[x[0],x[1]]),t,v=>{S.t=v;store.set('t',v);draw(false)});
  drawCurve(lane,t,cap);drawStack(lane,t,cap);drawScatter(lane);drawKeys(lane);drawPower(lane,t);drawItems(lane);
  $('#v2build').innerHTML=A.buildText();
}
function drawCurve(lane,t,cap){
  const host=$('#v2curveC'),series=A.combos.slice(0,4).map((c,i)=>({id:c[0],name:c[1],color:SER[i],pts:levelSeries(lane,t,c[0]),dots:true,area:i===0,w:i===0?2.4:1.6}));
  const ymax=niceMax(Math.max(100,...series.flatMap(s=>s.pts.map(p=>p.y)))*1.06);
  const qm=A.questMin(lane),qL=qm!=null?A.levelAt(qm+0.001,lane):null;
  const yt=[];for(let v=0;v<=ymax;v+=ymax>200?50:25)yt.push(v);
  xy(host,{h:360,x:[1,20],y:[0,ymax],xTicks:[1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20],yTicks:yt,yFmt:v=>v+'%',xLabel:'CHAMPION LEVEL',yLabel:'% OF TARGET HP',
    bands:lane==='top'?[{x0:18,x1:20,label:'TOP ONLY · AFTER QUEST'}]:[],
    vlines:[...(lane!=='top'?[{x:18,label:lane==='mid'?'MID CAP 18':'CAP 18',color:'#ff5c35',anchor:'end',dy:14}]:[]),...(qL?[{x:qL,label:`QUEST ${mmss(qm)}`,color:'#5b9dff',dy:lane==='top'?32:30}]:[])],
    hlines:[{y:100,label:'KILL LINE'}],series,cursor:S.L,curFmt:v=>'L'+v,
    onPick:v=>{if(v>cap)return;S.L=v;store.set('L',v);drawCurve(lane,t,cap);drawStack(lane,t,cap)},
    tip:L=>{const rows=series.map(s=>[s,s.pts.find(p=>p.x===L)]).filter(x=>x[1]);if(!rows.length)return `<h4>Level ${L}</h4><p>Not reachable in this lane (cap ${cap}).</p>`;const r0=rows[0][1];
      return `<h4>Level ${L} · ${mmss(r0.m)}${A.questOn(r0.m,lane)?' · quest done':''}</h4><table>${rows.map(([s,p])=>`<tr><td><i class="sw" style="background:${s.color}"></i>${esc(s.name)}</td><td class="n">${f1(p.y)}% · ${fmt(p.r.dmg)}</td></tr>`).join('')}</table>${mathLines(r0.r)}<div class="m">Earliest minute this level is reached on the ${A.laneName(lane).toLowerCase()} pace; same build as your Combo lab.</div>`}});
  $('#v2curveLeg').innerHTML=series.map(s=>`<span><i style="background:${s.color}"></i>${esc(s.name)}</span>`).join('')+`<span><i style="background:#ff5c35;height:1px"></i>Kill line</span>`;
}
function drawStack(lane,t,cap){
  const L=Math.min(S.L,cap),m=minuteFor(L,lane);const lv=$('#v2lvl');
  lv.innerHTML=`<b>L${L}</b><input type="range" min="1" max="${cap}" value="${L}" aria-label="Level"><span>${m!=null?mmss(m)+(A.questOn(m,lane)?' · quest done':''):''}<br>vs ${esc(A.targetName(t))}</span>`;
  lv.querySelector('input').oninput=e=>{S.L=+e.target.value;store.set('L',S.L);drawStack(lane,t,cap);drawCurve(lane,t,cap)};
  const host=$('#v2stackC');const rows=A.combos.map(c=>{const r=run({lane,L,m,combo:c[0],t});return {c,r,cs:catSum(r)}});
  const max=Math.max(100,...rows.map(x=>x.r.pct))*1.04;
  if(host.dataset.n!==String(rows.length)){host.dataset.n=rows.length;host.innerHTML=rows.map((x,i)=>`<div class="v2sb-r" data-i="${i}"><div class="v2sb-l"></div><div class="v2sb-v"></div><div class="v2sb-b">${CATK.map(k=>`<i data-k="${k}" style="background:${CAT[k][1]}"></i>`).join('')}<span class="kl"></span></div></div>`).join('')}
  rows.forEach((x,i)=>{const row=host.querySelector(`[data-i="${i}"]`);row.querySelector('.v2sb-l').innerHTML=`${esc(x.c[1])}<small>${esc(x.c[2])}</small>`;const v=row.querySelector('.v2sb-v');v.textContent=f1(x.r.pct)+'%';v.classList.toggle('kill',x.r.pct>=100);v.dataset.v=x.r.pct;
    CATK.forEach(k=>{const s=row.querySelector(`i[data-k="${k}"]`);const w=x.cs[k]/x.r.thp*100/max*100;s.style.width=Math.max(0,w)+'%';s.onmousemove=e=>{const hs=x.r.hitsAgg.filter(h=>h.cat===k);showTip(`<h4>${esc(x.c[1])} · ${CAT[k][0]}</h4><div class="big">${fmt(x.cs[k])}</div><table>${hs.map(h=>`<tr><td>${esc(h.n)}</td><td class="n">${fmt(h.d)}</td></tr>`).join('')}</table><div class="m">${f1(x.cs[k]/x.r.thp*100)}% of ${fmt(x.r.thp)} HP · level ${L}</div>`,e.clientX,e.clientY)};s.onmouseleave=hideTip});
    row.querySelector('.kl').style.left=(100/max*100)+'%';
    row.querySelector('.v2sb-v').onmousemove=e=>showTip(`<h4>${esc(x.c[1])} · level ${L}</h4><div class="big">${f1(x.r.pct)}%</div>${hitTable(x.r,9)}${mathLines(x.r)}`,e.clientX,e.clientY);row.querySelector('.v2sb-v').onmouseleave=hideTip});
  $('#v2stackLeg').innerHTML=CATK.filter(k=>rows.some(x=>x.cs[k]>0)).map(k=>`<span><i class="sq" style="background:${CAT[k][1]}"></i>${CAT[k][0]}</span>`).join('');
}
function drawScatter(lane){
  const host=$('#v2scC');const lanes=A.lanes.filter(l=>window.LAB&&LAB.rows(l[0]).length);const sl=S.scLane&&lanes.some(l=>l[0]===S.scLane)?S.scLane:(lanes.some(l=>l[0]===lane)?lane:lanes[0][0]);
  seg($('#v2scSeg'),lanes,sl,v=>{S.scLane=v;drawScatter(lane)});
  const rows=LAB.rows(sl).filter(r=>r.wr!=null&&r.g>0);if(!rows.length){host.innerHTML='';return}
  const gmin=Math.min(...rows.map(r=>r.g)),gmax=Math.max(...rows.map(r=>r.g));const lx0=Math.log10(Math.min(90,gmin*.9)),lx1=Math.log10(gmax*1.15);
  const wmin=Math.floor(Math.min(...rows.map(r=>r.wr))-1),wmax=Math.ceil(Math.max(...rows.map(r=>r.wr))+1);
  const W=Math.max(320,host.clientWidth),H=420,M={l:52,r:22,t:22,b:36},iw=W-M.l-M.r,ih=H-M.t-M.b;
  const X=g=>M.l+(Math.log10(g)-lx0)/(lx1-lx0)*iw,Y=w=>M.t+ih-(w-wmin)/(wmax-wmin)*ih;
  let svg=host.querySelector('svg');if(!svg){svg=el('svg',{class:'v2svg'},host);svg._g={grid:el('g',{class:'grid'},svg),ax:el('g',{class:'ax'},svg),q:el('g',{},svg),y:el('g',{},svg),d:el('g',{},svg),l:el('g',{},svg)}}
  svg.setAttribute('viewBox',`0 0 ${W} ${H}`);svg.setAttribute('height',H);const g=svg._g;g.grid.innerHTML='';g.ax.innerHTML='';g.q.innerHTML='';
  for(let w=Math.ceil(wmin);w<=wmax;w+=(wmax-wmin>16?4:2)){el('line',{x1:M.l,x2:W-M.r,y1:Y(w),y2:Y(w),class:w===50?'z':''},g.grid);const t=el('text',{x:M.l-10,y:Y(w)+3.5,'text-anchor':'end'},g.ax);t.textContent=w+'%'}
  [100,200,500,1000,2000,5000,10000,20000].filter(v=>Math.log10(v)>=lx0&&Math.log10(v)<=lx1).forEach(v=>{el('line',{x1:X(v),x2:X(v),y1:M.t,y2:M.t+ih},g.grid);const t=el('text',{x:X(v),y:M.t+ih+19,'text-anchor':'middle'},g.ax);t.textContent=v>=1000?(v/1000)+'k':v});
  if(Math.log10(200)>lx0){const x=X(200);el('rect',{x:M.l,y:M.t,width:x-M.l,height:ih,fill:'rgba(255,179,71,.04)'},g.q);const t=el('text',{x:M.l+8,y:M.t+14,fill:'#ffb347'},g.q);t.textContent='THIN · <200 GAMES'}
  const avg=(A.snap[sl]||{}).wr;if(avg){el('line',{x1:M.l,x2:W-M.r,y1:Y(avg),y2:Y(avg),class:'vl',stroke:'#5b9dff'},g.q);const t=el('text',{x:W-M.r-4,y:Y(avg)-6,'text-anchor':'end',fill:'#5b9dff'},g.q);t.textContent=`${A.name.toUpperCase()} ${A.laneName(sl).toUpperCase()} AVG ${avg}%`}
  const t1=el('text',{x:W-M.r,y:H-2,'text-anchor':'end'},g.ax);t1.textContent='GAMES (LOG SCALE)';const t2=el('text',{x:M.l-10,y:M.t-9,'text-anchor':'end'},g.ax);t2.textContent=A.name.toUpperCase()+' WIN RATE';
  const col=w=>w>=51?'#3ddc97':w>=49?'#c9ccd1':w>=46?'#ffb347':'#ff5c5c';
  const keep=new Set();
  rows.forEach(r=>{let c=g.d.querySelector(`[data-c="${CSS.escape(r.c)}"]`);const rad=Math.max(3.5,Math.min(15,Math.sqrt(r.g)/7));
    if(!c){c=el('circle',{class:'dot','data-c':r.c},g.d);c.style.cx=X(r.g)+'px';c.style.cy=(M.t+ih)+'px';c.setAttribute('r',0)}
    requestAnimationFrame(()=>{c.style.cx=X(r.g)+'px';c.style.cy=Y(r.wr)+'px';c.setAttribute('r',rad)});
    const thin=r.g<200;c.setAttribute('fill',thin?'transparent':col(r.wr));c.setAttribute('fill-opacity',thin?0:.82);c.setAttribute('stroke',thin?col(r.wr):'#000');c.setAttribute('stroke-dasharray',thin?'2 2':'');c.setAttribute('stroke-width',thin?1.4:1);c.dataset.wr=r.wr;c.dataset.g=r.g;keep.add(r.c);
    c.onmousemove=e=>showTip(`<h4><img src="${champImg(r.c)}" alt="">${esc(r.c)} · ${A.laneName(sl)}${thin?'<span class="v2thin">THIN</span>':''}</h4><div class="big">${r.wr.toFixed(2)}%</div><table><tr><td>Games</td><td class="n">${fmt(r.g)}</td></tr><tr><td>vs 50%</td><td class="n">${(r.wr-50>=0?'+':'')+(r.wr-50).toFixed(2)} pp</td></tr>${avg?`<tr><td>vs ${esc(A.name)} ${A.laneName(sl).toLowerCase()} average</td><td class="n">${(r.wr-avg>=0?'+':'')+(r.wr-avg).toFixed(2)} pp</td></tr>`:''}<tr><td>95% margin</td><td class="n">±${(196*Math.sqrt(.25/r.g)).toFixed(1)} pp</td></tr></table>${(()=>{const y=window.V3Y&&V3Y.mu(sl,r.c);return y&&y.n?`<div class="v3tipyou">Ladder <b>${r.wr.toFixed(1)}%</b> / You <b>${Math.round(y.wr)}%</b> (${y.n} game${y.n>1?'s':''}, ${y.w}–${y.l}) · ${esc(V3Y.filterText())}</div>`:''})()}<div class="m">${esc(LAB.tierOf(r.wr)[0])} · lolalytics Emerald+ 26.23 · click to open the matchup</div>`,e.clientX,e.clientY);
    c.onmouseleave=hideTip;c.onclick=()=>{hideTip();try{LAB.open(sl,r.c)}catch(e){}}});
  g.d.querySelectorAll('circle').forEach(c=>{if(!keep.has(c.dataset.c))c.remove()});
  g.y.innerHTML='';let ny=0;if(window.V3Y)rows.forEach(r=>{const y=V3Y.mu(sl,r.c);if(!y.n)return;ny++;const rad=Math.max(3.5,Math.min(15,Math.sqrt(r.g)/7))+5;const x=X(r.g),yy=Y(r.wr);el('circle',{cx:x,cy:yy,r:rad,fill:'none',stroke:'#5b9dff','stroke-width':1.6,class:'v3yr'},g.y);if(y.n>=2){const t=el('text',{x:x,y:yy-rad-4,'text-anchor':'middle',class:'v3yt',fill:y.wr>=50?'#5b9dff':'#ff5c35'},g.y);t.textContent=`${y.w}–${y.l}`}});
  g.l.innerHTML='';const big=rows.filter(r=>r.g>=400).sort((a,b)=>b.wr-a.wr);[...big.slice(0,4),...big.slice(-4)].forEach(r=>{const t=el('text',{class:'dlbl',x:X(r.g)+Math.max(3.5,Math.min(15,Math.sqrt(r.g)/7))+5,y:Y(r.wr)+3.5},g.l);t.textContent=r.c});
  $('#v2scN').innerHTML=`<b>${rows.length}</b> opponents with 100+ games · <b>${rows.filter(r=>r.g<200).length}</b> thin (dashed) · dot size = games · hover for the numbers, click to open the matchup.${window.V3Y?(ny?` <b style="color:#5b9dff">Blue rings = opponents you've played</b> (W–L shown from 2 games, ${esc(V3Y.filterText())}; hover for the full line).`:` No logged games vs these opponents on ${esc(V3Y.filterText())} yet.`):''}`;
}
function drawKeys(lane){const sn=A.snap[lane];const host=$('#v2keysC');if(!sn){host.innerHTML='';return}
  const ks=sn.keystones.slice(0,6),mx=Math.max(...ks.map(k=>k[2]));
  host.innerHTML=ks.map(k=>{const d=k[1]-sn.wr,cls=d>.5?'up':d<-.5?'dn':'eq',ic=A.perk[k[0]];return `<div class="v2kb-r">${ic?`<img src="${CDR+ic}" alt="" loading="lazy" onerror="this.replaceWith(Object.assign(document.createElement('span'),{className:'ph'}))">`:'<span class="ph"></span>'}<div><div class="v2kb-n">${esc(k[0])}${k[3]<200?'<span class="v2thin">THIN</span>':''}<small>${k[2]}% pick · ${fmt(k[3])}</small>${window.V3Y?V3Y.line(V3Y.key(lane,k[0])):''}</div><div class="v2kb-b"><i data-w="${k[2]/mx*100}"></i></div></div><div class="v2kb-w ${cls}">${k[1].toFixed(1)}%<small>${d>=0?'+':''}${d.toFixed(1)} vs avg</small></div></div>`}).join('');
  requestAnimationFrame(()=>host.querySelectorAll('.v2kb-b i').forEach(i=>i.style.width=i.dataset.w+'%'));
  $('#v2keysN').innerHTML=`Bar = pick rate, number = win rate on that keystone. Lane average <b>${sn.wr}%</b>. Emerald+ ${A.laneName(lane).toLowerCase()}, 26.23.${window.V3Y?(()=>{const y=V3Y.lane(lane);return y.n?` Blue = your games on it (${esc(V3Y.filterText())}; you're <b>${Math.round(y.wr)}%</b> over ${y.n} ${A.laneName(lane).toLowerCase()} games vs the ladder's ${sn.wr}%).`:''})():''}`;
}
function drawItems(lane){const sn=A.snap[lane];const host=$('#v2itC');if(!sn){host.innerHTML='';return}
  const row=(k,mx,kind)=>{const d=k[1]-sn.wr,cls=d>.5?'up':d<-.5?'dn':'eq',id=A.item[k[0]];const you=window.V3Y?V3Y.line(kind==='b'?V3Y.boots(lane,k[0]):V3Y.item(lane,k[0])):'';return `<div class="v2kb-r">${id?`<img src="${DD}item/${id}.png" alt="" loading="lazy">`:'<span class="ph" style="border-radius:0!important"></span>'}<div><div class="v2kb-n">${esc(k[0])}${k[3]<200?'<span class="v2thin">THIN</span>':''}<small>${k[2]}% · ${fmt(k[3])}</small>${you}</div><div class="v2kb-b"><i data-w="${k[2]/mx*100}"></i></div></div><div class="v2kb-w ${cls}">${k[1].toFixed(1)}%<small>${d>=0?'+':''}${d.toFixed(1)}</small></div></div>`};
  const fi=sn.first.slice(0,5),bo=sn.boots.filter(b=>b[0]!=='Boots').slice(0,4);
  host.innerHTML=`<div class="v2c-t" style="margin:0 0 12px">First item</div><div class="v2kb">${fi.map(k=>row(k,Math.max(...fi.map(x=>x[2])))).join('')}</div><div class="v2c-t" style="margin:22px 0 12px">Boots</div><div class="v2kb">${bo.map(k=>row(k,Math.max(...bo.map(x=>x[2])),'b')).join('')}</div><div class="v2c-t" style="margin:22px 0 10px">Most-built cores</div><table class="v2core">${sn.core.slice(0,3).map(c=>`<tr><td>${esc(c[0])}</td><td class="n">${c[1].toFixed(1)}%</td><td class="n">${fmt(c[3])}</td></tr>`).join('')}</table>`;
  requestAnimationFrame(()=>host.querySelectorAll('.v2kb-b i').forEach(i=>i.style.width=i.dataset.w+'%'));
}
function drawPower(lane,t){
  const host=$('#v2powC'),order=A.buildOrder(),main=A.combos[A.mainCombo][0],pts=[],lv=[],buys=[];let own=0;
  for(let m=1;m<=40;m++){const gold=A.gold(m);let n=0,acc=0;for(const it of order){if(acc+it.cost<=gold){acc+=it.cost;n++}else break}
    if(n>own){for(let k=own;k<n;k++)buys.push({m,it:order[k]});own=n}
    const L=A.levelAt(m,lane),items=order.slice(0,n).map(x=>x.id);const r=run({lane,L,m,combo:main,t,items});pts.push({x:m,y:r.pct,r,L,items});lv.push({x:m,y:L})}
  const ymax=niceMax(Math.max(100,...pts.map(p=>p.y))*1.08);const yt=[];for(let v=0;v<=ymax;v+=ymax>200?50:25)yt.push(v);
  const qm=A.questMin(lane);
  xy(host,{h:330,x:[1,40],y:[0,ymax],right:{y:[0,20*ymax/ymax],ticks:[1,6,11,16,20],fmt:v=>'L'+v},xTicks:[1,5,10,15,20,25,30,35,40],xFmt:v=>v+':00',yTicks:yt,yFmt:v=>v+'%',xLabel:'GAME MINUTE',yLabel:'% OF TARGET HP',
    vlines:[...(qm!=null?[{x:qm,label:lane==='top'?`TOP QUEST ${mmss(qm)} · CAP 20`:`MID QUEST ${mmss(qm)} · +8%`,color:'#5b9dff',dy:14}]:[]),...buys.map((b,i)=>({x:b.m,label:b.it.short,color:'#6c7077',dy:30+(i%3)*13}))],
    hlines:[{y:100,label:'KILL LINE'}],
    series:[{id:'lv',name:'Level',color:'#3a3e44',pts:lv,step:true,axis:'right',w:1.2},{id:'pw',name:A.combos[A.mainCombo][1],color:'#ff5c35',pts,area:true,dots:false,w:2.4}],
    tip:m=>{const p=pts.find(q=>q.x===m);if(!p)return '';return `<h4>${m}:00 · level ${p.L}${A.questOn(m,lane)?' · quest done':''}</h4><div class="big">${f1(p.y)}%</div><table><tr><td>Items owned</td><td class="n">${p.items.length?esc(order.slice(0,p.items.length).map(x=>x.short).join(' + ')):'starter'}</td></tr><tr><td>Gold earned (lab pace)</td><td class="n">${fmt(A.gold(m))}</td></tr><tr><td>Damage</td><td class="n">${fmt(p.r.dmg)}</td></tr></table>${mathLines(p.r)}`}});
  $('#v2powN').innerHTML=`${esc(A.combos[A.mainCombo][1])} against a ${esc(A.targetName(t).toLowerCase())}, with your Combo lab items bought in order as the lab's gold pace allows (finished items only, no components). Grey step = level (right axis).`;
}
/* ---------- section shell ---------- */
function mount(){
  if(!sec)return;
  sec.innerHTML=`<div class="v2t">
  <div class="v2h"><div class="v2-splash" id="v2splash"></div><div class="v2h-in">
    <div class="v2h-top"><div class="v2h-eb"><i></i><span><b>${esc(A.name)}</b> · ${esc(A.title)}</span><span>Patch 26.23</span><span>Emerald+ · pulled Dec 2, 2026</span></div><div class="v2seg" id="v2laneSeg"></div></div>
    <div><h1 class="v2h-name">${esc(A.name)}</h1><p class="v2h-sub">${A.sub}</p></div>
    <div class="v2h-ro" id="v2ro"></div></div></div>
  <div class="v2g">
    <div class="v2c s8"><div class="v2c-h"><div><div class="v2c-t">Damage vs level · simulator</div><h3>How hard each combo hits, level 1 to ${'20'}</h3></div><div class="v2c-ctl"><div class="v2seg" id="v2tSeg"></div></div></div>
      <div id="v2curveC"></div><div class="v2leg" id="v2curveLeg"></div><p class="v2c-n" id="v2build"></p></div>
    <div class="v2c s4"><div class="v2c-h"><div><div class="v2c-t">Breakdown · where the damage comes from</div><h3>Every combo at one level</h3></div></div>
      <div class="v2lvl" id="v2lvl"></div><div class="v2sb" id="v2stackC"></div><div class="v2leg" id="v2stackLeg" style="margin-top:16px"></div><p class="v2c-n">Bar = share of the target's HP, segmented by source. The orange tick is the kill line. Hover a segment for the hits inside it.</p></div>
    <div class="v2c s8"><div class="v2c-h"><div><div class="v2c-t">Matchups · win rate vs sample size</div><h3>Every opponent, sized by games played</h3></div><div class="v2c-ctl"><div class="v2seg" id="v2scSeg"></div></div></div>
      <div id="v2scC"></div><div class="v2leg"><span><i class="sq" style="background:#3ddc97"></i>51%+</span><span><i class="sq" style="background:#c9ccd1"></i>49–51%</span><span><i class="sq" style="background:#ffb347"></i>46–49%</span><span><i class="sq" style="background:#ff5c5c"></i>under 46%</span><span><i class="ring"></i>under 200 games</span></div><p class="v2c-n" id="v2scN"></p></div>
    <div class="v2c s4"><div class="v2c-h"><div><div class="v2c-t">Keystones · Emerald+ 26.23</div><h3>What the ladder runs, and what wins</h3></div></div><div class="v2kb" id="v2keysC"></div><p class="v2c-n" id="v2keysN"></p></div>
    <div class="v2c s7"><div class="v2c-h"><div><div class="v2c-t">Power curve · by minute</div><h3>Item spikes and the quest, on the clock</h3></div></div><div id="v2powC"></div><p class="v2c-n" id="v2powN"></p></div>
    <div class="v2c s5"><div class="v2c-h"><div><div class="v2c-t">Items · Emerald+ 26.23</div><h3>First buys, boots and cores</h3></div></div><div id="v2itC"></div></div>
  </div></div>`;
  const sp=$('#v2splash'),img=new Image();img.onload=()=>{sp.style.backgroundImage=`url("${A.splash}")`;sp.classList.add('on')};img.src=A.splash;
  if(!RM){const h=sec.querySelector('.v2h');h.addEventListener('mousemove',e=>{const b=h.getBoundingClientRect(),dx=(e.clientX-b.left)/b.width-.5,dy=(e.clientY-b.top)/b.height-.5;sp.style.transform=`translate3d(${(-dx*18).toFixed(1)}px,${(-dy*12).toFixed(1)}px,0) scale(1.03)`});h.addEventListener('mouseleave',()=>sp.style.transform='')}
}
let mounted=false,lastShown=false;
function onVis(){const vis=sec&&!sec.hidden;if(vis&&!lastShown){if(!mounted){mount();mounted=true}CACHE.clear();draw(true)}lastShown=vis}
if(sec){new MutationObserver(onVis).observe(sec,{attributes:true,attributeFilter:['hidden']});onVis()}
let rz;addEventListener('resize',()=>{clearTimeout(rz);rz=setTimeout(()=>{if(sec&&!sec.hidden)draw(false);burn()},180)});
/* ---------- combo-lab burn-down gauge ---------- */
function burn(){
  const anchor=A.gaugeAnchor();if(!anchor)return;let host=document.getElementById('v2burn');
  if(!host){host=document.createElement('div');host.id='v2burn';host.className='v2burn v2t';anchor.parentNode.insertBefore(host,anchor);
    host.innerHTML=`<svg viewBox="0 0 220 220" aria-label="Target HP burned"><circle class="trk" cx="110" cy="110" r="90"/><g class="segs" transform="rotate(-90 110 110)"></g><circle class="ovk" cx="110" cy="110" r="102" transform="rotate(-90 110 110)" stroke-dasharray="0 999"/><g class="tks"></g><text class="c1" x="110" y="118">0</text><text class="c2" x="110" y="142">OF TARGET HP</text><text class="c3" x="110" y="82"></text></svg><div class="v2burn-r"><h5>Burn-down · hit by hit</h5><div class="hpb"></div><div class="hits"></div><div class="mth"></div></div>`;
    const tk=host.querySelector('.tks');for(let i=0;i<40;i++){const a=i/40*Math.PI*2-Math.PI/2,r1=i%10?78:74,r2=80;el('line',{class:'tk',x1:110+r1*Math.cos(a),y1:110+r1*Math.sin(a),x2:110+r2*Math.cos(a),y2:110+r2*Math.sin(a)},tk)}}
  const r=A.labNow();if(!r)return;const C=2*Math.PI*90,cs=catSum(r);let acc=0;const g=host.querySelector('.segs');
  CATK.forEach(k=>{let c=g.querySelector(`[data-k="${k}"]`);if(!c){c=el('circle',{class:'seg','data-k':k,cx:110,cy:110,r:90,stroke:CAT[k][1],'stroke-dasharray':`0 ${C}`},g)}const frac=Math.min(1,cs[k]/r.thp),start=Math.min(1,acc/r.thp);acc+=cs[k];const len=Math.max(0,Math.min(frac,1-start))*C;c.style.strokeDasharray=`${len} ${C}`;c.style.strokeDashoffset=`${-start*C}`;
    c.onmousemove=e=>showTip(`<h4>${CAT[k][0]}</h4><div class="big">${fmt(cs[k])}</div><table>${r.hitsAgg.filter(h=>h.cat===k).map(h=>`<tr><td>${esc(h.n)}</td><td class="n">${fmt(h.d)}</td></tr>`).join('')}</table>`,e.clientX,e.clientY);c.onmouseleave=hideTip});
  const ov=host.querySelector('.ovk'),C2=2*Math.PI*102;ov.style.strokeDasharray=`${Math.max(0,Math.min(1,(r.pct-100)/100))*C2} ${C2}`;
  const c1=host.querySelector('.c1'),prev=+(c1.dataset.v||0);c1.dataset.v=r.pct;host.dataset.v=r.pct.toFixed(3);
  if(RM)c1.textContent=f1(r.pct)+'%';else{const t0=performance.now();const st=t=>{const k=Math.min(1,(t-t0)/700),e=1-Math.pow(1-k,3);c1.textContent=f1(prev+(r.pct-prev)*e)+'%';if(k<1)requestAnimationFrame(st)};requestAnimationFrame(st)}
  host.querySelector('.c3').textContent=r.pct>=100?(r.kill===false?'':'LETHAL'):'';
  const hp=host.querySelector('.hpb');hp.innerHTML=r.hits.filter(h=>h.d>0).map(h=>`<i style="background:${CAT[h.cat][1]}" data-w="${Math.min(100,h.d/r.thp*100)}" title="${esc(h.n)}: ${fmt(h.d)}"></i>`).join('')+'<span class="rest"></span>';
  const bars=[...hp.querySelectorAll('i')];if(RM)bars.forEach(b=>b.style.width=b.dataset.w+'%');else bars.forEach((b,i)=>setTimeout(()=>b.style.width=b.dataset.w+'%',60+i*70));
  host.querySelector('.hits').innerHTML=r.hits.filter(h=>h.d>0).slice(0,16).map(h=>`<span><i class="sw" style="display:inline-block;width:7px;height:7px;margin-right:6px;background:${CAT[h.cat][1]}"></i>${esc(h.n)}<b>${fmt(h.d)}</b></span>`).join('');
  host.querySelector('.mth').innerHTML=mathLines(r).replace('<div class="m">','<div>');
}
let bt;const obs=new MutationObserver(()=>{clearTimeout(bt);bt=setTimeout(burn,40)});
const wa=()=>{const t=A.gaugeWatch();if(t){obs.observe(t,{childList:true,subtree:true,characterData:true});burn()}else setTimeout(wa,400)};wa();
/* ---------- keyboard ---------- */
const help=document.createElement('div');help.className='v2help';help.hidden=true;help.innerHTML=`<div><h4>Keyboard</h4><dl><dt><kbd>O</kbd></dt><dd>Overview · telemetry</dd><dt><kbd>M</kbd></dt><dd>Matchups</dd><dt><kbd>C</kbd></dt><dd>Combo lab</dd><dt><kbd>K</kbd></dt><dd>Kit</dd><dt><kbd>G</kbd></dt><dd>Coach · your games graded</dd><dt><kbd>B</kbd></dt><dd>Mission brief vs the current opponent</dd><dt><kbd>D</kbd></dt><dd>26.23 data</dd><dt><kbd>[</kbd> <kbd>]</kbd></dt><dd>Previous / next tab</dd><dt><kbd>←</kbd> <kbd>→</kbd></dt><dd>Level down / up on the Overview charts</dd><dt><kbd>L</kbd></dt><dd>Light / dark</dd><dt><kbd>Ctrl</kbd> <kbd>K</kbd></dt><dd>Find a matchup</dd><dt><kbd>?</kbd></dt><dd>This panel</dd></dl></div>`;document.body.appendChild(help);help.onclick=()=>help.hidden=true;
function tabs(){return [...document.querySelectorAll('section.tab')].map(s=>s.id)}
function cur(){const s=[...document.querySelectorAll('section.tab')].find(s=>!s.hidden);return s?s.id:null}
function go(id){if(!document.getElementById(id))return;const b=document.querySelector(`#tabs button[data-id="${id}"]`);if(b)b.click();else if(window.showTab)window.showTab(id,true)}
addEventListener('keydown',e=>{if(e.ctrlKey||e.metaKey||e.altKey)return;const tg=e.target;if(tg&&(tg.isContentEditable||/^(INPUT|TEXTAREA|SELECT)$/.test(tg.tagName))&&tg.type!=='range')return;const k=e.key;
  if(k==='?'){help.hidden=!help.hidden;e.preventDefault();return}if(k==='Escape'&&!help.hidden){help.hidden=true;return}
  const map={o:'v2tele',m:'matchups',c:A.comboTab,k:'kit',d:'snap'};const lk=k.toLowerCase();
  if(map[lk]&&tg.type!=='range'){go(map[lk]);e.preventDefault();return}
  if(k==='['||k===']'){const t=tabs(),i=t.indexOf(cur());if(i>=0){go(t[(i+(k===']'?1:t.length-1))%t.length]);e.preventDefault()}return}
  if(lk==='l'&&tg.type!=='range'){V2THEME.toggle();e.preventDefault();return}
  if((k==='ArrowLeft'||k==='ArrowRight')&&cur()==='v2tele'&&tg.type!=='range'){const cap=A.cap(S.lane);S.L=Math.max(1,Math.min(cap,(S.L||cap)+(k==='ArrowRight'?1:-1)));store.set('L',S.L);drawCurve(S.lane,curT(),cap);drawStack(S.lane,curT(),cap);e.preventDefault()}});
/* ---------- theme (dark default, optional light) ---------- */
const V2THEME=window.V2THEME={mode:'dark',apply(m){this.mode=m;document.documentElement.classList.toggle(window.__HUB?'v2light-img':'v2light',m==='light')},toggle(){if(window.__HUB){try{parent.postMessage({v2:'theme-toggle'},'*')}catch(e){}}else{const m=this.mode==='light'?'dark':'light';try{localStorage.setItem('v2theme',m)}catch(e){};this.apply(m)}}};
if(!window.__HUB){try{V2THEME.apply(localStorage.getItem('v2theme')==='light'?'light':'dark')}catch(e){}}
addEventListener('message',e=>{const d=e.data||{};if(d.v2theme)V2THEME.apply(d.v2theme)});
if(window.__HUB){try{parent.postMessage({v2:'theme-ask'},'*')}catch(e){}}
window.V2T={run,levelSeries,minuteFor,catSum,state:S,xy,seg,el,showTip,hideTip,niceMax,countUp,redraw:()=>{if(sec&&!sec.hidden&&mounted)draw(false)}};
})();

/* ===== Daddy Panth Lab v3 (inside each champion lab): Coach report, your-stats-vs-ladder, live kill line, mission brief.
   Every damage number comes from this lab's own engine through window.V2A; games come from Daddy Panth Link (or the op.gg seed). ===== */
(function(){
const A=window.V2A,D=window.V3D,T=window.V2T;if(!A||!D||!T)return;
const $=s=>document.querySelector(s),esc=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const fmt=n=>Math.round(n).toLocaleString('en-US'),f1=n=>(Math.round(n*10)/10).toFixed(1);
const mmss=s=>{s=Math.max(0,Math.round(s));return Math.floor(s/60)+':'+String(s%60).padStart(2,'0')};
const sgn=(v,d=0)=>(v>0?'+':v<0?'−':'±')+Math.abs(v).toFixed(d);
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
const DD='https://ddragon.leagueoflegends.com/cdn/'+D.dd+'/img/';
const cImg=c=>DD+'champion/'+((D.CH[c]||[])[6]||String(c).replace(/[^A-Za-z]/g,''))+'.png';
/* v3.3 broadcast cards: tall loading-screen portraits, name rows */
const cLoad=c=>'https://ddragon.leagueoflegends.com/cdn/img/champion/loading/'+((D.CH[c]||[])[6]||String(c).replace(/[^A-Za-z]/g,''))+'_0.jpg';
const dpa=c=>`<span class="dpa"><img src="${cLoad(c)}" alt="" loading="lazy" onerror="if(!this.dataset.f){this.dataset.f=1;this.src='${cImg(c)}'}else{this.remove()}"></span>`;
const dpc=(c,side,cls)=>`<div class="dpc ${side} ${cls||''}" title="${esc(c)}">${dpa(c)}</div>`;
const dpr=(c,top,side)=>`<span class="dpr ${side||''}">${dpa(c)}<small>${esc(top)}</small><b>${esc(c)}</b></span>`;
const iImg=id=>DD+'item/'+id+'.png';
const LN={top:'Top',mid:'Mid',sup:'Support',jg:'Jungle',bot:'Bot'};
const QN={SOLORANKED:'Ranked solo',FLEXRANKED:'Ranked flex',NORMAL:'Normal',CLASH:'Clash',420:'Ranked solo',440:'Ranked flex',400:'Draft',430:'Blind',490:'Quickplay',480:'Swiftplay',700:'Clash',0:'Custom'};
const qName=g=>QN[g.q]||QN[g.qid]||String(g.q||'');
const ET=t=>new Date(t).toLocaleString('en-US',{timeZone:'America/New_York',month:'short',day:'numeric',hour:'numeric',minute:'2-digit'});
const acctKey=a=>a?(a.name+'#'+a.tag):'';
/* ---------- the engine's item table, so live item IDs can be priced by this lab ---------- */
const TBL=typeof LI!=='undefined'?LI:(typeof KI!=='undefined'?KI:null);
const norm=s=>String(s||'').toLowerCase().replace(/[^a-z0-9]/g,'');
const N2K={};if(TBL)for(const k in TBL){N2K[norm(TBL[k][0])]=k;const m=/^(.*?) \((.*)\)$/.exec(TBL[k][0]);if(m){N2K[norm(m[1])]=k;N2K[norm(m[2])]=k}}
const ALIAS={3040:"archangel's staff",3042:'muramana',3004:'manamune',323070:'tear of the goddess',323003:"archangel's staff",323004:'manamune'};
function itemKey(id){id=+id;const it=D.IT[id];if(!it||!TBL)return null;let k=N2K[norm(it[0])]||(ALIAS[id]&&N2K[norm(ALIAS[id])]);if(k)return k;
  const st=it[2]||{};if(!Object.keys(st).length)return null;k='__'+id;
  if(!TBL[k]){const s=Object.assign({},st);if(A.id==='panth'&&s.apen){s.pen=s.apen;delete s.apen}TBL[k]=A.id==='panth'?[it[0],it[1],s,'C']:[it[0],it[1],s]}
  return k}
const isBootName=n=>/Boots|Greaves|Shoes|Steelcaps|Treads|Lucidity|Swiftness|Swiftmarch|Crushers|Advance|Forever Forward|Immortal Path/i.test(n||'');
/* ---------- live target model: real base stats + the items they actually hold ---------- */
const grow_=(b,g,L)=>b+g*(L-1)*(0.7025+0.0175*(L-1));
const shardHP=L=>10+(180-10)*(Math.min(18,Math.max(1,L))-1)/17;   // same "they took the scaling HP shard" assumption as the lab's archetype targets
function liveModel(c,L,items){const b=D.CH[c];if(!b)return null;let hp=0,ar=0,mr=0;(items||[]).forEach(id=>{const s=(D.IT[id]||[])[2]||{};hp+=s.hp||0;ar+=s.ar||0;mr+=s.mr||0});
  const bh=hp+shardHP(L);return {c,L,hp:grow_(b[0],b[1],L)+bh,bh,ar:grow_(b[2],b[3],L)+ar,mr:grow_(b[4],b[5],L)+mr,itemHP:hp,itemAR:ar,itemMR:mr}}
function setLive(t){if(A.id==='panth'){TG['__live']={live:1,role:'live',hpL:t.hp,bhpL:t.bh,arL:t.ar,mrL:t.mr,hp:[t.hp,0],ar:[t.ar,0],bh:[0,0,0,0],ba:[0,0,0,0],am:[1,1,1,1],sh:[0,0,0,0]}}else window.__V3T=t}
const HUDC={panth:['5','6','0'],ryze:['full','root','poke'],jayce:['burst','full','poke']}[A.id]||A.combos.slice(0,3).map(c=>c[0]);
const laneOf=l=>A.lanes.some(x=>x[0]===l)?l:A.lane();
function liveCalc(L){
  const lane=laneOf(L.lane),m=Math.max(0,(L.t||0)/60),lvl=Math.max(1,Math.min(A.cap(lane)||18,L.me.lvl||1));
  const ids=(L.me.items||[]).map(Number),items=[...new Set(ids.map(itemKey).filter(Boolean))];
  const t=liveModel(L.opp.c,L.opp.lvl||lvl,L.opp.items);if(!t)return {err:'No base stats for '+L.opp.c};
  setLive(t);
  const rows=HUDC.filter(id=>A.combos.some(c=>String(c[0])===String(id))).map(id=>{const nm=A.combos.find(c=>String(c[0])===String(id))[1];let r=null;try{r=A.run({lane,L:lvl,m,combo:id,t:'__live',items})}catch(e){r=null}return r?{id,n:nm,pct:r.pct,dmg:r.dmg,thp:r.thp,kill:r.pct>=100,you:r.you}:null}).filter(Boolean);
  const unk=ids.filter(id=>{const k=itemKey(id);return !k&&D.IT[id]&&Object.keys(D.IT[id][2]||{}).length}).length;
  let sane='';const st=L.st||{};const mAD=/(\d+) AD/.exec((rows[0]||{}).you||''),mAP=/(\d+) AP/.exec((rows[0]||{}).you||'');
  if(A.id==='ryze'&&mAP&&st.abilityPower!=null)sane=`Live AP ${fmt(st.abilityPower)} · lab model ${mAP[1]}`;else if(mAD&&st.attackDamage!=null)sane=`Live AD ${fmt(st.attackDamage)} · lab model ${mAD[1]}`;
  return {lane,lvl,m,t,rows,unk,sane,opp:L.opp.c,olvl:L.opp.lvl,quest:A.questOn(m,lane)}}
/* ---------- your games ---------- */
const G={all:[],filter:'all',accts:[],lane:'all',sel:null,src:'seed'};
const mine=()=>G.all.filter(g=>g&&g.me&&g.me.c===A.name&&(G.filter==='all'||acctKey(g.acct)===G.filter));
const inLane=(gs,l)=>l==='all'?gs:gs.filter(g=>g.pos===l);
const rec=gs=>{const n=gs.length,w=gs.filter(g=>g.win).length;return {n,w,l:n-w,wr:n?100*w/n:null}};
const firstLeg=g=>{if(g.tl&&g.tl.buys){const b=g.tl.buys.find(([t,id])=>{const it=D.IT[id];return it&&it[3]&&!it[4]});return b?D.IT[b[1]][0]:null}return null};
const keyName=g=>D.RU[g.me.key]||'';
window.V3Y={
  ready:()=>G.all.length>0,
  mu(lane,c){return rec(mine().filter(g=>g.pos===lane&&g.opp&&g.opp.c===c))},
  key(lane,name){return rec(mine().filter(g=>g.pos===lane&&keyName(g)===name))},
  item(lane,name){return rec(mine().filter(g=>g.pos===lane&&(firstLeg(g)?firstLeg(g)===name:(g.me.items||[]).some(id=>(D.IT[id]||[])[0]===name))))},
  boots(lane,name){return rec(mine().filter(g=>g.pos===lane&&(g.me.items||[]).some(id=>(D.IT[id]||[])[0]===name)))},
  lane(lane){return rec(mine().filter(g=>g.pos===lane))},
  line(r,ladder){if(!r||!r.n)return '';return `<span class="v3you"><b>You ${Math.round(r.wr)}%</b> (${r.w}–${r.l}, ${r.n} game${r.n>1?'s':''})${ladder!=null?` · ladder ${(+ladder).toFixed(1)}%`:''}</span>`},
  filterText(){return G.filter==='all'?`all ${G.accts.length||D.KNOWN.length} accounts`:G.filter}
};
/* ---------- plan vs actual ---------- */
function planItems(lane){const order=A.buildOrder();let cum=0;const out=[];for(const it of order){cum+=it.cost;const nm=(TBL&&TBL[it.id]?TBL[it.id][0]:it.short);if(isBootName(nm)||(A.id==='panth'&&TBL[it.id]&&TBL[it.id][3]==='B'))continue;let m=null;for(let x=0;x<=45;x+=.05){if(A.gold(x)>=cum){m=x;break}}out.push({id:it.id,n:nm,short:it.short,m})}return out}
function lvlTime(g,L){const tl=g.tl;if(!tl||!tl.fr)return null;const f=tl.fr.findIndex(r=>r[4]>=L);if(f<0)return null;const sk=(tl.sk||[])[L-1];if(sk!=null&&sk>=(f-1)*60-5&&sk<=f*60+5)return sk;return Math.max(0,f*60-30)}
function minuteFor(L,lane){return T.minuteFor(L,lane)}
function analyze(g){
  const lane=laneOf(g.pos),tl=g.tl,o={g,lane,tl:!!(tl&&tl.fr&&tl.fr.length>2),dur:g.dur||0};
  o.cspm=g.me.cs/(Math.max(1,g.dur)/60);o.kda=(g.me.k+g.me.a)/Math.max(1,g.me.d);
  if(o.tl){const fr=tl.fr;const at=i=>fr[Math.min(i,fr.length-1)];
    o.cs10=fr.length>10?at(10)[2]:null;o.cs15=fr.length>15?at(15)[2]:null;
    o.ocs10=g.opp&&fr.length>10?at(10)[3]:null;o.ocs15=g.opp&&fr.length>15?at(15)[3]:null;
    o.gd10=g.opp&&fr.length>10?at(10)[0]-at(10)[1]:null;o.gd15=g.opp&&fr.length>15?at(15)[0]-at(15)[1]:null;
    o.gdc=g.opp?fr.map((r,i)=>({x:i,y:r[0]-r[1]})):[];o.gold=fr.map((r,i)=>({x:i,y:r[0]}));
    o.deaths=tl.deaths||[];o.d14=o.deaths.filter(d=>d[0]<14*60).length;
    const plan=planItems(lane);const legs=(tl.buys||[]).filter(([t,id])=>{const it=D.IT[id];return it&&it[3]&&!it[4]});
    o.items=plan.slice(0,3).map((p,k)=>{const b=legs[k];return {k,plan:p,act:b?b[0]:null,actN:b?D.IT[b[1]][0]:null,actId:b?b[1]:null,delta:b&&p.m!=null?b[0]/60-p.m:null}});
    o.levels=[6,11,16].filter(L=>L<=A.cap(lane)).map(L=>{const pm=minuteFor(L,lane),a=lvlTime(g,L);return {L,plan:pm,act:a,delta:a!=null&&pm!=null?a/60-pm:null}});
    const qm=A.questMin(lane);o.quest=null;
    if(qm!=null){let ev=null,how='';if(lane==='top'){const f=tl.fr.findIndex(r=>r[4]>=19);if(f>=0){ev=f*60;how='level 19 seen by'}}else if(lane==='mid'&&tl.t3!=null){ev=tl.t3;how='tier-3 boots at'}
      o.quest={plan:qm,act:ev,how,delta:ev!=null?ev/60-qm:null}}
    let s=0;const parts=[];
    const pd=o.d14===0?25:o.d14===1?17:o.d14===2?8:0;s+=pd;parts.push(['Deaths before 14:00',pd,25,`${o.d14}`]);
    const pc=o.cs10==null?10:o.ocs10!=null?Math.max(0,Math.min(20,10+(o.cs10-o.ocs10)*(10/15))):Math.max(0,Math.min(20,10+(o.cs10-70)*.5));s+=pc;parts.push(['CS @10'+(o.ocs10!=null?' vs lane':''),pc,20,o.cs10==null?'—':o.ocs10!=null?`${o.cs10} vs ${o.ocs10}`:`${o.cs10}`]);
    const pg=o.gd10==null?10:Math.max(0,Math.min(20,10+o.gd10/100));s+=pg;parts.push(['Gold diff @10',pg,20,o.gd10==null?'—':sgn(o.gd10)+' g']);
    const it1=o.items[0];const pi=!it1||it1.delta==null?(it1&&it1.act==null?0:10):Math.max(0,Math.min(20,20-5*Math.max(0,it1.delta)));s+=pi;parts.push(['First item vs plan',pi,20,!it1?'—':it1.delta==null?'not finished':sgn(it1.delta,1)+' min']);
    const l6=o.levels[0];const pl=!l6||l6.delta==null?7:Math.max(0,Math.min(15,15-6*Math.max(0,l6.delta-.5)));s+=pl;parts.push(['Level 6 vs plan',pl,15,!l6||l6.delta==null?'—':sgn(l6.delta,1)+' min']);
    o.score=Math.round(s);o.parts=parts;o.mode='timeline'}
  else{let s=0;const parts=[];const dp10=g.me.d/(Math.max(1,g.dur)/600);const pd=Math.max(0,Math.min(35,35-12*Math.max(0,dp10-1)));s+=pd;parts.push(['Deaths per 10 min',pd,35,f1(dp10)]);
    const pc=Math.max(0,Math.min(35,(o.cspm-5)*35/3));s+=pc;parts.push(['CS per minute',pc,35,f1(o.cspm)]);
    const pk=Math.max(0,Math.min(30,o.kda*7.5));s+=pk;parts.push(['KDA',pk,30,f1(o.kda)]);o.score=Math.round(s);o.parts=parts;o.mode='end'}
  o.grade=o.score>=90?'S':o.score>=80?'A':o.score>=68?'B':o.score>=55?'C':o.score>=40?'D':'F';
  return o}
const AN=new Map();const an=g=>{const k=g.id+'|'+A.sig();if(!AN.has(k))AN.set(k,analyze(g));return AN.get(k)};
/* ---------- Coach tab ---------- */
const sec=document.getElementById('v3coach');
function chips(host,opts,val,cb){host.innerHTML=opts.map(([v,l,n])=>`<button type="button" data-v="${esc(v)}" aria-pressed="${String(v)===String(val)}">${esc(l)}${n!=null?`<small>${n}</small>`:''}</button>`).join('');host.querySelectorAll('button').forEach(b=>b.onclick=()=>cb(b.dataset.v))}
function acctOpts(){const all=G.all.filter(g=>g&&g.me&&g.me.c===A.name);const ks=new Map();D.KNOWN.forEach(a=>ks.set(acctKey(a),0));G.accts.forEach(a=>{if(!ks.has(acctKey(a)))ks.set(acctKey(a),0)});all.forEach(g=>{const k=acctKey(g.acct);ks.set(k,(ks.get(k)||0)+1)});
  return [['all','All accounts',all.length],...[...ks].map(([k,n])=>[k,k,n])]}
function mountCoach(){if(!sec||sec.dataset.m)return;sec.dataset.m=1;
  sec.innerHTML=`<div class="v2t v3c">
   <div class="v3-hero"><div class="v3-eb"><i></i><span><b>${esc(A.name)}</b> · Coach</span><span id="v3src"></span></div>
    <h2>Every game, graded against the lab's plan</h2>
    <p class="v3-sub">Deaths by minute, CS at 10 and 15, gold against your lane opponent, and whether you hit the item, level and quest spikes when the lab says you should. Games come from Daddy Panth Link on your PC (match + timeline from the League client), tagged with the account you played on.</p>
    <div class="v3-ctl"><div class="v3-chips" id="v3acct" aria-label="Account"></div><div class="v3-chips sm" id="v3lane" aria-label="Lane"></div></div></div>
   <div class="v3-tele" id="v3tele"></div>
   <div class="v2g">
    <div class="v2c s12 v3rep" id="v3rep"></div>
    <div class="v2c s7"><div class="v2c-h"><div><div class="v2c-t">Gold vs your lane opponent</div><h3 id="v3gdH">Gold difference by minute</h3></div></div><div id="v3gdC"></div><p class="v2c-n" id="v3gdN"></p></div>
    <div class="v2c s5"><div class="v2c-h"><div><div class="v2c-t">Deaths by minute</div><h3>When the lane broke</h3></div></div><div id="v3dC"></div><div class="v2c-t" style="margin:22px 0 10px">CS at 10 and 15</div><div id="v3csC"></div></div>
    <div class="v2c s12"><div class="v2c-h"><div><div class="v2c-t">Trends · oldest to newest</div><h3>Are you getting better</h3></div></div><div class="v3-trends" id="v3tr"></div><p class="v2c-n" id="v3trN"></p></div>
    <div class="v2c s12"><div class="v2c-h"><div><div class="v2c-t">Game log</div><h3>Pick a game to grade</h3></div></div><div id="v3log"></div></div>
   </div></div>`}
function drawCoach(){if(!sec||sec.hidden)return;mountCoach();
  chips($('#v3acct'),acctOpts(),G.filter,v=>{G.filter=v;try{parent.postMessage({v3:'filter',f:v},'*')}catch(e){}drawCoach()});
  const lanes=[['all','All lanes'],...A.lanes];chips($('#v3lane'),lanes.map(l=>[l[0],l[1],inLane(mine(),l[0]).length]),G.lane,v=>{G.lane=v;G.sel=null;drawCoach()});
  const gs=inLane(mine(),G.lane).slice().sort((a,b)=>b.t-a.t);
  const nLink=G.all.filter(g=>g.src==='lcu').length,nSeed=G.all.filter(g=>g.src==='opgg').length;
  $('#v3src').innerHTML=nLink?`<b>${nLink}</b> from Daddy Panth Link${nSeed?` · ${nSeed} from op.gg (seed)`:''}`:`${nSeed} games from op.gg (seed, Dec 3) · Link adds timelines as you play`;
  const tele=$('#v3tele');
  if(!gs.length){tele.innerHTML='';$('#v3rep').innerHTML=`<div class="v3-empty"><b>No ${esc(A.name)} games${G.lane!=='all'?' '+esc(LN[G.lane]).toLowerCase():''} on ${esc(G.filter==='all'?'any of your accounts':G.filter)} yet.</b><br>Play one with Daddy Panth Link running and it shows up here a minute after the game ends.</div>`;['#v3gdC','#v3dC','#v3csC','#v3tr','#v3log','#v3gdN','#v3trN'].forEach(s=>{const e=$(s);if(e)e.innerHTML=''});return}
  const A_=gs.map(an),r=rec(gs),tlg=A_.filter(x=>x.tl);
  const avg=(xs)=>xs.length?xs.reduce((a,b)=>a+b,0)/xs.length:null;
  const cells=[['Games',r.n,'',`${r.w}–${r.l}`],['Win rate',r.wr,1,'%'],['KDA',avg(A_.map(x=>x.kda)),2,''],['CS / min',avg(A_.map(x=>x.cspm)),1,''],['Deaths before 14:00',avg(tlg.map(x=>x.d14)),1,'',tlg.length?`${tlg.length} timeline games`:'needs Link games'],['Gold diff @10',avg(tlg.filter(x=>x.gd10!=null).map(x=>x.gd10)),0,' g',tlg.length?'vs lane opponent':'needs Link games'],['Avg grade',avg(A_.map(x=>x.score)),0,'',`out of 100`]];
  tele.innerHTML=cells.map(([k,v,d,suf,sub],i)=>`<div class="v3-cell${i===1?' acc':''}"><div class="k">${esc(k)}</div><div class="v">${v==null?'—':(typeof v==='number'?(d?v.toFixed(d):fmt(v))+(i===0?'':suf):v)}</div><div class="s">${esc(i===0?suf:(sub||''))}</div></div>`).join('');
  const sel=gs.find(g=>g.id===G.sel)||gs[0];G.sel=sel.id;drawReport(an(sel));drawTrends(gs.slice().reverse());drawLog(gs)}
function ring(score,grade){const R=54,C=2*Math.PI*R,p=Math.max(0,Math.min(100,score))/100;return `<svg class="v3ring" viewBox="0 0 140 140"><circle cx="70" cy="70" r="${R}" class="bg"/><circle cx="70" cy="70" r="${R}" class="fg${score>=68?'':' lo'}" style="stroke-dasharray:${(C*p).toFixed(1)} ${C.toFixed(1)}"/><text x="70" y="72" class="g">${grade}</text><text x="70" y="96" class="s">${score} / 100</text></svg>`}
function spikeRow(lbl,plan,act,delta,note){const cls=delta==null?'na':delta<=.5?'ok':delta<=1.5?'meh':'late';return `<tr><td>${lbl}</td><td class="n">${plan!=null?mmss(plan*60):'—'}</td><td class="n">${act!=null?mmss(act):'—'}</td><td class="n ${cls}">${delta!=null?sgn(delta,1)+' min':note||'—'}</td></tr>`}
function drawReport(o){const g=o.g,opp=g.opp;
  const head=`<div class="v3r-h"><div class="v3r-cards">${dpc(g.me.c,'ours me','sm')}${opp?dpc(opp.c,'theirs lane','sm'):''}</div><div><div class="v2c-t">${esc(ET(g.t))} ET · ${esc(qName(g))} · ${esc(acctKey(g.acct))}</div><h3>${esc(g.me.c)} ${esc(LN[g.pos]||'').toLowerCase()}${opp?` vs ${esc(opp.c)}`:''} · <span class="${g.win?'w':'l'}">${g.win?'Win':'Loss'}</span> · ${mmss(g.dur)}</h3></div><span class="v3-badge ${g.src}">${g.src==='lcu'?'LINK · TIMELINE':'OP.GG · END OF GAME'}</span></div>`;
  const parts=`<table class="v3parts">${o.parts.map(([n,p,mx,v])=>`<tr><td>${esc(n)}</td><td class="n">${esc(v)}</td><td class="bar"><i style="width:${(100*p/mx).toFixed(0)}%"></i></td><td class="n">${Math.round(p)}/${mx}</td></tr>`).join('')}</table>`;
  let spikes='';
  if(o.tl){spikes=`<table class="v3sp"><thead><tr><th>Power spike</th><th class="n">Lab plan</th><th class="n">You</th><th class="n">Δ</th></tr></thead><tbody>${o.items.map(x=>spikeRow(`Item ${x.k+1}: ${x.actN&&x.actN!==x.plan.n?`<b>${esc(x.actN)}</b> <s>${esc(x.plan.short||x.plan.n)}</s>`:`<b>${esc(x.plan.n)}</b>`}`,x.plan.m,x.act,x.delta,'not built')).join('')}${o.levels.map(x=>spikeRow(`Level ${x.L}${x.L===6?' (ult)':''}`,x.plan,x.act,x.delta)).join('')}${o.quest?spikeRow(`${o.lane==='top'?'Top':'Mid'} quest`,o.quest.plan,o.quest.act,o.quest.delta,o.lane==='mid'?'not in match data':'not seen'):''}</tbody></table><p class="v2c-n">Plan = the lab's gold and XP pace with your Combo-lab build (finished items in order, boots aside). Δ is how late you were; within half a minute counts as on time.${o.quest&&o.quest.act!=null?` Quest evidence: ${esc(o.quest.how)} ${mmss(o.quest.act)}.`:''}</p>`}
  else spikes=`<div class="v3-empty sm">This game came from op.gg's public history, which only has end-of-game numbers, so it's graded on deaths, CS and KDA. Games logged by Daddy Panth Link carry the full timeline: CS@10, gold diff and spike timing.</div>`;
  const tips=coachTips(o);
  $('#v3rep').innerHTML=`${head}<div class="v3r-b"><div class="v3r-g">${ring(o.score,o.grade)}<div class="v2c-t" style="margin:14px 0 8px">${o.mode==='timeline'?'Graded on the timeline':'Graded on end-of-game stats'}</div>${parts}</div><div class="v3r-s">${spikes}</div><div class="v3r-t"><div class="v2c-t">Brutally honest</div><ul class="v3tips">${tips.map(t=>`<li>${t}</li>`).join('')}</ul><div class="v3stat"><span>K / D / A</span><b>${g.me.k} / ${g.me.d} / ${g.me.a}</b><span>CS</span><b>${g.me.cs} (${f1(o.cspm)}/min)</b><span>Damage to champs</span><b>${fmt(g.me.dmg||0)}</b><span>Items</span><b class="its">${(g.me.items||[]).map(id=>`<img src="${iImg(id)}" title="${esc((D.IT[id]||[])[0]||id)}" alt="">`).join('')}</b></div></div></div>`;
  /* gold diff */
  const gdH=$('#v3gdC');if(o.tl&&o.gdc.length){const ys=o.gdc.map(p=>p.y),mx=T.niceMax(Math.max(500,...ys.map(Math.abs))*1.1);const yt=[];const st=mx>3000?1000:mx>1200?500:250;for(let v=-mx;v<=mx;v+=st)yt.push(v);
    const pace=o.gold.map(p=>({x:p.x,y:A.gold(p.x)}));
    gdH.querySelectorAll('.v3-empty').forEach(e=>e.remove());
    T.xy(gdH,{h:300,x:[0,Math.max(10,o.gdc.length-1)],y:[-mx,mx],zero:0,yTicks:yt,yFmt:v=>(v>0?'+':'')+(Math.abs(v)>=1000?(v/1000)+'k':v),xTicks:[0,5,10,15,20,25,30,35,40].filter(v=>v<o.gdc.length),xFmt:v=>v+':00',xLabel:'GAME MINUTE',yLabel:'GOLD DIFF',
      bands:[{x0:0,x1:Math.min(14,o.gdc.length-1),label:'LANE PHASE'}],vlines:o.deaths.map(d=>({x:d[0]/60,label:'✕ '+(d[1]||''),color:'#ff5c5c',dy:16})).concat(o.items.filter(x=>x.act!=null).map(x=>({x:x.act/60,label:(x.actN||'').split(' ')[0],color:'#6c7077',dy:32}))),
      series:[{id:'gd',name:'Gold diff',color:'#5b9dff',pts:o.gdc,area:true,dots:true,w:2.2}],
      tip:m=>{const p=o.gdc.find(q=>q.x===m),r=g.tl.fr[m];if(!p||!r)return '';return `<h4>${m}:00</h4><div class="big">${sgn(p.y)} g</div><table><tr><td>You</td><td class="n">${fmt(r[0])} g · ${r[2]} CS · L${r[4]}</td></tr><tr><td>${esc(opp.c)}</td><td class="n">${fmt(r[1])} g · ${r[3]} CS · L${r[5]}</td></tr><tr><td>Lab gold pace</td><td class="n">${fmt(A.gold(m))} g</td></tr></table>`}});
    const last=o.gold[o.gold.length-1];$('#v3gdN').innerHTML=`At 10:00 <b>${o.gd10!=null?sgn(o.gd10)+' g':'—'}</b>, at 15:00 <b>${o.gd15!=null?sgn(o.gd15)+' g':'—'}</b> against ${esc(opp.c)}. Red lines = your deaths, grey = items finished. Your gold at ${Math.round(last.x)}:00 was ${fmt(last.y)} vs the lab's pace of ${fmt(A.gold(last.x))}.`}
  else{gdH.innerHTML=`<div class="v3-empty sm">${o.tl?'No lane opponent found in this game.':'Needs a Link-logged game (timeline).'}</div>`;$('#v3gdN').innerHTML=''}
  /* deaths strip */
  const dH=$('#v3dC'),mins=Math.ceil(g.dur/60);
  if(o.tl){const W=100/Math.max(1,mins);dH.innerHTML=`<div class="v3strip">${Array.from({length:mins},(_,i)=>{const n=o.deaths.filter(d=>Math.floor(d[0]/60)===i).length;return `<i class="${n?'d':''}${i<14?' lane':''}" style="height:${n?18+n*14:6}px" title="${i}:00–${i+1}:00${n?` · ${n} death${n>1?'s':''}`:''}"></i>`}).join('')}</div><div class="v3strip-x"><span>0:00</span><span>14:00 · end of lane</span><span>${mmss(g.dur)}</span></div>
    <ul class="v3dl">${o.deaths.map(d=>`<li><span class="n">${mmss(d[0])}</span>${d[1]?`<img src="${cImg(d[1])}" alt="">killed by ${esc(d[1])}`:'executed'}</li>`).join('')||'<li class="ok">No deaths. Clean.</li>'}</ul>`}
  else dH.innerHTML=`<div class="v3-big">${g.me.d}<small> deaths · ${f1(g.me.d/(g.dur/600))} per 10 min</small></div><p class="v2c-n">op.gg's public history doesn't say when.</p>`;
  const cs=$('#v3csC');if(o.tl&&o.cs10!=null){const mx=Math.max(100,o.cs15||0,o.ocs15||0,o.cs10,o.ocs10||0)*1.1;const bar=(lbl,v,ov,b)=>`<div class="v3cs"><span>${lbl}</span><div class="t"><i class="me" style="width:${(100*v/mx).toFixed(1)}%"><b>${v}</b></i>${ov!=null?`<i class="op" style="width:${(100*ov/mx).toFixed(1)}%"><b>${ov}</b></i>`:''}<u style="left:${(100*b/mx).toFixed(1)}%" title="8 CS a minute"></u></div></div>`;
    cs.innerHTML=bar('10:00',o.cs10,o.ocs10,80)+(o.cs15!=null?bar('15:00',o.cs15,o.ocs15,120):'')+`<div class="v2leg"><span><i class="sq" style="background:#5b9dff"></i>You</span>${opp?`<span><i class="sq" style="background:#3a3e44"></i>${esc(opp.c)}</span>`:''}<span><i class="sq" style="background:#ff5c35;width:2px"></i>8 CS / min bar</span></div>`}
  else cs.innerHTML=`<div class="v3-big">${f1(o.cspm)}<small> CS / min overall</small></div>`}
function coachTips(o){const g=o.g,t=[];
  if(o.tl){if(o.d14>=2)t.push(`<b>${o.d14} deaths before 14:00.</b> That's the game. ${o.deaths.slice(0,3).map(d=>mmss(d[0])).join(', ')}: look at what wave state you were in.`);else if(o.d14===0)t.push('<b>Zero lane deaths.</b> Keep that discipline.');
    if(o.cs10!=null&&o.ocs10!=null&&o.cs10-o.ocs10<=-10)t.push(`<b>Down ${o.ocs10-o.cs10} CS at 10</b> to ${esc(g.opp.c)}. Pantheon-style lanes win on Q last-hits under tower; you're giving the lead away for free.`.replace('Pantheon-style',A.name));
    else if(o.cs10!=null&&o.cs10<65)t.push(`<b>${o.cs10} CS at 10</b> is below 6.5 a minute. Bar is 80.`);
    const i1=o.items[0];if(i1&&i1.delta!=null&&i1.delta>1.5)t.push(`<b>${esc(i1.actN||i1.plan.n)} ${f1(i1.delta)} min late</b> (${mmss(i1.act)} vs the plan's ${mmss(i1.plan.m*60)}). Every kill-line window in the lab moves back by that much.`);
    else if(i1&&i1.delta!=null&&i1.delta<=.5)t.push(`<b>First item on time</b> (${mmss(i1.act)}).`);
    const l6=o.levels[0];if(l6&&l6.delta!=null&&l6.delta>1)t.push(`<b>Level 6 at ${mmss(l6.act)}</b>, ${f1(l6.delta)} min behind the lab's XP pace. Missed waves or long resets.`);
    if(o.gd10!=null&&o.gd10>=500)t.push(`<b>${sgn(o.gd10)} g at 10.</b> You won lane; check the gold line for whether you converted it.`);
    if(o.gd10!=null&&o.gd10<=-500)t.push(`<b>${sgn(o.gd10)} g at 10.</b> Lost lane on gold; the deaths above are most of it.`)}
  else{const dp=g.me.d/(g.dur/600);if(dp>1.6)t.push(`<b>${g.me.d} deaths</b> (${f1(dp)} per 10 min) is too many to carry from.`);if(o.cspm<6)t.push(`<b>${f1(o.cspm)} CS/min.</b> Farming is free gold; the bar is 7–8.`);if(o.kda>=4)t.push(`<b>${f1(o.kda)} KDA.</b> Good.`)}
  if(!t.length)t.push('Solid, nothing glaring. Look at the trend charts for patterns.');return t}
function drawTrends(gs){const host=$('#v3tr');const A_=gs.map(an);const ix=A_.map((o,i)=>i+1);
  const roll=(pts)=>pts.map((p,i)=>{const w=pts.slice(Math.max(0,i-4),i+1).filter(q=>q.y!=null);return {x:p.x,y:w.length?w.reduce((a,b)=>a+b.y,0)/w.length:null}});
  const defs=[['cspm','CS / min','all games',o=>o.cspm,v=>v.toFixed(1)],['d','Deaths',' all games',o=>o.g.me.d,v=>v.toFixed(0)],['gd10','Gold diff @10','timeline games',o=>o.gd10,v=>(v>0?'+':'')+fmt(v)],['i1','First item vs plan','minutes late · timeline games',o=>o.items&&o.items[0]?o.items[0].delta:null,v=>(v>0?'+':'')+v.toFixed(1)]];
  host.innerHTML=defs.map(d=>`<div class="v3tr"><div class="v3tr-h"><b>${d[1]}</b><small>${d[2]}</small></div><div id="v3tr-${d[0]}"></div></div>`).join('');
  defs.forEach(([id,name,sub,f,ff])=>{const pts=A_.map((o,i)=>({x:i+1,y:f(o)})),P=pts.filter(p=>p.y!=null);const el=$('#v3tr-'+id);if(P.length<1){el.innerHTML='<div class="v3-empty sm">Needs Link games</div>';return}
    let lo=Math.min(0,...P.map(p=>p.y)),hi=Math.max(...P.map(p=>p.y));if(hi===lo)hi=lo+1;const pad=(hi-lo)*.15;lo=lo<0?lo-pad:lo;hi+=pad;const st=(hi-lo)/4;
    T.xy(el,{h:200,x:[.5,Math.max(1.5,gs.length+.5)],y:[lo,hi],zero:0,yTicks:[0,1,2,3,4].map(k=>lo+k*st),yFmt:v=>ff(v),xTicks:ix.filter((v,i)=>gs.length<=12||i%Math.ceil(gs.length/10)===0),xFmt:v=>'#'+v,
      series:[{id:'v',name,color:'#5b9dff',pts:P,dots:true,w:1.2,op:.5},{id:'r',name:'5-game avg',color:'#ff5c35',pts:roll(pts).filter(p=>p.y!=null),w:2.2}],
      tip:x=>{const o=A_[x-1];if(!o)return '';const v=f(o);return `<h4>#${x} · ${esc(ET(o.g.t))} ET</h4><div class="big">${v==null?'—':ff(v)}</div><table><tr><td>${esc(o.g.me.c)} ${esc(LN[o.g.pos]||'')}</td><td class="n">${o.g.opp?'vs '+esc(o.g.opp.c):''}</td></tr><tr><td>Result</td><td class="n">${o.g.win?'Win':'Loss'} · ${o.grade}</td></tr><tr><td>Account</td><td class="n">${esc(acctKey(o.g.acct))}</td></tr></table>`},
      onPick:x=>{const o=A_[x-1];if(o){G.sel=o.g.id;drawCoach();$('#v3rep').scrollIntoView({behavior:RM?'auto':'smooth',block:'start'})}}})});
  $('#v3trN').innerHTML=`Blue dots = each game, orange = 5-game rolling average. Click a dot to grade that game. ${gs.length} games on ${esc(V3Y.filterText())}.`}
function drawLog(gs){$('#v3log').innerHTML=`<table class="v3log"><thead><tr><th>When (ET)</th><th>Account</th><th>Lane · vs</th><th>Queue</th><th>Result</th><th class="n">K/D/A</th><th class="n">CS/min</th><th class="n">Grade</th><th>Source</th></tr></thead><tbody>${gs.map(g=>{const o=an(g);return `<tr data-id="${esc(g.id)}" class="${g.id===G.sel?'on':''}"><td>${esc(ET(g.t))}</td><td>${esc(acctKey(g.acct))}</td><td>${g.opp?dpr(g.opp.c,(LN[g.pos]||'Lane')+' · vs','theirs'):esc(LN[g.pos]||'—')}</td><td>${esc(qName(g))}</td><td class="${g.win?'w':'l'}">${g.win?'Win':'Loss'}</td><td class="n">${g.me.k}/${g.me.d}/${g.me.a}</td><td class="n">${f1(o.cspm)}</td><td class="n"><b class="gr g${o.grade}">${o.grade}</b> ${o.score}</td><td><span class="v3-badge sm ${g.src}">${g.src==='lcu'?'Link':'op.gg'}</span></td></tr>`}).join('')}</tbody></table>`;
  $('#v3log').querySelectorAll('tr[data-id]').forEach(tr=>tr.onclick=()=>{G.sel=tr.dataset.id;drawCoach();$('#v3rep').scrollIntoView({behavior:RM?'auto':'smooth',block:'start'})})}
if(sec){new MutationObserver(()=>{if(!sec.hidden)drawCoach()}).observe(sec,{attributes:true,attributeFilter:['hidden']})}
/* ---------- live HUD inside the lab ---------- */
const hud=document.createElement('div');hud.className='v3hud';hud.hidden=true;document.body.appendChild(hud);
let lastHud=null;
function drawHud(r){if(!r||r.err){hud.hidden=true;return}lastHud=r;hud.hidden=false;
  const t=r.t;hud.innerHTML=`<div class="v3h-h"><span class="dot"></span><span>KILL LINE · LIVE</span><span class="clk">${mmss(r.m*60)}</span></div>
   <div class="v3h-vs"><img src="${cImg(A.name)}" alt=""><b>L${r.lvl}</b><span>vs</span><img src="${cImg(r.opp)}" alt=""><b>${esc(r.opp)} L${r.olvl}</b></div>
   ${r.rows.map(x=>`<div class="v3h-r${x.kill?' kill':''}"><div class="v3h-n"><span>${esc(x.n)}</span><b>${Math.round(x.pct)}%</b></div><div class="v3h-b"><i style="width:${Math.min(100,x.pct).toFixed(1)}%"></i><u></u></div><small>${fmt(x.dmg)} of ${fmt(x.thp)} HP${x.kill?' · KILL':''}</small></div>`).join('')}
   <div class="v3h-m">Target: ${fmt(t.hp)} HP · ${fmt(t.ar)} armor · ${fmt(t.mr)} MR (${esc(r.opp)} base at L${r.olvl}${t.itemHP||t.itemAR||t.itemMR?` + items ${t.itemHP?fmt(t.itemHP)+' HP ':''}${t.itemAR?fmt(t.itemAR)+' AR ':''}${t.itemMR?fmt(t.itemMR)+' MR':''}`:''}). Full HP, their runes not counted.${r.quest?' Quest bonus on.':''}${r.unk?` ${r.unk} component${r.unk>1?'s':''} counted as raw stats.`:''}</div>
   ${r.sane?`<div class="v3h-s">${esc(r.sane)}</div>`:''}
   <div class="v3h-a"><button type="button" data-a="brief">Brief</button><button type="button" data-a="pop">Pop out</button><button type="button" data-a="hide">Hide</button></div>`;
  hud.querySelectorAll('button').forEach(b=>b.onclick=()=>{const a=b.dataset.a;if(a==='hide'){hud.classList.add('min')}else if(a==='brief'){showBrief(G.lastBrief||{lane:r.lane,opp:r.opp},true)}else try{parent.postMessage({v3:'pop'},'*')}catch(e){}})}
hud.addEventListener('click',e=>{if(hud.classList.contains('min')&&e.target===hud)hud.classList.remove('min')});
/* ---------- mission brief ---------- */
function targetFor(c){if(A.id==='panth'){if(typeof TG!=='undefined'&&TG[c])return c;const tg=(D.CH[c]||[])[9]||[];return tg.includes('Tank')&&!tg.includes('Fighter')?'Archetype: Tank':tg.includes('Fighter')||tg.includes('Tank')?'Archetype: Bruiser':'Archetype: Squishy mage'}
  const tg=(D.CH[c]||[])[9]||[];return tg[0]==='Tank'?'tank':(tg[0]==='Fighter'||tg.includes('Tank'))?'bruiser':'squishy'}
function briefCalc(o){const lane=laneOf(o.lane),c=o.opp,t=targetFor(c);const order=A.buildOrder();const main=A.combos[A.mainCombo][0];const ign=A.combos.find(x=>/Ignite/i.test(x[1]));
  const pts=[],pi=[];for(let m=1;m<=20;m+=.5){const gold=A.gold(m);let n=0,acc=0;for(const it of order){if(acc+it.cost<=gold){acc+=it.cost;n++}else break}const L=A.levelAt(m,lane),items=order.slice(0,n).map(x=>x.id);
    const r=T.run({lane,L,m,combo:main,t,items});pts.push({x:m,y:r.pct,L,n});if(ign){const r2=T.run({lane,L,m,combo:ign[0],t,items});pi.push({x:m,y:r2.pct})}}
  const win=[];let cur=null;(ign?pi:pts).forEach((p,i)=>{if(p.y>=100){if(!cur)cur={a:p.x,b:p.x,max:p.y};cur.b=p.x;cur.max=Math.max(cur.max,p.y)}else if(cur){win.push(cur);cur=null}});if(cur)win.push(cur);
  const jumps=[];for(let i=1;i<pts.length;i++){const d=pts[i].y-pts[i-1].y;if(d>=12)jumps.push({m:pts[i].x,d,why:pts[i].L!==pts[i-1].L&&[6,11,16].includes(pts[i].L)?`level ${pts[i].L}`:pts[i].n!==pts[i-1].n?order[pts[i].n-1].short:'level '+pts[i].L})}
  const lvl=L=>T.minuteFor(L,lane);const first=(()=>{for(let m=0;m<=30;m+=.25)if(A.gold(m)>=3500)return m;return null})();
  const theirs=[[2,'Level 2',lvl(2)],[3,'Level 3',lvl(3)],[6,'Level 6 · ult',lvl(6)],[0,'First item (~3,000 g at lab pace)',first],[0,lane==='top'?'Top quest · cap 20':'Mid quest · +8%',A.questMin(lane)],[11,'Level 11',lvl(11)]].filter(x=>x[2]!=null).sort((a,b)=>a[2]-b[2]);
  const lad=((A.snap[lane]||{}).mu||[]).find(r=>r[0]===c);const you=V3Y.mu(lane,c);
  return {lane,c,t,pts,pi,win,jumps:jumps.slice(0,4),theirs,ladder:lad?{wr:lad[1],n:lad[3]}:null,you,ign:ign?ign[1]:null,main:A.combos[A.mainCombo][1]}}
const bw=document.createElement('div');bw.className='v3brief';bw.hidden=true;document.body.appendChild(bw);
let bTimer=null;
function showBrief(o,manual){let b;try{b=briefCalc(o)}catch(e){console.error(e);return}G.lastBrief=o;
  const tn=A.targetName?A.targetName(b.t):b.t;const DUR=60;
  bw.innerHTML=`<div class="v3b-in" role="dialog" aria-label="Mission brief"><div class="v3b-h"><div><div class="v3-eb"><i></i><span><b>Mission brief</b> · ${esc(A.name)} ${esc(LN[b.lane]).toLowerCase()} vs ${esc(b.c)}</span></div><h2><span class="v3b-cards">${dpc(A.name,'ours me','sm')}${dpc(b.c,'theirs lane','sm')}</span> vs ${esc(b.c)}</h2></div>
     <div class="v3b-clock"><svg viewBox="0 0 64 64"><circle cx="32" cy="32" r="28" class="bg"/><circle cx="32" cy="32" r="28" class="fg" style="animation-duration:${DUR}s"/></svg><b id="v3bT">${DUR}</b><button type="button" id="v3bX">Close · Esc</button></div></div>
    <div class="v3b-g"><div class="v3b-c"><div class="v2c-t">Your all-in windows · ${esc(b.ign||b.main)}</div><div id="v3bC"></div>
      <div class="v3b-w">${b.win.length?b.win.map(w=>`<div class="win"><b>${mmss(w.a*60)}${w.b>w.a?'–'+mmss(w.b*60):''}${w.b>=20?'+':''}</b><span>kill line up to ${Math.round(w.max)}%</span></div>`).join(''):`<div class="win no"><b>No clean kill window</b><span>before 20:00 against a ${esc(String(tn).toLowerCase())}: poke, don't all-in</span></div>`}</div></div>
     <div class="v3b-c"><div class="v2c-t">Their spikes (lab pace)</div><ol class="v3b-tl">${b.theirs.map(x=>`<li><span class="n">${mmss(x[2]*60)}</span>${esc(x[1])}</li>`).join('')}</ol>
      <div class="v2c-t" style="margin-top:18px">Your spikes</div><ol class="v3b-tl you">${b.jumps.map(j=>`<li><span class="n">${mmss(j.m*60)}</span>${esc(j.why)} <small>+${Math.round(j.d)} pts</small></li>`).join('')||'<li>No big jumps</li>'}</ol>
      <div class="v3b-rec">${b.ladder?`<span>Ladder</span><b>${b.ladder.wr.toFixed(1)}%</b><small>${fmt(b.ladder.n)} games · Emerald+ 26.23</small>`:'<span>Ladder</span><b>—</b><small>under 100 games</small>'}${b.you.n?`<span>You</span><b>${Math.round(b.you.wr)}%</b><small>${b.you.w}–${b.you.l} on ${esc(V3Y.filterText())}</small>`:'<span>You</span><b>—</b><small>no games logged vs them yet</small>'}</div></div></div>
    <p class="v3b-n">Target = ${esc(tn)} on the lab's gold and XP pace (your Combo-lab build). Their spike times assume they keep the same pace as you; a fed or starving lane moves them.</p></div>`;
  bw.hidden=false;requestAnimationFrame(()=>bw.classList.add('on'));
  const drawB=()=>{const ymax=T.niceMax(Math.max(110,...b.pts.map(p=>p.y),...b.pi.map(p=>p.y))*1.05);const yt=[];for(let v=0;v<=ymax;v+=ymax>200?50:25)yt.push(v);
  T.xy($('#v3bC'),{h:250,x:[1,20],y:[0,ymax],yTicks:yt,yFmt:v=>v+'%',xTicks:[1,5,10,15,20],xFmt:v=>v+':00',hlines:[{y:100,label:'KILL LINE'}],bands:b.win.map(w=>({x0:w.a,x1:Math.max(w.a+.5,w.b),label:'GO'})),
    series:[{id:'m',name:b.main,color:'#f2f3f5',pts:b.pts,w:2},...(b.pi.length?[{id:'i',name:b.ign,color:'#ff5c35',pts:b.pi,area:true,w:2.4}]:[])],tip:m=>{const p=b.pts.find(q=>q.x===m),q=b.pi.find(q=>q.x===m);return p?`<h4>${mmss(m*60)} · level ${p.L}</h4><table><tr><td>${esc(b.main)}</td><td class="n">${f1(p.y)}%</td></tr>${q?`<tr><td>${esc(b.ign)}</td><td class="n">${f1(q.y)}%</td></tr>`:''}</table>`:''}});};
  drawB();if(window.ResizeObserver){if(bw._ro)bw._ro.disconnect();let lw=$('#v3bC').clientWidth;bw._ro=new ResizeObserver(()=>{const w=$('#v3bC')&&$('#v3bC').clientWidth;if(w&&Math.abs(w-lw)>8){lw=w;const h=$('#v3bC');h.innerHTML='';drawB()}});bw._ro.observe($('#v3bC'))}
  let left=DUR;clearInterval(bTimer);bTimer=setInterval(()=>{left--;const e=$('#v3bT');if(e)e.textContent=left;if(left<=0)hideBrief()},1000);
  $('#v3bX').onclick=hideBrief;
  try{parent.postMessage({v3hud:{title:'MISSION · VS '+b.c.toUpperCase(),opp:b.c,olvl:'',rows:[...b.win.slice(0,2).map(w=>['All-in '+mmss(w.a*60)+(w.b>w.a?'–'+mmss(w.b*60):''),Math.min(100,w.max)]),...b.theirs.filter(x=>/6|item|quest/i.test(x[1])).slice(0,3).map(x=>[x[1].replace(/ \(.*\)/,'')+' '+mmss(x[2]*60),null])],note:'their spikes on the lab pace',brief:1}},'*')}catch(e){}}
function hideBrief(){const was=!bw.hidden;clearInterval(bTimer);bw.classList.remove('on');if(was)try{parent.postMessage({v3:'briefClosed'},'*')}catch(e){}setTimeout(()=>bw.hidden=true,RM?0:250)}
function briefNow(){let cur=null;try{cur=window.LAB&&LAB.current?LAB.current():null}catch(e){}const lane=laneOf((cur&&cur.lane)||A.lane());let c=cur&&cur.c;if(!c){const mu=((A.snap[lane]||{}).mu||[]).slice().sort((x,y)=>y[3]-x[3]);c=mu.length?mu[0][0]:null}if(c)showBrief(G.lastBrief&&!cur?G.lastBrief:{lane,opp:c},true)}
addEventListener('keydown',e=>{if(e.key==='Escape'&&!bw.hidden)hideBrief();if((e.key==='b'||e.key==='B')&&!e.ctrlKey&&!e.metaKey&&!e.altKey&&!/^(INPUT|TEXTAREA|SELECT)$/.test((e.target||{}).tagName||'')){if(bw.hidden)briefNow();else hideBrief();e.preventDefault()}if((e.key==='g'||e.key==='G')&&!e.ctrlKey&&!e.metaKey&&!/^(INPUT|TEXTAREA|SELECT)$/.test((e.target||{}).tagName||'')){const b=document.querySelector('#tabs button[data-id="v3coach"]');if(b)b.click();else if(window.showTab)window.showTab('v3coach',true)}});
/* ---------- messages from the shell ---------- */
addEventListener('message',e=>{const d=e.data||{};
  if(d.v3games){G.all=d.v3games.games||[];G.filter=d.v3games.filter||'all';G.accts=d.v3games.accts||[];AN.clear();drawCoach();if(T.redraw)T.redraw()}
  if(d.v3live){let r;try{r=liveCalc(d.v3live)}catch(err){r={err:String(err)}}drawHud(r);if(r&&!r.err&&bw.hidden)try{parent.postMessage({v3hud:{title:'KILL LINE · VS '+r.opp.toUpperCase(),opp:r.opp,olvl:r.olvl,lvl:r.lvl,rows:r.rows.map(x=>[x.n,Math.round(x.pct*10)/10]),note:r.sane||''}},'*')}catch(err){}}
  if(d.v3liveOff){hud.hidden=true}
  if(d.v3brief)showBrief(d.v3brief)});
window.V3B={games:()=>G.all,hideBrief,last:()=>lastHud,briefNow,liveCalc,briefCalc,analyze,showBrief,planItems,G,drawCoach,liveModel,itemKey};
try{parent.postMessage({v3:'ready',id:A.id},'*')}catch(e){}
})();

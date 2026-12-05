/* ===== v3.3 broadcast draft stage (injected inside the Draft view IIFE; uses H, LIVE, B, cid, esc, tierOf, LANE_NM, choose2) ===== */
const DPCH=__DPCH__;
const DP_ROLES=['top','jg','mid','bot','sup'],DP_RN={top:'Top',jg:'Jungle',mid:'Mid',bot:'Bottom',sup:'Support'};
const DP_POS={top:'top',jungle:'jg',jg:'jg',middle:'mid',mid:'mid',bottom:'bot',bot:'bot',adc:'bot',utility:'sup',support:'sup',sup:'sup'};
const DP_JG=new Set(["Amumu","Bel'Veth","Briar","Diana","Ekko","Elise","Evelynn","Fiddlesticks","Gragas","Graves","Hecarim","Ivern","Jarvan IV","Jax","Karthus","Kayn","Kha'Zix","Kindred","Lee Sin","Lillia","Master Yi","Nidalee","Nocturne","Nunu & Willump","Olaf","Rammus","Rek'Sai","Rengar","Sejuani","Shaco","Skarner","Taliyah","Trundle","Udyr","Vi","Viego","Volibear","Warwick","Wukong","Xin Zhao","Zac"]);
const DPG=__DPG__;
const dpGlyph=r=>DPG[r]||'';
const dpId=n=>(DPCH[n]||[])[0]||cid(n);
const dpArt=(n,cls)=>n?`<span class="dpa ${cls||''}"><img src="https://ddragon.leagueoflegends.com/cdn/img/champion/loading/${dpId(n)}_0.jpg" alt="" loading="lazy" onerror="if(!this.dataset.f){this.dataset.f=1;this.src='${DD}champion/${dpId(n)}.png'}else{this.parentNode.classList.add('noimg');this.remove()}"></span>`:`<span class="dpa empty ${cls||''}"></span>`;
function dpScore(c,r){const t=(DPCH[c]||[0,[]])[1],h=x=>t.includes(x),jg=DP_JG.has(c);
  if(r==='jg')return jg?5:(h('Fighter')||h('Assassin')?.8:.3)+(h('Tank')?.4:0);
  const pen=jg?-.6:0;
  if(r==='top')return pen+(h('Fighter')?2:0)+(h('Tank')?1.5:0)+(h('Mage')?.3:0)+.2;
  if(r==='mid')return pen+(h('Mage')?2:0)+(h('Assassin')?1.8:0)+(h('Fighter')?.3:0)+.2;
  if(r==='bot')return pen+(h('Marksman')?4:0)+(h('Mage')?.3:0)+.1;
  return pen+(h('Support')?3:0)+(h('Tank')?.7:0)+(h('Mage')?.4:0)+.1}
/* champion list + pinned roles -> {role:{c,est}}; unknown roles are estimated from Data Dragon tags, so they are flagged */
function dpPlace(list,pins){const out={};Object.keys(pins).forEach(r=>{if(pins[r])out[r]={c:pins[r],est:false}});
  const used=new Set(Object.values(pins).filter(Boolean)),rest=list.filter(c=>c&&!used.has(c)),free=DP_ROLES.filter(r=>!out[r]);let best=null;
  (function go(i,taken,sum,pick){if(i===rest.length){if(!best||sum>best.s)best={s:sum,p:pick.slice()};return}
    for(const r of free){if(taken.has(r))continue;taken.add(r);pick.push(r);go(i+1,taken,sum+dpScore(rest[i],r),pick);pick.pop();taken.delete(r)}})(0,new Set(),0,[]);
  if(best)rest.forEach((c,i)=>{out[best.p[i]]={c,est:true}});return out}
function dpPatch(){const m=String(IC.V||'').match(/^(\d+)\.(\d+)/);return m?(+m[1]+10)+'.'+m[2]:''}
function dpPlayer(){const st=LIVE.st,v=window.V3S;const a=st&&st.v3&&st.v3.acct;if(a&&a.name)return a.name;
  if(v&&v.filter&&v.filter!=='all'){const k=(v.accts||[]).find(x=>x.name+'#'+x.tag===v.filter);if(k)return k.name}
  const k=v&&(v.accts||[])[0];return (k&&k.name)||'Daddy Panth'}
function dpForm(){const v=window.V3S;if(!v||!v.games)return [];let g=v.games;if(v.filter&&v.filter!=='all')g=g.filter(x=>x.acct&&x.acct.name+'#'+x.acct.tag===v.filter);return g.slice(0,3).map(x=>!!x.win)}
const DPSIL='<svg class="sil" viewBox="0 0 100 130" aria-hidden="true"><circle cx="50" cy="44" r="21"/><path d="M8 130C8 96 28 78 50 78s42 18 42 52z"/></svg>';
let DPSLOT=null,DPBAN=null,DPWR=null;
const DPRM=()=>{try{return matchMedia('(prefers-reduced-motion:reduce)').matches}catch(e){return false}};
function dpCard(role,o,side,mo){const c=o&&o.c,cls=`dpc ${side}${c?'':' empty'}${o&&o.me?' me':''}${o&&o.lane?' lane':''}${o&&o.dim?' dim':''}${mo?' '+mo:''}`;
  if(!c)return `<div class="dp-col"><div class="${cls}" aria-label="${DP_RN[role]} not picked yet"><div class="dpe"><b>${DP_RN[role]}</b>${DPSIL}</div></div><div class="dp-role off" title="${DP_RN[role]}">${dpGlyph(role)}</div></div>`;
  const tx=o.player?`<b>${esc(o.player)}</b><small>${esc(c)}</small>`:`<b>${esc(c)}</b>`;
  const clk=side==='theirs'&&!o.lane;
  return `<div class="dp-col"><div class="${cls}" data-c="${esc(c)}" title="${esc(c)}${o.est?' · role estimated':''}${clk?' · click to set as lane opponent':''}"${clk?' tabindex="0" role="button"':''}>${dpArt(c)}<div class="dpc-tx">${tx}</div>${o.tag?`<em class="dpc-tag">${o.tag}</em>`:''}</div><div class="dp-role${o.est?' est':''}" title="${DP_RN[role]}${o.est?' (estimated)':''}">${dpGlyph(role)}</div></div>`}
function dpBans(list,side){const n=[...list];while(n.length<5)n.push(null);const seen=DPBAN;
  return `<div class="dp-bans ${side}"><span>Bans</span>${n.slice(0,5).map(c=>c?`<i class="dp-ban${seen&&!seen.has(side+c)?' rv':''}" title="${esc(c)}"><img src="${DD}champion/${dpId(c)}.png" alt=""></i>`:`<i class="dp-ban off"></i>`).join('')}</div>`}
function dpShort(n){return String(n||'—').replace(/^(Nunu & Willump)$/,'Nunu')}
/* ctx: {lab,lane,S,st,ok,inCS,champ,opp,row,t} */
function dpStage(x){const {lab,lane,st,inCS,champ,opp,row,t}=x;
  const meRole=(inCS&&st.me&&st.me.pos&&DP_POS[String(st.me.pos).toLowerCase()])||DP_POS[lane]||'mid';
  const meC=(inCS&&st.me&&st.me.champ)||champ,allies=inCS?(st.allies||[]):[],enemies=inCS?(st.enemies||[]):[];
  const oppIn=opp&&(!inCS||enemies.includes(opp))?opp:null;
  const us=dpPlace(allies,{[meRole]:meC}),them=dpPlace(enemies.filter(c=>c!==oppIn),oppIn?{[meRole]:oppIn}:{});
  if(oppIn&&!enemies.includes(oppIn)&&!them[meRole])them[meRole]={c:oppIn,est:false};
  const pl=dpPlayer();
  const prevS=DPSLOT,nowS={},rm=DPRM();let ix=0;
  const mk=(side,set)=>DP_ROLES.map(r=>{const o=set[r];if(!o)return dpCard(r,null,side);
    const me=side==='ours'&&r===meRole&&o.c===meC,ln=side==='theirs'&&r===meRole&&o.c===oppIn;
    const dim=!!(side==='theirs'&&oppIn&&!ln),key=side+r,stt=(dim?'d':'')+(ln?'l':'')+(me?'m':''),pv=prevS&&prevS[key];nowS[key]={c:o.c,s:stt};
    let mo='';if(prevS&&!rm){if(!pv||pv.c!==o.c)mo='rv';else if(pv.s!==stt)mo='fd'}
    return dpCard(r,Object.assign({},o,{me,lane:ln,player:me?pl:'',tag:me?'You':ln?'Lane':'',dim}),side,mo?mo+'" style="--i:'+(ix++):'')}).join('');
  const bans=st&&inCS?(st.bans||[]):[];
  const locked=(meC&&inCS?1:0)+allies.length+enemies.length;
  const form=dpForm(),sqs=[0,1,2].map(i=>`<i class="${form[i]===true?'w':form[i]===false?'l':''}"></i>`).join('');
  const side=st&&inCS&&st.side?String(st.side).toUpperCase()+' SIDE':'YOUR TEAM',fp=st&&inCS&&st.firstPick?(st.firstPick==='me'?'1ST PICK':'2ND PICK'):'';
  const turn=st&&inCS&&st.turn==='me'?'<span class="dp-arr o">◀</span>':st&&inCS&&st.turn==='them'?'<span class="dp-arr t">▶</span>':'';
  const ph=inCS?`Champ select · ${locked}/10 picked`:st&&liveOk()&&/InProgress|GameStart|Reconnect/.test(st.phase||'')?'In game':'Draft preview';
  const nm=n=>{if(!n)return '<b class="e">—</b>';const s=dpShort(n),l=s.length;return `<b class="${l>11?'xs':l>8?'s':''}">${esc(s)}</b>`};
  const bo=dpBans(bans.filter(b=>b.mine).map(b=>b.c),'ours'),bt=dpBans(bans.filter(b=>!b.mine).map(b=>b.c),'theirs');
  const wr=row&&row.wr!=null?row.wr:null;
  const html=`<div class="dp" aria-label="Champion select">
   <div class="dp-side ours">${bo}<div class="dp-cards">${mk('ours',us)}</div></div>
   <div class="dp-sb">
     <div class="dp-sb-top"><span class="o">${esc(side)}${fp&&st.firstPick==='me'?` · ${fp}`:''}</span>${turn}<span class="t">ENEMY TEAM${fp&&st.firstPick!=='me'?' · 1ST PICK':''}</span></div>
     <div class="dp-sb-main">
       <div class="dp-sb-tags"><span class="o">${nm(meC)}</span><i>VS</i><span class="t">${nm(oppIn||opp||'')}</span></div>
       <div class="dp-sb-mid"><div class="dp-form" title="Your last 3 games on this account filter">${sqs}<em>Last 3</em></div>${wr!=null?`<div class="dp-wr"><b class="t-${t[1]}" data-wr="${wr}">${wr.toFixed(1)}%</b><em>${esc((LANE_NM[lane]||lane))} odds</em></div>`:''}</div>
       <div class="dp-sb-ph">${esc(ph)}</div>
     </div>
     <div class="dp-sb-bot">PATCH ${esc(dpPatch())}</div>
   </div>
   <div class="dp-side theirs">${bt}<div class="dp-cards">${mk('theirs',them)}</div></div>
  </div>`;
  DPSLOT=nowS;DPBAN=new Set([...bans.filter(b=>b.mine).map(b=>'ours'+b.c),...bans.filter(b=>!b.mine).map(b=>'theirs'+b.c)]);
  return html}
/* after draw: count the lane-odds number up/down (ease-out, 260ms; skipped for reduced motion) */
function dpAfter(el){const b=el.querySelector('.dp-wr b[data-wr]');if(!b){DPWR=null;return}
  const to=+b.dataset.wr,from=DPWR==null?0:DPWR;DPWR=to;if(DPRM()||from===to)return;
  const t0=performance.now(),D=260;(function f(n){const k=Math.min(1,(n-t0)/D),e=1-Math.pow(1-k,3);b.textContent=(from+(to-from)*e).toFixed(1)+'%';if(k<1)requestAnimationFrame(f)})(t0)}

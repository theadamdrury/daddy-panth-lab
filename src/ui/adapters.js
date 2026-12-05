/*__PANTH__*/
(function(){
const PRE=PRESETS,ARC=[['Archetype: Squishy mage','Squishy'],['Archetype: Bruiser','Bruiser'],['Archetype: Tank','Tank']];
const catP=s=>s==='none'?'ability':(s||'item');
function norm(r){const hits=r.log.filter(x=>x[1]>0).map(x=>({n:x[0],d:x[1],cat:catP(x[3])}));const ag={};hits.forEach(h=>{const k=h.n.replace(/ \(empowered[^)]*\)/,'').replace(/ \d$/,'');(ag[k]=ag[k]||{n:k,d:0,cat:h.cat}).d+=h.d});
  return {dmg:r.dmg,pct:r.pct,thp:r.thp,kill:r.kill,hits,hitsAgg:Object.values(ag).sort((a,b)=>b.d-a.d),tgt:{hp:r.thp,ar:r.tar,arEff:r.eff,mr:r.tmr,mrEff:r.tmr},you:`${r.stats.ad} AD · ${r.stats.leth} lethality · ${Math.round(r.stats.pen*100)}% armor pen · ${r.stats.hp.toLocaleString('en-US')} HP`}}
const combos=[[5,'Full all-in'],[3,'Boxer + E'],[1,'Loaded spear'],[0,'Q poke'],[6,'All-in + Ignite']].map(([i,n])=>[String(i),n,PRE[i][2].join(' → ')+(PRE[i][1]?` · ${PRE[i][1]} stacks`:'')]);
const maxL=l=>{let mx=1;for(let m=0;m<=45;m+=.5)mx=Math.max(mx,l==='sup'?LV_SUP(m):LVL(m,l));return Math.min(LCAP(l),mx)};
const isB=i=>LI[i]&&LI[i][3]==='B';
window.V2A={id:'panth',name:'Pantheon',title:'Spear Lab',comboTab:'combos',splash:'https://ddragon.leagueoflegends.com/cdn/img/champion/splash/Pantheon_0.jpg',
 sub:'Top, mid and support. Every chart below is drawn live by the lab\'s own damage engine with the corrected 26.23 numbers, and every win rate is <b>lolalytics Emerald+, patch 26.23</b>.',
 lanes:[['top','Top'],['mid','Mid'],['sup','Support']],lane:()=>LB.lane||'top',laneName:l=>({top:'Top',mid:'Mid',sup:'Support'})[l],
 levelAt:(m,l)=>l==='sup'?LV_SUP(m):LVL(m,l),cap:maxL,questMin:l=>l==='top'?QUEST.top:l==='mid'?QUEST.mid:null,questOn:(m,l)=>questOn(m,l),
 get targets(){const t=ARC.slice();if(TG['Their ADC'])t.push(['Their ADC','Their ADC']);if(LB.t&&!t.some(x=>x[0]===LB.t))t.unshift([LB.t,LB.t]);return t},
 target0:l=>l==='sup'&&TG['Their ADC']?'Their ADC':l==='top'?'Archetype: Bruiser':'Archetype: Squishy mage',targetName:t=>t.replace('Archetype: ',''),
 combos,mainCombo:0,
 run(o){const p=PRE[+o.combo];const c=cfg({lane:o.lane,m:o.m,L:o.L,t:o.t,hp:100,seq:p[2],stk:p[1]});if(o.items)c.items=o.items;return norm(sim(c))},
 sig:()=>JSON.stringify([LB.items,LB.key,[...LB.runes],LB.shards,LB.crit,LB.tk]),
 buildText:()=>`Build from your Combo lab: <b>${LB.items.map(i=>LI[i]?LI[i][0]:i).join(' · ')}</b> · <b>${esc2(LB.key)}</b> with ${[...LB.runes].join(', ')} · shards ${LB.shards.join(' / ')}. Change it in the Combo lab and these charts follow.`,
 buildOrder(){const it=LB.items.filter(i=>LI[i]);const b=it.filter(isB),o=it.filter(i=>!isB(i));const seq=o.length?[o[0],...b,...o.slice(1)]:b;return seq.map(i=>({id:i,cost:LI[i][1],short:LI[i][0].replace(/'s Ghostblade| Cyclosword|breaker|Boots of | of Lucidity/g,'')}))},
 gold:m=>GOLD_AT(m),
 labNow:()=>norm(sim(cfg())),gaugeAnchor:()=>document.getElementById('lbRes'),gaugeWatch:()=>document.getElementById('lbRes'),
 record:'97–95',recordNote:'op.gg · Nov 30 · 50.5%'};
function esc2(s){return String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]))}
})();
/*__RJ__*/
(function(){
const ID='__ID__';
const KEYS=/Deathfire|Comet|Electrocute|Aery|Conqueror|First Strike|Press the Attack|Dark Harvest|Hail of Blades|Phase Rush|Stormraider|Grasp|Fleet/i,RUNES=/Scorch|Cheap Shot|Sudden Impact|Cut Down|Coup|Absolute|Gathering|Taste of Blood|Shield Bash|Demolish|Nimbus|Manaflow|Transcendence/i;
const cat=n=>KEYS.test(n)?'keystone':RUNES.test(n)?'rune':/Ignite/i.test(n)?'spell':/(^|\b)(Auto|AA|attack|Basic)/i.test(n)?'auto':/^(Q|W|E|R|cQ|cE|cW|hQ|hE|hW)\b|Shock Blast|Thundering|Lightning Field|Acceleration Gate|Hyper Charge|To the Skies|Spell Flux|Rune Prison|Overload|Realm Warp|Transform|Mercury|Hammer|Cannon/i.test(n)?'ability':'item';
const ARC=[['squishy','Squishy'],['bruiser','Bruiser'],['tank','Tank']];
function norm(r,k,t,c){const hits=r.log.filter(x=>x[1]>0).map(([n,d])=>({n,d,cat:cat(n)}));
  const arEff=ID==='jayce'?Math.max(0,t.ar*(1-(k.pen||0))-(k.leth||0)):(t.ar!=null?t.ar:null);
  const mrEff=ID==='ryze'?effMR(t,k):t.mr;
  return {dmg:r.dmg,pct:r.pct,thp:t.hp,kill:r.pct>=100,hits,hitsAgg:hits.slice().sort((a,b)=>b.d-a.d),tgt:{hp:t.hp,ar:t.ar!=null?t.ar:(ARCH[t.kind]&&ARCH[t.kind].ar?grow(ARCH[t.kind].ar[0],ARCH[t.kind].ar[1],c.L):null),arEff:ID==='jayce'?arEff:null,mr:t.mr,mrEff},
   you:ID==='ryze'?`${Math.round(k.ap)} AP · ${Math.round(k.maxMana||0).toLocaleString('en-US')} mana · ${Math.round(k.mpen||0)} flat + ${Math.round((k.ppen||0)*100)}% magic pen · ${Math.round(k.hp).toLocaleString('en-US')} HP`:`${Math.round(k.ad)} AD · ${k.leth} lethality${k.pen?` · ${Math.round(k.pen*100)}% armor pen`:''} · ${Math.round(k.hp).toLocaleString('en-US')} HP`}}
function one(o){const its=o.items||LB.items.concat([LB.boots]);const c={m:o.m,L:o.L,items:its,page:PAGES[LB.page],shards:SHARDSETS[LB.sh],lane:o.lane,tk:LB.tk};if(ID==='jayce')c.tear=true;
  const k=ID==='ryze'?ryze(c):jayce(c),t=target(o.t,c),C=COMBOS[o.combo];const r=combo(c,k,t,ID==='ryze'?{seq:C.seq,sec:C.sec,actualizer:LB.act}:{seq:C.seq});return norm(r,k,t,c)}
const order=ID==='ryze'?['full','root','poke','dps']:['burst','full','poke','dps','nogate'];
const combos=order.filter(id=>COMBOS[id]).map(id=>[id,COMBOS[id].name,COMBOS[id].seq?COMBOS[id].seq.join(' → '):'5-second rotation']);
const maxL=l=>{let mx=1;for(let m=0;m<=45;m+=.5)mx=Math.max(mx,LVL(m,l));return Math.min(LCAP(l),mx)};
window.V2A={id:ID,name:ID==='ryze'?'Ryze':'Jayce',title:ID==='ryze'?'Rune Lab':'Hextech Lab',comboTab:'lab',splash:`https://ddragon.leagueoflegends.com/cdn/img/champion/splash/${ID==='ryze'?'Ryze':'Jayce'}_0.jpg`,
 sub:ID==='ryze'?'Mid and top. Every chart is drawn live by the lab\'s own engine on 26.23 numbers (26.24 preview toggle in the Combo lab), with <b>lolalytics Emerald+, patch 26.23</b> win rates.':'Top and mid. Every chart is drawn live by the lab\'s own engine with flat lethality, cannon shred and the 26.23 items, with <b>lolalytics Emerald+, patch 26.23</b> win rates.',
 lanes:LAB.lanes,lane:()=>LB.lane,laneName:l=>({top:'Top',mid:'Mid'})[l],levelAt:(m,l)=>LVL(m,l),cap:maxL,questMin:l=>QUEST[l],questOn:(m,l)=>questOn(m,l),
 targets:ARC,target0:()=>'squishy',targetName:t=>(ARCH[t]?ARCH[t].name:t),
 combos,mainCombo:0,run:one,
 sig:()=>JSON.stringify([LB.items,LB.boots,LB.page,LB.sh,LB.tk,LB.act,typeof PATCHV!=='undefined'?PATCHV:0]),
 buildText:()=>`Build from your Combo lab: <b>${LB.items.map(i=>KI[i]?KI[i][0]:i).join(' · ')} · ${KI[LB.boots]?KI[LB.boots][0]:LB.boots}</b> · rune page <b>${(PAGES[LB.page]&&PAGES[LB.page].name)||LB.page}</b> · shards ${LB.sh}${typeof PATCHV!=='undefined'?` · numbers ${PATCHV}`:''}. Change it in the Combo lab and these charts follow.`,
 buildOrder(){const it=LB.items.filter(i=>KI[i]);const seq=it.length?[it[0],LB.boots,...it.slice(1)]:[LB.boots];return seq.filter(i=>KI[i]).map(i=>({id:i,cost:KI[i][1],short:KI[i][0].replace(/'s (Staff|Ghostblade|Hourglass|Veil)|Rod of Ages|Boots of |Sorcerer's Shoes| \(Manamune\)/g,m=>m==='Rod of Ages'?'RoA':m==="Sorcerer's Shoes"?'Sorcs':'')}))},
 gold:m=>GOLD(m),
 labNow:()=>{const m=LB.m,L=LVL(m,LB.lane);return one({lane:LB.lane,m,L,t:LB.tgt,combo:LB.combo})},
 gaugeAnchor:()=>{const p=document.getElementById('lbPct');return p?p.parentNode:null},gaugeWatch:()=>document.getElementById('lbPct'),
 record:ID==='ryze'?'13–13':'0 games',recordNote:ID==='ryze'?'op.gg · Nov 30 · 50%':'ranked this season · op.gg'};
})();

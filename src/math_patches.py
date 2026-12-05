from core import rep, rrep
LVL_JS = r'''
/* ===== v2 level model (XP based) =====
   Base pace = the lab's original minute->level table converted to XP (wiki XP curve, levels 1-20).
   Top: the role quest gives +600 XP and +11% XP from then on, and raises the cap to 20. ASSUMPTION: the quest finishes at 12:25,
   2 minutes before the passive-points-only time of 14:25 (CS, plates and takedowns usually finish it 1-3 minutes early). +80 XP per takedown is not modelled.
   Mid: capped at 18; quest at 14:05 (2 minutes before the passive-only 16:05) gives +8% bonus AD/AP and tier-3 boots. */
const XPC=[0,0,280,660,1140,1720,2400,3180,4060,5040,6120,7300,8580,9960,11440,13020,14700,16480,18360,20340,22420];
const QUEST={top:12+25/60,mid:14+5/60};
const xpL=l=>{l=Math.max(1,Math.min(20,l));const f=Math.floor(l);return f>=20?XPC[20]:XPC[f]+(l-f)*(XPC[f+1]-XPC[f])};
const lvX=x=>{let f=1;while(f<20&&x>=XPC[f+1])f++;return f>=20?20:f+(x-XPC[f])/(XPC[f+1]-XPC[f])};
function xpPace(t,m){if(m<=t[0][0])return xpL(t[0][1]);const n=t.length-1;
  if(m>=t[n][0]){const [ma,la]=t[n-1],[mb,lb]=t[n];return xpL(lb)+(xpL(lb)-xpL(la))/(mb-ma)*(m-mb)}
  for(let i=n-1;i>=0;i--)if(m>=t[i][0]){const [m0,l0]=t[i],[m1,l1]=t[i+1];return xpL(l0+(l1-l0)*(m-m0)/(m1-m0))}return 0}
const LCAP=lane=>lane==='top'?20:18;
const questOn=(m,lane)=>lane==='top'?m>=QUEST.top:lane==='mid'?m>=QUEST.mid:false;
function LVL(m,lane,t){t=t||LVT;const x=xpPace(t,m);let xx=x;
  if(lane==='top'&&m>=QUEST.top){const q=xpPace(t,QUEST.top);xx=q+600+1.11*(x-q)}
  return Math.max(1,Math.min(LCAP(lane),Math.round(lvX(xx))))}
/* tier-3 boots from the mid quest (wiki 26.23) */
const T3={Steel:["Armored Advance",{ar:10}],Steelcaps:["Armored Advance",{ar:10}],Ionian:["Crimson Lucidity",{ah:10}],Merc:["Chainlaced Crushers",{mr:5}],Mercs:["Chainlaced Crushers",{mr:5}],
  Swift:["Swiftmarch",{adaptive:20.5}],Sorc:["Spellslinger's Shoes",{mpen:8,ppen:.08}],Berserker:["Gunmetal Greaves",{as:.15}],Greaves:["Immortal Path",{}]};
const lerp18=(a,b,L)=>lerp(a,b,Math.min(18,L));
'''
def ryze_jayce_common(s,tag):
    s=rep(s,"const lerp=(a,b,L)=>a+(b-a)*(Math.min(18,Math.max(1,L))-1)/17;",
            "const lerp=(a,b,L)=>a+(b-a)*(Math.min(20,Math.max(1,L))-1)/17;   // v2: rune 'based on level' values keep the same slope through 19-20 (wiki); level-18 ends are the clean numbers",tag=tag)
    old="const LV=m=>{const t=[[0,1],[2,3],[4,5],[6,6],[8,8],[10,9],[14,11],[18,13],[25,16],[32,18]];"
    s=rep(s,old,"const LVT=[[0,1],[2,3],[4,5],[6,6],[8,8],[10,9],[14,11],[18,13],[25,16],[32,18]];"+LVL_JS+"\n"+old,tag=tag)
    s=rep(s,"const m=LB.m,L=LV(m);$('#lbMin').value=m;$('#lbMinV').textContent=m+':00';$('#lbLv').textContent=L;",
            "const m=LB.m,L=LVL(m,LB.lane);$('#lbMin').value=m;$('#lbMinV').textContent=m+':00';$('#lbLv').textContent=L+(LB.lane==='top'?(questOn(m,'top')?' · top quest done (cap 20)':' · quest at 12:25'):(questOn(m,'mid')?' · mid quest done (+8%, tier-3 boots)':' · cap 18'));",tag=tag)
    s=rep(s,"c={m:LB.m,L:LV(LB.m),","c={m:LB.m,L:LVL(LB.m,LB.lane),",tag=tag)
    s=rep(s,'max="40" step="1" value="20"></div>','max="45" step="1" value="20"></div>',tag=tag)
    s=rep(s,"if(s==='hp')hp+=lerp(10,180,L)","if(s==='hp')hp+=lerp18(10,180,L)",tag=tag)
    s=rrep(s,r"\(\[m,L,n\](?:,i)?\)=>","([m,_L,n],i,_a,L=LVL(m,lane))=>",count=9,tag=tag)
    return s

def panth(s):
    t='panth'
    s=rep(s,"const lerp=(a,b,L)=>a+(b-a)*(L-1)/17;","const lerp=(a,b,L)=>a+(b-a)*(Math.min(20,Math.max(1,L))-1)/17;",tag=t)
    old="const LV_AT=m=>"
    s=rep(s,old,"const LVT=[[0,1],[1,2],[2,3],[3,4],[4,5],[5,6],[6,6],[7,7],[8,8],[9,8],[10,9],[11,9],[12,10],[13,10],[14,10],[15,11],[16,11],[17,12],[18,12],[19,13],[20,13],[21,13],[22,14],[23,14],[24,14],[25,15],[26,15],[27,15],[28,16],[29,16],[30,16],[40,18]];   // v2: the original Pantheon top pace per minute, extended to 18 at 40:00"+LVL_JS+"\n"+old,tag=t)
    # rune constants (level-18 ends)
    s=rep(s,'bad+=lerp(1.8,19.91,L);','bad+=lerp(1.8,18,L)*.55;   /* v2: 1.8-18 AD at 1-18; ASSUMPTION ~55% uptime (needs you above 70% HP) */',tag=t)
    s=rep(s,'lerp(10,49.12,L)','lerp(10,45,L)',tag=t)
    s=rep(s,'lerp(70,260,L)+.1*BAD()','lerp(70,240,L)+.1*BAD()',tag=t)
    s=rep(s,'(lerp(15,110,L)+.1*BAD())','(lerp(15,100,L)+.1*BAD())',tag=t)
    s=rep(s,'lerp(10,54.71,L)','lerp(10,50,L)',tag=t)
    s=rep(s,'lerp(20,42.35,L)','lerp(20,40,L)',tag=t)
    s=rep(s,'lerp(1.08,2.56,L)','lerp(1.08,2.4,L)',tag=t)
    s=rep(s,'lerp(1.5,6.53,L)','lerp(1.5,6,L)',tag=t)
    s=rep(s,'lerp(2.63,11.43,L)','lerp(2.625,10.5,L)',tag=t)
    s=rep(s,'lerp(20,265.88,L)','lerp(20,240,L)',tag=t)
    s=rep(s,'deal("Sudden Impact",lerp(20,80,L)','deal("Sudden Impact",lerp18(20,80,L)',tag=t)
    s=rep(s,"if(s==='hp')bhp+=lerp(10,180,L)","if(s==='hp')bhp+=lerp18(10,180,L)",tag=t)
    s=rep(s,"const tmaxHP=grow(T.hp[0],T.hp[1],L)+ip(T.bh,m)+lerp(10,180,L),tbhp=ip(T.bh,m)+lerp(10,180,L);",
            "const tmaxHP=grow(T.hp[0],T.hp[1],L)+ip(T.bh,m)+lerp18(10,180,L),tbhp=ip(T.bh,m)+lerp18(10,180,L);",tag=t)
    s=rep(s,'deal("Ignite (full burn)",50+20*L,','deal("Ignite (full burn)",50+20*Math.min(18,L),',tag=t)
    # W: +0.4% target max HP per 100 bonus HP
    s=rep(s,'[0,.06,.065,.07,.075,.08][rk.W]*tmaxHP','([0,.06,.065,.07,.075,.08][rk.W]+.004*bhp/100)*tmaxHP',tag=t)
    # E channel 100% AD
    s=rep(s,'deal("E channel",.5*AD()','deal("E channel",1.0*AD()',tag=t)
    # Berserker's 30%
    s=rep(s,'Berserker:["Berserker\'s Greaves",1100,{as:.25},"B"]','Berserker:["Berserker\'s Greaves",1100,{as:.30},"B"]',tag=t)
    # lane-aware quest effects inside sim
    s=rep(s,"  const TK=c.tk!=null?c.tk:(c.em?1:0);if(TK>0&&c.items.includes(\"Hubris\"))bad+=15+3*TK;",
            "  const TK=c.tk!=null?c.tk:(c.em?1:0);if(TK>0&&c.items.includes(\"Hubris\"))bad+=15+3*TK;\n"
            "  const lane=c.lane||(typeof LANE!=='undefined'?LANE:'top');const midQ=lane==='mid'&&questOn(m,'mid');if(midQ){for(const i of c.items){const u=T3[i];if(!u)continue;bar+=u[1].ar||0;bmr+=u[1].mr||0;ah+=u[1].ah||0;bad+=u[1].adaptive||0}bad*=1.08}   /* v2: mid quest +8% bonus AD, tier-3 boots */",tag=t)
    # combo-lab level controls: lane aware
    s=rep(s,"function Lv(){return LB.L||LV_AT(LB.m)}","function Lv(){const ln=LB.lane||'top';const a=ln==='sup'?LV_SUP(LB.m):LVL(LB.m,ln);return LB.L?Math.min(LB.L,LCAP(ln==='sup'?'sup':ln)):a}",tag=t)
    s=rep(s,"function cfg(over){return Object.assign({t:LB.t,m:LB.m,L:Lv(),","function cfg(over){return Object.assign({lane:LB.lane||'top',t:LB.t,m:LB.m,L:Lv(),",tag=t)
    s=rep(s,"LB.L=Math.min(18,Lv()+1)","LB.L=Math.min(LCAP(LB.lane||'top'),Lv()+1)",tag=t)
    s=rep(s,"$('#lbLnote').textContent=LB.L?'(set by you)':'(typical for the minute)';",
            "$('#lbLnote').textContent=(LB.L?'(set by you)':'(typical for the minute)')+((LB.lane||'top')==='top'?(questOn(LB.m,'top')?' · top quest done, cap 20':' · top quest at 12:25 lifts the cap to 20'):(LB.lane==='mid'?(questOn(LB.m,'mid')?' · mid quest done: +8% bonus AD, tier-3 boots':' · cap 18, mid quest at 14:05'):' · support pace, cap 18'));"
            "{const el=document.getElementById('lbLane');if(el&&!el.dataset.v2){el.dataset.v2=1;seg(el,[['top','Top'],['mid','Mid'],['sup','Support']],LB.lane||'top',v=>{LB.lane=v;LB.L=null;save();upd()})}}",tag=t)
    s=rep(s,'<input type="range" id="lbMin" min="3" max="30" step="1">','<input type="range" id="lbMin" min="3" max="40" step="1">',tag=t)
    s=rep(s,'if(!(LB.m>=3&&LB.m<=30))LB.m=d.m;','if(!(LB.m>=3&&LB.m<=40))LB.m=d.m;if(!["top","mid","sup"].includes(LB.lane))LB.lane="top";',tag=t)
    s=rep(s,'<div class="frow"><span class="note">Your level</span>','<div class="frow"><span class="note">Lane</span><div class="seg" id="lbLane" role="group" aria-label="Lane"></div></div>\n        <div class="frow"><span class="note">Your level</span>',tag=t)
    return s

def ryze(s):
    t='ryze'
    s=ryze_jayce_common(s,t)
    s=rep(s,'if(R.has("Absolute Focus"))ap+=lerp(1.8,30,L)*.55;','if(R.has("Absolute Focus"))ap+=lerp(3,30,L)*.55;   // v2: 3-30 AP at 1-18 (wiki); ASSUMPTION ~55% uptime',tag=t)
    s=rep(s,"+A.bh[Math.min(4,n)]+lerp(10,180,L),mr:","+A.bh[Math.min(4,n)]+lerp18(10,180,L),mr:",tag=t)
    s=rep(s,"const quest=c.lane==='mid'&&m>=15;","const quest=c.lane==='mid'&&questOn(m,'mid');",tag=t)
    s=rep(s,'lerp(1.5,6.53,k.L)','lerp(1.5,6,k.L)',tag=t)
    s=rep(s,'lerp(2.63,11.43,k.L)','lerp(2.625,10.5,k.L)',tag=t)
    s=rep(s,'const cd=lerp(20,8,k.L),n=Math.max(1,Math.floor(window/cd)+1);add("Arcane Comet",n*(lerp(15,110,k.L)','const cd=lerp18(20,8,k.L),n=Math.max(1,Math.floor(window/cd)+1);add("Arcane Comet",n*(lerp(15,100,k.L)',tag=t)
    s=rep(s,'lerp(10,54.7,k.L)','lerp(10,50,k.L)',tag=t)
    s=rep(s,'add("Electrocute",lerp(70,260,k.L)','add("Electrocute",lerp(70,240,k.L)',tag=t)
    # 26.24 preview toggle
    s=rep(s,"const QB=[0,75,95,115,135,155]","let PATCHV=(()=>{try{return localStorage.getItem('ryzePatchV')==='26.24'?'26.24':'26.23'}catch(e){return '26.23'}})();\nconst QAP=()=>PATCHV==='26.24'?.60:.55, EAP=()=>PATCHV==='26.24'?.60:.50;   // 26.24 (live Dec 9): Q 55% -> 60% AP, E 50% -> 60% AP\nconst QB=[0,75,95,115,135,155]",tag=t)
    s=rep(s,"const r=EB[rk.E]+.5*k.ap+.02*k.bm;","const r=EB[rk.E]+EAP()*k.ap+.02*k.bm;",tag=t)
    s=rep(s,"let r=QB[rk.Q]+.55*k.ap+.02*k.bm;","let r=QB[rk.Q]+QAP()*k.ap+.02*k.bm;",tag=t)
    s=rep(s,'<div class="controls"><span class="note">Lane</span><div class="seg" id="lbLane"></div></div>',
            '<div class="controls"><span class="note">Lane</span><div class="seg" id="lbLane"></div><span class="note" style="margin-left:18px">Ryze numbers</span><div class="seg" id="lbPatch" role="group" aria-label="Patch"></div></div>',tag=t)
    s=rep(s,"const m=LB.m,L=LVL(m,LB.lane);","{const el=$('#lbPatch');if(el&&!el.dataset.v2){el.dataset.v2=1;seg('#lbPatch',[['26.23','26.23 live'],['26.24','26.24 preview · Dec 9']],PATCHV,v=>{PATCHV=v;try{localStorage.setItem('ryzePatchV',v)}catch(e){};for(const k in MBCACHE)delete MBCACHE[k];for(const k in PCACHE)delete PCACHE[k];drawLab()})}}\n  const m=LB.m,L=LVL(m,LB.lane);",tag=t)
    # kit/cheat text to 26.21+ values
    s=rep(s,"gives 28–44% move speed for 2 seconds","gives 30–50% move speed (by Q rank) for 2 seconds",tag=t)
    s=rep(s,"On a Fluxed target: +15% / 40% / 65% / 90% d","On a Fluxed target: +10% / 40% / 70% / 100% d",tag=t)
    s=rep(s,"Two Runes (two W/E casts) then Q gives 28–44% move speed for 2s.","Two Runes (two W/E casts) then Q gives 30–50% move speed (by Q rank) for 2s.",tag=t)
    s=rep(s,"60/90/120/150/180 (+60% AP)(+3% bonus mana)","60/90/120/150/180 (+70% AP)(+3% bonus mana)",tag=t)
    s=rep(s,"The Flux bonus on Q jumps from 15% to 40%","The Flux bonus on Q jumps from 10% to 40%",count=2,tag=t)
    s=rep(s,"The win rates on this page are still from 26.19.","Win rates on this page are lolalytics Emerald+ 26.23, pulled Dec 2, 2026.",tag=t)
    return s

def jayce(s):
    t='jayce'
    s=ryze_jayce_common(s,t)
    s=rep(s,"leth:leth*(.6+.4*L/18),","leth:leth,   /* v2: lethality is flat since V14.1 (wiki) */",tag=t)
    s=rep(s,"as=.658*(1+.03*(L-1));","as=.658*(1+grow(0,.03,L));   /* v2: AS growth uses the standard growth curve */",tag=t)
    s=rep(s,'if(R.has("Absolute Focus"))bad+=lerp(1.8,18,L)*.55;','if(R.has("Absolute Focus"))bad+=lerp(1.8,18,L)*.55;\n  const midQ=c.lane===\'mid\'&&questOn(m,\'mid\');if(midQ){for(const i of its){const u=T3[i];if(!u)continue;ar+=u[1].ar||0;mr+=u[1].mr||0;ah+=u[1].ah||0;bad+=u[1].adaptive||0}notes.push("Mid quest: +8% bonus AD, tier-3 boots")}',tag=t)
    s=rep(s,"  if(awe)bad+=awe*maxMana;","  if(awe)bad+=awe*maxMana;\n  if(midQ)bad*=1.08;",tag=t)
    s=rep(s,"1+Math.min(.15,.15*(t.bh||0)/2500)","1+Math.min(.15,.15*(t.bh||0)/1500)",tag=t)
    s=rep(s,"const per=lerp(1.08,2.56,k.L);","const per=lerp(1.08,2.4,k.L);",tag=t)
    s=rep(s,'add("Electrocute",lerp(70,260,k.L)','add("Electrocute",lerp(70,240,k.L)',tag=t)
    s=rep(s,'add("Arcane Comet",(lerp(15,110,k.L)+.10*k.bad)*1.6','add("Arcane Comet",(lerp(15,100,k.L)+.10*k.bad)*1.6',tag=t)
    s=rep(s,"return {kind,hp:grow(A.hp[0],A.hp[1],L)+A.bh[j]+lerp(10,180,L),","return {kind,hp:grow(A.hp[0],A.hp[1],L)+A.bh[j]+lerp18(10,180,L),",tag=t)
    # shred: Transform to cannon -> next basic attack shreds armor+MR for 5s (applies to later hits)
    s=rep(s,"const armEff=()=>Math.max(0,t.ar*(1-k.ppen)-k.leth);",
            "let shredOn=false,shredArm=false;const SH=()=>shredOn?k.shred:0;\n  const armEff=()=>Math.max(0,t.ar*(1-SH())*(1-k.ppen)-k.leth);",tag=t)
    s=rep(s,"mag=raw=>raw*100/(100+t.mr);","mag=raw=>raw*100/(100+t.mr*(1-SH()));",tag=t)
    s=rep(s,"if(aaBonus){aaBonus=false;add(\"Hammer swap bonus\",k.aaBonus,'mag')}",
            "if(aaBonus){aaBonus=false;add(\"Hammer swap bonus\",k.aaBonus,'mag')}\n    if(shredArm&&!melee){shredArm=false;shredOn=true}   /* v2: Transmogrifier shred lands with this attack, so it helps every hit after it */",tag=t)
    s=rep(s,"else if(s==='R'){form=form==='c'?'h':'c';if(form==='h')aaBonus=true;time+=.2}",
            "else if(s==='R'){form=form==='c'?'h':'c';if(form==='h')aaBonus=true;else shredArm=true;time+=.2}",tag=t)
    s=rep(s,"  const span=time, nh=Math.max(hits,0);","  const span=time, nh=Math.max(hits,0);shredOn=false;   /* ASSUMPTION: end-of-combo keystone/rune procs are counted without shred (conservative) */",tag=t)
    s=rep(s,"out.ehp=(k.hp*(1+k.ar/100)*.5+k.hp*(1+k.mr/100)*.5)","out.ehp=(k.hp*(1+(k.ar+k.resR)/100)*.5+k.hp*(1+(k.mr+k.resR)/100)*.5)   /* v2: hammer stance resists counted (you take the melee damage in hammer) */",tag=t)
    s=rep(s,"<h3>It scales with level</h3><p class=\"note\">Lethality is 60% effective at level 1 and full at 18. At low armor it's more than armor penetration;","<h3>It's flat</h3><p class=\"note\">Lethality removes the same armor at every level; it stopped scaling with level in V14.1. That makes it strongest early and into squishies;",tag=t)
    return s

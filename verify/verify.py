"""v2 verification: run the built books headless and compare against independent Python hand-calcs."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import json,math,re,gzip,base64,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from paths import BOOKS as BOOK_DIR, VERIFY
BOOKS={k:(BOOK_DIR/f"{k}.html").as_uri() for k in ['panth','ryze','jayce']}
LEVELS=[6,11,16,18,20]
def grow(b,g,L): return b+g*(L-1)*(0.7025+0.0175*(L-1))
def lerp(a,b,L): return a+(b-a)*(min(20,max(1,L))-1)/17
def lerp18(a,b,L): return lerp(a,b,min(18,L))
XPC=[0,0,280,660,1140,1720,2400,3180,4060,5040,6120,7300,8580,9960,11440,13020,14700,16480,18360,20340,22420]
def xpL(l):
    l=max(1,min(20,l));f=int(math.floor(l))
    return XPC[20] if f>=20 else XPC[f]+(l-f)*(XPC[f+1]-XPC[f])
def lvX(x):
    f=1
    while f<20 and x>=XPC[f+1]: f+=1
    return 20 if f>=20 else f+(x-XPC[f])/(XPC[f+1]-XPC[f])
def pace(t,m):
    if m<=t[0][0]: return xpL(t[0][1])
    n=len(t)-1
    if m>=t[n][0]:
        (ma,la),(mb,lb)=t[n-1],t[n];return xpL(lb)+(xpL(lb)-xpL(la))/(mb-ma)*(m-mb)
    for i in range(n-1,-1,-1):
        if m>=t[i][0]:
            (m0,l0),(m1,l1)=t[i],t[i+1];return xpL(l0+(l1-l0)*(m-m0)/(m1-m0))
def jsround(x): return math.floor(x+0.5)
def LVL(m,lane,t):
    x=pace(t,m);xx=x;QT=12+25/60
    if lane=='top' and m>=QT:
        q=pace(t,QT);xx=q+600+1.11*(x-q)
    return max(1,min(20 if lane=='top' else 18,jsround(lvX(xx))))
LVT_RJ=[[0,1],[2,3],[4,5],[6,6],[8,8],[10,9],[14,11],[18,13],[25,16],[32,18]]
PARR=[1,2,3,4,5,6,6,7,8,8,9,9,10,10,10,11,11,12,12,13,13,13,14,14,14,15,15,15,16,16,16]
LVT_P=[[i,v] for i,v in enumerate(PARR)]+[[40,18]]
rows=[];fails=0
def check(lab,case,L,page,hand,tol=0.02):
    global fails
    ok=abs(page-hand)<=tol*max(1,abs(hand)) if isinstance(hand,(int,float)) else page==hand
    if not ok: fails+=1
    rows.append((lab,case,L,page,hand,'OK' if ok else 'MISMATCH'))

PANTH_JS="""(args)=>{const out=[];const T=TG[args.t];
 for(const L of args.levels){for(const cs of args.cases){
  const c={lane:'top',t:args.t,m:3,L,hp:100,items:cs.items,key:cs.key,runes:new Set(cs.runes),shards:cs.shards,crit:'avg',tk:0,stk:cs.stk,seq:cs.seq};
  const r=sim(c);out.push({L,id:cs.id,dmg:r.dmg,log:r.log.map(x=>[x[0],x[1]]),tar:r.tar,eff:r.eff,tmr:r.tmr,tmaxHP:r.tmaxHP})}}
 const lv={};for(const ln of ['top','mid','sup'])lv[ln]=[10,14,15,16,17,20,25,30,35,40].map(m=>{LB.lane=ln;LB.m=m;LB.L=null;return [m,Lv()]});
 return {out,T,lv}}"""
PCASES=[dict(id='P1 Q hurl + Comet',seq=['Qh'],key='Comet',runes=[],shards=[],items=['LongSword'],stk=0),
        dict(id='P2 empowered Q + Aery + Scorch',seq=['Q'],key='Aery',runes=['Scorch'],shards=[],items=['LongSword'],stk=5),
        dict(id='P3 W, E, auto + Electrocute (HP shard)',seq=['W','E','AA'],key='Electrocute',runes=[],shards=['hp'],items=['LongSword'],stk=0)]
SK="QWEQQRQEQEREEWWRWW"
def prank(L):
    r={'Q':0,'W':0,'E':0,'R':0}
    for s in SK[:max(L,1)]: r[s]+=1
    return r
def panth_hand(T,L,cid):
    rk=prank(L);bad=10;base=grow(64,3.3,L);AD=base+bad
    tar=grow(T['ar'][0],T['ar'][1],L);eff=max(tar*(1-[0,.1,.2,.3][rk['R']]),0)
    tmax=grow(T['hp'][0],T['hp'][1],L)+lerp18(10,180,L);tmr=32+2.05*(L-1)*.8
    ph=lambda x:x*100/(100+eff);mg=lambda x:x*100/(100+tmr)
    Q=[0,70,100,130,160,190][rk['Q']]
    if cid.startswith('P1'): return ph(2*(lerp(15,100,L)+.1*bad))+ph(Q+1.15*bad)
    if cid.startswith('P2'): return ph(lerp(10,50,L)+.1*bad)+mg(lerp(20,40,L))+ph(Q+1.15*bad+lerp(20,240,L)+1.15*bad)
    if cid.startswith('P3'):
        bhp=lerp18(10,180,L);W=([0,.06,.065,.07,.075,.08][rk['W']]+.004*bhp/100)*tmax
        E=[0,55,105,155,205,255][rk['E']]+1.5*bad
        return ph(W)+ph(1.0*AD)+ph(E)+ph(AD)+ph(lerp(70,240,L)+.1*bad)

RYZE_JS="""(args)=>{const out=[];
 for(const L of args.levels){for(const ln of args.lanes){
  const m=args.m[ln];const c={m,L,items:['Sorc'],page:PAGES.df_res,shards:SHARDSETS['ap/ms/hp'],lane:ln};
  const k=ryze(c),t=target('squishy',c);
  const r=combo(c,k,t,{seq:['E','Q'],actualizer:false});
  const kAF=ryze(Object.assign({},c,{page:Object.assign({},PAGES.df_res,{p:['Manaflow Band','Absolute Focus','Scorch']})}));
  out.push({L,ln,m,ap:k.ap,bm:k.bm,mpen:k.mpen,ppen:k.ppen,rk:k.rk,quest:k.quest,thp:t.hp,tmr:t.mr,dmg:r.dmg,log:r.log,apAF:kAF.ap})}}
 const lv={};for(const ln of ['top','mid'])lv[ln]=[10,14,15,16,17,20,25,32,36,40,45].map(m=>[m,LVL(m,ln)]);
 const p={};for(const v of ['26.23','26.24']){PATCHV=v;const c={m:20,L:14,items:['Sorc'],page:PAGES.df_res,shards:SHARDSETS['ap/ms/hp'],lane:'mid'};const k=ryze(c),t=target('squishy',c);const r=combo(c,k,t,{seq:['E','Q'],actualizer:false});p[v]={log:r.log,ap:k.ap,bm:k.bm}}PATCHV='26.23';
 return {out,lv,p}}"""
RORDER=["E","Q","W","Q","Q","R","Q","E","Q","E","R","E","E","W","W","R","W","W"]
def rrank(L):
    r={'Q':0,'W':0,'E':0,'R':0}
    for s in RORDER[:L]: r[s]+=1
    return r
def ryze_hand(o,patch='26.23'):
    L=o['L'];rk=rrank(L);AP=o['ap'];bm=o['bm']
    thp=grow(590,104,L)+lerp18(10,180,L);tmr=grow(30,1.3,L)
    mpen=12+(8 if o['quest'] else 0);ppen=.08 if o['quest'] else 0
    em=max(tmr*(1-ppen)-mpen,0);mg=lambda x:x*100/(100+em)
    qa,ea=(.60,.60) if patch=='26.24' else (.55,.50)
    E=[0,60,90,120,150,180][rk['E']]+ea*AP+.02*bm
    Q=([0,75,95,115,135,155][rk['Q']]+qa*AP+.02*bm)*(1+[.10,.40,.70,1.00][rk['R']])
    T=4.35;n=6;e=T*2-6
    DF=n*(lerp(1.5,6,L)+.0125*AP)+e*(lerp(2.625,10.5,L)+.02188*AP)
    SC=lerp(20,40,L)
    return dict(E=mg(E),Q=mg(Q),DF=mg(DF),SC=mg(SC),tot=mg(E)+mg(Q)+mg(DF)+mg(SC),thp=thp,tmr=tmr)

JAYCE_JS="""(args)=>{const out=[];const S=["cE","cQ","R","hQ","hE","AA","R","AA","AA"];
 for(const L of args.levels){for(const ln of args.lanes){
  const m=args.m[ln];const c={m,L,items:['Youmuu','Ionian'],page:PAGES.elec_prec,shards:SHARDSETS['ad/ms/hp'],lane:ln,tear:true,tk:0};
  const k=jayce(c),t=target('squishy',c);const r=combo(c,k,t,{seq:S});const p=combo(c,k,t,{seq:['cE','cQ']});
  const e=metrics(c).ehp;
  out.push({L,ln,m,bad:k.bad,base:k.base,leth:k.leth,ar:k.ar,mr:k.mr,hp:k.hp,resR:k.resR,shred:k.shred,aaBonus:k.aaBonus,rk:k.rk,tar:t.ar,tmr:t.mr,thp:t.hp,bh:t.bh,dmg:r.dmg,log:r.log,poke:p.dmg,ehp:e,ehpGA:null})}}
 const lv={};for(const ln of ['top','mid'])lv[ln]=[10,14,15,16,17,20,25,32,36,40,45].map(m=>[m,LVL(m,ln)]);
 return {out,lv}}"""
JORDER=["Q","E","Q","W","Q","W","Q","W","Q","W","Q","W","W","E","E","E","E","E"]
def jrank(L):
    r={'Q':0,'W':0,'E':0}
    for s in JORDER[:L]: r[s]+=1
    return r
def jayce_hand(o):
    L=o['L'];rk=jrank(L);Rr=3 if L>=16 else 2 if L>=11 else 1 if L>=6 else 0
    midQ=o['ln']=='mid' and o['m']>=14+5/60
    bad=(55+5.4)*(1.08 if midQ else 1);base=grow(59,4.25,L);ad=base+bad;leth=18
    tar=grow(22,4.7,L)+0;tmr=grow(30,1.3,L);thp=grow(590,104,L)+200+lerp18(10,180,L)
    sh=[.20,.25,.30,.35][Rr];amp=1.04
    ph=lambda x,s=0:x*100/(100+max(0,tar*(1-s)-leth));mg=lambda x,s=0:x*100/(100+tmr*(1-s))
    QG=[0,112,169.4,226.8,284.2,341.6,399][rk['Q']];QH=[0,60,110,160,210,260,310][rk['Q']];EP=[0,8,10.8,13.6,16.4,19.2,22][rk['E']]
    aab=[25,60,95,130][Rr]+.30*bad
    d=ph(QG+1.82*bad)+ph(QH+1.35*bad)+lerp(10,45,L)+mg(EP/100*thp+bad)+ph(ad)+mg(aab)+ph(ad)+ph(ad,sh)+ph(lerp(70,240,L)+.1*bad)
    poke=ph(QG+1.82*bad)*amp
    # EHP with hammer resists
    ar=grow(22,5,L);mr=grow(30,1.3,L);hp=grow(590,109,L)+lerp18(10,180,L);resR=[5,12,19,26][Rr]+.075*bad   # Ionian -> Crimson Lucidity adds haste only
    ehp=(hp*(1+(ar+resR)/100)*.5+hp*(1+(mr+resR)/100)*.5)
    return dict(tot=d*amp,poke=poke,ehp=ehp,bad=bad,thp=thp,noshred=(d-ph(ad,sh)+ph(ad))*amp)

with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome",headless=True,args=["--no-sandbox","--disable-gpu"])
    def run(url,js,args):
        pg=b.new_page();pg.goto(url,wait_until="load");pg.wait_for_timeout(1200);r=pg.evaluate(js,args);pg.close();return r
    # ---- Pantheon
    P=run(BOOKS['panth'],PANTH_JS,dict(t='Ornn',levels=LEVELS,cases=PCASES))
    for o in P['out']:
        check('Pantheon',o['id']+' vs Ornn',o['L'],round(o['dmg'],1),round(panth_hand(P['T'],o['L'],o['id']),1))
    for ln,arr in P['lv'].items():
        for m,l in arr:
            hand=LVL(m,ln,LVT_P) if ln!='sup' else (7 if m<=10 else 9 if m<=15 else 11 if m<=20 else 13 if m<=25 else 14 if m<=30 else 15)
            check('Pantheon','Combo-lab level, '+ln+f' {m}:00','-',l,hand,0)
    # ---- Ryze
    R=run(BOOKS['ryze'],RYZE_JS,dict(levels=LEVELS,lanes=['top','mid'],m={'top':20,'mid':20}))
    for o in R['out']:
        if o['ln']=='mid' and o['L']>18: continue
        h=ryze_hand(o)
        check('Ryze',f"E→Q poke, Deathfire+Scorch, {o['ln']} 20:00 (quest {'on' if o['quest'] else 'off'})",o['L'],round(o['dmg'],1),round(h['tot'],1))
        check('Ryze',f"target HP squishy {o['ln']}",o['L'],round(o['thp'],1),round(h['thp'],1),.001)
        af=lerp(3,30,o['L'])*.55*(1.08 if o['quest'] else 1)
        check('Ryze',f"Absolute Focus AP delta ({o['ln']})",o['L'],round(o['apAF']-o['ap'],2),round(af,2),.01)
    for ln,arr in R['lv'].items():
        for m,l in arr: check('Ryze',f'Combo-lab level, {ln} {m}:00','-',l,LVL(m,ln,LVT_RJ),0)
    for v,x in R['p'].items():
        o=dict(L=14,ap=x['ap'],bm=x['bm'],quest=True);h=ryze_hand(o,v)
        lg=dict(x['log']);check('Ryze',f'{v} numbers: E then Flux Q (mid 20:00)',14,round(lg.get('E Spell Flux',0)+lg.get('Q Overload (Flux)',0)),round(h['E']+h['Q']),.01)
    # ---- Jayce
    J=run(BOOKS['jayce'],JAYCE_JS,dict(levels=LEVELS,lanes=['top','mid'],m={'top':22,'mid':22}))
    for o in J['out']:
        if o['ln']=='mid' and o['L']>18: continue
        h=jayce_hand(o)
        check('Jayce',f"Gate Q → hammer → shred autos + Electrocute, {o['ln']} 22:00",o['L'],round(o['dmg'],1),round(h['tot'],1))
        check('Jayce',f"Gate Q poke ({o['ln']})",o['L'],round(o['poke'],1),round(h['poke'],1))
        check('Jayce',f"Lethality used (flat 18)",o['L'],round(o['leth'],2),18,0)
        check('Jayce',f"EHP with hammer resists ({o['ln']})",o['L'],round(o['ehp']),round(h['ehp']),.01)
        check('Jayce',f"bonus AD ({o['ln']}, mid quest x1.08 after 16:05)",o['L'],round(o['bad'],2),round(h['bad'],2),.001)
    for ln,arr in J['lv'].items():
        for m,l in arr: check('Jayce',f'Combo-lab level, {ln} {m}:00','-',l,LVL(m,ln,LVT_RJ),0)
    cmp=[]
    b.close()
json.dump(dict(rows=rows,cmp=cmp,fails=fails,P=P['lv'],R=R['lv'],J=J['lv']),open(VERIFY/'verify_results.json','w'),indent=1)
for r in rows:
    if r[5]!='OK': print('MISMATCH',r)
print('checks',len(rows),'fails',fails)
for c in cmp: print('cmp',c)

"""v3 feature checks inside each lab (headless Chrome), with Python hand-calcs where the math matters.
- live target model vs a Python re-derivation from ddragon stats (base growth + item stats + shard HP)
- the engine patch only swaps inputs: a live target built from an existing target's own numbers gives the identical result
- kill-line rows are self-consistent (pct = dmg / HP) and move the right way with armor / MR
- item ID -> lab item mapping
- Coach grading on Link-logged fixture games vs numbers recomputed from the raw LCU fixture
- account filter (incl. Lab Ält), demo-seed/Link de-dup, ladder-vs-you lines on the Overview charts"""
import json,glob,os,sys,math
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import fixtures as F
import sys as _sys
_sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from paths import DATA, BOOKS as BOOK_DIR, LAB
D=json.load(open(DATA/'v3data.json',encoding='utf-8'))
link=[json.load(open(f,encoding='utf-8')) for f in sorted(glob.glob(HERE+'/fixture_games/5*.json'))]
link=[g for g in link if not g.get('skip')]
R=[];fails=0
def ok(name,cond,info=''):
    global fails
    R.append((name,bool(cond),str(info)[:300]));fails+=0 if cond else 1;print(('PASS ' if cond else 'FAIL ')+name,str(info)[:200],flush=True)
grow=lambda b,g,L:b+g*(L-1)*(0.7025+0.0175*(L-1))
shard=lambda L:10+170*(min(18,max(1,L))-1)/17
def hand(c,L,items):
    b=D['CH'][c];hp=sum(D['IT'][str(i)][2].get('hp',0) for i in items);ar=sum(D['IT'][str(i)][2].get('ar',0) for i in items);mr=sum(D['IT'][str(i)][2].get('mr',0) for i in items)
    return {'hp':grow(b[0],b[1],L)+hp+shard(L),'ar':grow(b[2],b[3],L)+ar,'mr':grow(b[4],b[5],L)+mr}
CASES=[('Darius',9,[3071,3047]),('Ahri',11,[3165,3020,1058]),('Ornn',16,[3068,3075,3065,3111]),('Jayce',6,[]),('Sett',13,[3053,3742,3047]),('Kai\'Sa',18,[])]
# raw fixture truth for the Coach checks
RAW={g['gameId']:(g,t) for g,t in F.all_games()}
def truth(gid):
    g,t=RAW[gid];me=[p for p in g['participantIdentities'] if p['player']['puuid'] in [a['puuid'] for a in F.ACCTS.values()]][0]['participantId']
    fr=t['frames'];pf=lambda i,p:fr[i]['participantFrames'][str(p)]
    return me,fr,pf
games=link+D['SEED']
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome",headless=True,args=["--no-sandbox","--disable-gpu"])
    for lab in ['panth','ryze','jayce']:
        pg=b.new_page(viewport={"width":1600,"height":1000},color_scheme='dark');errs=[]
        pg.on("pageerror",lambda e,errs=errs:errs.append(str(e)))
        pg.on("console",lambda m,errs=errs:errs.append('console:'+m.text) if m.type=='error' else None)
        pg.goto((BOOK_DIR/f"{lab}.html").as_uri(),wait_until="load");pg.wait_for_timeout(1200)
        pg.evaluate("m=>window.postMessage(m,'*')",{'v3games':{'games':games,'accts':D['KNOWN'],'filter':'all'}});pg.wait_for_timeout(400)
        # 1 live target model vs hand calc
        for c,L,its in CASES:
            t=pg.evaluate("([c,L,i])=>V3B.liveModel(c,L,i)",[c,L,its]);h=hand(c,L,its)
            ok(f'{lab}: live target {c} L{L} matches hand calc',t and all(abs(t[k]-h[k])<1e-6 for k in h),(t and {k:round(t[k],2) for k in h},{k:round(h[k],2) for k in h}))
        # 2 patch equivalence
        if lab=='panth':
            eq=pg.evaluate("""()=>{const out=[];for(const [c,m,L] of [['Darius',10,9],['Ornn',20,14],['Ahri',8,7]]){const T=TG[c];if(!T)continue;
               const hp=grow(T.hp[0],T.hp[1],L)+ip(T.bh,m)+lerp18(10,180,L),bh=ip(T.bh,m)+lerp18(10,180,L),ar=(grow(T.ar[0],T.ar[1],L)+ip(T.ba,m))*(m<=3?1:ip(T.am.map(x=>x-1),m)+1),mr=32+2.05*(L-1)*.8+ip([10,25,45,60],m);
               TG['__live']=Object.assign({},T,{live:1,hpL:hp,bhpL:bh,arL:ar,mrL:mr});
               for(const k of ['5','6','0']){const a=V2A.run({lane:'top',L,m,combo:k,t:c}),b=V2A.run({lane:'top',L,m,combo:k,t:'__live'});out.push([c,k,a.dmg,b.dmg,a.thp,b.thp])}}return out}""")
        else:
            eq=pg.evaluate("""()=>{const out=[];const c0={items:[],L:9};for(const kind of ['squishy','bruiser','tank']){for(const L of [6,11,16]){const t=target(kind,{items:V2A.buildOrder().slice(0,2).map(x=>x.id),L});
               window.__V3T={hp:t.hp,mr:t.mr,ar:t.ar||0,bh:0};const m=L*1.3;
               for(const cb of V2A.combos.slice(0,3)){const a=V2A.run({lane:V2A.lane(),L,m,combo:cb[0],t:kind,items:V2A.buildOrder().slice(0,2).map(x=>x.id)}),b=V2A.run({lane:V2A.lane(),L,m,combo:cb[0],t:'__live',items:V2A.buildOrder().slice(0,2).map(x=>x.id)});out.push([kind+L,cb[0],a.dmg,b.dmg,a.thp,b.thp])}}}return out}""")
        bad=[r for r in eq if abs(r[2]-r[3])>1e-6 or abs(r[4]-r[5])>1e-6]
        ok(f'{lab}: live-target patch only swaps inputs ({len(eq)} same-target runs identical)',eq and not bad,bad[:3])
        # 3 kill line self-consistency + direction
        kl=pg.evaluate("""()=>{const L={t:612,lane:V2A.lane(),me:{c:V2A.name,lvl:9,items:[]},opp:{c:'Darius',lvl:9,items:[3071,3047]},st:{}};const r=V3B.liveCalc(L);
             const r2=V3B.liveCalc(Object.assign({},L,{opp:{c:'Darius',lvl:9,items:[3071,3047,3143,3075]}}));const r3=V3B.liveCalc(Object.assign({},L,{opp:{c:'Darius',lvl:9,items:[3071,3047,3065,4401]}}));
             return {r:r.rows,t:r.t,r2:r2.rows,t2:r2.t,r3:r3.rows,t3:r3.t}}""")
        cons=all(abs(x['pct']-100*x['dmg']/x['thp'])<0.6 for x in kl['r'])
        ok(f'{lab}: kill line pct = damage / target HP',cons and kl['r'],[(x['n'],round(x['pct'],1),round(x['dmg']),round(x['thp'])) for x in kl['r']])
        ok(f'{lab}: kill line target HP = live model HP',all(abs(x['thp']-kl['t']['hp'])<=max(2,0.002*kl['t']['hp']) for x in kl['r']),(kl['t']['hp'],[x['thp'] for x in kl['r']]))
        if lab=='ryze':
            ok(f'{lab}: more MR on the target -> lower kill %',all(b['pct']<a['pct'] for a,b in zip(kl['r'],kl['r3'])),[(round(a['pct'],1),round(b['pct'],1)) for a,b in zip(kl['r'],kl['r3'])])
        else:
            ok(f'{lab}: more armor + HP on the target -> lower kill %',all(b['pct']<a['pct'] for a,b in zip(kl['r'],kl['r2'])),[(round(a['pct'],1),round(b['pct'],1)) for a,b in zip(kl['r'],kl['r2'])])
        # 4 item mapping
        ids={'panth':[6699,3158,6692,3071,3036,6333,3156,3814,6701],'ryze':[3040,3042,3004,6655,3165,3157,3020,3089,3116],'jayce':[6692,3142,6701,3071,3036,3814,3158,6699]}[lab]
        mp=pg.evaluate("ids=>ids.map(id=>{const k=V3B.itemKey(id);const T=typeof LI!=='undefined'?LI:KI;return [id,V3D.IT[id]&&V3D.IT[id][0],k,k&&T[k]?T[k][0]:null]})",ids)
        unm=[m for m in mp if not m[2]]
        named=[m for m in mp if m[2] and not str(m[2]).startswith('__')]
        wrong=[m for m in named if m[3] and m[1] and m[1].lower().replace("'","")[:8] not in m[3].lower().replace("'","") and m[0] not in (3040,3042,3004)]
        ok(f'{lab}: every live item ID maps to a lab item ({len(named)} by name, {len(mp)-len(named)-len(unm)} priced from ddragon stats)',not unm and not wrong,(unm,wrong))
        # 5 Coach grading on Link games vs raw fixture
        if lab=='panth':
            for g in [x for x in link if x['me']['c']=='Pantheon' and x.get('tl')]:
                gid=int(g['id']);me,fr,pf=truth(gid);opp=None
                o=pg.evaluate("id=>{const g=V3B.games().find(x=>x.id===id);const a=V3B.analyze(g);return {cs10:a.cs10,ocs10:a.ocs10,gd10:a.gd10,d14:a.d14,score:a.score,grade:a.grade,parts:a.parts,opp:g.opp&&g.opp.c}}",g['id'])
                cs10=pf(10,me)['minionsKilled']+pf(10,me)['jungleMinionsKilled']
                d14=sum(1 for f in fr for e in f['events'] if e['type']=='CHAMPION_KILL' and e['victimId']==me and e['timestamp']<14*60000)
                ok(f'coach {gid}: CS@10 and deaths<14 match the raw client timeline',o['cs10']==cs10 and o['d14']==d14,(o['cs10'],cs10,o['d14'],d14))
                ok(f'coach {gid}: score = sum of parts, grade band right',abs(sum(x[1] for x in o['parts'])-o['score'])<=0.5 and o['grade']==('S' if o['score']>=90 else 'A' if o['score']>=80 else 'B' if o['score']>=68 else 'C' if o['score']>=55 else 'D' if o['score']>=40 else 'F'),(o['score'],o['grade']))
            # end-of-game grading for op.gg seed
            sg=[x for x in D['SEED'] if x['me']['c']=='Pantheon'][0]
            o=pg.evaluate("id=>{const a=V3B.analyze(V3B.games().find(x=>x.id===id));return {mode:a.mode,score:a.score,parts:a.parts}}",sg['id'])
            dur=sg['dur'];dp10=sg['me']['d']/(dur/600);cspm=sg['me']['cs']/(dur/60);kda=(sg['me']['k']+sg['me']['a'])/max(1,sg['me']['d'])
            exp=round(max(0,min(35,35-12*max(0,dp10-1)))+max(0,min(35,(cspm-5)*35/3))+max(0,min(30,kda*7.5)))
            ok('coach: demo seed game graded end-of-game, hand calc agrees',o['mode']=='end' and o['score']==exp,(o['score'],exp))
            # 6 account filter + unicode Riot ID
            for f,acct in [('Lab Ält#NA1','Lab Ält'),('Practice#NA1','Practice'),('Daddy Panth#TSLA','Daddy Panth')]:
                pg.evaluate("m=>window.postMessage(m,'*')",{'v3games':{'games':games,'accts':D['KNOWN'],'filter':f}});pg.wait_for_timeout(250)
                got=pg.evaluate("()=>V3Y.lane('top').n");exp=sum(1 for x in games if x['me']['c']=='Pantheon' and x['pos']=='top' and x['acct']['name']==acct)
                ok(f'filter {f}: Pantheon top games = {exp}',got==exp,(got,exp))
            pg.evaluate("m=>window.postMessage(m,'*')",{'v3games':{'games':games,'accts':D['KNOWN'],'filter':'all'}});pg.wait_for_timeout(250)
            got=pg.evaluate("()=>V3Y.lane('top').n");exp=sum(1 for x in games if x['me']['c']=='Pantheon' and x['pos']=='top')
            ok(f'filter all accounts (Practice included): {exp}',got==exp,(got,exp))
            pg.keyboard.press('g');pg.wait_for_timeout(900)
            chips=pg.evaluate("()=>[...document.querySelectorAll('#v3coach button')].map(b=>b.innerText.replace(/\\n/g,' '))")
            ok('Coach chips show Lab Ält#NA1 (unicode intact)',any('Lab Ält#NA1' in c for c in chips),chips[:5])
            # 7 ladder vs you on Overview
            pg.keyboard.press('o');pg.wait_for_timeout(1500)
            rings=pg.evaluate("()=>document.querySelectorAll('.v3yr').length");you=pg.evaluate("()=>document.querySelectorAll('#v2t .v3you, section .v3you').length")
            ok('Overview scatter: rings on opponents you have played',rings>0,rings)
            ok('Overview keystones/items: "You X% (n games)" lines',you>0,you)
        bad=[e for e in errs if 'ERR_' not in e and 'Failed to load resource' not in e]
        ok(f'{lab}: no console errors',not bad,bad[:3])
        pg.close()
    # 8 shell de-dup demo seed vs Link
    pg=b.new_page();pg.goto(LAB.as_uri());pg.wait_for_timeout(2500)
    s=D['SEED'][0];dup=dict(s);dup.update({'id':'999','src':'lcu','t':s['t']+120000,'tl':None})
    r=pg.evaluate("d=>{const n0=V3S.games.length;window.__dplGames({v:3,link:{accts:[]},games:[d]});return [n0,V3S.games.length,V3S.games.some(g=>g.id===d.id),V3S.games.some(g=>g.id==='%s')]}"%s['id'],dup)
    ok('shell: a Link game replaces its seed twin (same account, <5 min apart)',r[1]==r[0] and r[2] and not r[3],r)
    pg.evaluate("()=>localStorage.clear()");pg.close()
    b.close()
json.dump({'checks':R,'fails':fails},open(os.path.join(HERE,'verify_v3_results.json'),'w'),ensure_ascii=False,indent=1)
print('checks',len(R),'fails',fails)

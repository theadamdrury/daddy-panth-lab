"""Chart-vs-lab checks: every number a v2 chart draws is re-derived by driving the book's own Combo lab UI to the same state and reading what the lab prints."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import json,re,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from paths import BOOKS as BOOK_DIR, DATA, VERIFY
B={n:(BOOK_DIR/f"{n}.html").as_uri() for n in ['panth','ryze','jayce']}
SNAP=json.load(open(DATA/'snap.json'))
SN={'panth':{'top':'pantheon_top','mid':'pantheon_middle','sup':'pantheon_support'},'ryze':{'mid':'ryze_middle','top':'ryze_top'},'jayce':{'top':'jayce_top','mid':'jayce_middle'}}
rows=[];fails=0
def ck(lab,what,got,exp,tol):
    global fails
    ok=abs(got-exp)<=tol;fails+=0 if ok else 1;rows.append((lab,what,got,exp,'OK' if ok else 'FAIL'))
GET=r"""(lane)=>{const A=window.V2A;const out={curve:[],stack:[],sc:[],keys:[],series:{}};
 document.querySelectorAll('#v2curveC circle.pt').forEach(c=>out.curve.push({sid:c.dataset.sid,x:+c.dataset.x,v:+c.dataset.v}));
 document.querySelectorAll('#v2stackC .v2sb-v').forEach((v,i)=>out.stack.push({i,v:+v.dataset.v}));
 document.querySelectorAll('#v2scC circle.dot').forEach(c=>out.sc.push({c:c.dataset.c,wr:+c.dataset.wr,g:+c.dataset.g,cy:parseFloat(c.style.cy)}));
 out.rows=LAB.rows(lane).filter(r=>r.wr!=null&&r.g>0).map(r=>({c:r.c,wr:r.wr,g:r.g}));
 out.keys=[...document.querySelectorAll('#v2keysC [data-wr]')].map(k=>+k.dataset.wr);
 out.S=JSON.parse(JSON.stringify(V2T.state));out.t=V2T.state.t||A.target0;out.L=V2T.state.L;
 for(const ln of A.lanes){out.series[ln]=V2T.levelSeries(ln,out.t,A.combos[0][0]).map(p=>({x:p.x,m:p.m}))}
 out.combos=A.combos.map(c=>c[0]);out.cap={};A.lanes.forEach(l=>out.cap[l]=A.cap(l));out.qm={};A.lanes.forEach(l=>out.qm[l]=A.questMin(l));
 return out}"""
# drive the real Combo lab to (lane, minute, level, target, combo) and read the printed %
LAB_P=r"""([lane,m,L,t,combo])=>{const p=PRESETS[+combo];LB.lane=lane;LB.m=m;LB.L=L;LB.t=t;LB.hp=100;LB.stk=p[1];LB.seq=p[2].slice();upd();
 const txt=document.getElementById('lbRes').textContent;const mm=txt.match(/([\d.]+)\s*%/);return mm?+mm[1]:null}"""
LAB_RJ_SET=r"""([lane,m,L,t,combo])=>{LB.lane=lane;LB.m=m;LB.tgt=t;LB.combo=combo;const f=FX.countEl;FX.countEl=()=>{};try{drawLab()}finally{FX.countEl=f}return [LVL(m,lane),document.getElementById('lbPct').textContent]}"""
def LAB_RJ_RUN(pg,args):
    lv,b_=pg.evaluate(LAB_RJ_SET,args)
    return float(re.search(r'[\d.]+',b_).group(0)),lv
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome",headless=True,args=["--no-sandbox","--disable-gpu"])
    for n in ['panth','ryze','jayce']:
        pg=b.new_page(viewport={"width":1920,"height":1080});errs=[]
        pg.on("pageerror",lambda e,errs=errs:errs.append(str(e)))
        pg.on("console",lambda m,errs=errs:errs.append(m.text) if m.type=='error' else None)
        pg.goto(B[n],wait_until="load");pg.wait_for_timeout(1200)
        pg.locator("nav button",has_text="Overview").first.click();pg.wait_for_timeout(2500)
        lane=pg.evaluate("()=>V2T.state.lane||V2A.lane()")
        d=pg.evaluate(GET,lane)
        lab={'panth':'Pantheon','ryze':'Ryze','jayce':'Jayce'}[n]
        # 1) curve dots vs the Combo lab driven to the same state
        pts=[c for c in d['curve']]
        minute=pg.evaluate("([lane])=>{const o={};for(let L=1;L<=20;L++)o[L]=V2T.minuteFor(L,lane);return o}",[lane])
        for c in pts:
            m=minute[str(c['x'])];combo=c['sid']
            if n=='panth': got=pg.evaluate(LAB_P,[lane,m,c['x'],d['t'],combo]);tol=0.051
            else:
                got,lv=LAB_RJ_RUN(pg,[lane,m,c['x'],d['t'],combo]);tol=0.51
                ck(lab,f'curve L{c["x"]} lab level at {m:.2f} min',lv,c['x'],0)
            ck(lab,f'damage-vs-level dot {combo} L{c["x"]} ({lane}, {d["t"]})',c['v'],got,tol)
        # 2) stacked bars equal the curve/run at the selected level
        L=d['L'] or d['cap'][lane]
        for s in d['stack']:
            combo=d['combos'][s['i']] if s['i']<len(d['combos']) else None
            if combo is None: continue
            m=minute[str(L)]
            got=pg.evaluate(LAB_P,[lane,m,L,d['t'],combo])[0] if False else (pg.evaluate(LAB_P,[lane,m,L,d['t'],combo]) if n=='panth' else LAB_RJ_RUN(pg,[lane,m,L,d['t'],combo])[0])
            ck(lab,f'stack bar {combo} at L{L}',s['v'],got,0.051 if n=='panth' else 0.51)
        # 3) scatter = matchup rows (same WR / games, vertical order follows WR)
        R={r['c']:r for r in d['rows']}
        ck(lab,f'scatter dot count ({lane})',len(d['sc']),len(R),0)
        bad=sum(1 for s in d['sc'] if s['c'] not in R or abs(s['wr']-R[s['c']]['wr'])>1e-9 or s['g']!=R[s['c']]['g'])
        ck(lab,f'scatter dots matching matchup table WR+games ({lane})',bad,0,0)
        srt=sorted(d['sc'],key=lambda s:s['wr']);inv=sum(1 for a,b2 in zip(srt,srt[1:]) if b2['wr']>a['wr'] and b2['cy']>a['cy']+0.01)
        ck(lab,f'scatter y-order follows WR ({lane})',inv,0,0)
        # 4) keystone bars equal the 26.23 snapshot
        ks=[k[1] for k in SNAP[SN[n][lane]]['keystones'][:6]]
        if d['keys']: ck(lab,f'keystone bars = 26.23 snapshot ({lane})',sum(abs(a-b2) for a,b2 in zip(d['keys'],ks)),0,1e-6)
        # 5) quest timing: levels above 18 only appear after the quest, mid capped at 18
        for ln,ser in d['series'].items():
            mx=max(p_['x'] for p_ in ser);ck(lab,f'level series max ({ln})',mx,d['cap'][ln],0)
            late=[p_ for p_ in ser if p_['x']>18]
            if d['qm'][ln] is None: ck(lab,f'no level above 18 without a quest ({ln})',len(late),0,0);continue
            ck(lab,f'levels 19-20 only after the {ln} quest ({d["qm"][ln]:.2f} min)',sum(1 for p_ in late if p_['m']<d['qm'][ln]-1e-9),0,0)
        # 6) burn-down gauge equals the lab readout
        pg.locator("nav button",has_text="Combo lab").first.click();pg.wait_for_timeout(1500)
        pg.wait_for_timeout(1500);g=pg.evaluate("()=>{const h=document.getElementById('v2burn');return h?+h.dataset.v:null}")
        shown=pg.evaluate("()=>{const e=document.getElementById('lbRes')||document.getElementById('lbPct');const m=e.textContent.match(/([\\d.]+)/);return +m[1]}")
        ck(lab,'burn-down gauge = Combo lab readout',round(g,1) if n=='panth' else g,shown,0.051 if n=='panth' else 0.51)
        ck(lab,'console errors on Overview + Combo lab',len([e for e in errs if 'ERR_' not in e and 'Failed to load resource' not in e]),0,0)
        pg.close()
    b.close()
json.dump(dict(rows=rows,fails=fails),open(VERIFY/'verify_charts.json','w'),indent=1)
for r in rows:
    if r[4]!='OK': print('FAIL',r)
from collections import Counter
print('chart checks',len(rows),'fails',fails,dict(Counter(r[0] for r in rows)))

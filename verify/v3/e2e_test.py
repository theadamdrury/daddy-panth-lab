"""Browser end-to-end: releases/daddy-panth-lab.html (file://) + link/DaddyPanthLink.ps1 under pwsh + mock League client / live client.
Checks the shell pulls /games.js, the labs get the game log, the mission brief fires at load-in, the kill line runs in game,
the overlay is fed through /hud.js, and a finished game shows up in Coach. Saves screenshots to verify/v3/e2e_shots/ (gitignored)."""
import json,os,subprocess,time,urllib.request,urllib.parse,shutil,sys,re
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__))
import sys as _sys
from pathlib import Path as _P
_sys.path.insert(0,str(_P(HERE).resolve().parent))
from paths import pwsh, LINK, LAB as LAB_PATH, VERIFY
PW=pwsh();SRC=str(LINK);LD=os.path.join(HERE,'Daddy Panth Link E2E')
LAB=str(LAB_PATH);SS=str(VERIFY/'v3'/'e2e_shots')+'/'

os.makedirs(SS,exist_ok=True)
R=[];fails=0
def ok(name,cond,info=''):
    global fails
    R.append((name,bool(cond),str(info)[:300]));fails+=0 if cond else 1;print(('PASS ' if cond else 'FAIL ')+name,str(info)[:200],flush=True)
def ctl(**k):
    p=os.path.join(HERE,'ctl.json');c=json.load(open(p)) if os.path.exists(p) else {}
    c.update(k);json.dump(c,open(p+'.tmp','w'),ensure_ascii=False);os.replace(p+'.tmp',p)
def get(path): return urllib.request.urlopen('http://localhost:52700'+path,timeout=5).read().decode('utf-8')
def wait(cond,secs=30):
    t=time.time()
    while time.time()-t<secs:
        try:
            v=cond()
            if v: return v
        except Exception: pass
        time.sleep(.5)
    return None
shutil.rmtree(LD,ignore_errors=True);os.makedirs(LD)
s=open(SRC,encoding='utf-8-sig').read()
s=s.replace('function Find-Client {',"function Find-Client { return @{ Port = 55555; Token = 'token'; From = 'mock' } }\nfunction Find-Client-Orig {",1)
open(os.path.join(LD,'DaddyPanthLink.ps1'),'w',encoding='utf-8-sig').write(s)
ctl(phase='Lobby',acct='kr',hide=[5101],gameId=0,live={})

mock=subprocess.Popen([sys.executable,os.path.join(HERE,'mock_server.py')],cwd=HERE,stdout=subprocess.DEVNULL,stderr=subprocess.STDOUT);time.sleep(1.2)
log=open(os.path.join(HERE,'pwsh_e2e.log'),'w')
ps=subprocess.Popen([PW,'-NoProfile','-File',os.path.join(LD,'DaddyPanthLink.ps1')],cwd=LD,stdout=log,stderr=subprocess.STDOUT)
hudreq=[]
def labframe(pg,lab):
    for f in pg.frames:
        try:
            if f.evaluate("()=>window.V2A?V2A.id:null")==lab: return f
        except Exception: pass
try:
    wait(lambda:json.loads(get('/state.json'))['v3']['n']>=1,60)
    with sync_playwright() as p:
        b=p.chromium.launch(channel="chrome",headless=True,args=["--no-sandbox","--disable-gpu"])
        pg=b.new_page(viewport={"width":1600,"height":1000},color_scheme='dark');errs=[]
        pg.on("pageerror",lambda e:errs.append(str(e)))
        pg.on("console",lambda m:errs.append('console:'+m.text) if m.type=='error' else None)
        pg.on("request",lambda r:hudreq.append(r.url) if '/hud.js' in r.url else None)
        pg.goto(Path(LAB).as_uri(),wait_until="load")
        n=wait(lambda:pg.evaluate("()=>window.V3S&&V3S.link.length"),40)
        ok('shell pulled /games.js from the Link',n,n)
        ok('shell knows the 3 accounts (seed) incl. Lab Ält',pg.evaluate("()=>V3S.accts.map(a=>a.name+'#'+a.tag)").count('Lab Ält#NA1')==1,pg.evaluate("()=>V3S.accts.map(a=>a.name)"))
        dedup=pg.evaluate("()=>V3S.games.length");ok('Link + demo seed merged',dedup>=n+20,dedup)
        fr=wait(lambda:labframe(pg,'panth'),20)
        g=wait(lambda:fr.evaluate("()=>window.V3B&&V3B.games().length"),20)
        ok('Pantheon lab received the merged log',g,g)
        # load-in: game starts, under 75 s on the clock
        ctl(phase='InProgress',gameId=5101,live={'riot':'Lab Ält#NA1','opp':'Darius','t':41.0,'me_lvl':1,'opp_lvl':1,'me_items':[1055,2003],'opp_items':[1054,2003]})
        br=wait(lambda:fr.evaluate("()=>{const b=document.querySelector('.v3brief');return b&&!b.hidden?b.innerText:null}"),40)
        ok('mission brief opens at load-in vs Darius',br and 'Darius' in br,(br or '')[:160].replace('\n',' | '))
        ok('brief brings the Pantheon lab up (was Draft view)',pg.evaluate("()=>document.body.dataset.view==='lab'&&H.active==='panth'"),pg.evaluate("()=>[document.body.dataset.view,H.active]"))
        pg.wait_for_timeout(1500);pg.screenshot(path=SS+'04_mission_brief.png')
        hb=wait(lambda:[u for u in hudreq if 'brief' in urllib.parse.unquote(u)],10)
        ok('brief sent to the Link overlay (/hud.js, brief:1)',hb,len(hudreq))
        ok('brief hud payload keeps text rows (pct null)',hb and '"rows":[[' in urllib.parse.unquote(hb[-1]) and 'null' in urllib.parse.unquote(hb[-1]))
        fr.evaluate("()=>window.V3B&&V3B.hideBrief&&V3B.hideBrief()")
        ok('closing the brief puts Draft view back',wait(lambda:pg.evaluate("()=>document.body.dataset.view==='board'"),5),pg.evaluate("()=>document.body.dataset.view"))
        # mid-game: 10:12, level 9, real items
        ctl(live={'riot':'Lab Ält#NA1','opp':'Darius','t':612.0})
        h=wait(lambda:fr.evaluate("()=>{const h=document.querySelector('.v3hud');return h&&!h.hidden&&/Darius L9/.test(h.innerText)&&/%/.test(h.innerText)?h.innerText:null}"),30)
        ok('in-lab kill line updates to 10:12, Darius L9, % rows',h,(h or '')[:200].replace('\n',' | '))
        calc=fr.evaluate("()=>V3B.last&&V3B.last()")
        ok('kill line used the live target (Darius base stats + his items)',calc and calc.get('t',{}).get('c')=='Darius' and calc['t']['itemHP']>0,calc and calc.get('t'))
        ok('kill line sanity line vs live AD',calc and 'Live AD 171' in (calc.get('sane') or ''),calc and calc.get('sane'))
        n0=len(hudreq);pg.wait_for_timeout(3500)
        ok('overlay fed about once a second while in game',len(hudreq)-n0>=2,len(hudreq)-n0)
        kl=wait(lambda:pg.evaluate("()=>{const k=document.getElementById('v3kl');return k&&/Darius L9/i.test(k.innerText)?k.innerText:null}"),10)
        ok('Draft view: kill line card in the live panel',kl,(kl or '').replace('\n',' | ')[:160])
        pg.screenshot(path=SS+'03a_live_kill_line_draft.png')
        pg.evaluate("()=>document.querySelector('.views button[data-v=lab]').click()");pg.wait_for_timeout(1200)
        pg.screenshot(path=SS+'03b_live_kill_line_lab.png')
        pg.evaluate("()=>document.querySelector('.views button[data-v=board]').click()")
        # game ends -> logged -> appears in Coach
        ctl(phase='EndOfGame',hide=[])
        got=wait(lambda:pg.evaluate("()=>V3S.link.some(g=>g.id==='5101')"),90)
        ok('finished game reached the shell',got)
        got2=wait(lambda:fr.evaluate("()=>V3B.games().some(g=>g.id==='5101')"),20)
        ok('finished game reached the Pantheon Coach',got2)
        ok('kill line closed after the game',wait(lambda:fr.evaluate("()=>{const h=document.querySelector('.v3hud');return !h||h.hidden}"),20))
        ctl(phase='Lobby')
        bad=[e for e in errs if 'ERR_' not in e and 'Failed to load resource' not in e]
        ok('no console errors',not bad,bad[:4])
        b.close()
finally:
    ps.terminate();mock.terminate()
    json.dump({'checks':R,'fails':fails},open(os.path.join(HERE,'e2e_results.json'),'w'),ensure_ascii=False,indent=1)
    print('FAILS',fails)

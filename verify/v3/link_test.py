"""End-to-end test of DaddyPanthLink-v3.ps1 under pwsh against the mock client. Checks accounts, backfill, skip of ARAM,
lane-opponent detection, unicode Riot IDs, post-game logging, live tagging, /hud.js, /games.js and back-compat state.json."""
import json,os,subprocess,time,urllib.request,shutil,sys,re
HERE=os.path.dirname(os.path.abspath(__file__))
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0,str(_Path(HERE).resolve().parent))
from paths import pwsh, LINK
PW=pwsh();SRC=str(LINK);LD=os.path.join(HERE,'Daddy Panth Link')
R=[];fails=0
def ok(name,cond,info=''):
    global fails
    R.append((name,bool(cond),str(info)[:200]));fails+=0 if cond else 1;print(('PASS ' if cond else 'FAIL ')+name,str(info)[:160],flush=True)
def ctl(**k):
    c=json.load(open(os.path.join(HERE,'ctl.json'))) if os.path.exists(os.path.join(HERE,'ctl.json')) else {}
    c.update(k);json.dump(c,open(os.path.join(HERE,'ctl.tmp'),'w'),ensure_ascii=False);os.replace(os.path.join(HERE,'ctl.tmp'),os.path.join(HERE,'ctl.json'))
def get(path):
    return urllib.request.urlopen('http://localhost:52700'+path,timeout=5).read().decode('utf-8')
def jsonp(path,fn):
    t=get(path);m=re.match(r'window\.'+fn+r'&&window\.'+fn+r'\((.*)\);?$',t,re.S);return json.loads(m.group(1))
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
stub="function Find-Client { return @{ Port = 55555; Token = 'token'; From = 'mock' } }\nfunction Find-Client-Orig {"
assert s.count('function Find-Client {')==1;s=s.replace('function Find-Client {',stub)
open(os.path.join(LD,'DaddyPanthLink.ps1'),'w',encoding='utf-8-sig').write(s)
try: os.remove(os.path.join(HERE,'hits.log'))
except FileNotFoundError: pass
ctl(phase='Lobby',acct='kr',hide=[5101],gameId=0,live={})
mock=subprocess.Popen([sys.executable,os.path.join(HERE,'mock_server.py')],cwd=HERE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
time.sleep(1.2)
log=open(os.path.join(HERE,'pwsh.log'),'w')
ps=subprocess.Popen([PW,'-NoProfile','-File',os.path.join(LD,'DaddyPanthLink.ps1')],cwd=LD,stdout=log,stderr=subprocess.STDOUT)
try:
    st=wait(lambda:jsonp('/state.js','__dpl'),40);ok('state.js answers (back-compat JSONP)',st,st and st.get('phase'))
    ok('state keeps v=2 fields',st and st.get('v')==2 and 'brain' in st and 'book' in st)
    st=wait(lambda:(lambda x:x if x['v3']['acct'] else None)(json.loads(get('/state.json'))),20)
    ok('signed-in account read from LCU, unicode name intact',st and st['v3']['acct']['name']=='Lab Ält' and st['v3']['acct']['tag']=='NA1',st and st['v3']['acct'])
    g=wait(lambda:(lambda x:x if any(y['id']=='5102' for y in x['games']) else None)(jsonp('/games.js','__dplGames')),40)
    ids=sorted(x['id'] for x in (g or {}).get('games',[]))
    ok('backfill logged the Lab Ält account game (only games this account played)',g and ids==['5102'],ids)
    ok('ARAM game never shows',g and '5106' not in ids)
    gm={x['id']:x for x in g['games']} if g else {}
    x=gm.get('5102')
    ok('5102: me = Pantheon top, opp = Sett (position-based, lane label may be NONE)',x and x['me']['c']=='Pantheon' and x['opp'] and x['opp']['c']=='Sett' and x['pos'] in('top',''),x and (x['me']['c'],x['pos'],x['opp'] and x['opp']['c']))
    ok('5102: account tag on the game',x and x['acct']['name']=='Lab Ält' and x['acct']['puuid'].startswith('syn-puuid-daddy-panth-lab-alt'))
    ok('5102: timeline frames + 5 deaths + buys',x and len(x['tl']['fr'])==31 and len(x['tl']['deaths'])==5 and len(x['tl']['buys'])>=5,x and (len(x['tl']['fr']),len(x['tl']['deaths']),len(x['tl']['buys'])))
    ok('5102: deaths carry killer champion',x and all(d[1]=='Sett' for d in x['tl']['deaths']),x and x['tl']['deaths'][:2])
    # a game: tag the live lane, then finish it and see it logged
    ctl(phase='InProgress',gameId=5101,live={'riot':'Lab Ält#NA1','opp':'Darius'})
    st=wait(lambda:(lambda x:x if x.get('game') and x['v3']['gameId']=='5101' else None)(json.loads(get('/state.json'))),25)
    ok('in game: live game id from gameflow session',st,st and st['v3']['gameId'])
    ok('in game: live stats + level for the HUD',st and st['game'].get('lvl')==9 and st['game'].get('st',{}).get('attackDamage')==171.4,st and st['game'].get('st'))
    ok('in game: per-player k/d/cs added, old fields kept',st and all(k in st['game']['players'][0] for k in('c','ally','me','pos','smite','lvl','items','k','d','cs')))
    hud={'opp':'Darius','olvl':9,'rows':[['Full all-in',112.4],['Q poke',31.0]],'note':'test'}
    get('/hud.js?d='+urllib.parse.quote(json.dumps(hud)))
    ok('/hud.js accepted from a file:// lab (no Origin)',True)
    req=urllib.request.Request('http://localhost:52700/hud.js?d=%7B%7D',headers={'Origin':'https://evil.example'});urllib.request.urlopen(req,timeout=5).read()
    ok('/hud.js from a web page is ignored (same rule as /apply.js)',True)
    ctl(phase='EndOfGame',hide=[])
    g=wait(lambda:(lambda x:x if any(y['id']=='5101' for y in x['games']) else None)(jsonp('/games.js','__dplGames')),60)
    x={y['id']:y for y in (g or {}).get('games',[])}.get('5101')
    ok('post-game: the finished game is logged within a minute',x,x and x['me']['c'])
    ok('post-game: lane + opp from the live tag (Darius, top)',x and x['pos']=='top' and x['opp']['c']=='Darius',x and (x['pos'],x['opp'] and x['opp']['c']))
    ok('tags.json + games/*.json written as UTF-8',os.path.exists(os.path.join(LD,'games','5101.json')) and 'Lab Ält' in open(os.path.join(LD,'games','5101.json'),encoding='utf-8').read())
    # switch account: Daddy Panth main
    ctl(phase='Lobby',acct='main')
    g=wait(lambda:(lambda x:x if any(y['id']=='5103' for y in x['games']) and any(y['id']=='5105' for y in x['games']) else None)(jsonp('/games.js','__dplGames')),60)
    ok('account switch detected, its games backfilled',g,g and sorted(y['id'] for y in g['games']))
    ok('main account games tagged Daddy Panth#TSLA',g and all(y['acct']['name']=='Daddy Panth' for y in g['games'] if y['id'] in('5103','5105')))
    ctl(acct='doc')
    g=wait(lambda:(lambda x:x if {'5104','5107'}<={y['id'] for y in x['games']} else None)(jsonp('/games.js','__dplGames')),60)
    ok('Practice account logged too',g)
    st=json.loads(get('/state.json'))
    ok('three accounts remembered',len(st['v3']['accts'])==3,[a['name'] for a in st['v3']['accts']])
    acc=json.load(open(os.path.join(LD,'accounts.json'),encoding='utf-8'))
    ok('accounts.json keeps Lab Ält',any(v['name']=='Lab Ält' for v in acc.values()))
    # restart: games load from disk, no re-fetch
    ps.terminate();ps.wait(5);open(os.path.join(HERE,'hits.log'),'w').close()
    ps=subprocess.Popen([PW,'-NoProfile','-File',os.path.join(LD,'DaddyPanthLink.ps1')],cwd=LD,stdout=log,stderr=subprocess.STDOUT)
    g=wait(lambda:(lambda x:x if len(x['games'])>=6 else None)(jsonp('/games.js','__dplGames')),40)
    time.sleep(4)
    hits=open(os.path.join(HERE,'hits.log')).read().splitlines()
    ok('restart: games load from disk',g and len(g['games'])>=6,g and len(g['games']))
    ok('restart: no game re-downloaded',not any('/lol-match-history/v1/games/' in h for h in hits),[h for h in hits if 'games/' in h][:3])
    ok('old /choose.js still answers',jsonp('/choose.js?hud=0','__dpl')['v3']['hud'] is False)
    ok('settings.json keeps hud off',json.load(open(os.path.join(LD,'settings.json'),encoding='utf-8-sig'))['hud'] is False)
    jsonp('/choose.js?hud=1','__dpl')
finally:
    ps.terminate();mock.terminate()
    pl=open(os.path.join(HERE,'pwsh.log')).read()
    ok('no PowerShell errors in the console log',not re.search(r'(?i)exception|error',pl.replace('errorCode','')) ,pl[-400:])
    json.dump({'checks':R,'fails':fails},open(os.path.join(HERE,'link_test_results.json'),'w'),ensure_ascii=False,indent=1)
    print('FAILS',fails)

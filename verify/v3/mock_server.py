"""Mock League client (LCU) + Riot live client API over HTTPS on 127.0.0.1. Control: ctl.json {phase, acct, live:{...}}."""
import json,ssl,threading,sys,re,os
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
import fixtures as F
HERE=os.path.dirname(os.path.abspath(__file__));CTL=os.path.join(HERE,'ctl.json')
GAMES=F.all_games();BYID={g['gameId']:(g,t) for g,t in GAMES}
NAMES=[{'id':v,'name':k,'roles':['fighter']} for k,v in F.CH.items()]
HITS=[]
def ctl():
    try: return json.load(open(CTL))
    except Exception: return {'phase':'Lobby','acct':'kr'}
class H(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def send(self,o,code=200,ctype='application/json'):   # deliberately no charset: Windows PowerShell must still read a non-Latin Riot ID (Lab Ält) right
        b=json.dumps(o,ensure_ascii=False).encode('utf-8') if not isinstance(o,(bytes,str)) else (o.encode('utf-8') if isinstance(o,str) else o)
        self.send_response(code);self.send_header('Content-Type',ctype);self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
    def do_GET(self):
        p=self.path;c=ctl();HITS.append(p)
        with open(os.path.join(HERE,'hits.log'),'a') as f: f.write(p+'\n')
        if self.server.server_port==2999:
            pl,ap,gs=F.live(**c.get('live',{}))
            if c.get('phase') not in('InProgress','GameStart','Reconnect'): return self.send({'errorCode':'RESOURCE_NOT_FOUND'},404)
            if p.startswith('/liveclientdata/playerlist'): return self.send(pl)
            if p.startswith('/liveclientdata/activeplayer'): return self.send(ap)
            if p.startswith('/liveclientdata/gamestats'): return self.send(gs)
            return self.send({},404)
        if self.headers.get('Authorization')!='Basic cmlvdDp0b2tlbg==': return self.send({'error':'auth'},401)
        if p=='/lol-game-data/assets/v1/champion-summary.json': return self.send(NAMES)
        if p.startswith('/lol-game-data/assets/v1/champions/'): return self.send({'tacticalInfo':{'damageType':'kPhysical'}})
        if p=='/lol-gameflow/v1/gameflow-phase': return self.send(json.dumps(c.get('phase','Lobby')))
        if p=='/lol-gameflow/v1/session': return self.send({'gameData':{'gameId':c.get('gameId',0),'queue':{'gameMode':'CLASSIC'}},'map':{'id':11,'gameMode':'CLASSIC'}})
        if p=='/lol-summoner/v1/current-summoner': a=F.ACCTS[c.get('acct','kr')];return self.send({**a,'displayName':a['gameName'],'summonerLevel':300})
        if p.startswith('/lol-lobby/v2/lobby'): return self.send({'gameConfig':{'gameMode':'CLASSIC','queueId':420},'localMember':{'playerSlots':[]}})
        m=re.match(r'/lol-match-history/v1/products/lol/current-summoner/matches\?begIndex=(\d+)&endIndex=(\d+)',p)
        if m:
            h=F.history([x for x in GAMES if x[0]['gameId'] not in c.get('hide',[])],c.get('acct','kr'));h['games']['games']=h['games']['games'][int(m.group(1)):int(m.group(2))];return self.send(h)
        m=re.match(r'/lol-match-history/v1/games/(\d+)$',p)
        if m and int(m.group(1)) in BYID: return self.send(BYID[int(m.group(1))][0])
        m=re.match(r'/lol-match-history/v1/game-timelines/(\d+)$',p)
        if m and int(m.group(1)) in BYID: return self.send(BYID[int(m.group(1))][1])
        if p.startswith('/lol-perks') or p.startswith('/lol-item-sets'): return self.send([])
        return self.send({'errorCode':'RPC_ERROR','message':'not mocked '+p},404)
def serve(port):
    s=ThreadingHTTPServer(('127.0.0.1',port),H);cx=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);cx.load_cert_chain(os.path.join(HERE,'cert.pem'),os.path.join(HERE,'key.pem'));s.socket=cx.wrap_socket(s.socket,server_side=True);s.serve_forever()
if __name__=='__main__':
    for port in (55555,2999): threading.Thread(target=serve,args=(port,),daemon=True).start()
    print('mock up',flush=True);threading.Event().wait()

"""Seed Adam's personal game log from op.gg's free public MCP (mcp-api.op.gg). Last 20 games per account.
Output: seed_games.json in the same slim format the Link v3 logger writes (source='opgg', no per-minute timeline)."""
import json,sys,time,urllib.request
from opgg_parse import parse
ACCTS=[('Daddy Panth','TSLA')]  # add your own Riot IDs here if you rebuild seed data locally
URL='https://mcp-api.op.gg/mcp'
def call(name,args,tries=3):
    body=json.dumps({"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":name,"arguments":args}},ensure_ascii=False).encode('utf-8')
    for k in range(tries):
        try:
            req=urllib.request.Request(URL,data=body,headers={'Content-Type':'application/json','Accept':'application/json, text/event-stream'})
            r=urllib.request.urlopen(req,timeout=60).read().decode('utf-8')
            if r.startswith('event:') or '\ndata:' in r or r.startswith('data:'):
                r=[l[5:].strip() for l in r.splitlines() if l.startswith('data:')][-1]
            d=json.loads(r)
            if 'error' in d: raise RuntimeError(d['error'])
            c=d['result']['content'][0]['text']
            try: return json.loads(c)
            except Exception: return {'raw':c,'parsed':parse(c)}
        except Exception as e:
            print('retry',name,e,file=sys.stderr);time.sleep(2+k*3)
    return None
F_LIST=['data.game_history[].{created_at,game_length_second,game_map,game_type,id}',
 'data.game_history[].participants[].{champion_id,champion_name,items[],items_names[],position,spells[],team_key}',
 'data.game_history[].participants[].summoner.{game_name,puuid,tagline}',
 'data.game_history[].participants[].rune.{primary_page_id,primary_rune_id,secondary_page_id}',
 'data.game_history[].participants[].stats.{assist,champion_level,death,gold_earned,kill,minion_kill,neutral_minion_kill,result,total_damage_dealt_to_champions,total_damage_taken,op_score,vision_wards_bought_in_game,ward_place}']
F_DET=['data.game_detail.{created_at,game_length_second,game_map,game_type,id}',
 'data.game_detail.teams[].participants[].{champion_id,champion_name,is_target,items[],items_names[],position,rune,spells[],team_key}',
 'data.game_detail.teams[].participants[].summoner.{game_name,puuid,tagline}',
 'data.game_detail.teams[].participants[].stats.{assist,champion_level,death,gold_earned,kill,minion_kill,neutral_minion_kill,result,total_damage_dealt_to_champions,total_damage_taken,op_score,op_score_timeline}',
 'data.game_detail.teams[].{key}','data.game_detail.teams[].game_stat.{is_win}']
out={'pulled':time.strftime('%Y-%m-%dT%H:%M:%S%z'),'accounts':[],'raw':{}}
for gn,tl in ACCTS:
    rid=f'{gn}#{tl}'
    L=call('lol_list_summoner_matches',{'game_name':gn,'tag_line':tl,'region':'NA','limit':20,'desired_output_fields':F_LIST})
    out['raw'][rid]={'list':L,'detail':{}}
    hist=(((L or {}).get('parsed') or L or {}).get('data') or {}).get('game_history') or []
    print(rid,'games',len(hist),file=sys.stderr)
    for g in hist:
        if 'RIFT' not in str(g.get('game_map')).upper(): continue
        D=call('lol_get_summoner_game_detail',{'region':'NA','game_id':str(g['id']),'created_at':g['created_at'],'focus_riot_id':rid,'game_name':gn,'tag_line':tl,'desired_output_fields':F_DET})
        out['raw'][rid]['detail'][str(g['id'])]=D
    out['accounts'].append(rid)
json.dump(out,open('opgg_raw.json','w'),ensure_ascii=False)
print('done',file=sys.stderr)

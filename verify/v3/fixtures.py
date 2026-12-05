"""Synthetic but format-faithful League client fixtures (LCU match-history v4 shape + timelines, live client data)."""
import json,random,math
CH={'Pantheon':80,'Darius':122,'Ryze':13,'Jayce':126,'Ornn':516,'Lee Sin':64,'Ahri':103,'Jinx':222,'Thresh':412,'Sett':875,'Viktor':112,'Kai\'Sa':145,'Lulu':117,'Graves':104,'Syndra':134,'Malphite':54,'Caitlyn':51,'Nami':267,'Renekton':58,'Orianna':61,'Vi':254,'Ezreal':81,'Leona':89,'Aatrox':266,'Yone':777}
LANEPOS={'top':(2500,12000),'mid':(7400,7400),'bot':(12000,2500),'sup':(12100,2700),'jg':(6000,9000)}
ACCTS={'kr':{'puuid':'syn-puuid-daddy-panth-lab-alt-'+'0'*40,'gameName':'Lab Ält','tagLine':'NA1','summonerId':'syn-sid-alt'},
       'main':{'puuid':'syn-puuid-daddy-panth-lab-main-'+'0'*39,'gameName':'Daddy Panth','tagLine':'TSLA','summonerId':'syn-sid-main'},
       'doc':{'puuid':'syn-puuid-daddy-panth-lab-practice-'+'0'*35,'gameName':'Practice','tagLine':'NA1','summonerId':'syn-sid-prac'}}
def game(gid,acct,me_c,me_lane,opp_c,win,t0,q=420,mapId=11,seed=1,dur=1800,item_plan=None,deaths_at=(),kills_at=(),lv_pace=1.0,gold_pace=1.0,cs_pace=1.0):
    R=random.Random(seed);A=ACCTS[acct]
    lanes=['top','jg','mid','bot','sup'];champs_b={me_lane:me_c};champs_r={me_lane:opp_c}
    pool=[c for c in CH if c not in (me_c,opp_c)];R.shuffle(pool)
    for l in lanes:
        if l not in champs_b: champs_b[l]=pool.pop()
        if l not in champs_r: champs_r[l]=pool.pop()
    parts=[];ids=[];pid=1;lane_of={}
    for team,cmap in((100,champs_b),(200,champs_r)):
        for l in lanes:
            c=cmap[l];me=(team==100 and l==me_lane)
            s1,s2=(4,11) if l=='jg' else (4,12 if l=='top' else 14)
            st={'win':(win if team==100 else not win),'kills':0,'deaths':0,'assists':R.randint(2,9),'champLevel':16,'totalMinionsKilled':0,'neutralMinionsKilled':4 if l!='jg' else 160,'goldEarned':0,
                'totalDamageDealtToChampions':R.randint(9000,30000),'totalDamageTaken':R.randint(12000,30000),'perk0':8128 if me else 8010,'perkPrimaryStyle':8100 if me else 8000,'perkSubStyle':8000 if me else 8300,'visionScore':R.randint(8,40)}
            for k in range(7): st[f'item{k}']=0
            lane,role={'top':('TOP','SOLO'),'jg':('JUNGLE','NONE'),'mid':('MIDDLE','SOLO'),'bot':('BOTTOM','DUO_CARRY'),'sup':('BOTTOM','DUO_SUPPORT')}[l]
            if R.random()<.25 and l in('top','mid'): lane,role='NONE','NONE'   # the client's lane guess is often wrong; the Link must not trust it
            parts.append({'participantId':pid,'teamId':team,'championId':CH[c],'spell1Id':s1,'spell2Id':s2,'stats':st,'timeline':{'lane':lane,'role':role}})
            pl={'puuid':A['puuid'],'gameName':A['gameName'],'tagLine':A['tagLine'],'summonerId':A['summonerId'],'summonerName':''} if me else {'puuid':f'p{gid}-{pid}','gameName':f'Player{pid}','tagLine':'NA1','summonerId':f's{pid}','summonerName':''}
            ids.append({'participantId':pid,'player':pl});lane_of[pid]=(team,l);pid+=1
    myId=1+lanes.index(me_lane);oppId=6+lanes.index(me_lane)
    frames=[];events_all=[]
    nmin=dur//60+1
    gold={p:500 for p in lane_of};cs={p:0 for p in lane_of};xp={p:0 for p in lane_of};lvl={p:1 for p in lane_of}
    XPC=[0,0,280,660,1140,1720,2400,3180,4060,5040,6120,7300,8580,9960,11440,13020,14700,16480,18360,20340,22420]
    plan=item_plan or []
    bought=[];sk_count={p:0 for p in lane_of}
    for m in range(nmin):
        ev=[]
        pf={}
        for p,(team,l) in lane_of.items():
            if m>0:
                mult=(gold_pace if p==myId else 1.0)
                gold[p]+=int((330 if l!='sup' else 230)*mult+R.randint(-30,30))
                if l not in('sup','jg') and m>=1: cs[p]+=int(round((7.2*(cs_pace if p==myId else 1.0))+R.uniform(-1,1)))
                xp[p]+=int((560 if l in('top','mid') else 470)*(lv_pace if p==myId else 1.0)+m*14)
            cap=20 if l=='top' and m>=14 else 18
            nl=1
            while nl<cap and xp[p]>=XPC[nl+1]: nl+=1
            while lvl[p]<nl:
                lvl[p]+=1;sk_count[p]+=1
                ev.append({'type':'SKILL_LEVEL_UP','timestamp':m*60000-R.randint(1000,40000) if m else 1000,'participantId':p,'skillSlot':1,'levelUpType':'NORMAL'})
            bx,by=LANEPOS[l]
            if team==200: bx,by=bx+R.randint(200,700),by+R.randint(200,700)
            pf[str(p)]={'participantId':p,'currentGold':gold[p]%900,'totalGold':gold[p],'level':lvl[p],'xp':xp[p],'minionsKilled':cs[p],'jungleMinionsKilled':(cs[p]//10 if l!='jg' else m*6),'position':{'x':bx+R.randint(-900,900),'y':by+R.randint(-900,900)}}
        if m==0: ev.append({'type':'SKILL_LEVEL_UP','timestamp':800,'participantId':myId,'skillSlot':1,'levelUpType':'NORMAL'})
        for (t,iid) in plan:
            if m*60<=t<(m+1)*60: ev.append({'type':'ITEM_PURCHASED','timestamp':t*1000,'participantId':myId,'itemId':iid})
        for t in deaths_at:
            if m*60<=t<(m+1)*60: ev.append({'type':'CHAMPION_KILL','timestamp':t*1000,'killerId':oppId,'victimId':myId,'assistingParticipantIds':[],'position':{'x':3000,'y':11000}})
        for t in kills_at:
            if m*60<=t<(m+1)*60: ev.append({'type':'CHAMPION_KILL','timestamp':t*1000,'killerId':myId,'victimId':oppId,'assistingParticipantIds':[],'position':{'x':3000,'y':11000}})
        if m==7: ev.append({'type':'ITEM_PURCHASED','timestamp':m*60000+5000,'participantId':oppId,'itemId':3071})
        ev.sort(key=lambda e:e['timestamp'])
        frames.append({'timestamp':m*60000,'participantFrames':pf,'events':ev})
    me=parts[myId-1];me['stats'].update(kills=len(kills_at),deaths=len(deaths_at),totalMinionsKilled=cs[myId],goldEarned=gold[myId],champLevel=lvl[myId])
    for k,(t,iid) in enumerate([x for x in plan if x[1] not in(1036,1037,2003)][:6]): me['stats'][f'item{k}']=iid
    op=parts[oppId-1];op['stats'].update(kills=len(deaths_at),deaths=len(kills_at),totalMinionsKilled=cs[oppId],goldEarned=gold[oppId],champLevel=lvl[oppId],item0=3071,item1=3047)
    g={'gameId':gid,'platformId':'NA1','gameCreation':t0,'gameDuration':dur,'queueId':q,'mapId':mapId,'gameMode':'CLASSIC' if mapId==11 else 'ARAM','gameType':'MATCHED_GAME','participants':parts,'participantIdentities':ids}
    return g,{'frames':frames,'frameInterval':60000}
def history(games,acct):
    out=[]
    for g,_ in games:
        me=[i for i in g['participantIdentities'] if i['player']['puuid']==ACCTS[acct]['puuid']]
        if not me: continue
        pid=me[0]['participantId'];out.append({'gameId':g['gameId'],'gameCreation':g['gameCreation'],'gameDuration':g['gameDuration'],'queueId':g['queueId'],'mapId':g['mapId'],'participants':[p for p in g['participants'] if p['participantId']==pid],'participantIdentities':me})
    out.sort(key=lambda x:-x['gameCreation'])
    return {'accountId':0,'games':{'gameBeginDate':'','gameCount':len(out),'games':out}}
def all_games():
    T=1764700000000;G=[]
    # Pantheon top, Lab Ält: on-time spikes, clean lane
    G.append(game(5101,'kr','Pantheon','top','Darius',True,T-1*86400000,seed=1,item_plan=[(0,1055),(0,2003),(400,3134),(560,3158),(690,6699),(1080,3814),(1350,6694)],kills_at=(390,830),deaths_at=(1130,),lv_pace=1.06,gold_pace=1.05,cs_pace=1.05))
    # Pantheon top, Lab Ält: died early twice, late first item
    G.append(game(5102,'kr','Pantheon','top','Sett',False,T-2*86400000,seed=2,item_plan=[(0,1055),(0,2003),(520,3134),(700,3158),(1010,6699),(1500,3814)],deaths_at=(170,355,610,920,1400),kills_at=(1200,),lv_pace=.9,gold_pace=.86,cs_pace=.85))
    # Pantheon mid, main account
    G.append(game(5103,'main','Pantheon','mid','Ahri',True,T-3*86400000,q=400,seed=3,item_plan=[(0,1055),(0,2003),(410,3134),(600,3158),(760,6699),(1150,3814)],kills_at=(360,600,1000),deaths_at=(800,),gold_pace=1.0))
    # Ryze mid, Practice account
    G.append(game(5104,'doc','Ryze','mid','Syndra',False,T-4*86400000,q=700,seed=4,item_plan=[(0,1056),(0,2003),(300,3070),(520,3020),(900,6657),(1300,3003)],deaths_at=(500,1100),kills_at=(700,),lv_pace=1.0,gold_pace=.95))
    # Jayce top, main
    G.append(game(5105,'main','Jayce','top','Renekton',True,T-5*86400000,q=420,seed=5,item_plan=[(0,1055),(0,2003),(320,3070),(480,3158),(760,3004),(1100,6699)],kills_at=(450,900),deaths_at=(1500,)))
    # ARAM on main: must be skipped, never shown
    G.append(game(5106,'main','Pantheon','mid','Ahri',True,T-6*86400000,q=450,mapId=12,seed=6))
    # Pantheon top vs Darius on the Practice account (counts in your stats by default)
    G.append(game(5107,'doc','Pantheon','top','Darius',False,T-7*86400000,q=430,seed=7,item_plan=[(0,1055),(0,2003),(450,3134),(640,3158),(840,6699),(1250,3814)],deaths_at=(300,700,1000),kills_at=(500,)))
    return G
def live(t=612.0,me_items=(6699,3158,1036),me_lvl=9,opp='Darius',opp_items=(3071,3047),opp_lvl=9,me_champ='Pantheon',pos='TOP',riot='Lab Ält#NA1'):
    pl=[{'championName':me_champ,'riotId':riot,'summonerName':riot.split('#')[0],'team':'ORDER','position':pos,'level':me_lvl,'isDead':False,'items':[{'itemID':i} for i in me_items],'scores':{'kills':2,'deaths':1,'assists':1,'creepScore':78},'summonerSpells':{'summonerSpellOne':{'displayName':'Flash','rawDisplayName':'Flash'},'summonerSpellTwo':{'displayName':'Ignite','rawDisplayName':'Ignite'}}},
        {'championName':'Lee Sin','riotId':'Player2#NA1','team':'ORDER','position':'JUNGLE','level':8,'isDead':False,'items':[],'scores':{},'summonerSpells':{'summonerSpellOne':{'displayName':'Smite','rawDisplayName':'Smite'},'summonerSpellTwo':{'displayName':'Flash'}}},
        {'championName':'Ahri','riotId':'Player3#NA1','team':'ORDER','position':'MIDDLE','level':9,'items':[],'scores':{},'summonerSpells':{}},
        {'championName':'Jinx','riotId':'Player4#NA1','team':'ORDER','position':'BOTTOM','level':8,'items':[],'scores':{},'summonerSpells':{}},
        {'championName':'Thresh','riotId':'Player5#NA1','team':'ORDER','position':'UTILITY','level':7,'items':[],'scores':{},'summonerSpells':{}},
        {'championName':opp,'riotId':'Enemy1#NA1','team':'CHAOS','position':pos,'level':opp_lvl,'isDead':False,'items':[{'itemID':i} for i in opp_items],'scores':{'kills':1,'deaths':2,'assists':0,'creepScore':70},'summonerSpells':{'summonerSpellOne':{'displayName':'Flash'},'summonerSpellTwo':{'displayName':'Teleport'}}},
        {'championName':'Graves','riotId':'Enemy2#NA1','team':'CHAOS','position':'JUNGLE','level':8,'items':[],'scores':{},'summonerSpells':{'summonerSpellOne':{'displayName':'Smite'},'summonerSpellTwo':{'displayName':'Flash'}}},
        {'championName':'Syndra','riotId':'Enemy3#NA1','team':'CHAOS','position':'MIDDLE','level':9,'items':[],'scores':{},'summonerSpells':{}},
        {'championName':'Caitlyn','riotId':'Enemy4#NA1','team':'CHAOS','position':'BOTTOM','level':8,'items':[],'scores':{},'summonerSpells':{}},
        {'championName':'Nami','riotId':'Enemy5#NA1','team':'CHAOS','position':'UTILITY','level':7,'items':[],'scores':{},'summonerSpells':{}}]
    ap={'riotId':riot,'summonerName':riot.split('#')[0],'level':me_lvl,'currentGold':1240.5,'championStats':{'attackDamage':171.4,'abilityPower':0,'armor':78.2,'magicResist':45.1,'maxHealth':1580.0,'currentHealth':1580.0,'physicalLethality':10.0,'armorPenetrationPercent':1.0,'magicPenetrationFlat':0,'magicPenetrationPercent':1,'abilityHaste':25,'resourceMax':0}}
    return pl,ap,{'gameTime':t,'gameMode':'CLASSIC','mapNumber':11}

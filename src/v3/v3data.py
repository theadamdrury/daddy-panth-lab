"""Build the compact data block v3 needs: champion base stats, item stats/names, rune names, known accounts, and a bundled synthetic demo game log."""
import json,re,os,sys,pathlib
D=str((pathlib.Path(__file__).resolve().parents[2]/'data'))
KNOWN=[{'name':'Daddy Panth','tag':'TSLA'},{'name':'Lab Ält','tag':'NA1'},{'name':'Practice','tag':'NA1'}]
POS={'TOP':'top','JUNGLE':'jg','MID':'mid','MIDDLE':'mid','ADC':'bot','BOTTOM':'bot','SUPPORT':'sup','UTILITY':'sup'}
STATRX=[('ad',r'Attack Damage'),('ap',r'Ability Power'),('hp',r'Health'),('ar',r'Armor'),('mr',r'Magic Resist'),('leth',r'Lethality'),('ah',r'Ability Haste'),('mana',r'Mana'),('crit',r'Critical Strike Chance'),('ppen',r'Magic Penetration'),('apen',r'Armor Penetration'),('as',r'Attack Speed')]
def item_table(d=None):
    d=d or json.load(open(f'{D}/dd_item.json'))['data'];out={}
    for k,v in d.items():
        if not v.get('maps',{}).get('11'): continue
        m=re.search(r'<stats>(.*?)</stats>',v.get('description',''),re.S);st={}
        if m:
            for val,pc,name in re.findall(r'<attention>\s*([\d.]+)(%?)\s*</attention>\s*([A-Za-z ]+?)(?:<br>|$|<)',m.group(1)+'<'):
                name=name.strip()
                for key,rx in STATRX:
                    if re.fullmatch(rx,name):
                        x=float(val)
                        if key=='ppen' and not pc: key='mpen'
                        elif pc: x=x/100
                        st[key]=round(x,3) if x%1 else int(x);break
        g=v['gold']['total'];tags=v.get('tags',[])
        leg=1 if (g>=2200 and (not v.get('into') or int(k) in (3003,3004)) and 'Boots' not in tags and 'Consumable' not in tags and 'Trinket' not in tags) else 0
        boots=1 if 'Boots' in tags else 0
        out[int(k)]=[v['name'],g,st,leg,boots]
    return out
def champ_table(d=None):
    d=d or json.load(open(f'{D}/dd/champion.json'))['data'];out={}
    for k,v in d.items():
        s=v['stats'];out[v['name']]=[s['hp'],s['hpperlevel'],s['armor'],s['armorperlevel'],s['spellblock'],s['spellblockperlevel'],k,int(v['key']),s['attackrange']>=300,v.get('tags',[])]
    return out
def rune_table():
    out={};ks=[]
    for t in json.load(open(f'{D}/dd_runes.json')):
        out[t['id']]=t['name']
        for si,s in enumerate(t['slots']):
            for r in s['runes']:
                out[r['id']]=r['name']
                if si==0: ks.append(r['id'])
    return out,ks
def seed_games():
    """Load the bundled synthetic demo games (not real match history)."""
    p=os.path.join(D,'seed_synth.json')
    if not os.path.exists(p):
        return [],'none'
    games=json.load(open(p,encoding='utf-8'))
    return games,'synthetic-demo'

def build():
    IT=item_table();CH=champ_table();RU,KS=rune_table();SEED,pulled=seed_games()
    return {'IT':IT,'CH':CH,'RU':RU,'KS':KS,'SEED':SEED,'seedAt':pulled,'KNOWN':KNOWN,'dd':'16.23.1'}
if __name__=='__main__':
    b=build();print(len(b['IT']),len(b['CH']),len(b['RU']),len(b['SEED']),b['seedAt'])
    print(b['IT'][6699],b['IT'][3135],b['IT'][1036],b['IT'][3047])
    from collections import Counter
    print(Counter((g['acct']['name'],g['me']['c'],g['pos'],g['q']) for g in b['SEED']).most_common(30))
    json.dump(b,open(f'{D}/v3data.json','w'),ensure_ascii=False)

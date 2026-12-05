import json,re
from core import rep,rrep
def try_rep(s,old,new,tag=""):
    """Like rep(), but skip if the lab text was already scrubbed."""
    if old not in s: return s
    return rep(s,old,new,tag=tag)
def try_rrep(s,pat,new,tag="",flags=0):
    if not re.search(pat,s,flags): return s
    return rrep(s,pat,new,tag=tag,flags=flags)

from repo import DATA
SNAP=json.load(open(DATA/'snap.json'))
PULLED='Dec 2, 2026'
SRC=f'lolalytics · Emerald+ · patch 26.23 · pulled {PULLED}'
def fmtn(n): return f'{n:,}'
def murows(key,minn=100):
    rows=[[r[0],r[1],r[2],r[3]] for r in SNAP[key]['mu'] if r[3]>=minn]
    rows.sort(key=lambda r:r[1]); return rows
CHANGES=[]
TGFIX=[]
def set_json_line(s,name,fn,tag):
    m=re.search(r'^(const |)'+re.escape(name)+r'\s?=\s?(\{.*\})(;?)\s*$',s,re.M)
    assert m,(tag,name)
    obj=json.loads(m.group(2)); obj=fn(obj)
    return s[:m.start(2)]+json.dumps(obj,ensure_ascii=False,separators=(',',':'))+s[m.end(2):]

RECORD=None  # personal rank/record is stripped for the public tree
def common_record(s,t,old_lp,old_w,old_l,old_master):
    newm=397
    return s

def panth(s):
    t='panth'
    def upd(obj,key,label):
        fresh={r[0]:r for r in SNAP[key]['mu']}
        miss=[]
        for c,v in obj.items():
            if c in fresh: v['wr']=[fresh[c][1],fresh[c][3]]
            else: miss.append(c)
        CHANGES.append((t,label,len(obj)-len(miss),miss))
        return obj
    # v3: refresh the per-champion target base HP / armor to Data Dragon 16.23.1 (= the League wiki). Found by the patch radar.
    def fixtg(o):
        dd=json.load(open(DATA/'dd'/'champion.json'))['data'];by={v['name']:v['stats'] for v in dd.values()}
        for c,v in o.items():
            st=by.get(c)
            if not st or v.get('role')=='archetype': continue
            hp=[st['hp'],st['hpperlevel']];ar=[st['armor'],st['armorperlevel']]
            if abs(v['hp'][0]-hp[0])>0.5 or abs(v['hp'][1]-hp[1])>0.05 or abs(v['ar'][0]-ar[0])>0.5 or abs(v['ar'][1]-ar[1])>0.05:
                TGFIX.append((c,list(v['hp']),hp,list(v['ar']),ar));v['hp']=hp;v['ar']=ar
        return o
    s=set_json_line(s,'TG',fixtg,t)
    s=set_json_line(s,'MU',lambda o:(upd(o['champs'],'pantheon_top','top'),o)[1],t)
    s=set_json_line(s,'MIDC',lambda o:upd(o,'pantheon_middle','mid'),t)
    s=set_json_line(s,'SUPC',lambda o:upd(o,'pantheon_support','sup'),t)
    s=rep(s,"const THIN=wr=>wr&&wr[1]<100;","const THIN=wr=>wr&&wr[1]<200;   // v2: flag samples under 200 games",tag=t)
    s=rep(s,"(under 100 games, so treat the label as a guess)","(under 200 games, so treat the label as a guess)",tag=t)
    s=rep(s,"${SUPL?'Emerald+ support':MIDL?'Emerald+ mid':'Diamond+'} games","${SUPL?'Emerald+ support':MIDL?'Emerald+ mid':'Emerald+ top'} games (26.23)",tag=t)
    s=rep(s,":'No Diamond+ matchup sample'}",":'No Emerald+ 26.23 matchup sample'}",tag=t)
    s=rep(s,"Top-lane win rates are Diamond+ from Oct 2 (26.19). Mid win rates are Emerald+ on 26.21, pulled Nov 1, 2026.",
            f"Matchup win rates in every lane: {SRC}. Rune pages and damage plans were computed by the original lab before the v2 rune corrections (each number moves under 3%).",tag=t)
    s=rrep(s,r"Win rates are Pantheon's in Diamond\+\. \* = under 100 games \([^)]*\), so treat that label as a guess\.",
             f"Win rates are Pantheon's, {SRC}. * = under 200 games, so treat that label as a guess.",tag=t)
    s=rep(s,"board:'Win rates are Pantheon mid vs mid in Emerald+ on 26.21 (lolalytics, pulled Nov 1). Diamond+ mid samples are too small per matchup.",
            f"board:'Win rates are Pantheon mid vs mid, {SRC}.",tag=t)
    s=rep(s,'board:"Win rates are Pantheon support vs support in Emerald+ on 26.21 (lolalytics, pulled Nov 6, every support with 100+ games). Overall, Pantheon support wins 49.83% over 93,154 games.',
            f'board:"Win rates are Pantheon support vs support, {SRC}. Overall, Pantheon support wins {SNAP["pantheon_support"]["wr"]}% over {fmtn(SNAP["pantheon_support"]["n"])} games.',tag=t)
    s=rep(s,"Pantheon support's win rate against each bot laner, Emerald+ 26.21.","Pantheon support's win rate against each bot laner, Emerald+ 26.21 (bot-lane pairs were not refreshed in v2).",tag=t)
    s=rep(s,"'Win rates: Pantheon support vs support, Emerald+, patch 26.21 (lolalytics, pulled Nov 6).",f"'Win rates: Pantheon support vs support, {SRC}.",tag=t)
    s=rep(s,"'Win rates: Pantheon mid vs mid, Emerald+, patch 26.21 (lolalytics, pulled Nov 1).",f"'Win rates: Pantheon mid vs mid, {SRC}.",tag=t)
    s=rep(s,"'Win rates: Pantheon top, Diamond+, patch 26.19 (lolalytics, pulled Oct 2).",f"'Win rates: Pantheon top, {SRC}.",tag=t)
    return s

def rj(s,t,champ,lanes,mu_lanes):
    def f(o):
        for ln,key in mu_lanes.items():
            o[ln]=murows(key)
            CHANGES.append((t,ln,len(o[ln]),'rows (n>=100)'))
        return o
    s=set_json_line(s,'MU',f,t)
    return s

def ryze(s):
    t='ryze'
    s=rj(s,t,'ryze',None,{'mid':'ryze_middle','top':'ryze_top'})
    s=rep(s,"Diamond+ and Master+ match data was pulled Oct 4, 2026 on 26.19, and your own Ryze games this season.",
            f"Matchup win rates: {SRC}; other Diamond+/Master+ numbers in the guides keep their own source labels.",tag=t)
    s=rep(s,"Win rates are Ryze's in that lane against that champion, Diamond+ on lolalytics (26.19, at least 100 games); champions marked \"op.gg\" only reach 30–99 games on op.gg Diamond+ and are a rougher read.",
            f"Win rates are Ryze's in that lane against that champion, {SRC} (at least 100 games; under 200 is flagged as thin).",tag=t)
    s=rep(s,"source:lane=>'Win rates: Ryze in that lane, Diamond+ on lolalytics (26.19); op.gg rows are 30–99 games.",f"source:lane=>'Win rates: Ryze in that lane, {SRC}.",tag=t)
    s=rep(s,"Live values for 26.19 (wiki and game data;","Live values for 26.23 (wiki and game data;",tag=t)
    s=rep(s,"AP and mana items on 26.19, with what they do for Ryze.","AP and mana items on 26.23, with what they do for Ryze.",tag=t)
    s=rep(s,"Every keystone family in Diamond+ Ryze games (op.gg, 26.19), next to what the simulator says.","Every keystone family in Diamond+ Ryze games (op.gg sample from Oct 4), next to what the simulator says. Current Emerald+ 26.23 keystone rates are in the 26.23 data tab.",tag=t)
    s=rep(s,'<span class="tag">New tech · 26.19</span>','<span class="tag">Tech · Oct 4 sample</span>',tag=t)
    s=rep(s,"Red is a hard lane for Ryze in Diamond+, green a good one; a white ring means you've played it this season.","Red is a hard lane for Ryze in Emerald+ on 26.23, green a good one; an outlined name means you've played it this season.",tag=t)
    return s

def jayce(s):
    t='jayce'
    s=rj(s,t,'jayce',None,{'mid':'jayce_middle','top':'jayce_top'})
    s=rep(s,"Diamond+ and Master+ match data was pulled Oct 19, 2026 on 26.20.",f"Matchup win rates: {SRC}; other Diamond+/Master+ numbers in the guides keep their own source labels.",tag=t)
    s=rep(s,"Win rates are Jayce's in that lane against that champion, Diamond+ on lolalytics (26.20, at least 100 games).",f"Win rates are Jayce's in that lane against that champion, {SRC} (at least 100 games; under 200 is flagged as thin).",tag=t)
    s=rep(s,"source:lane=>'Win rates: Jayce in that lane, Diamond+ on lolalytics (26.20).",f"source:lane=>'Win rates: Jayce in that lane, {SRC}.",tag=t)
    s=rep(s,"The AD, lethality and mana items Jayce builds on 26.20.","The AD, lethality and mana items Jayce builds on 26.23.",tag=t)
    s=rep(s,"<span>Diamond+ top <b>49.8%</b></span>",f"<span>Emerald+ top <b>{SNAP['jayce_top']['wr']}%</b></span>",tag=t)
    s=rep(s,"Red is a hard lane for Jayce in Diamond+, green a good one.","Red is a hard lane for Jayce in Emerald+ on 26.23, green a good one.",tag=t)
    s=rrep(s,r"No patch since 26\.20 changed Jayce himself, but several opponents changed since this data was pulled \([^)]*\), so those win rates may drift\.","The matchup data is from 26.23, so it already includes the 26.22 and 26.23 changes to his opponents.",tag=t)
    return s

def apply(books):
    books['panth']=panth(books['panth']);books['ryze']=ryze(books['ryze']);books['jayce']=jayce(books['jayce'])
    for c in CHANGES: print('data',c)
    return books

import html as _h
LANE_NM={'top':'Top','middle':'Mid','support':'Support'}
ASSUME={
 'panth':["Quest timing ASSUMPTION: role quests finish at 12:25 top and 14:05 mid, 2 minutes before the passive-points-only times (14:25 / 16:05), because CS, plates and takedowns usually finish them 1–3 minutes early.","Rune values use the wiki's level-18 ends (Electrocute 240, Comet 100, Aery 50, Cheap Shot 45, Scorch 40, Conqueror 2.4 AD a stack, Deathfire 6 / 10.5 a tick) and keep the same slope to levels 19–20.",
          "Absolute Focus: 1.8–18 AD at levels 1–18, counted at 55% because it only works above 70% HP.",
          "Empowered Q adds 20–240 (levels 1–18). W deals 6–8% of the target's max HP, plus 0.4% for every 100 bonus HP you have.",
          "E is modelled as one full channel worth 100% of your AD, then the slam. This is an assumption: real E damage depends on how many channel ticks land.",
          "Levels: the original minute-to-level pace converted to XP. Top quest done at 12:25: +600 XP, +11% XP from then on, cap 20. Mid: cap 18; quest at 14:05 gives +8% bonus AD and tier-3 boots. Support: support pace, cap 18.",
          "Scaling HP shards and Sudden Impact stop at their level-18 values. Ignite stops at level 18."],
 'ryze':["Quest timing ASSUMPTION: role quests finish at 12:25 top and 14:05 mid, 2 minutes before the passive-points-only times (14:25 / 16:05), because CS, plates and takedowns usually finish them 1–3 minutes early.","Q 75–155 (+55% AP, +2% bonus mana), W 60–180 (+70% AP, +3% bonus mana), E 60–180 (+50% AP, +2% bonus mana), Flux bonus 10 / 40 / 70 / 100% by R rank. These are the 26.21 values, still live on 26.23.",
         "26.24 preview (live Dec 9): Q 60% AP, E 60% AP. Switch it in the Combo lab; 26.23 is the default.",
         "Absolute Focus: 3–30 AP at levels 1–18, counted at 55% uptime.",
         "Levels: top quest at 12:25 (+600 XP, +11% XP, cap 20). Mid quest at 14:05: +8% AP, and Sorcerer's Shoes become Spellslinger's (+8 flat and 8% magic pen). Mid caps at 18.",
         "Rune values use the wiki's level-18 ends and keep the same slope through levels 19–20."],
 'jayce':["Quest timing ASSUMPTION: role quests finish at 12:25 top and 14:05 mid, 2 minutes before the passive-points-only times (14:25 / 16:05), because CS, plates and takedowns usually finish them 1–3 minutes early.","Lethality is flat at every level. It stopped scaling with level in V14.1.",
          "Arcane Comet is counted at ×1.6 for its long-range bonus on a gated Shock Blast. Voltaic Cyclosword's Firmament hits for 8% (melee) / 6% (ranged) of current HP, with current HP counted as 90% of max.",
          "Transmogrifier shred: switching back to cannon makes your next cannon attack shred 20–35% armor and MR, and every hit after it uses the lower resists. End-of-combo keystone and rune procs are counted without shred, so those numbers run a little low.",
          "Lord Dominik's Giant Slayer reaches its full 15% at 1,500 bonus HP difference.",
          "EHP counts hammer-stance resists, because you take melee damage in hammer.",
          "Hubris is charged at ranged values (10 AD +2 a stack). Levels: top quest at 12:25 (cap 20); mid quest at 14:05 (+8% bonus AD, tier-3 boots), mid cap 18."]}
def _row(cells,n):
    thin=' <em class="thin">thin</em>' if n<200 else ''
    return '<tr>'+''.join(cells[:-1])+f'<td class="n">{n:,}{thin}</td></tr>'
def snap_section(book,keys):
    out=[f'<section class="tab" id="snap" data-name="26.23 data" data-group="Data" hidden>',
         '<div class="v2-head"><span class="v2-eyebrow">Live data</span><h2>Patch 26.23, Emerald+</h2>',
         f'<p class="sub">Source: lolalytics, Emerald+ ranked solo, patch 26.23 (Data Dragon 16.23.1). Pulled {PULLED}. Samples under 200 games are marked <em class="thin">thin</em>.</p></div>']
    for key in keys:
        d=SNAP[key];ln=LANE_NM[key.split('_')[1]]
        out.append(f'<div class="v2-lane"><div class="v2-kpis"><div class="kpi"><span>{ln} win rate</span><b>{d["wr"]}%</b></div><div class="kpi"><span>Games</span><b>{d["n"]:,}</b></div><div class="kpi"><span>Pick</span><b>{d["pr"]}%</b></div><div class="kpi"><span>Ban</span><b>{d["br"]}%</b></div><div class="kpi"><span>Tier</span><b>{_h.escape(str(d["t"]))}</b></div><div class="kpi"><span>Rank in lane</span><b>{d["rank"]}</b></div></div>')
        out.append('<div class="v2-grid">')
        for title,rows in [('Keystone',d['keystones'][:5]),('Summoner spells',d['spells'][:4]),('Boots',d['boots'][:5]),('First item',d['first'][:5]),('Most built 3-item core',d['core'][:4]),('Skill order, levels 1–6',d['skill'][:3])]:
            body=''.join(_row([f'<td>{_h.escape(r[0])}</td>',f'<td class="n">{r[1]:.1f}%</td>',f'<td class="n">{r[2]:.1f}%</td>',''],int(r[3])) for r in rows)
            out.append(f'<div class="panel tbl v2-t"><h3>{title}</h3><table><thead><tr><th>{ln}</th><th class="n">Win</th><th class="n">Pick</th><th class="n">Games</th></tr></thead><tbody>{body}</tbody></table></div>')
        out.append('</div></div>')
    out.append('<div class="panel v2-assume"><span class="v2-eyebrow">How the math works</span><h3>Model assumptions</h3><ul>'+''.join(f'<li>{_h.escape(a)}</li>' for a in ASSUME[book])+'</ul></div>')
    out.append('</section>\n')
    return '\n'.join(out)
_apply0=apply
def apply(books):
    books=_apply0(books)
    for b,keys in [('panth',['pantheon_top','pantheon_middle','pantheon_support']),('ryze',['ryze_middle','ryze_top']),('jayce',['jayce_top','jayce_middle'])]:
        books[b]=rep(books[b],'<section class="tab" id="elo"',snap_section(b,keys)+'<section class="tab" id="elo"',tag=b)
    return books

SENT=re.compile(r'[^.!?]*?(?:\d+(?:\.\d+)?)?[^.!?]*(?:[.!?](?=\s|$))',re.S)
PCT=re.compile(r'\d{2}\.\d%')
def _refresh_note(text,fresh,lane_word):
    sents=re.split(r'(?<=[.!?)])\s+(?=[A-Z0-9"(])',text)
    assert ''.join(sents).replace(' ','')==text.replace(' ',''),text
    keep=[x for x in sents if not PCT.search(x)]
    dropped=len(sents)-len(keep)
    if not dropped: return text,0
    head=''
    if fresh:
        wr,n=fresh[1],fresh[3]
        head=f"{wr:.1f}% over {n:,} {lane_word} games on 26.23 (Emerald+{', thin sample' if n<200 else ''}). "
    return (head+' '.join(keep).strip()).strip(),dropped
def refresh_notes(s,tag,lanes_for_key):
    m=re.search(r'(?:const |^)MNOTE\s?=\s?\{',s,re.M);start=m.end();end=s.find('\n}',start)
    blk=s[start:end];cnt=[0,0]
    def fix(mm):
        key,txt=mm.group(1),mm.group(2)
        lane,champ=lanes_for_key(key,txt)
        sk={'mid':'_middle','top':'_top'}[lane]
        fresh=next((r for r in SNAP[tag+sk]['mu'] if r[0]==champ),None)
        new,d=_refresh_note(txt,fresh,lane)
        if d: cnt[0]+=1
        return f'\n"{key}":"{new}"'
    blk2=re.sub(r'\n"([^"]+)":"((?:[^"\\]|\\.)*)"',fix,blk)
    CHANGES.append((tag,'MNOTE refreshed',cnt[0]))
    return s[:start]+blk2+s[end:]
_apply1=apply
def apply(books):
    books['jayce']=rep(books['jayce'],"\"mid:Ryze\":\"Careful with this one: lolalytics has Jayce at 48.5% into Ryze over 103 games on 26.20, while the Ryze lab's 26.19 data has Ryze at 42.1% over 140 games. They don't agree, so treat it as a coin flip.",
        "\"mid:Ryze\":\"62.1% over 145 mid games on 26.23 (Emerald+, thin sample). The Ryze lab reads the same games (Ryze 40.3% over 144), so both labs agree: Jayce wins this one clearly.",tag='jayce')
    books['jayce']=refresh_notes(books['jayce'],'jayce',lambda k,t:(k.split(':')[0],k.split(':',1)[1]))
    def rl(k,t):
        if ':' in k: return k.split(':')[0],k.split(':',1)[1]
        tl=t.lower();i_top=tl.find('top');i_mid=tl.find('mid')
        lane='top' if (i_top!=-1 and (i_mid==-1 or i_top<i_mid)) else 'mid'
        return lane,k
    books['ryze']=refresh_notes(books['ryze'],'ryze',rl)
    books['ryze']=rep(books['ryze'],"Ryze sits near the bottom of both lanes in Diamond+ (47.3% mid, 49.6% top).",
        f"On 26.23 Emerald+ Ryze wins {SNAP['ryze_middle']['wr']}% mid and {SNAP['ryze_top']['wr']}% top.",tag='ryze')
    return _apply1(books)

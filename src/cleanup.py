"""v2.1 cleanups: Diamond+ prose that now has Emerald+ 26.23 numbers, support ADC table, dated 'Your games'."""
import json,re,sys
from core import rep,rrep
from repo import DATA
SNAP=json.load(open(DATA/'snap.json'))
def ks(lab,name):
    return next(k for k in SNAP[lab]['keystones'] if k[0]==name)
def adcwr():
    sys.path.insert(0,str(DATA))
    from lola import R,IDN
    h=open(DATA/'b_pantheon_support.html',errors='ignore').read()
    O=json.loads(re.search(r'<script type="qwik/json">(.*?)</script>',h,re.S).group(1))['objs']
    d=[o for o in O if isinstance(o,dict) and 'enemy' in o and 'header' in o][0]
    rows=R(O,d['enemy'])['bottom']
    out={IDN.get(r[0],str(r[0])):[r[1],r[5]] for r in rows if r[5]>=100}
    return dict(sorted(out.items(),key=lambda kv:kv[1][0]))
def fmt(n): return f'{n:,}'
def panth(s):
    T,M=SNAP['pantheon_top'],SNAP['pantheon_middle']
    st=ks('pantheon_top',"Stormraider's Surge")
    s=rep(s,"Top and mid are a statistical tie in Diamond+ win rate (52.69% vs 52.55%).",f"Top and mid are a statistical tie in Emerald+ win rate on 26.23 ({T['wr']}% top vs {M['wr']}% mid).",tag='cl-p')
    s=rep(s,'<tr><td>Win rate, Diamond+ (lolalytics)</td><td class="n">52.69%</td><td class="n">52.55%</td><td>+0.14 pp top, ±1.5 pp margin (95%)</td></tr>',
          f'<tr><td>Win rate, Emerald+ 26.23 (lolalytics)</td><td class="n">{T["wr"]}%</td><td class="n">{M["wr"]}%</td><td>{T["wr"]-M["wr"]:+.2f} pp top, ±0.7 pp margin (95%), not significant</td></tr>',tag='cl-p')
    s=rep(s,'<tr><td>Games, Diamond+</td><td class="n">20,948</td><td class="n">5,197</td>',f'<tr><td>Games, Emerald+ 26.23</td><td class="n">{fmt(T["n"])}</td><td class="n">{fmt(M["n"])}</td>',tag='cl-p')
    s=rep(s,'<tr><td>Pick rate, Diamond+</td><td class="n">2.89%</td><td class="n">0.71%</td>',f'<tr><td>Pick rate, Emerald+ 26.23</td><td class="n">{T["pr"]}%</td><td class="n">{M["pr"]}%</td>',tag='cl-p')
    new=f"{st[1]}% over {fmt(st[3])} Emerald+ 26.23 games"
    s=rep(s,"Ladder pick: best-winning Diamond+ top page (53.95%, 2,115 games), 54.1% on op.gg Master+ (891 games)",f"Ladder pick: best-winning common top keystone on Emerald+ 26.23 ({new}), 54.1% on op.gg Master+ (891 games)",tag='cl-p')
    s=rep(s,"the best-winning Diamond+ top page (53.95% over 2,115 games, lolalytics)",f"the best-winning common Emerald+ top keystone on 26.23 ({new}, lolalytics)",tag='cl-p')
    s=rep(s,"(53.95% over 2,115 Diamond+ games; 54.1% at Master+)",f"({new}; 54.1% at Master+ on op.gg)",tag='cl-p')
    s=rep(s,"The best-winning Diamond+ top page (lolalytics, 53.95% over 2,115 games): Stormraider's",f"The best-winning common Emerald+ top keystone on 26.23 (lolalytics, {new}): Stormraider's",tag='cl-p')
    s=rep(s,"of ${C.wr[1]} Diamond+ games`","of ${C.wr[1]} Emerald+ 26.23 games`",tag='cl-p')
    # support ADC table -> 26.23
    m=re.search(r'const ADCWR = \{.*?\};',s,re.S)
    s=s[:m.start()]+'const ADCWR = '+json.dumps(adcwr(),ensure_ascii=False)+';'+s[m.end():]
    s=rep(s,"Pantheon support's win rate against each bot laner, Emerald+ 26.21 (bot-lane pairs were not refreshed in v2).","Pantheon support's win rate against each bot laner, lolalytics Emerald+ 26.23, pulled Dec 2 (100+ games per pair).",tag='cl-p')
    s=s  # personal season record/rank copy is omitted in the public tree
    return s
def ryze(s):
    M,T=SNAP['ryze_middle'],SNAP['ryze_top']
    sm,dm=ks('ryze_middle',"Stormraider's Surge"),ks('ryze_middle','Deathfire Touch')
    st,dt=ks('ryze_top',"Stormraider's Surge"),ks('ryze_top','Deathfire Touch')
    s=rep(s,"Stormraider's Surge is a third of Diamond+ mid Ryze pages and wins 43.2% over 7,194 games. Deathfire Touch wins 46.4% over 13,469.",
          f"On Emerald+ 26.23 mid, Stormraider's Surge is {sm[2]}% of pages and wins {sm[1]}% over {fmt(sm[3])} games. Deathfire Touch wins {dm[1]}% over {fmt(dm[3])}, a {dm[1]-sm[1]:.1f}-point edge.",tag='cl-r')
    c=M['core'][1]
    s=rep(s,"The Diamond+ core: 53.9% over 10,142 mid games.",f"RoA → Sorcerer's → Archangel's wins {c[1]}% over {fmt(c[3])} Emerald+ 26.23 mid games (lolalytics).",tag='cl-r')
    s=rep(s,'<span class="tag">Diamond+ Ryze in numbers</span><ul class="tight">\n      <li>Mid: 47.3% over 24,846 games, 93rd of 104 mids. Top: 49.6% over 6,031, 103rd of 114 tops.</li>',
          f'<span class="tag">Ryze in numbers</span><ul class="tight">\n      <li>Emerald+ 26.23: mid {M["wr"]}% over {fmt(M["n"])} games, {M["t"]} tier ({M["rank"].replace("/"," of ")}). Top {T["wr"]}% over {fmt(T["n"])}, {T["t"]} tier ({T["rank"].replace("/"," of ")}). The lines below are the Diamond+ sample from Oct 4.</li>',tag='cl-r')
    sk=M['skill'][0]
    s=rep(s,"<li>Q→E→W max, E-Q-W start: 53.0% over 8,649 mid games.</li>",f"<li>E-Q-W start, Q max: {sk[1]}% over {fmt(sk[3])} Emerald+ 26.23 mid games ({sk[2]}% of games).</li>",tag='cl-r')
    s=rep(s,"Diamond+ mid: Deathfire Touch wins 46.4% over 13,469 games against 43.2% for Stormraider's.",f"Emerald+ 26.23 mid: Deathfire Touch wins {dm[1]}% over {fmt(dm[3])} games against {sm[1]}% for Stormraider's ({fmt(sm[3])}).",tag='cl-r')
    s=rep(s,"Diamond+ top: Deathfire with Demolish + Overgrowth wins 52.7% over 321 games, the best Ryze top page with a real sample.",f"Top: on Emerald+ 26.23 the Deathfire keystone wins {dt[1]}% over {fmt(dt[3])} games against {st[1]}% for Stormraider's. Demolish + Overgrowth was the best Diamond+ top page in the Oct sample (52.7% over 321).",tag='cl-r')
    s=rep(s,"Never: Stormraider's Surge. A third of Diamond+ mid Ryzes run it, and it wins 43.2% over 7,194 games.",f"Skip Stormraider's Surge: on Emerald+ 26.23 mid it wins {sm[1]}% over {fmt(sm[3])} games, {dm[1]-sm[1]:.1f} points behind Deathfire Touch.",tag='cl-r')
    s=rep(s,"' · op.gg Diamond+':' · lolalytics Diamond+'}`:'No Diamond+ sample in this lane'","' · op.gg Diamond+':' · lolalytics Emerald+ 26.23'}`:'No Emerald+ sample in this lane'",count=None,tag='cl-r')
    s=rep(s,'<optgroup label="Diamond+ data (100+ games)">','<optgroup label="Emerald+ 26.23 data (100+ games)">',tag='cl-r')
    s=rep(s,'next to Diamond+ Ryze</span>','next to Emerald+ 26.23 Ryze</span>',tag='cl-r')
    s=rep(s,'<th class="n">Diamond+ Ryze</th>','<th class="n">Emerald+ Ryze</th>',tag='cl-r')
    s=rep(s,'"Diamond+ Ryze" uses the lane','"Emerald+ Ryze" uses the lane',tag='cl-r')
    # personal season-record subtitle omitted in the public tree
    return s
def jayce(s):
    T,M=SNAP['jayce_top'],SNAP['jayce_middle']
    s=rep(s,"so this lab runs on Diamond+ data, not your record.","so this lab runs on Emerald+ data, not your record.",tag='cl-j')
    s=rep(s,'<span class="k">Diamond+ Jayce · top</span><span class="v g">49.8%</span><p>65,404 games on lolalytics, +1.75 over the lane average. Mid: 50.2% over 9,255.</p>',
          f'<span class="k">Emerald+ Jayce · top · 26.23</span><span class="v">{T["wr"]}%</span><p>{fmt(T["n"])} games on lolalytics, {T["t"]} tier ({T["rank"].replace("/"," of ")}). Mid: {M["wr"]}% over {fmt(M["n"])}.</p>',tag='cl-j')
    s=rep(s,"Jayce is a decent Diamond+ pick (49.8% top, +1.75 over his lane's average; 50.2% mid) with a high ceiling: his best players win 55.8%. He's also banned in 9.4% of games.",
          f"Jayce is a middling Emerald+ pick on 26.23 ({T['wr']}% top, {M['wr']}% mid, {T['t']} tier in both lanes) with a high ceiling: his best players win 55.8%. He's also banned in {T['br']}% of games.",tag='cl-j')
    s=rep(s,"it comes from Diamond+ averages and a simulator.","it comes from Emerald+ averages and a simulator.",tag='cl-j')
    s=rep(s,'<span class="tag">Diamond+ Jayce in numbers</span><ul class="tight">\n      <li>Top: 49.78% over 65,404 games, +1.75 over the lane average, B- tier (75th of 114), pick 6.3%, ban 9.4%.</li>\n      <li>Mid: 50.15% over 9,255 games, +1.59, B tier (55th of 104), pick 0.9%.</li>',
          f'<span class="tag">Jayce in numbers · Emerald+ 26.23</span><ul class="tight">\n      <li>Top: {T["wr"]}% over {fmt(T["n"])} games, {T["t"]} tier ({T["rank"].replace("/"," of ")}), pick {T["pr"]}%, ban {T["br"]}%.</li>\n      <li>Mid: {M["wr"]}% over {fmt(M["n"])} games, {M["t"]} tier ({M["rank"].replace("/"," of ")}), pick {M["pr"]}%.</li>',tag='cl-j')
    st=ks('jayce_top',"Stormraider's Surge");em=ks('jayce_middle','Electrocute');sm=ks('jayce_middle',"Stormraider's Surge")
    s=rep(s,'"Diamond+ top: on op.gg Emerald+ NA,',f'"Top: on lolalytics Emerald+ 26.23 Stormraider\'s Surge is {st[2]}% of pages and wins {st[1]}% over {fmt(st[3])} games. On op.gg Emerald+ NA,',tag='cl-j')
    s=rep(s,'"Diamond+ mid: the most-used lolalytics page runs Electrocute and wins 52.8% over 2,339 games;',f'"Mid: on lolalytics Emerald+ 26.23 Electrocute wins {em[1]}% over {fmt(em[3])} games ({sm[1]}% for the more common Stormraider\'s);',tag='cl-j')
    s=rep(s,"${fmt(r[3])} games · lolalytics Diamond+`:'No Diamond+ sample in this lane'","${fmt(r[3])} games · lolalytics Emerald+ 26.23`:'No Emerald+ sample in this lane'",count=None,tag='cl-j')
    s=rep(s,'<optgroup label="Diamond+ data (100+ games)">','<optgroup label="Emerald+ 26.23 data (100+ games)">',tag='cl-j')
    # personal rank-refresh subtitle omitted in the public tree
    return s
def apply(books):
    books['panth']=panth(books['panth']);books['ryze']=ryze(books['ryze']);books['jayce']=jayce(books['jayce'])
    return books

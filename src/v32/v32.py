"""v3.3 build step: Worlds-broadcast champion cards, draft stage in the Draft view (shell), card treatment in matchup picker / brief / coach (books)."""
import json,os
from core import rep
HERE=os.path.dirname(__file__)
def _r(n): return open(os.path.join(HERE,n),encoding='utf-8').read()
def _dpg():
    return json.load(open(os.path.join(HERE,"..","..","data","role_icons","icons.json"),encoding="utf-8"))
def _dpch():
    from repo import DATA
    d=json.load(open(DATA/'v3data.json',encoding='utf-8'))
    return {n:[v[6],v[9]] for n,v in d['CH'].items()}
BOOK_CSS='''
.v3r-cards,.v3b-cards{display:flex;gap:2px;flex:none}
.v3r-h>.v3r-cards .dpc.sm{width:44px}
.v3b-h h2 .v3b-cards .dpc.sm{width:58px}
.v3b-h h2{align-items:flex-end!important}
.v3b-h h2 .dpa img,.v3r-h .dpa img{width:100%;height:100%;border:0}
.v3b-cards{margin-right:6px}
.v3log td .dpr{min-width:150px}
.v3log .dpa img{width:100%;height:100%;margin:0;vertical-align:baseline}
.v3log tr.on .dpr{border-left-color:#fff}
.dpc::after{display:none}
'''
def shell(s):
    s=rep(s,"function draw(){const el=$('#board');",_r('draft_v32.js').replace('__DPCH__',json.dumps(_dpch(),ensure_ascii=False,separators=(',',':'))).replace('__DPG__',json.dumps(_dpg(),ensure_ascii=False,separators=(',',':')))+"\nfunction draw(){const el=$('#board');",tag='v32-js')
    s=rep(s,"const rk=JSON.stringify([H.active,S,alias,curMode,p.n,p.magic,statusOf(lab),mine,st&&st.enemies]);",
            "const rk=JSON.stringify([H.active,S,alias,curMode,p.n,p.magic,statusOf(lab),mine,st&&st.enemies,st&&[st.allies,st.bans,st.me,st.phase,st.side,st.firstPick,st.turn,st.v3&&st.v3.acct],dpForm(),dpPlayer()]);",tag='v32-rk')
    s=rep(s,"el.innerHTML=`<div class=\"bd\">\n   <section class=\"bd-head\">","el.innerHTML=`<div class=\"bd\">${dpStage({lab,lane,S,st,ok,inCS,champ,opp:alias||S.c||'',row,t})}\n   <section class=\"bd-head\">",tag='v32-stage')
    s=rep(s,"const bl=$('#bdLab');if(bl)bl.onclick=()=>setView('lab')}","const bl=$('#bdLab');if(bl)bl.onclick=()=>setView('lab');\n  el.querySelectorAll('.dp-side.theirs .dpc[data-c]').forEach(c=>c.onclick=()=>{const n=c.dataset.c;if(n&&n!==S.c)choose2(lane,n)});\n  el.querySelectorAll('.dp-side.theirs .dpc[tabindex]').forEach(c=>c.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();c.click()}});dpAfter(el)}",tag='v32-wire')
    s=rep(s,"${esc(LANE_NM[l]||l)}</button>`).join('')}</div>`}",
            "${dpGlyph(l)}${esc(LANE_NM[l]||l)}</button>`).join('')}</div>`}",tag='v32-lanechip')
    s=rep(s,"${esc(LANE_NM[lane]||lane)} opponent","${dpGlyph(lane)}${esc(LANE_NM[lane]||lane)} opponent",count=4,tag='v32-lanelbl')
    s=rep(s,"${cIc(champ,'xl')}","",tag='v32-me')
    s=rep(s,"${cIc(alias,'lg')}","${dpArt(alias,'slot')}",tag='v32-alias')
    s=rep(s,"${cIc(S.c,'lg')}","${dpArt(S.c,'slot')}",tag='v32-opp')
    s=rep(s,"${cIc('', 'lg')}","${dpArt('','slot')}",tag='v32-opp0')
    s=rep(s,"${en.length?`<span class=\"grp\">Their team ${en.map(n=>cIc(n,'sm')).join('')}</span>`:''}","",tag='v32-grp')
    s=rep(s,"${cIc(r.c)}<span>${esc(r.c)}</span>","${dpArt(r.c)}<span>${esc(r.c)}</span>",count=2,tag='v32-pk')
    i=s.rfind('</body>')
    return s[:i]+'<style id="v32shell">'+_r('cards.css')+_r('draft_v32.css')+'</style>'+s[i:]
def book(name,s):
    i=s.rfind('</body>')
    return s[:i]+'<style id="v32cards">'+_r('cards.css')+BOOK_CSS+'</style>'+s[i:]

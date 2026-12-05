"""v3 build step: inject coach / your-stats / live kill line / mission brief into each lab, and the game-log glue into the shell."""
import json,os
from core import rep
HERE=os.path.dirname(__file__)
def _data():
    from repo import DATA
    return json.load(open(DATA/'v3data.json',encoding='utf-8'))
def _js(o): return json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
SECTION='<section class="tab" id="v3coach" data-name="Coach" data-group="Play" hidden></section>\n\n'
def panth_live_patch(s):
    """let the Pantheon engine take a live target (real base stats + their items), leaving every existing target untouched"""
    s=rep(s,"const tmaxHP=grow(T.hp[0],T.hp[1],L)+ip(T.bh,m)+lerp18(10,180,L),tbhp=ip(T.bh,m)+lerp18(10,180,L);",
            "const tmaxHP=T.live?T.hpL:grow(T.hp[0],T.hp[1],L)+ip(T.bh,m)+lerp18(10,180,L),tbhp=T.live?T.bhpL:ip(T.bh,m)+lerp18(10,180,L);   /* v3: live target */",tag='v3-panth')
    s=rep(s,"const tar=(grow(T.ar[0],T.ar[1],L)+ip(T.ba,m))*(m<=3?1:ip(T.am.map(x=>x-1),m)+1);",
            "const tar=T.live?T.arL:(grow(T.ar[0],T.ar[1],L)+ip(T.ba,m))*(m<=3?1:ip(T.am.map(x=>x-1),m)+1);",tag='v3-panth')
    s=rep(s,"const tmr=32+2.05*(L-1)*.8+ip([10,25,45,60],m);","const tmr=T.live?T.mrL:32+2.05*(L-1)*.8+ip([10,25,45,60],m);",tag='v3-panth')
    return s
RJ_TARGET="<script>/* v3: live target for Ryze / Jayce (real base stats + their items); every other target is unchanged */(function(){if(typeof target!=='function')return;const _t=target;window.target=target=function(kind,c){if(kind==='__live'&&window.__V3T){const t=window.__V3T;return {kind:'__live',hp:t.hp,mr:t.mr,ar:t.ar,bh:t.bh}}return _t(kind,c)}})();</script>"
def book(name,s):
    d=_data()
    if name=='panth': s=panth_live_patch(s)
    s=rep(s,'<!-- MATCHUPS -->',SECTION+'<!-- MATCHUPS -->',tag='v3-'+name)
    v3d={'IT':d['IT'],'CH':d['CH'],'RU':d['RU'],'KNOWN':d['KNOWN'],'dd':d['dd']}
    css=open(os.path.join(HERE,'book_v3.css'),encoding='utf-8').read()
    js=open(os.path.join(HERE,'book_v3.js'),encoding='utf-8').read()
    i=s.rfind('</body>')
    inj='<style id="v3css">'+css+'</style>'+(RJ_TARGET if name!='panth' else '')+'<script>window.V3D='+_js(v3d)+';</script><script>'+js+'</script>'
    return s[:i]+inj+s[i:]
def shell(s):
    d=_data()
    seed={'games':d['SEED'],'known':d['KNOWN'],'at':d['seedAt']}
    i=s.rfind('</body>')
    inj='<style id="v3shell">'+open(os.path.join(HERE,'shell_v3.css'),encoding='utf-8').read()+'</style><script>window.V3SEED='+_js(seed)+';</script><script>'+open(os.path.join(HERE,'shell_v3.js'),encoding='utf-8').read()+'</script>'
    return s[:i]+inj+s[i:]

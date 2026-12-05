"""Embed official rune and shard icons in the Rune Lab pages.

Keystones, minor runes and tree crests come from Data Dragon 16.23.1
(runesReforged.json, images at https://ddragon.leagueoflegends.com/cdn/img/<icon>).
Stat shards are not in Data Dragon; they come from CommunityDragon
(https://raw.communitydragon.org/latest/game/assets/perks/statmods/...).
Each icon is resized to 64px WebP and stored as a data URI so the single
HTML file still works offline.

window.RI lives once in the shell. Each book reads parent.RI when it runs
inside the hub iframe (the packed BLOBS stay slim). The copies written to
src/books/ also embed RI so the verify suites, which open those files
directly, still render icons.
"""
import json,os
from core import rep

HERE=os.path.dirname(__file__)
URIS=os.path.join(HERE,'..','data','rune_icons','uris.json')

def _uris():
    return json.load(open(URIS,encoding='utf-8'))

def _js(o):
    return json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')

RIC=r"function ric(name,fb){const u=(window.RI||{})[name];return u?`<img class=\"ric\" alt=\"\" draggable=\"false\" src=\"${u}\">`:(fb||'');}"

CSS=r'''
/* official rune / shard icons (data URIs in window.RI) */
.rnode .orb,.snode .orb,.crest .cr,.crestR .cr{
  border-radius:50%!important;overflow:hidden;padding:0;
  font-size:0!important;color:transparent!important;line-height:0;
  display:grid;place-items:center;
}
.rnode .orb img.ric,.snode .orb img.ric,.crest .cr img.ric,.crestR .cr img.ric{
  width:100%;height:100%;object-fit:contain;display:block;
  border-radius:50%!important;pointer-events:none;max-width:none;
}
.rnode .orb,.snode .orb{filter:grayscale(1) brightness(.62);background:#080808!important;}
.rnode.on .orb,.snode.on .orb{filter:none;background:#080808!important;color:transparent!important;}
.rnode.big .orb{width:48px;height:48px;}
.crest .cr,.crestR .cr{background:#060606!important;border-radius:50%!important;}
html.v2light .rnode .orb img.ric,html.v2light .snode .orb img.ric,html.v2light .crest .cr img.ric,html.v2light .crestR .cr img.ric,
html.v2light-img .rnode .orb img.ric,html.v2light-img .snode .orb img.ric,html.v2light-img .crest .cr img.ric,html.v2light-img .crestR .cr img.ric{
  filter:invert(1) hue-rotate(180deg);
}
'''

HUB_STUB=';try{window.RI=window.RI||(parent&&parent.RI)||{}}catch(e){window.RI=window.RI||{}}'

# ryze + jayce share this block
RJ_CREST="let h=`<div class=\"crestR\" style=\"--tc:${T.c}\"><span class=\"cr\">${name[0]}</span><div><small>${primary?'Primary':'Secondary'}</small><b>${name}</b></div></div><div class=\"rrows\" style=\"--tc:${T.c}\"><span class=\"rail\"></span>`;"
RJ_CREST_NEW="let h=`<div class=\"crestR\" style=\"--tc:${T.c}\"><span class=\"cr\">${ric(name,name[0])}</span><div><small>${primary?'Primary':'Secondary'}</small><b>${name}</b></div></div><div class=\"rrows\" style=\"--tc:${T.c}\"><span class=\"rail\"></span>`;"
RJ_NODE="const node=(n,big)=>`<div class=\"rnode${big?' big':''}${on(n)?' on':''}\"><span class=\"orb\">${abbr(n)}</span><span class=\"nm\">${esc(n)}</span></div>`;"
RJ_NODE_NEW="const node=(n,big)=>`<div class=\"rnode${big?' big':''}${on(n)?' on':''}\"><span class=\"orb\">${ric(n,abbr(n))}</span><span class=\"nm\">${esc(n)}</span></div>`;"
RJ_SHARD="const shards=SHROWS.map((row,i)=>`<div class=\"rrowc sh\">${row.map(([id,n,v])=>`<div class=\"snode${sh[i]===id?' on':''}\" style=\"--sc:${SHCOL[i]}\"><span class=\"orb\">${abbr(n)}</span><span class=\"nm\">${n} ${v}</span></div>`).join('')}</div>`).join('');"
RJ_SHARD_NEW="const shards=SHROWS.map((row,i)=>`<div class=\"rrowc sh\">${row.map(([id,n,v])=>`<div class=\"snode${sh[i]===id?' on':''}\" style=\"--sc:${SHCOL[i]}\"><span class=\"orb\">${ric(id,abbr(n))}</span><span class=\"nm\">${n} ${v}</span></div>`).join('')}</div>`).join('');"

P_AB="const ab=r=>r.replace(':','').split(/\\s+/).map(w=>w[0]).join('').slice(0,2);"
P_NODE="function node(name,on,col,big,delta){\n  return `<div class=\"rnode ${on?'on':''} ${big?'big':''}\" style=\"--tc:${col}\"><span class=\"orb\">${ab(name)}</span><span class=\"nm\">${name}</span>${!on&&delta!=null?`<span class=\"dl\">${Math.abs(delta)<1?'tie':(delta>0?'+':'')+delta+'%'}</span>`:''}</div>`}"
P_NODE_NEW="function node(name,on,col,big,delta){\n  return `<div class=\"rnode ${on?'on':''} ${big?'big':''}\" style=\"--tc:${col}\"><span class=\"orb\">${ric(name,ab(name))}</span><span class=\"nm\">${name}</span>${!on&&delta!=null?`<span class=\"dl\">${Math.abs(delta)<1?'tie':(delta>0?'+':'')+delta+'%'}</span>`:''}</div>`}"
P_CREST="const crest=(t,role)=>`<div class=\"crest\" style=\"--tc:${TREES_C[t].c}\"><span class=\"cr\">${t[0]}</span><div><b>${t}</b><small>${role}</small></div></div>`;"
P_CREST_NEW="const crest=(t,role)=>`<div class=\"crest\" style=\"--tc:${TREES_C[t].c}\"><span class=\"cr\">${ric(t,t[0])}</span><div><b>${t}</b><small>${role}</small></div></div>`;"
P_SHARD='${SHARD_C.map((row,i)=>`<div class="rrowc sh">${row.map(([k,g,l,c])=>`<div class="snode ${o.sh[i]===k?\'on\':\'\'}" style="--sc:${c}" title="${l}"><span class="orb">${g}</span><span class="nm">${l}</span></div>`).join(\'\')}</div>`).join(\'\')}'
P_SHARD_NEW='${SHARD_C.map((row,i)=>`<div class="rrowc sh">${row.map(([k,g,l,c])=>`<div class="snode ${o.sh[i]===k?\'on\':\'\'}" style="--sc:${c}" title="${l}"><span class="orb">${ric(k,g)}</span><span class="nm">${l}</span></div>`).join(\'\')}</div>`).join(\'\')}'

def _stub_hub(name,s):
    old=f'<script>window.__HUB="{name}"</script>'
    new=f'<script>window.__HUB="{name}"{HUB_STUB}</script>'
    return rep(s,old,new,tag='ri-hub-'+name)

def book(name,s,embed=False):
    s=_stub_hub(name,s)
    if name in ('ryze','jayce'):
        s=rep(s,'function runeTree(name,picks,primary){',RIC+'\nfunction runeTree(name,picks,primary){',tag='ri-fn-'+name)
        s=rep(s,RJ_CREST,RJ_CREST_NEW,tag='ri-crest-'+name)
        s=rep(s,RJ_NODE,RJ_NODE_NEW,tag='ri-node-'+name)
        s=rep(s,RJ_SHARD,RJ_SHARD_NEW,tag='ri-shard-'+name)
    elif name=='panth':
        s=rep(s,P_AB,RIC+'\n'+P_AB,tag='ri-fn-panth')
        s=rep(s,P_NODE,P_NODE_NEW,tag='ri-node-panth')
        s=rep(s,P_CREST,P_CREST_NEW,tag='ri-crest-panth')
        s=rep(s,P_SHARD,P_SHARD_NEW,tag='ri-shard-panth')
    else:
        raise AssertionError(f'unknown book {name}')
    i=s.rfind('</body>')
    if i<0: raise AssertionError(f'[{name}] no </body>')
    s=s[:i]+'<style id="runeicons">'+CSS+'</style>'+s[i:]
    if embed:
        s=inject_ri(s)
    return s

def inject_ri(s):
    if 'window.RI=' in s and 'data:image/' in s:
        return s
    tag='<script>window.RI='+_js(_uris())+';</script>'
    # put it before the hub stub so window.RI is set, then the stub keeps it
    needle='<script>window.__HUB='
    i=s.find(needle)
    if i<0: raise AssertionError('missing hub script for RI inject')
    return s[:i]+tag+s[i:]

def shell(s):
    tag='<script>window.RI='+_js(_uris())+';</script>'
    i=s.find('</head>')
    if i<0: raise AssertionError('shell missing </head>')
    return s[:i]+tag+s[i:]

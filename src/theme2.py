"""v2.1 theme: true-black aerospace dark (default) + optional light (inverted) mode, telemetry UI injection."""
import re,colorsys,json,os
from core import rep,rrep
from theme import strip_fonts,refont,FONT_LINK,SANS,MONO
HERE=os.path.dirname(__file__)
ACC='#5b9dff';HOT='#ff5c35'
def clamp(x,a,b): return max(a,min(b,x))
CHAMP={'e5132b','c40f24','ff6b4a','ffb347','4cc3ff','7f8cff','9fe7ff','ffd23f','ffe58a','e0a800','f5b800','2a8fd6','1f6fff','f5001a'}
GOLD={'c8aa6e':('#f2f3f5','#3a3e44'),'cdbe91':('#f2f3f5','#3a3e44'),'e2c98a':('#ffffff','#f2f3f5'),'785a28':('#a1a5ab','#2b2f35'),'463714':('#8d9198','#1e2125'),'f0e6d2':('#ffffff','#f2f3f5')}
CHAMP_RGB={(229,19,43),(76,195,255),(255,210,63),(31,111,255),(245,184,0),(196,15,36)}
GOLD_RGB={(200,170,110),(120,90,40),(70,55,20),(205,190,145)}
def map_rgb(r,g,b,alpha=None):
    h,l,s=colorsys.rgb_to_hls(r/255,g/255,b/255);sat=(max(r,g,b)-min(r,g,b))/255
    if alpha is not None:
        if sat<.2:
            if l>.5: return (255,255,255,round(min(alpha,.10),3))
            return (0,0,0,round(alpha,3))
        nl=clamp(l,.55,.66);rr,gg,bb=colorsys.hls_to_rgb(h,nl,min(s,.85))
        return (round(rr*255),round(gg*255),round(bb*255),round(min(alpha*.6,.14),3))
    if sat<.16:
        if l<.14: nl=l*.38
        elif l<.3: nl=.053+(l-.14)*.75
        else: nl=l
        v=round(nl*255);return (v,v,v,None)
    nl=clamp(l,.52,.68);rr,gg,bb=colorsys.hls_to_rgb(h,nl,min(.85,s))
    return (round(rr*255),round(gg*255),round(bb*255),None)
def _is_text_ctx(m):
    pre=m.string[max(0,m.start()-14):m.start()].lower()
    return bool(re.search(r'(^|[^-\w])color:\s*$',pre))
def hexc(m):
    x=m.group(0)[1:].lower()
    if x in CHAMP: return ACC
    if x in GOLD: return GOLD[x][0] if _is_text_ctx(m) else GOLD[x][1]
    if len(x)==3:
        if x not in ('fff','000','888'): return m.group(0)
        x=''.join(c*2 for c in x)
    r,g,b=int(x[0:2],16),int(x[2:4],16),int(x[4:6],16)
    R,G,B,_=map_rgb(r,g,b);return '#%02x%02x%02x'%(R,G,B)
def rgbac(m):
    r,g,b=int(m.group(1)),int(m.group(2)),int(m.group(3));a=float(m.group(4))
    if (r,g,b) in CHAMP_RGB: return f'rgba(91,157,255,{round(min(a*.5,.08),3)})'
    if (r,g,b) in GOLD_RGB: return f'rgba(255,255,255,{round(min(a*.4,.06),3)})'
    R,G,B,A=map_rgb(r,g,b,a);return f'rgba({R},{G},{B},{A})'
def hex8(m):
    x=m.group(0)[1:];r,g,b,a=int(x[0:2],16),int(x[2:4],16),int(x[4:6],16),int(x[6:8],16)/255
    R,G,B,A=map_rgb(r,g,b,a);return f'rgba({R},{G},{B},{A})'
def recolor(s):
    s=refont(s)
    s=re.sub(r'(?<=[^\w&])#[0-9a-fA-F]{8}(?![\w-])',hex8,s)
    s=re.sub(r'(?<=[^\w&])#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![\w-])',hexc,s)
    s=re.sub(r'rgba\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*([\d.]+)\s*\)',rgbac,s)
    s=s.replace('color-scheme:light','color-scheme:dark')
    return s
VARS=f'''
:root,html,body{{
 --acc:{ACC}!important;--acc2:{HOT}!important;--acc3:{ACC}!important;--red:{ACC}!important;--hot:{ACC}!important;
 --glow:rgba(91,157,255,.22)!important;--redsoft:rgba(91,157,255,.08)!important;--plasma:{HOT}!important;
 --gold:#f2f3f5!important;--gold2:#8d9198!important;--gold3:#24272c!important;--goldhi:#ffffff!important;
 --bg:#000000!important;--stage:#000000!important;--panel:#070809!important;--panel2:#0c0d0f!important;--panel-2:#0c0d0f!important;
 --line:#16181b!important;--line2:#24272c!important;--line-2:#24272c!important;
 --ink:#f2f3f5!important;--muted:#9a9ea5!important;--dim:#6c7077!important;--silver:#c9ccd1!important;
 --good:#3ddc97!important;--warn:#ffb347!important;--bad:#ff5c5c!important;
 --bronze:{ACC}!important;--bronze-soft:rgba(91,157,255,.10)!important;--sky:#8d9198!important;--sky-soft:rgba(255,255,255,.05)!important;
 --xA:{ACC}!important;--xP:#070809!important;--xP2:#0c0d0f!important;--xL:#16181b!important;--xL2:#24272c!important;--xG:rgba(91,157,255,.22)!important;
 --cA:{ACC}!important;--cP:#070809!important;--cP2:#0c0d0f!important;--cL:#16181b!important;--cL2:#24272c!important;--cI:#f2f3f5!important;--cM:#9a9ea5!important;
 --mA:{ACC}!important;--mG:rgba(91,157,255,.22)!important;--mL:#24272c!important;
 --f-display:{SANS}!important;--f-body:{SANS}!important;--f-num:{SANS}!important;--f-mono:{MONO}!important;
 color-scheme:dark;
}}
'''
COMMON_CSS=r'''
html,body{background:#000!important;background-image:none!important;color:var(--ink);font-family:var(--f-body)!important;font-feature-settings:"ss01","cv11";-webkit-font-smoothing:antialiased;font-size:15.5px}
*,*::before,*::after{text-shadow:none!important;box-shadow:none!important}
body::before,body::after{display:none!important}
*{border-radius:0!important}
.bi.cp,.bi.cp img,img.round,.av,.avatar,.dot,.live i,.bd-status i,.gauge,.ring,.v2leg i.ring{border-radius:50%!important}
::-webkit-scrollbar{width:10px;height:10px}::-webkit-scrollbar-track{background:#000}::-webkit-scrollbar-thumb{background:#1e2125;border:3px solid #000}::-webkit-scrollbar-thumb:hover{background:#2b2f35}
h1,h2,h3,h4,.h1,.h2{font-family:var(--f-display)!important;font-weight:400!important;letter-spacing:-.025em!important;text-transform:none!important;color:var(--ink)!important}
h2{font-size:clamp(32px,2.7vw,46px)!important;line-height:1.05!important;font-weight:300!important;letter-spacing:-.035em!important}
h3{font-size:19px!important;font-weight:500!important;letter-spacing:-.01em!important}
b,strong{font-weight:600}
.sub,p.sub{color:var(--muted)!important;font-size:16px!important;line-height:1.6!important;max-width:88ch}
.note{color:var(--muted)!important}
.tag,.eyebrow,.k,.grp,th,.khead span,.kfoot span,small.lbl,.v2-eyebrow{font-family:var(--f-mono)!important;text-transform:uppercase!important;letter-spacing:.14em!important;font-weight:500!important}
.tag,.eyebrow,.v2-eyebrow{display:inline-flex;align-items:center;gap:10px;color:#9a9ea5!important;background:none!important;border:0!important;padding:0!important;font-size:10.5px!important}
.tag::before,.eyebrow::before,.v2-eyebrow::before{content:"";width:6px;height:6px;background:#5b9dff;display:inline-block;flex:none}
h2::after{content:"";display:block;width:18px;height:2px;background:#ff5c35;margin-top:14px}
html body .panel,html body .card,html body .slot,html body .rule,html body .hs,html body .step,html body .tile,html body .box,html body .cs-wrap{background:#050607!important;background-image:none!important;border:1px solid var(--line)!important}
table{border-collapse:collapse}
th{font-size:10px!important;color:#7d8187!important;background:transparent!important;border-bottom:1px solid var(--line2)!important}
td{border-bottom:1px solid var(--line)!important}
tbody tr:hover td{background:rgba(255,255,255,.025)}
td.n,th.n,.n{font-variant-numeric:tabular-nums}
button,.btn,.chip,.seg button{font-family:var(--f-body)!important}
.seg{background:#050607!important;border:1px solid #24272c!important;padding:0!important;gap:0}
.seg button{background:transparent!important;color:#9a9ea5!important;border:0!important;font-weight:500!important;text-transform:none!important;letter-spacing:0!important;transition:color .2s,background .2s}
.seg button:hover{color:#f2f3f5!important}
.seg button[aria-pressed="true"]{background:#f2f3f5!important;color:#000!important}
.chip{background:#0c0d0f!important;border:1px solid #1e2125!important;color:#e6e8eb!important;transition:border-color .2s}
.chip:hover{border-color:#3a3e44!important}
.chip[aria-pressed="true"]{background:#f2f3f5!important;color:#000!important;border-color:#f2f3f5!important}
.chip[aria-pressed="true"] small{color:rgba(0,0,0,.6)!important}
.btn{background:#f2f3f5!important;color:#000!important;border:0!important;text-transform:none!important;letter-spacing:0!important;font-weight:500!important}
.btn.ghost,.btn.alt{background:#111316!important;color:#f2f3f5!important;border:1px solid #24272c!important}
input[type=range]{accent-color:#f2f3f5}
select,input[type=text],input:not([type]){background:#050607!important;color:#f2f3f5!important;border:1px solid var(--line2)!important}
::selection{background:rgba(91,157,255,.35)}
.good{color:var(--good)!important}.bad{color:var(--bad)!important}.warn{color:var(--warn)!important}
@media (prefers-reduced-motion:no-preference){section.tab:not([hidden]){animation:v2in .5s cubic-bezier(.2,.7,.2,1) both}}
@keyframes v2in{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
@media (min-width:1200px){.wrap{max-width:min(1780px,100%)!important}}
/* sidebar nav */
#tabs .navbrand b{font:400 22px/1.05 var(--f-display)!important;letter-spacing:-.03em!important;color:#f7f8f9!important;text-transform:none!important}
#tabs .navbrand small{font:500 9.5px var(--f-mono)!important;letter-spacing:.2em!important;color:#7d8187!important}
#tabs button[role=tab]{font:500 12px/1 var(--f-mono)!important;letter-spacing:.12em!important;text-transform:uppercase!important;color:#8d9198!important;transition:color .2s,background .2s}
#tabs button[role=tab]:hover{color:#f2f3f5!important}
html body nav button[role=tab][aria-selected="true"],html body nav.tabs button[aria-selected="true"]{color:#ffffff!important;background:linear-gradient(90deg,rgba(91,157,255,.16),rgba(91,157,255,0) 80%)!important;border-left:2px solid #5b9dff!important}
html body nav button[role=tab][aria-selected="true"] *{color:#ffffff!important}
html body nav .ind{display:none!important}
#tabs .grp{color:#4d5157!important;font-size:9.5px!important;letter-spacing:.24em!important}
/* v2 data tab */
.v2-head{margin-bottom:24px}
.v2-lane{margin:28px 0 36px}
.v2-kpis{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));border-top:1px solid #f2f3f5;border-bottom:1px solid var(--line);margin-bottom:16px}
.v2-kpis .kpi{padding:16px 16px 18px 0}
.v2-kpis .kpi span{display:block;font-family:var(--f-mono);font-size:10px;letter-spacing:.14em;text-transform:uppercase;color:var(--muted)}
.v2-kpis .kpi b{display:block;font-size:34px;font-weight:300;letter-spacing:-.03em;margin-top:6px;font-variant-numeric:tabular-nums}
.v2-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
.v2-t{padding:18px 18px 10px!important}
.v2-t h3{font-size:15px!important;margin:0 0 10px!important}
.v2-t table{width:100%;font-size:13px}
.v2-t td,.v2-t th{padding:7px 6px 7px 0;text-align:left}
.v2-t td.n,.v2-t th.n{text-align:right}
em.thin{font-style:normal;font-family:var(--f-mono);font-size:9.5px;letter-spacing:.08em;text-transform:uppercase;color:#ffb347;margin-left:4px}
.v2-assume{padding:24px 28px!important}
.v2-assume ul{margin:12px 0 0;padding-left:18px;columns:2;column-gap:40px}
.v2-assume li{margin:0 0 10px;line-height:1.55;color:#c9ccd1;break-inside:avoid}
.v2core{width:100%;font-size:12.5px}.v2core td{padding:7px 0;color:#c9ccd1}.v2core td.n{text-align:right;padding-left:12px;color:#f2f3f5}
@media (max-width:1100px){.v2-grid{grid-template-columns:1fr 1fr}.v2-kpis{grid-template-columns:repeat(3,1fr)}.v2-assume ul{columns:1}}
/* command palette */
.kpal{background:rgba(0,0,0,.7)!important;backdrop-filter:blur(8px)!important}
.kbox{background:#07080a!important;border:1px solid #2b2f35!important}
.kin input,#pin{background:transparent!important;color:#f7f8f9!important;font:300 22px var(--f-display)!important;letter-spacing:-.02em}
.kit[aria-selected="true"],.krow[aria-selected="true"]{background:#f2f3f5!important;color:#000!important}
/* light mode (optional, off by default): invert the true-black theme, re-invert pictures */
html.v2light{filter:invert(1) hue-rotate(180deg);background:#000}
html.v2light img,html.v2light .v2-splash,html.v2light video,html.v2light-img img,html.v2light-img .v2-splash,html.v2light-img video{filter:invert(1) hue-rotate(180deg)}
html.v2light .v2-splash,html.v2light-img .v2-splash{filter:invert(1) hue-rotate(180deg) saturate(.55) brightness(.82)}
'''
SHELL_CSS=r'''
:root,html,body{--ac:#5b9dff!important;--bar:#000!important;--bg:#000!important;--line:#16181b!important;--line2:#24272c!important;--ink:#f2f3f5!important;--muted:#9a9ea5!important;--good:#3ddc97!important;--warn:#ffb347!important;--tough:#ff8a5c!important;--bad:#ff5c5c!important;--f:"Inter Tight","Helvetica Neue",Arial,sans-serif!important;--m:"Geist Mono",ui-monospace,Menlo,monospace!important}
.top{background:rgba(0,0,0,.86)!important;backdrop-filter:blur(10px);background-image:none!important;border-bottom:1px solid #16181b!important;height:60px!important}
.top::after{display:none!important}
.brand .mark{display:none!important}
.brand::before{content:"";width:10px;height:10px;background:#f2f3f5;display:block;flex:none}
.brand b{font:500 15px/1.1 var(--f)!important;letter-spacing:-.01em!important;text-transform:none!important;color:#f7f8f9!important}
.brand small{font:500 9.5px var(--m)!important;letter-spacing:.16em!important;color:#7d8187!important;text-transform:uppercase}
.ch{border:0!important;background:transparent!important;color:#8d9198!important;height:60px!important;padding:0 14px!important;font:500 14px var(--f)!important;transition:color .2s}
.ch:hover{color:#f2f3f5!important}
.ch small{font:500 9.5px var(--m)!important;letter-spacing:.14em!important;text-transform:uppercase;color:#5d6066!important}
.ch[aria-pressed="true"]{color:#f7f8f9!important;background:transparent!important;box-shadow:inset 0 -2px 0 #f2f3f5!important}
.ch[aria-pressed="true"] small{color:#5b9dff!important}
.ch .ld{background:linear-gradient(90deg,transparent,#5b9dff,transparent)!important}
.views{border:1px solid #24272c!important;background:#050607!important;padding:0!important;gap:0}
.views button{border:0!important;background:transparent!important;color:#8d9198!important;font:500 11px var(--m)!important;letter-spacing:.12em!important;text-transform:uppercase!important;padding:0 16px!important;height:32px!important}
.views button[aria-pressed="true"]{background:#f2f3f5!important;color:#000!important}
.find,.live{background:#050607!important;border:1px solid #24272c!important;color:#c9ccd1!important}
.find kbd,.ch kbd{border-color:#2b2f35!important;color:#8d9198!important;background:#0c0d0f!important}
.sync{color:#8d9198!important}
.board{background:#000!important;background-image:none!important}
.board section,.bd-head,.bd-strip,.bd-slot,.bd-card,.bd-quick,.bd-key,.bd-empty{background:#050607!important;background-image:none!important;border-color:#16181b!important}
.bd-key{border-left:2px solid #5b9dff!important;color:#c9ccd1!important}
.bd-btn,.bd-card .bc-go{background:#f2f3f5!important;background-image:none!important;color:#000!important;border:0!important}
.bd-lanes{border:1px solid #24272c!important;background:#050607!important;padding:0}
.bd-lanes button{color:#8d9198!important;border:0!important}
.bd-lanes button[aria-pressed="true"]{color:#000!important;background:#f2f3f5!important}
.bd-empty b{font:300 30px/1.1 var(--f)!important;letter-spacing:-.03em!important;text-transform:none!important;color:#f7f8f9!important}
.bd-foot span{font-family:var(--m)!important;font-size:10px!important;letter-spacing:.12em;text-transform:uppercase;color:#6c7077!important}
.stage{background:#000!important}
.kbox{background:#07080a!important;border:1px solid #2b2f35!important}
.kpal{background:rgba(0,0,0,.72)!important;backdrop-filter:blur(8px)}
.v2tb{background:#050607;border:1px solid #24272c;color:#c9ccd1;font:500 10.5px/1 var(--m);letter-spacing:.14em;text-transform:uppercase;height:34px;padding:0 12px;cursor:pointer;display:inline-flex;align-items:center;gap:8px}
.v2tb:hover{color:#fff;border-color:#3a3e44}
.v2tb i{width:10px;height:10px;border:1px solid currentColor;background:linear-gradient(90deg,currentColor 50%,transparent 50%);border-radius:50%!important}
html.v2light{filter:invert(1) hue-rotate(180deg);background:#000}
html.v2light img,html.v2light .v2-splash{filter:invert(1) hue-rotate(180deg)}
'''
def book_extras(name,snap,ic):
    css=open(os.path.join(HERE,'ui','tele.css')).read()
    ad=open(os.path.join(HERE,'ui','adapters.js')).read()
    pa=ad.split('/*__RJ__*/')[0].replace('/*__PANTH__*/','')
    rj=ad.split('/*__RJ__*/')[1]
    adapter=pa if name=='panth' else rj.replace("'__ID__'",f"'{name}'")
    lanes={'panth':{'top':'pantheon_top','mid':'pantheon_middle','sup':'pantheon_support'},'ryze':{'mid':'ryze_middle','top':'ryze_top'},'jayce':{'top':'jayce_top','mid':'jayce_middle'}}[name]
    sn={l:snap[k] for l,k in lanes.items()}
    extra=f"Object.assign(window.V2A||{{}},{{snap:{json.dumps(sn,ensure_ascii=False)},perk:{json.dumps(ic['perks'],ensure_ascii=False)},item:{json.dumps(ic['items'],ensure_ascii=False)},champEx:{json.dumps(ic['champEx'],ensure_ascii=False)}}});"
    js=open(os.path.join(HERE,'ui','tele.js')).read()
    return css,'<script>try{'+adapter+extra+'}catch(e){console.error("v2 adapter",e)}</script><script>'+js+'</script>'
SECTION='<section class="tab" id="v2tele" data-name="Overview" data-group="Play" hidden></section>\n\n'
def book(name,s,snap,ic):
    s=strip_fonts(s);s=recolor(s)
    s=rep(s,'</head>',FONT_LINK+'</head>',tag='t2-'+name)
    s=rep(s,'<!-- MATCHUPS -->',SECTION+'<!-- MATCHUPS -->',tag='t2-'+name)
    css,js=book_extras(name,snap,ic)
    i=s.rfind('</body>')
    s=s[:i]+'<style id="v2theme">'+VARS+COMMON_CSS+css+'</style>'+js+s[i:]
    return s
SHELL_JS=r'''<script>(function(){
const KEY='v2theme';let mode='dark';try{mode=localStorage.getItem(KEY)==='light'?'light':'dark'}catch(e){}
const btn=document.createElement('button');btn.type='button';btn.className='v2tb';btn.id='v2themeBtn';btn.title='Light / dark (L)';
const find=document.getElementById('find');if(find)find.parentNode.insertBefore(btn,find);
function frames(){return [...document.querySelectorAll('iframe')]}
function send(f){try{f.contentWindow.postMessage({v2theme:mode},'*')}catch(e){}}
function apply(){document.documentElement.classList.toggle('v2light',mode==='light');btn.innerHTML='<i></i>'+(mode==='light'?'Light':'Dark');frames().forEach(send)}
function toggle(){mode=mode==='light'?'dark':'light';try{localStorage.setItem(KEY,mode)}catch(e){}apply()}
btn.onclick=toggle;apply();
addEventListener('message',e=>{const d=e.data||{};if(d.v2==='theme-ask'&&e.source){try{e.source.postMessage({v2theme:mode},'*')}catch(err){}}else if(d.v2==='theme-toggle')toggle()});
new MutationObserver(()=>frames().forEach(f=>{if(!f.dataset.v2t){f.dataset.v2t=1;f.addEventListener('load',()=>send(f))}})).observe(document.body,{childList:true,subtree:true});
addEventListener('keydown',e=>{if(e.ctrlKey||e.metaKey||e.altKey)return;const t=e.target;if(t&&(t.isContentEditable||/^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName)))return;if(e.key==='l'||e.key==='L'){toggle();e.preventDefault()}});
/* champion splash behind the draft head */
const SPL={panth:'Pantheon_0',ryze:'Ryze_0',jayce:'Jayce_0'};
function champ(){const b=document.querySelector('#champs [aria-pressed="true"]');return b?b.dataset.id:null}
function upd(){const c=champ();if(c&&document.body.dataset.v2c!==c){document.body.dataset.v2c=c;document.documentElement.style.setProperty('--v2splash',`url("https://ddragon.leagueoflegends.com/cdn/img/champion/splash/${SPL[c]||'Pantheon_0'}.jpg")`)}}
new MutationObserver(upd).observe(document.body,{attributes:true,subtree:true,attributeFilter:['aria-pressed']});upd();
})();</script>'''
def shell(s):
    s=rep(s,"<span>Win rates: Diamond+ (lolalytics), patch 26.23 · Bars: the lab's simulator for each build.</span>","<span>Win rates: lolalytics Emerald+, patch 26.23, pulled Dec 2 · Bars: the lab's simulator for each build</span>",tag='shell')
    s=rep(s,"||'Diamond+ win rate, patch 26.23.'","||'Emerald+ win rate, patch 26.23.'",tag='shell')
    m=re.search(r'const BLOBS=\{.*?\};',s,re.S)
    head,blob,tail=s[:m.start()],s[m.start():m.end()],s[m.end():]
    head=strip_fonts(recolor(head));tail=recolor(tail)
    s=head+blob+tail
    s=rep(s,'</head>',FONT_LINK+'</head>',tag='t2-shell')
    i=s.rfind('</body>')
    s=s[:i]+'<style id="v2theme">'+SHELL_CSS+open(os.path.join(HERE,'ui','shell.css')).read()+'</style>'+SHELL_JS+s[i:]
    return s

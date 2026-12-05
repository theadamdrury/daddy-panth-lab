import re,colorsys
from core import rep,rrep
FONT_LINK='<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@300;400;500;600&family=Geist+Mono:wght@400;500&display=swap">'
SANS='"Inter Tight","Helvetica Neue",Helvetica,"Segoe UI",Arial,system-ui,sans-serif'
MONO='"Geist Mono",ui-monospace,"SFMono-Regular",Menlo,Consolas,monospace'
ACC='#0055ff'
def clamp(x,a,b): return max(a,min(b,x))
def map_rgb(r,g,b,alpha=None):
    h,l,s=colorsys.rgb_to_hls(r/255,g/255,b/255)
    sat=(max(r,g,b)-min(r,g,b))/255
    if alpha is not None:
        if sat<.2:
            if l>.5:  # white overlay on dark -> black overlay on light
                return (0,0,0,round(min(alpha*0.4,.05) if alpha<.3 else alpha*.5,3))
            return (0,0,0,round(min(alpha*.06,.025),3))  # dark overlays/scrims become near-invisible on light
        # saturated translucent (glows/tints): keep hue, softer
        nl=clamp(l,.35,.55); rr,gg,bb=colorsys.hls_to_rgb(h,nl,min(s,.9))
        return (round(rr*255),round(gg*255),round(bb*255),round(min(alpha*.6,.08),3))
    if sat<.16:
        # neutral: invert lightness into a light palette
        if l<.12: nl=1.0
        elif l<.22: nl=.985-(l-.12)*.25
        elif l<.4: nl=.93-(l-.22)*.6
        elif l<.62: nl=1-l
        elif l<.8: nl=.36-(l-.62)*.9
        else: nl=.04+(1-l)*.5
        v=round(nl*255); return (v,v,v,None)
    nl=clamp(l,.32,.48) if l>.48 or l<.32 else l
    rr,gg,bb=colorsys.hls_to_rgb(h,nl,min(1,s))
    return (round(rr*255),round(gg*255),round(bb*255),None)
CHAMP={'e5132b','c40f24','ff6b4a','ffb347','4cc3ff','7f8cff','9fe7ff','ffd23f','ffe58a','e0a800','f5b800','2a8fd6','1f6fff','f5001a'}
GOLD={'c8aa6e':('#2b2e33','#c9cbce'),'cdbe91':('#2b2e33','#c9cbce'),'e2c98a':('#0a0a0a','#0a0a0a'),'785a28':('#5d6066','#d2d4d7'),'463714':('#5d6066','#e3e4e6'),'f0e6d2':('#0a0a0a','#0a0a0a')}
CHAMP_RGB={(229,19,43),(76,195,255),(255,210,63),(31,111,255),(245,184,0),(196,15,36)}
GOLD_RGB={(200,170,110),(120,90,40),(70,55,20),(205,190,145)}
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
    R,G,B,_=map_rgb(r,g,b)
    return '#%02x%02x%02x'%(R,G,B)
def rgbac(m):
    r,g,b=int(m.group(1)),int(m.group(2)),int(m.group(3)); a=float(m.group(4))
    if (r,g,b) in CHAMP_RGB: return f'rgba(0,85,255,{round(min(a*.5,.07),3)})'
    if (r,g,b) in GOLD_RGB: return f'rgba(0,0,0,{round(min(a*.4,.06),3)})'
    R,G,B,A=map_rgb(r,g,b,a)
    return f'rgba({R},{G},{B},{A})'
def hex8(m):
    x=m.group(0)[1:];r,g,b,a=int(x[0:2],16),int(x[2:4],16),int(x[4:6],16),int(x[6:8],16)/255
    R,G,B,A=map_rgb(r,g,b,a);return f'rgba({R},{G},{B},{A})'
FONTMAP=[('"Barlow Condensed"','"Inter Tight"'),("'Barlow Condensed'","'Inter Tight'"),('"IBM Plex Mono"','"Geist Mono"'),("'IBM Plex Mono'","'Geist Mono'"),
 ('"Bodoni Moda"','"Inter Tight"'),('"Beaufort for LOL"','"Inter Tight"'),('"Cinzel"','"Inter Tight"'),('"Barlow"','"Inter Tight"'),("'Barlow'","'Inter Tight'"),("'Cinzel'","'Inter Tight'"),("'Bodoni Moda'","'Inter Tight'")]
def refont(s):
    for a,b in FONTMAP: s=s.replace(a,b)
    s=re.sub(r'(?<=[\s,:])(Cinzel|Barlow Condensed|Barlow)(?=\s*[,;"}])', '"Inter Tight"', s)
    s=re.sub(r'font-family="([^"]*)"',lambda m:'font-family="'+("Geist Mono, monospace" if 'Mono' in m.group(1) else "Inter Tight, Helvetica Neue, Arial, sans-serif")+'"',s)
    return s
def recolor(s):
    s=refont(s)
    s=re.sub(r'(?<=[^\w&])#[0-9a-fA-F]{8}(?![\w-])',hex8,s)
    s=re.sub(r'(?<=[^\w&])#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![\w-])',hexc,s)
    s=re.sub(r'rgba\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*([\d.]+)\s*\)',rgbac,s)
    return s
VARS=f'''
:root,html,body{{
 --acc:{ACC}!important;--acc2:#ff1a1a!important;--acc3:{ACC}!important;--red:{ACC}!important;--hot:{ACC}!important;
 --glow:rgba(0,85,255,.16)!important;--redsoft:rgba(0,85,255,.06)!important;--plasma:#ff1a1a!important;
 --gold:#0a0a0a!important;--gold2:#6b6e72!important;--gold3:#e0e1e2!important;--goldhi:#0a0a0a!important;
 --bg:#f4f5f6!important;--stage:#f4f5f6!important;--panel:#ffffff!important;--panel2:#f7f8f9!important;--panel-2:#f7f8f9!important;
 --line:#e3e4e6!important;--line2:#d2d4d7!important;--line-2:#d2d4d7!important;
 --ink:#0a0a0a!important;--muted:#5d6066!important;--dim:#8b8e93!important;--silver:#2b2e33!important;
 --good:#0a8f4e!important;--warn:#b56a00!important;--bad:#d81f2a!important;
 --bronze:{ACC}!important;--bronze-soft:rgba(0,85,255,.06)!important;--sky:#5d6066!important;--sky-soft:rgba(0,0,0,.035)!important;
 --f-display:{SANS}!important;--f-body:{SANS}!important;--f-num:{SANS}!important;--f-mono:{MONO}!important;
 color-scheme:light;
}}
'''
COMMON_CSS=r'''
html,body{background:#f4f5f6!important;background-image:none!important;color:var(--ink);font-family:var(--f-body)!important;font-feature-settings:"ss01","cv11";-webkit-font-smoothing:antialiased}
*,*::before,*::after{text-shadow:none!important;box-shadow:none!important;filter:none}
body::before,body::after{display:none!important}
*{border-radius:0!important}
.bi.cp,.bi.cp img,img.round,.av,.avatar,.dot,.live i,.bd-status i,.gauge,.ring{border-radius:50%!important}
h1,h2,h3,h4,.h1,.h2{font-family:var(--f-display)!important;font-weight:500!important;letter-spacing:-.02em!important;text-transform:none!important;color:var(--ink)!important}
h2{font-size:clamp(26px,2.3vw,34px)!important;line-height:1.12!important}
h3{font-size:19px!important;font-weight:500!important;letter-spacing:-.01em!important}
b,strong{font-weight:600}
.sub,p.sub{color:var(--muted)!important;font-size:15px!important;line-height:1.55!important;max-width:80ch}
.note{color:var(--muted)!important}
.tag,.eyebrow,.k,.grp,th,.khead span,.kfoot span,small.lbl,.v2-eyebrow{font-family:var(--f-mono)!important;text-transform:uppercase!important;letter-spacing:.08em!important;font-weight:500!important}
.tag,.eyebrow,.v2-eyebrow{display:inline-flex;align-items:center;gap:8px;color:#0a0a0a!important;background:none!important;border:0!important;padding:0!important;font-size:11px!important}
.tag::before,.eyebrow::before,.v2-eyebrow::before{content:"";width:9px;height:9px;background:#0055ff;display:inline-block;flex:none}
h2::after{content:"";display:block;width:14px;height:2px;background:#ff1a1a;margin-top:12px}
html body .panel,html body .card,html body .slot,html body .rule,html body .hs,html body .step,html body .tile,html body .box,html body .cs-wrap{background:#fff!important;background-image:none!important;border:1px solid var(--line)!important}
table{border-collapse:collapse}
th{font-size:10.5px!important;color:var(--muted)!important;background:transparent!important;border-bottom:1px solid var(--line2)!important}
td{border-bottom:1px solid var(--line)!important}
td.n,th.n,.n{font-variant-numeric:tabular-nums}
button,.btn,.chip,.seg button{font-family:var(--f-body)!important}
.seg{background:#eceef0!important;border:0!important;padding:2px!important;gap:2px}
.seg button{background:transparent!important;color:#3a3d42!important;border:0!important;font-weight:500!important;text-transform:none!important;letter-spacing:0!important}
.seg button[aria-pressed="true"]{background:#0a0a0a!important;color:#fff!important}
.chip{background:#f1f2f4!important;border:1px solid transparent!important;color:#0a0a0a!important}
.chip[aria-pressed="true"]{background:#0a0a0a!important;color:#fff!important}
.chip[aria-pressed="true"] small{color:rgba(255,255,255,.7)!important}
.btn{background:#0a0a0a!important;color:#fff!important;border:0!important;text-transform:none!important;letter-spacing:0!important;font-weight:500!important}
.btn.ghost,.btn.alt{background:#e9ebed!important;color:#0a0a0a!important}
input[type=range]{accent-color:#0a0a0a}
select,input[type=text],input:not([type]){background:#fff!important;color:#0a0a0a!important;border:1px solid var(--line2)!important}
::selection{background:rgba(0,85,255,.18)}
.good{color:var(--good)!important}.bad{color:var(--bad)!important}.warn{color:var(--warn)!important}
@media (prefers-reduced-motion:no-preference){section.tab:not([hidden]){animation:v2in .45s cubic-bezier(.2,.7,.2,1) both}}
@keyframes v2in{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
/* v2 data tab */
.v2-head{margin-bottom:24px}
.v2-lane{margin:28px 0 36px}
.v2-kpis{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));border-top:1px solid #0a0a0a;border-bottom:1px solid var(--line);margin-bottom:16px}
.v2-kpis .kpi{padding:16px 16px 18px 0}
.v2-kpis .kpi span{display:block;font-family:var(--f-mono);font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
.v2-kpis .kpi b{display:block;font-size:30px;font-weight:400;letter-spacing:-.02em;margin-top:6px;font-variant-numeric:tabular-nums}
.v2-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
.v2-t{padding:18px 18px 10px!important}
.v2-t h3{font-size:15px!important;margin:0 0 10px!important}
.v2-t table{width:100%;font-size:13px}
.v2-t td,.v2-t th{padding:7px 6px 7px 0;text-align:left}
.v2-t td.n,.v2-t th.n{text-align:right}
em.thin{font-style:normal;font-family:var(--f-mono);font-size:9.5px;letter-spacing:.06em;text-transform:uppercase;color:#b56a00;margin-left:4px}
.v2-assume{padding:24px 28px!important}
.v2-assume ul{margin:12px 0 0;padding-left:18px;columns:2;column-gap:40px}
.v2-assume li{margin:0 0 10px;line-height:1.5;color:#2b2e33;break-inside:avoid}
@media (max-width:1100px){.v2-grid{grid-template-columns:1fr 1fr}.v2-kpis{grid-template-columns:repeat(3,1fr)}.v2-assume ul{columns:1}}
'''
def strip_fonts(s):
    s=re.sub(r'<link[^>]+fonts\.googleapis\.com/css2[^>]*>','',s)
    s=re.sub(r'<link rel="preconnect"[^>]*>','',s)
    return s
def book(name,s):
    s=strip_fonts(s)
    s=recolor(s)
    s=rep(s,'</head>',FONT_LINK+'</head>',tag='theme-'+name)
    i=s.rfind('</body>')
    s=s[:i]+'<style id="v2theme">'+VARS+COMMON_CSS+BOOK_CSS+'</style>'+s[i:]
    return s
BOOK_CSS=''
SHELL_CSS=r"""
.bd-empty b{font:500 26px/1.15 var(--f)!important;letter-spacing:-.02em!important;text-transform:none!important;color:#0a0a0a!important}
.bd-foot span{font-family:var(--m)!important;font-size:10.5px!important;letter-spacing:.06em;text-transform:uppercase;color:#6b6e72!important}
.bd-head{border-top:1px solid #0a0a0a!important}

:root,html,body{--ac:#0055ff!important;--bar:#ffffff!important;--f:"Inter Tight","Helvetica Neue",Arial,sans-serif!important;--m:"Geist Mono",ui-monospace,Menlo,monospace!important}
.top{background:#fff!important;background-image:none!important;border-bottom:1px solid #e3e4e6!important;height:56px!important}
.top::after{display:none!important}
.brand .mark{display:none!important}
.brand::before{content:"";width:12px;height:12px;background:#0a0a0a;display:block;flex:none}
.brand b{font:500 15px/1.1 var(--f)!important;letter-spacing:-.01em!important;text-transform:none!important;color:#0a0a0a!important}
.brand small{font:500 9.5px var(--m)!important;letter-spacing:.1em!important;color:#6b6e72!important}
.ch{border:0!important;background:transparent!important;color:#5d6066!important;height:56px!important;padding:0 12px!important;font:500 14px var(--f)!important}
.ch small{font:500 9.5px var(--m)!important;letter-spacing:.08em!important;text-transform:uppercase;color:#8b8e93!important}
.ch[aria-pressed="true"]{color:#0a0a0a!important;background:transparent!important;box-shadow:inset 0 -2px 0 #0a0a0a!important}
.ch[aria-pressed="true"] small{color:#0055ff!important}
.ch .ld{background:linear-gradient(90deg,transparent,#0055ff,transparent)!important}
.views{border:0!important;background:#eceef0!important;padding:2px!important;gap:2px}
.views button{border:0!important;background:transparent!important;color:#3a3d42!important;font:500 12px var(--f)!important;letter-spacing:0!important;text-transform:none!important;padding:0 14px!important;height:30px!important}
.views button[aria-pressed="true"]{background:#0a0a0a!important;color:#fff!important}
.find,.live{background:#fff!important;border:1px solid #e3e4e6!important;color:#3a3d42!important}
.find kbd,.ch kbd{border-color:#e3e4e6!important;color:#6b6e72!important;background:#f4f5f6!important}
.board{background:#f4f5f6!important;background-image:none!important}
.board section,.bd-head,.bd-strip,.bd-slot,.bd-card,.bd-quick,.bd-key,.bd-empty{background:#fff!important;background-image:none!important;border-color:#e3e4e6!important}
.bd-key{border-left:2px solid #0055ff!important;color:#2b2e33!important}
.bd-btn,.bd-card .bc-go{background:#0a0a0a!important;background-image:none!important;color:#fff!important;border:0!important}
.bd-lanes{border:0!important;background:#eceef0!important;padding:2px}
.bd-lanes button{color:#3a3d42!important;border:0!important}
.bd-lanes button[aria-pressed="true"]{color:#fff!important;background:#0a0a0a!important}
.stage{background:#f4f5f6!important}
.kbox{background:#fff!important;border:1px solid #d2d4d7!important}
.kpal{background:rgba(244,245,246,.72)!important;backdrop-filter:blur(6px)}
"""
def shell(s):
    s=rep(s,"<span>Win rates: Diamond+ (lolalytics), patch 26.23 · Bars: the lab's simulator for each build.</span>","<span>Win rates: lolalytics Emerald+, patch 26.23, pulled Dec 2 · Bars: the lab's simulator for each build</span>",tag='shell')
    s=rep(s,"||'Diamond+ win rate, patch 26.23.'","||'Emerald+ win rate, patch 26.23.'",tag='shell')
    m=re.search(r'const BLOBS=\{.*?\};',s,re.S)
    head,blob,tail=s[:m.start()],s[m.start():m.end()],s[m.end():]
    head=strip_fonts(recolor(head));tail=recolor(tail)
    s=head+blob+tail
    s=rep(s,'</head>',FONT_LINK+'</head>',tag='theme-shell')
    i=s.rfind('</body>')
    s=s[:i]+'<style id="v2theme">'+VARS+COMMON_CSS+SHELL_CSS+'</style>'+s[i:]
    return s

/* ===== Daddy Panth Lab v3 (shell): game log from Daddy Panth Link + op.gg seed, account filter, live kill line, mission brief, overlay feed ===== */
(function(){
const SEED=window.V3SEED||{games:[],known:[]};
const K='v3:';const ls={get(k,d){try{const v=localStorage.getItem(K+k);return v==null?d:JSON.parse(v)}catch(e){return d}},set(k,v){try{localStorage.setItem(K+k,JSON.stringify(v))}catch(e){}}};
const V3S=window.V3S={link:[],linkInfo:null,filter:ls.get('acct','all'),games:[],accts:[],lastHud:null,hudSent:0,briefKey:'',pop:null,liveLab:null};
const acctKey=a=>a?(a.name+'#'+a.tag):'';
/* merge: Link games (full timeline) win over op.gg seed rows for the same game (same account, start within 5 minutes) */
function merge(){const out=new Map();const link=(V3S.link||[]).filter(g=>g&&g.me&&!g.skip);
  link.forEach(g=>out.set('l'+g.id,g));
  (SEED.games||[]).forEach(s=>{const dup=link.some(g=>(g.acct&&s.acct&&(g.acct.puuid===s.acct.puuid||acctKey(g.acct)===acctKey(s.acct)))&&Math.abs(g.t-s.t)<5*60000);if(!dup)out.set('s'+s.id,s)});
  V3S.games=[...out.values()].sort((a,b)=>b.t-a.t);
  const ak=new Map();(SEED.known||[]).forEach(a=>ak.set(acctKey(a),{name:a.name,tag:a.tag}));((V3S.linkInfo||{}).accts||[]).forEach(a=>{if(a&&a.name)ak.set(acctKey(a),{name:a.name,tag:a.tag,puuid:a.puuid})});V3S.games.forEach(g=>{if(g.acct&&!ak.has(acctKey(g.acct)))ak.set(acctKey(g.acct),{name:g.acct.name,tag:g.acct.tag})});
  V3S.accts=[...ak.values()];
  if(V3S.filter!=='all'&&!V3S.accts.some(a=>acctKey(a)===V3S.filter))V3S.filter='all'}
function push(id){merge();const msg={v3games:{games:V3S.games,accts:V3S.accts,filter:V3S.filter}};Object.entries(H.frames).forEach(([k,f])=>{if(id&&k!==id)return;try{f.contentWindow.postMessage(msg,'*')}catch(e){}})}
/* cached Link games so the coach report works with the Link closed (last 300) */
V3S.link=ls.get('games',[]);
window.__dplGames=d=>{if(!d||!Array.isArray(d.games))return;V3S.link=d.games.filter(g=>g&&!g.skip).sort((a,b)=>b.t-a.t).slice(0,300);V3S.linkInfo=d.link||null;ls.set('games',V3S.link);push()};
let gAsked=0,gSeen=-1;
function pollGames(force){if(typeof liveOk!=='function'||!liveOk())return;const st=LIVE.st||{},v3=st.v3||{};const n=(v3.n||0)+'|'+(v3.at||0)+'|'+((v3.acct||{}).puuid||'');
  if(!force&&n===gSeen&&Date.now()-gAsked<60000)return;if(Date.now()-gAsked<4000)return;gAsked=Date.now();gSeen=n;
  const sc=document.createElement('script');sc.src='http://localhost:52700/games.js?t='+Date.now();sc.charset='utf-8';sc.onload=sc.onerror=()=>sc.remove();document.head.appendChild(sc)}
/* messages from the labs */
addEventListener('message',e=>{const d=e.data||{};
  if(d.v3==='ready'){const id=Object.keys(H.frames).find(k=>H.frames[k].contentWindow===e.source);push(id)}
  else if(d.v3==='filter'){V3S.filter=d.f||'all';ls.set('acct',V3S.filter);push()}
  else if(d.v3==='pop')popOut();
  else if(d.v3==='briefClosed'){if(V3S.prev){const p=V3S.prev;V3S.prev=null;try{if(p.active!==H.active)setActive(p.active,true);goView(p.view)}catch(err){}}}
  else if(d.v3hud){V3S.lastHud=d.v3hud;drawPop();feedLink(d.v3hud);const lab=Object.keys(H.frames).find(k=>H.frames[k].contentWindow===e.source);
    if(d.v3hud.brief){/* the brief lives in the lab: bring that lab up for its 60 seconds, then put the view back */
      try{if(lab&&(curView()!=='lab'||H.active!==lab)){if(!V3S.prev)V3S.prev={view:curView(),active:H.active};if(H.active!==lab)setActive(lab,true);goView('lab')}}catch(err){}}
    else{V3S.kl=Object.assign({},d.v3hud,{at:Date.now(),lab});drawKL()}}});
const curView=()=>document.body.dataset.view||'board';
const goView=v=>{const b=document.querySelector('.views button[data-v="'+v+'"]');if(b&&curView()!==v)b.click()};
/* compact kill line inside the live panel on the right, so it shows in Draft view too */
function drawKL(){const rail=document.getElementById('rail');if(!rail)return;let sec=document.getElementById('v3kl');const k=V3S.kl;
  const fresh=k&&Date.now()-k.at<8000&&typeof inGame==='function'&&inGame();
  if(!fresh){if(sec)sec.remove();return}
  if(!sec){sec=document.createElement('section');sec.id='v3kl';sec.className='rc v3kl'}
  const hd=rail.querySelector('.rh');if(sec.parentNode!==rail||(hd&&sec.previousElementSibling!==hd)){if(hd)hd.after(sec);else rail.prepend(sec)}
  sec.innerHTML=`<div class="rt"><span>Kill line · vs ${esc(k.opp||'')} L${esc(k.olvl||'')}</span><button type="button" class="v3klgo">Open ›</button></div>${(k.rows||[]).map(r=>{const p=r[1]==null?0:r[1],kill=p>=100;return `<div class="v3klr${kill?' kill':''}"><div><span>${esc(r[0])}</span><b>${Math.round(p)}%</b></div><i><u style="width:${Math.min(100,p).toFixed(1)}%"></u></i></div>`}).join('')}${k.note?`<small>${esc(k.note)}</small>`:''}`;
  sec.querySelector('.v3klgo').onclick=()=>{try{if(k.lab&&H.active!==k.lab)setActive(k.lab);goView('lab')}catch(e){}}}
{const rail=document.getElementById('rail');if(rail){let busy=false;new MutationObserver(()=>{if(busy)return;busy=true;try{const k=V3S.kl;const sec=document.getElementById('v3kl');const hd=rail.querySelector('.rh');if(k&&(!sec||sec.parentNode!==rail||(hd&&sec.previousElementSibling!==hd)))drawKL()}finally{busy=false}}).observe(rail,{childList:true})}}
setInterval(drawKL,2000);
/* the click-through overlay on the game is drawn by the Link; send it the lab's numbers at most once a second */
function feedLink(h){if(typeof liveOk!=='function'||!liveOk()||!(LIVE.st&&LIVE.st.v3))return;const now=Date.now();if(now-V3S.hudSent<900&&!h.brief)return;V3S.hudSent=now;
  try{linkCall('hud.js?d='+encodeURIComponent(JSON.stringify({title:h.title,opp:h.opp,olvl:h.olvl,rows:(h.rows||[]).slice(0,5),note:h.note||'',brief:h.brief?1:0})))}catch(e){}}
/* every Link poll */
const _dpl=window.__dpl;window.__dpl=st=>{_dpl(st);try{onState(st)}catch(e){console.error('v3',e)}};
function onState(st){pollGames(false);
  const g=st&&st.game,inG=typeof inGame==='function'&&inGame()&&isSR();
  const lab=inG?CHAMP_LAB[g.me]:null;
  if(inG&&lab&&H.frames[lab]){const me=g.players.find(p=>p.me)||{};const o=gameOpp();const op=o&&g.players.find(p=>!p.ally&&p.c===o.c);
    if(op){V3S.liveLab=lab;try{H.frames[lab].contentWindow.postMessage({v3live:{t:g.time,lane:o.lane,me:{c:g.me,lvl:g.lvl||me.lvl,items:me.items||[]},opp:{c:op.c,lvl:op.lvl,items:op.items||[]},st:g.st||{}}},'*')}catch(e){}}
    /* mission brief: once per game, during the first 75 seconds */
    const key=(st.v3&&st.v3.gameId)||(g.me+'|'+(o&&o.c));if(o&&(g.time||0)<75&&V3S.briefKey!==key&&ls.get('brief',true)){V3S.briefKey=key;try{H.frames[lab].contentWindow.postMessage({v3brief:{lane:o.lane,opp:o.c}},'*')}catch(e){}}}
  else if(V3S.liveLab){try{H.frames[V3S.liveLab].contentWindow.postMessage({v3liveOff:1},'*')}catch(e){}V3S.liveLab=null}
  /* loading screen: brief from champ select's lane opponent */
  if(st&&st.phase==='GameStart'&&H.vs&&H.vs.c){const lab2=CHAMP_LAB[(st.me&&st.me.champ)||'']||H.active;const key='gs|'+H.vs.c+'|'+((st.v3&&st.v3.gameId)||'');if(V3S.briefKey!==key&&H.frames[lab2]&&ls.get('brief',true)){V3S.briefKey=key;try{H.frames[lab2].contentWindow.postMessage({v3brief:{lane:H.vs.lane,opp:H.vs.c}},'*')}catch(e){}}}}
/* pop-out window for a second monitor */
function popOut(){try{if(V3S.pop&&!V3S.pop.closed){V3S.pop.focus();return}V3S.pop=window.open('','dplHud','width=360,height=330');if(!V3S.pop)return;const d=V3S.pop.document;d.open();d.write('<!doctype html><meta charset="utf-8"><title>Daddy Panth · kill line</title><style>body{margin:0;background:#000;color:#c9ccd1;font:400 12px/1.4 "Inter Tight",system-ui,sans-serif;padding:16px 18px}h1{font:500 10px/1 ui-monospace,monospace;letter-spacing:.18em;color:#8d9198;margin:0 0 14px}.r{margin:12px 0}.n{display:flex;justify-content:space-between;align-items:baseline}.n span{font-size:13px;color:#e6e7ea}.n b{font:300 30px/1 "Inter Tight",system-ui;color:#f7f8f9}.k .n b{color:#ff5c35}.b{height:4px;background:#16181b;margin-top:6px;position:relative}.b i{position:absolute;left:0;top:0;bottom:0;background:#5b9dff}.k .b i{background:#ff5c35}small{color:#6c7077;font:400 10.5px ui-monospace,monospace}</style><body><h1>Waiting for the game…</h1></body>');d.close();drawPop()}catch(e){}}
function drawPop(){const w=V3S.pop;if(!w||w.closed||!V3S.lastHud)return;const h=V3S.lastHud;try{w.document.body.innerHTML=`<h1>${esc(h.title||'')}</h1>${(h.rows||[]).map(r=>{const p=r[1];return `<div class="r${p!=null&&p>=100?' k':''}"><div class="n"><span>${esc(r[0])}</span><b>${p==null?'':Math.round(p)+'%'}</b></div>${p==null?'':`<div class="b"><i style="width:${Math.min(100,p)}%"></i></div>`}</div>`}).join('')}<small>${esc(h.note||'')}</small>`}catch(e){}}
/* top-bar switches: the Link's in-game overlay, and the auto mission brief */
const tb=document.getElementById('v2themeBtn');
if(tb){const mk=(id,title)=>{const b=document.createElement('button');b.type='button';b.className='v2tb v3tb';b.id=id;b.title=title;tb.parentNode.insertBefore(b,tb);return b};
  const ob=mk('v3ovBtn','The kill-line overlay the Link draws on top of League (Borderless or Windowed mode)'),bb=mk('v3brBtn','Show the 60-second mission brief when a game loads');
  const draw=()=>{const on=!!(LIVE.st&&LIVE.st.v3&&LIVE.st.v3.hud),has=!!(LIVE.st&&LIVE.st.v3)&&liveOk();ob.hidden=!has;ob.innerHTML='<i class="v3sw'+(on?' on':'')+'"></i>Overlay';bb.innerHTML='<i class="v3sw'+(ls.get('brief',true)?' on':'')+'"></i>Brief'};
  ob.onclick=()=>{const on=!!(LIVE.st&&LIVE.st.v3&&LIVE.st.v3.hud);choose({hud:on?'0':'1'})||linkCall('choose.js?hud='+(on?'0':'1'));setTimeout(draw,600)};
  bb.onclick=()=>{ls.set('brief',!ls.get('brief',true));draw()};setInterval(draw,1500);draw()}
setInterval(()=>pollGames(false),15000);
setTimeout(()=>push(),1500);
})();

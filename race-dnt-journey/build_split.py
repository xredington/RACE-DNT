import re, json, os, sys
sys.path.insert(0,'/home/user/RACE-DNT/race-dnt-journey')
from stage_mode import stage
D='/home/user/RACE-DNT/race-dnt-journey'
SP='/tmp/claude-0/-home-user-RACE-DNT/4183109d-cbc7-5f4b-a143-c33c17390141/scratchpad/v21/'
src=open(D+'/index.html').read()

def R(h,a,b,cnt=1):
    assert a in h, a[:80]
    return h.replace(a,b,cnt)

# ---- slide region ----
start=src.index('<!-- ================= HOME ================= -->')
end=src.index('</div></div>\n\n<!-- ================= NARRATION BAR')
secs=re.findall(r'<section class="slide.*?</section>',src[start:end],re.S)
def find(txt):
    m=[s for s in secs if txt in s]; assert len(m)==1,(txt,len(m)); return m[0]
s_origin=find('Three problems, <em>three answers</em>')
s_video=find('data-hold="video"')
s_dash=find('Where we lead, <em>where we must move</em>')
dnt=[s for s in secs if s.startswith('<section class="slide dnt"')]
assert len(dnt)==10,len(dnt)
ON=re.findall(r'<section class="slide.*?</section>',open('/tmp/claude-0/-home-user-RACE-DNT/4183109d-cbc7-5f4b-a143-c33c17390141/scratchpad/v21/v22_on.html').read(),re.S);assert len(ON)==2
ONCSS=open('/tmp/claude-0/-home-user-RACE-DNT/4183109d-cbc7-5f4b-a143-c33c17390141/scratchpad/v21/on.css').read()
BET=open('/tmp/claude-0/-home-user-RACE-DNT/4183109d-cbc7-5f4b-a143-c33c17390141/scratchpad/v21/v22_bet.html').read().strip()
BET=BET.replace('data-say="Our bet is','data-say="I\'m Janvi. Our bet is',1)
assert "I'm Janvi. Our bet" in BET
BET=re.sub(r'data-(at|seen)="(\d+)"',lambda m:'data-%s="%d"'%(m.group(1),int(m.group(2))+1),BET)
BETCSS=open('/tmp/claude-0/-home-user-RACE-DNT/4183109d-cbc7-5f4b-a143-c33c17390141/scratchpad/v21/bet.css').read()
KPIS=[('i-target','Reach: traffic to lead to adoption'),('i-spark','Idea leads per quarter'),('i-clock','Activation: days from idea to prototype (time to value)'),('i-zap','Solution experiments and PoCs run'),('i-rocket','PoC-to-production rate'),('i-coins','Pull-through revenue per prototype'),('i-users','Technical enablement: trainings conducted')]
kli=''.join('<li><svg class="ic"><use href="#%s"/></svg><span>%s</span></li>'%k for k in KPIS)
s_dash=re.sub(r'<div class="xl next" data-at="4">.*?</ol></div>','<div class="xl next kpi" data-at="4"><div class="xlh">KPIs we track</div><ul>'+kli+'</ul></div>',s_dash,flags=re.S)
s_dash=re.sub(r'So our next moves are clear\..*?ninety-day roadmap\.','And this is how we measure RACE: reach from traffic to lead to adoption, idea leads each quarter, days from idea to prototype, experiments and PoCs run, the PoC-to-production rate, pull-through revenue per prototype, and the technical trainings we run.',s_dash,flags=re.S)
assert 'kpi' in s_dash and 'NVIDIA' not in s_dash
s_dash=open('/tmp/claude-0/-home-user-RACE-DNT/4183109d-cbc7-5f4b-a143-c33c17390141/scratchpad/v21/v22_dash.html').read().strip()
V22CSS=open('/tmp/claude-0/-home-user-RACE-DNT/4183109d-cbc7-5f4b-a143-c33c17390141/scratchpad/v21/v22.css').read()
V22CSS+=open('/tmp/claude-0/-home-user-RACE-DNT/4183109d-cbc7-5f4b-a143-c33c17390141/scratchpad/v21/v22_dnt.css').read()
V22CSS+=open(SP+'v22_meera.css').read()+open(SP+'v22_origin.css').read()+open(SP+'v22_status.css').read()+'.xt .cl{flex-direction:column;align-items:flex-start;justify-content:center;gap:5px;padding:8px 12px}.xct{font-size:12px;line-height:1.3;color:var(--dim)}.xco{display:flex;flex-wrap:wrap;gap:4px}.xco b{font:700 12px var(--f-body);padding:2px 7px;border-radius:7px;background:rgba(255,255,255,.06);border:1px solid var(--line);color:var(--ink);white-space:nowrap}.xt.must .xco b{border-color:rgba(201,165,90,.45);background:rgba(201,165,90,.1)}'
D22=re.findall(r'<section class="slide.*?</section>',open('/tmp/claude-0/-home-user-RACE-DNT/4183109d-cbc7-5f4b-a143-c33c17390141/scratchpad/v21/v22_dnt.html').read(),re.S);assert len(D22)==4
assert 'What held the <em>ISV motion</em>' in dnt[1] and 'marketplaces</em>' in dnt[2] and 'one gap' in dnt[4] and 'module by module' in dnt[7]
ORIGIN=open(SP+'v22_origin.html').read().strip()
MEERA=re.findall(r'<section class="slide.*?</section>',open(SP+'v22_meera.html').read(),re.S)[0]
assert 'Real companies' in dnt[8] and 'Local to global' in dnt[9]
STATUS=re.findall(r'<section class="slide.*?</section>',open(SP+'v22_status.html').read(),re.S)[0]
CO={'mh':['Infopercept','Dynatrace'],'mv':['GoComet','VeriPark'],'bh':['ZIWO','Marmin','Octane HRMS'],'bv':['Ken42'],'gh':['Lockfy','Swayam','signNow'],'gv':['inPiazza']}
def _co(k):return '<span class="xco">'+''.join('<b>%s</b>'%x for x in CO[k])+'</span>'
R0=dnt[0]
for old,k in [('Category anchors: AI agents, security, observability','mh'),('Industry anchors: banking, logistics','mv'),('Proven regional tools: contact centre, e-invoicing, HR','bh'),('Industry apps with regional demand: education','bv'),('Everyday tools: e-sign, assessments, endpoint security','gh'),('Niche industry apps: hospitality, retail','gv')]:
    assert old+'</span>' in R0,old
    R0=R0.replace(old+'</span>','<span class="xct">'+old+'</span>'+_co(k)+'</span>',1)
dnt[0]=R0
dnt=[dnt[0],D22[0],STATUS,D22[1],dnt[3],D22[2],D22[3]]
s_video=re.sub(r'\s*<div class="src abs">The film plays.*?</div>','',s_video)

AGC={'aira':('Aira','#3B4C7A','CEO'),'sachin':('Sachin','#4A5E96','Origin'),'mansi':('Mansi','#5B5F95','Capability study'),'janvi':('Janvi','#6A5A86','Virtual CoE'),'hardik':('Hardik','#7A6A4E','Outcome Network'),'shruti':('Shruti','#2F7A68','Why DNT, the market'),'rohan':('Rohan','#2F6E7A','Where we are'),'meera':('Meera','#6E7A44','Real companies, reach')}
def thanks(kind):
    if kind=='race':
        line="That was RACE, the Redington AI Centre of Excellence."; sub='RACE · Redington AI Centre of Excellence'; crew=['aira','sachin','janvi','hardik','mansi']; cls='slide tyx'
    else:
        line="That was DNT, Digital Native Technologies."; sub='DNT · Digital Native Technologies'; crew=['aira','shruti','rohan']; cls='slide dnt tyx'
    say="Thank you for your time. "+line+" Any of us will take your questions now."
    av=''.join('<div class="tya"><i style="background:%s">%s</i><b>%s</b><small>%s</small></div>'%(AGC[k][1],AGC[k][0][0],AGC[k][0],AGC[k][2]) for k in crew)
    return ('<section class="%s" id="close" data-kind="close" data-agent="aira" data-say="%s">\n'
      '  <div class="bgv" style="--o:.3" aria-hidden="true"><video muted loop playsinline preload="none" data-src="img/v/home.mp4"></video></div>\n'
      '  <div class="tyc">\n'
      '    <h1 class="tyt">Thank you</h1><p class="tys">%s</p>\n'
      '    <div class="tyr">%s</div>\n'
      '    <p class="tyq">Questions? Ask any of us by name.</p></div>\n</section>')%(cls,say,sub,av)
TYCSS=""".tyx .tyc{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:14px}
.tyt{margin:6px 0 0;font:800 128px/1 var(--f-display);letter-spacing:-.03em;background:linear-gradient(180deg,#fff,#AFC0E8);-webkit-background-clip:text;background-clip:text;color:transparent}
.dnt .tyt{background:linear-gradient(180deg,#fff,#9FD9C2);-webkit-background-clip:text;background-clip:text}
.tys{margin:0;font:600 15px var(--f-mono);letter-spacing:.16em;text-transform:uppercase;color:var(--dim)}
.tyr{display:flex;gap:26px;margin-top:22px}
.tya{display:flex;flex-direction:column;align-items:center;gap:6px;animation:tyin .6s both}
.tya:nth-child(2){animation-delay:.1s}.tya:nth-child(3){animation-delay:.2s}.tya:nth-child(4){animation-delay:.3s}.tya:nth-child(5){animation-delay:.4s}
.tya i{width:58px;height:58px;border-radius:50%;display:grid;place-items:center;font:800 22px var(--f-display);font-style:normal;color:#fff;border:2px solid rgba(255,255,255,.25);box-shadow:0 8px 24px rgba(0,0,0,.35)}
.tya b{font-size:14px}.tya small{font-size:11px;color:var(--dim)}
.tyq{margin:18px 0 0;font-size:15px;color:#C9D2EA}
@keyframes tyin{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
"""

ROSTER={'race':[('aira','Aira','CEO','Opens and closes the session, and routes your questions'),('sachin','Sachin','Origin','Three problems, three answers, and RACE in action'),('janvi','Janvi','Virtual CoE','From idea to working prototype, at pace'),('hardik','Hardik','Outcome Network','How the network works, and the customer visit'),('mansi','Mansi','Capability study','Where we lead against global distributors, and our KPIs')],
 'dnt':[('aira','Aira','CEO','Opens and closes the session, and routes your questions'),('shruti','Shruti','Why DNT','ISVs renamed DNTs, the bottlenecks, the modules, status, the market and peers'),('rohan','Rohan','How we win','How Redington wins, value for the ecosystem, and module status')]}
def roster(kind):
    return '<div class="rost">'+''.join('<div class="rc"><i style="background:%s">%s</i><div><b>%s</b><small>%s</small><p>%s</p></div></div>'%(AGC[k][1],n[0],n,r,t) for k,n,r,t in ROSTER[kind])+'</div>'
UICSS='''
#hud{display:none!important}#crew{display:none!important}body:not(.narr) #spk{display:none!important}
#fab{position:fixed;right:18px;bottom:16px;z-index:30;display:flex;gap:8px}
#fab button{width:46px;height:46px;border-radius:50%;border:1px solid rgba(255,255,255,.18);background:rgba(10,14,30,.72);backdrop-filter:blur(8px);color:#fff;font-size:17px;cursor:pointer;display:grid;place-items:center;opacity:.6;transition:opacity .2s,background .2s}
#fab button:hover,#fab button:focus-visible{opacity:1}
#fab #fVoice[aria-pressed="true"]{background:#2F7A68;border-color:#8FD3B6;opacity:1}
#fLive{align-self:center;font-size:12px;color:rgba(255,255,255,.25);padding:0 2px;cursor:default}#fLive.on{color:#FF6B6B;animation:micp 1.6s ease-in-out infinite}
@keyframes micp{50%{opacity:.35}}
#askBox{position:fixed;left:50%;bottom:76px;transform:translateX(-50%);z-index:31;width:min(560px,80vw);padding:8px;border-radius:16px;background:rgba(8,10,24,.92);border:1px solid rgba(255,255,255,.18);backdrop-filter:blur(8px)}
#askBox[hidden]{display:none}#askBox .cmd{display:block;margin:0}#askBox input{width:100%;box-sizing:border-box;padding:11px 14px;border-radius:11px;border:1px solid rgba(255,255,255,.2);background:rgba(255,255,255,.06);color:#fff;font-size:15px;outline:none}
#conv{bottom:76px!important}
#fcap{position:fixed;left:50%;bottom:20px;transform:translate(-50%,8px);max-width:min(780px,68vw);z-index:29;padding:9px 16px;border-radius:14px;background:rgba(8,10,24,.8);backdrop-filter:blur(8px);border:1px solid rgba(255,255,255,.12);color:#E6E9F8;font-size:15px;line-height:1.4;opacity:0;pointer-events:none;transition:opacity .3s,transform .3s;text-align:center}
#fcap.on{opacity:1;transform:translate(-50%,0)}
.cover .covt{font-size:150px!important;line-height:.95!important;margin:4px 0!important}
.rost{display:flex;gap:9px;justify-content:center;margin:12px 0 6px;width:1180px;flex-wrap:nowrap}
.rc{display:flex;gap:9px;align-items:flex-start;text-align:left;width:228px;flex:none;padding:10px 12px;border-radius:14px;background:rgba(10,14,30,.55);border:1px solid rgba(255,255,255,.12);backdrop-filter:blur(6px)}
.rc i{flex:none;width:38px;height:38px;border-radius:50%;display:grid;place-items:center;font:800 16px var(--f-display);font-style:normal;color:#fff;border:2px solid rgba(255,255,255,.25)}
.rc b{display:block;font:800 15px var(--f-display)}.rc small{display:block;font:700 9.5px var(--f-mono);letter-spacing:.1em;text-transform:uppercase;color:#D8B76A;margin:1px 0 4px}
.rc p{margin:0;font-size:11.5px;line-height:1.35;color:#C9D2EA}
.rostk{font:700 10.5px var(--f-mono);letter-spacing:.16em;text-transform:uppercase;color:#A7DCC8;margin-top:10px}
'''
UIJS='''<script>(function(){var f=document.createElement('div');f.id='fab';f.innerHTML='<span id="fLive" title="Agents are listening">●</span><button id="fType" type="button" title="Type a question to any agent">⌨</button><button id="fVoice" type="button" aria-pressed="false" title="Agent voice off: click to let the agents present">🔈</button><button id="fPrev" type="button" aria-label="Back" title="Back (←)">◀</button><button id="fNext" type="button" aria-label="Next" title="Next (→)">▶</button>';document.body.appendChild(f);
var c=document.createElement('div');c.id='fcap';c.setAttribute('aria-live','polite');document.body.appendChild(c);
var bv=document.getElementById('bVoice');function on(){return bv&&bv.getAttribute('aria-pressed')==='true'}
function sync(){var o=on();document.body.classList.toggle('narr',o);var b=document.getElementById('fVoice');b.setAttribute('aria-pressed',o?'true':'false');b.textContent=o?'🔊':'🔈';b.title=o?'Agent voice on: click to present yourself':'Agent voice off: click to let the agents present';if(!o)c.classList.remove('on')}
var tried=0;function wake(){var m=document.getElementById('bMic');if(!window.claude||!m||tried>=2||m.getAttribute('aria-pressed')==='true')return;tried++;m.click()}window.addEventListener('pointerdown',wake,true);window.addEventListener('keydown',wake,true);
var ap=document.createElement('div');ap.id='askBox';ap.hidden=true;document.body.appendChild(ap);var cf=document.getElementById('cmdForm');if(cf){ap.appendChild(cf);document.getElementById('cmd').placeholder='Ask any agent, e.g. Shruti, how many DNTs are live?'}
ap.addEventListener('pointerdown',function(e){e.stopPropagation()});ap.addEventListener('click',function(e){e.stopPropagation()});
if(cf)cf.addEventListener('submit',function(){setTimeout(function(){ap.hidden=true},50)});
document.getElementById('fType').addEventListener('click',function(e){e.stopPropagation();ap.hidden=!ap.hidden;if(!ap.hidden)document.getElementById('cmd').focus()});
document.addEventListener('keydown',function(e){if(e.key==='Escape')ap.hidden=true});
setInterval(function(){var m=document.getElementById('bMic'),on=m&&m.getAttribute('aria-pressed')==='true';document.getElementById('fLive').classList.toggle('on',!!on)},400);
document.getElementById('fPrev').addEventListener('click',function(e){e.stopPropagation();document.getElementById('bPrev').click()});document.getElementById('fNext').addEventListener('click',function(e){e.stopPropagation();document.getElementById('bNext').click()});
document.getElementById('fVoice').addEventListener('click',function(e){e.stopPropagation();bv.click();sync()});
f.addEventListener('pointerdown',function(e){e.stopPropagation()});
var cap=document.getElementById('cap'),hT;new MutationObserver(function(){if(!on())return;var nw=cap.querySelector('.now');var t=(nw?nw.textContent:cap.textContent).trim();if(!t||/^Press Start|^Ask any agent/.test(t))return;c.textContent=t;c.classList.add('on');clearTimeout(hT);hT=setTimeout(function(){c.classList.remove('on')},5000)}).observe(cap,{childList:true,characterData:true,subtree:true});
setInterval(sync,500);sync()})();</script>'''

WAKEJS=r'''
/* ---- wake phrase: the agents act only on speech that starts with "Hey <name>" ---- */
var WAKE={until:0,rx:null,last:''};
function wakeRx(){if(WAKE.rx)return WAKE.rx;var n=[];Object.keys(ALIAS).forEach(function(k){ALIAS[k].split(' ').forEach(function(a){if(a)n.push(a)})});Object.keys(QALIAS).forEach(function(a){n.push(a.replace(/ /g,'\\s+'))});
  WAKE.rx=new RegExp('\\b(?:hey|hay|hei|he|hi|hello|ok|okay)[\\s,.!]+((?:'+n.join('|')+')\\b[\\s\\S]*)$','i');return WAKE.rx}
function wakeCut(t){var m=String(t||'').match(wakeRx());return m?m[1]:null}
function wakeOpen(){return Date.now()<WAKE.until}
function wakeSeen(c){WAKE.until=Date.now()+12000;var f=findCall(c,0);if(f&&!isSpeaking()&&(CV.mode==='idle'||CV.mode==='answered')){CV.agent=f.agent;setHudAgent(f.agent);showConv(f.agent);convQ('');convA('');convState('listen');HOLO.listen(f.agent,c)}}
function gateP(e){var t=(e&&e.text)||'',c=wakeCut(t);if(c!=null){if(WAKE.last!==c.split(' ')[0]){WAKE.last=c.split(' ')[0];wakeSeen(c)}WAKE.until=Date.now()+12000;return onPartial({text:c})}if(wakeOpen())return onPartial(e)}
function gateF(e){var t=(e&&e.text)||'',c=wakeCut(t);WAKE.last='';if(c!=null){WAKE.until=Date.now()+12000;return onFinal({text:c})}if(wakeOpen()){WAKE.until=Date.now()+12000;return onFinal(e)}}
window.__wake={p:gateP,f:gateF,cv:function(){return CV.mode}};
setInterval(function(){var m=CV.mode;if(m==='hold'||m==='soft'||m==='think'||m==='answer')WAKE.until=Math.max(WAKE.until,Date.now()+10000)},500);
'''
def wake_patch(h):
    a='d.onPartial(onPartial);d.onFinal(onFinal)'
    assert h.count(a)==1; h=h.replace(a,'d.onPartial(gateP);d.onFinal(gateF)')
    a='function flushBuf(){'
    assert h.count(a)==1; h=h.replace(a,WAKEJS+a)
    a="CV.bufT=setTimeout(flushBuf,(CV.mode==='hold'||CV.mode==='answered'||CV.mode==='soft')?1100:650)"
    assert h.count(a)==1; h=h.replace(a,"CV.bufT=setTimeout(flushBuf,(CV.mode==='hold'||CV.mode==='answered'||CV.mode==='soft')?800:450)")
    for o,n in [("'Ask your question.'","'Ask your question. Start with “Hey '+a.name+'”.'"),("'Say “'+a.name+'” to cut in.'","'Say “Hey '+a.name+'” to cut in.'")]:
        h=h.replace(o,n)
    return h


def scope_patch(h,kind):
    import re as _re, json as _json
    keep={'race':{'aira','mansi','sachin','janvi','hardik','satvik'},'dnt':{'aira','shruti','rohan','meera'}}[kind]
    m=_re.search(r'(<script type="application/json" id="reports">)(.*?)(</script>)',h,_re.S)
    r=[x for x in _json.loads(m.group(2)) if x['agent'] in keep and not (kind=='dnt' and x['id']=='overview' and False)]
    h=h[:m.start(2)]+_json.dumps(r,ensure_ascii=False).replace('<','\\u003c')+h[m.end(2):]
    a="if(r.agent===k)sc+=.6;"
    assert h.count(a)==1; h=h.replace(a,"if(r.agent!==k&&k!=='aira')return;sc+=.6;")
    a="var top=sents.filter(function(s){return s.sc>=1})"
    assert h.count(a)==1; h=h.replace(a,"var top=sents.filter(function(s){return s.sc>=1&&(s.own||k==='aira')})")
    a="function wakeOpen(){return Date.now()<WAKE.until}"
    assert h.count(a)==1; h=h.replace(a,"function wakeOpen(){return true}")
    return h

def cover(kind):
    if kind=='race':
        say="This is RACE, the Redington AI Centre of Excellence. What RACE is, the film, how the Outcome Network works, and where we stand against our peers. Ask any of us a question at any time."
        title='RACE'; sub='Redington AI Centre of Excellence'
        chips=[('i-hub','What RACE is'),('i-rocket','RACE in action'),('i-target','The Outcome Network'),('i-chart','Where we lead')]
        cls='slide home on cover'
    else:
        say="This is DNT, Digital Native Technologies. Why we renamed ISVs as DNTs, the market, how a DNT lifts off on CloudQuarks, and where it lands. Ask any of us a question at any time."
        title='DNT'; sub='Digital Native Technologies'
        chips=[('i-wind','Why DNT, and the market'),('i-rocket','Lift-off on CloudQuarks'),('i-chart','Where we are')]
        cls='slide dnt home on cover'
    ch=''.join('<span class="cchip"><span class="icw sm"><svg class="ic"><use href="#%s"/></svg></span>%s</span>'%c for c in chips)
    return ('<section class="%s" data-kind="home" data-agent="aira" data-say="%s">\n'
      '  <div class="bgv" style="--o:.28" aria-hidden="true"><video muted loop playsinline preload="none" data-src="img/v/home.mp4"></video></div>\n'
      '  <div class="cov">\n'
      '    <img class="rlogo big" src="img/redington-logo.svg" alt="Redington" draggable="false">\n'
      '    <div class="kick">EXTENDED GLOBAL LEADERSHIP TEAM</div>\n'
      '    <h1 class="covt">%s</h1>\n'
      '    <p class="covs">%s</p>\n'
      '    <div class="rostk">Your agents · trained on each part of the work</div>'+roster(kind)+'\n'
      '    <div class="beginrow"><button class="begin" type="button" id="brand">Start <span>→</span></button></div>\n'
      '    <p class="covh">Press Start or your clicker. Turn on 🔈 for an agent to present; otherwise you present. Ask any agent by saying “Hey” and their name. F for full screen.</p>\n'
      '  </div>\n</section>\n')%(cls,say,title,sub)

QCSS='''
/* quiet mode: presenter-led, agents on call in the bottom bar */
body.quiet .nextpill,body.quiet .head .by{display:none!important}
body.quiet #hud .who,body.quiet #bPlay,body.quiet #bVoices,body.quiet #bHome{display:none}
body.quiet #hud{grid-template-columns:auto minmax(0,1fr) auto;gap:16px}
body.quiet #crew{position:static;transform:none;padding:6px 10px;border-radius:14px;background:rgba(255,255,255,.04);border:1px solid var(--line);backdrop-filter:none;max-width:none;overflow:visible}
body.quiet #crew .crl{writing-mode:vertical-rl;transform:rotate(180deg);font-size:9px;margin-right:2px}
body.quiet #crew .cr i{width:32px;height:32px}
body.quiet #crew .cr.ceo i{width:34px;height:34px}
body.quiet #cap{font-size:13.5px;color:#aeb4dc}
body.quiet #cap .qh b{color:#fff}
.cover{align-items:center;justify-content:center;text-align:center}
.cover .cov{position:relative;z-index:1;display:flex;flex-direction:column;align-items:center;max-width:900px}
.cover .rlogo.big{height:48px;margin:0 0 22px}
.cover .kick{font:700 12px var(--f-mono);letter-spacing:.22em;color:#aab0dd}
.covt{font:800 150px/1 var(--f-display);letter-spacing:-.02em;margin:14px 0 6px;background:linear-gradient(180deg,#fff,#B9C3F0);-webkit-background-clip:text;background-clip:text;color:transparent}
.dnt .covt{background:linear-gradient(180deg,#fff,#A8E0CB);-webkit-background-clip:text;background-clip:text}
.covs{font-size:22px;color:#cfd4f2;margin:0 0 30px}
.cchips{display:flex;gap:12px;flex-wrap:wrap;justify-content:center;margin-bottom:34px}
.cchip{display:flex;align-items:center;gap:10px;padding:10px 16px 10px 10px;border-radius:999px;border:1px solid var(--line);background:rgba(255,255,255,.05);font-size:15px;font-weight:600}
.covh{margin-top:22px;font-size:14px;color:#9ea5d4}
.cover .beginrow{justify-content:center}
@media (max-width:900px){body.quiet #crew .crl{display:none}body.quiet #hud{grid-template-columns:minmax(0,1fr) auto}body.quiet #cap{display:none}.covt{font-size:96px}}
'''

def build(kind):
    h=src
    slides=[cover(kind)]+([ORIGIN,BET]+ON+[s_dash] if kind=='race' else dnt)+[thanks(kind)]
    h=h[:start]+'<!-- ================= SLIDES ================= -->\n'+'\n\n'.join(slides)+'\n'+h[end:]
    h=R(h,'<title>RACE and DNT Journey</title>','<title>%s · Redington</title>'%('RACE' if kind=='race' else 'DNT'))
    h=R(h,'</style>',QCSS+ONCSS+BETCSS+V22CSS+TYCSS+'</style>')
    h=R(h,",.xlists>.xl';",",.xlists>.xl,.ongrid>.onst,.ongrid>.ondeal,.ongrid>.onloop,.onfoot>div,.ontop>div,.onops,.btvp,.bt3>.btj,.bt2>.btl,.bpipe,.bjour>.bj,.bwn>.bw,.wtop>.wview,.wops,.dsh>.dsc,.dlead>.dlc,.dsr>.dpeer,.dsr>.dkpi,.bnc>.bnp,.bnc>.bnf,.mkl>.card,.mkl>.mkb,.mk2>.mkx,.pt>.ptr,.pfoot>div,.cll>div,.cl2>.clm,.mml>.mmland,.mml>.mmr,.mmrt>.mmg,.mmrt>.mmf';")
    h=R(h,"s._sync=false;if(items.some(","s._sync=false;$$('[data-at]',s).forEach(function(el){el.classList.remove('seen','lit')});if(items.some(")
    crew=['aira','sachin','mansi','janvi','hardik','satvik'] if kind=='race' else ['aira','shruti','rohan']
    h=R(h,"(function buildCrew(){var c=$('#crew');if(!c)return;Object.keys(AG).forEach(","(function buildCrew(){var c=$('#crew');if(!c)return;var CREW="+json.dumps(crew)+";Object.keys(AG).filter(function(k){return CREW.indexOf(k)>=0}).forEach(")
    h=R(h,'<canvas id="bg" aria-hidden="true"></canvas>','<script>document.body.classList.add("quiet")</script>\n<canvas id="bg" aria-hidden="true"></canvas>')
    # engine patches
    h=R(h,'var cur=0,auto=false,voiceOn=true,timer=null,speakTok=0','var cur=0,auto=false,voiceOn=true,timer=null,speakTok=0,QUIET=document.body.classList.contains(\'quiet\'),narrOn=false')
    h=R(h,"var MODS=[","var MODS0=[")
    h=R(h,"function modById(id){","var MODS=MODS0.filter(function(m){return !!document.querySelector('.slide[data-mod=\"'+m.id+'\"]')});\nfunction modById(id){")
    h=R(h,"function narrate(s,from,lead){\n  var say=s.dataset.say||'';if(!say)return;",
          "var QHINT='<span class=\"qh\">Ask any agent: <b>say a name</b>, click one, press <b>✋</b> or type below.</span>';\nfunction narrate(s,from,lead){\n  if(QUIET&&!narrOn){NAR=null;setCap(QHINT);return}\n  var say=s.dataset.say||'';if(!say)return;")
    h=R(h,"  if(!opts.silent)narrate(s);\n}","  if(!opts.silent)narrate(s);\n  if(QUIET&&!narrOn&&s.dataset.hold==='video'&&!opts.keep&&!s.querySelector('[data-at]'))timer=setTimeout(function(){if(SL[cur]===s)playFilm(s)},900);\n}")
    h=R(h,"function split(){","function split(){if(QUIET){go(1);return}")
    h=R(h,"if(r.idx==null){next();return}","if(r.idx==null){if(!QUIET)next();return}")
    # fill the screen: content keeps its 16:9 shape; each slide's background stretches to the window edges, so there are no bars
    h=R(h,"function fit(){var vp=$('#viewport');var k=Math.min(vp.clientWidth/1280,vp.clientHeight/720);stage.style.transform='translate(-50%,-50%) scale('+k+')';}",
          "function fit(){var vp=$('#viewport'),W=vp.clientWidth,H=vp.clientHeight;var k=Math.min(W/1280,H/720);stage.style.transform='translate(-50%,-50%) scale('+k+')';}")
    h=R(h,'</style>','#viewport{background:#000}#stage{overflow:hidden;background:var(--bg,#0B0F1A);box-shadow:0 0 0 1px rgba(255,255,255,.06)}</style>')
    h=R(h,"function playFilm(s){var v=$('#wt');if(!v)return;","function playFilm(s){var v=$('#wt');if(!v)return;SL[cur]._filmed=true;")
    h=R(h,"s._sync=false;$$('[data-at]',s)","s._sync=false;s._filmed=false;$$('[data-at]',s)")
    # click-to-build: each click / next key reveals the next block of a step-by-step slide, whether or not the agent is talking; muted = click only
    h=R(h,"if(!s._sync)syncLit(s,","if(!s._sync&&!(QUIET&&!narrOn))syncLit(s,",2)
    h=R(h,"function next(){var s=SL[cur];","function stepBuild(s){if(!s.classList.contains('v22'))return false;var un=$$('[data-at]',s).filter(function(el){return !el.classList.contains('seen')});if(!un.length)return false;var th=Math.min.apply(null,un.map(function(el){return el.dataset.seen!=null?+el.dataset.seen:+el.dataset.at}));s._sync=true;spot.forEach(clearTimeout);spot=[];syncLit(s,th);if(QUIET&&narrOn&&(CV.mode==='idle'||CV.mode==='answered')){stopSpeech();clearTimeout(timer);narrate(s,th)}return true}\nfunction next(){var s=SL[cur];if(stepBuild(s))return;if(s.dataset.hold==='video'&&s.querySelector('[data-at]')&&!s._filmed){playFilm(s);return}")
    h=R(h,"acc+=pt.split(/\\s+/).length*330})","acc+=pt.split(/\\s+/).length*(QUIET&&!narrOn?70:330)})")
    h=R(h,"$('#bVoice').addEventListener('click',function(){",
          "$('#bVoice').addEventListener('click',function(){if(QUIET){narrOn=!narrOn;this.setAttribute('aria-pressed',narrOn?'true':'false');if(narrOn)narrate(SL[cur]);else{stopSpeech();setCap(QHINT)}return}")
    h=R(h,'id="bVoice" aria-label="Narration voice" aria-pressed="true" title="Narration voice"','id="bVoice" aria-label="Narrate the slides" aria-pressed="false" title="Narrate the slides (off by default)"')
    h=R(h,'in "The New Age Orchestra", Redington\\\'s live agentic presentation','in Redington\\\'s live presentation')
    h=R(h,"Click ORCHESTRA to begin.","Press Start.")
    h=R(h,"setCap('Press <b>Begin</b> to start.')","setCap('Press <b>Start</b>.')")
    h=R(h,'<span class="crl">YOUR AGENTS</span>','<span class="crl">AGENTS</span>')
    KPITXT=' RACE KPIs (Bet 2, Virtual CoE), the measures on the scorecard slide: reach, traffic to lead to adoption; idea leads per quarter; activation, days from idea to prototype (time to value); solution experiments and PoCs run; PoC-to-production rate; pull-through revenue per prototype; technical enablement, trainings conducted. The NVIDIA and Microsoft environments are no longer on the list of next moves; do not present them as planned.'
    h=R(h,'Add NVIDIA and Microsoft AI environments beside Oracle, AWS, Cisco; ','')
    h=R(h,'Package Build Zone blueprints as partner-led workshops with 90-day roadmaps.','Package Build Zone blueprints as partner-led workshops with 90-day roadmaps.'+KPITXT)
    h=R(h,'"janvi": "','"janvi": "BET 2, RACE VIRTUAL COE (Janvi presents this slide, after the film): from a customer\'s idea to a working prototype, at pace. One portal, three journeys, one route to AI impact. Channel partners: build pace, enable, co-sell; a repeatable AI practice using playbooks, saved blueprints, Redington enablement and co-selling; outcome, a customer-ready AI offer. Enterprise customers: discover, assess, plan; choose an outcome, assess readiness, create a private downloadable AI plan with security and data guardrails; outcome, a clear path to a governed first pilot. Innovators, OEMs and ISVs: showcase, engage, grow; publish approved content, appear in blueprints, reach local partners, measure interest through analytics; outcome, an industry-led route to market. Why it matters: most AI initiatives stall between idea and proof; partners can sell AI without in-house depth; each prototype pulls through compute, cloud and services. What it needs: a sandbox (GPUs, cloud, OEM models, test data), AI engineers and data scientists, reusable accelerators and demo agents. Investment and payback figures are not yet set; do not quote any.'+KPITXT+' ')
    # move crew into the bottom bar
    h=R(h,"(function buildCrew(){","if(QUIET){var _hud=document.getElementById('hud'),_cr=document.getElementById('crew');if(_hud&&_cr)_hud.insertBefore(_cr,_hud.firstChild)}\n(function buildCrew(){")
    h=stage(h,R)
    # prune clips to lines that still exist
    m=re.search(r'(<script type="application/json" id="clips">)(.*?)(</script>)',h,re.S)
    clips=json.loads(m.group(2))
    allsay=set(); keep=set()
    for s in secs:
        mm=re.search(r'data-say="([^"]*)"',s)
        if mm: allsay.add(mm.group(1))
    kept_says=[re.search(r'data-say="([^"]*)"',s).group(1) for s in slides if 'data-say="' in s]
    nc={}
    for k,v in clips.items():
        sent=k.split('|',1)[1]
        in_all=any(sent in x for x in allsay)
        in_kept=any(sent in x for x in kept_says)
        if (not in_all) or in_kept: nc[k]=v
    xp='/home/user/RACE-DNT/race-dnt-journey/extra_clips.json'
    if os.path.exists(xp):
        for k,v in json.load(open(xp)).items():
            if os.path.exists(D+'/audio/'+v): nc[k]=v
    h=h[:m.start(2)]+json.dumps(nc,ensure_ascii=False,separators=(',',':'))+h[m.end(2):]
    out=D+'/%s.html'%kind
    h=h.replace('Kore.ai (H)','Infopercept (H)').replace('Kore.ai (governed enterprise AI agents)','Infopercept (cybersecurity and managed security services)').replace("'mh':['Kore.ai'","'mh':['Infopercept'")
    h=h.replace('narrOn=true;','narrOn=false;').replace('id="bVoice" aria-label="Narration" aria-pressed="true" title="Narration on (click to mute)"','id="bVoice" aria-label="Narration" aria-pressed="false" title="Narration off"')
    assert 'narrOn=false;' in h
    h=h.replace('if(QUIET&&dict&&!CV.live&&!CV.autoLive){CV.autoLive=true;toggleLive()}','',1)
    assert "if(QUIET){narrOn=!narrOn;this.setAttribute('aria-pressed',narrOn?'true':'false');if(narrOn)narrate(SL[cur]);else{stopSpeech();setCap(QHINT)}return}" in h
    h=h.replace("if(QUIET){narrOn=!narrOn;this.setAttribute('aria-pressed',narrOn?'true':'false');if(narrOn)narrate(SL[cur]);else{stopSpeech();setCap(QHINT)}return}","if(QUIET){narrOn=!narrOn;this.setAttribute('aria-pressed',narrOn?'true':'false');if(narrOn){var s0=SL[cur],un=$$('[data-at]',s0).filter(function(el){return !el.classList.contains('seen')}),st=0;if(CV.vres&&CV.vres.s===s0)st=CV.vres.i;else if(un.length&&$$('[data-at].seen',s0).length)st=Math.min.apply(null,un.map(function(el){return el.dataset.seen!=null?+el.dataset.seen:+el.dataset.at}));CV.vres=null;narrate(s0,st)}else{CV.vres=(NAR&&NAR.s===SL[cur])?{s:NAR.s,i:NAR.idx}:null;stopSpeech();NAR=null;setCap(QHINT)}return}",1)
    h=h.replace("if(QUIET&&dict&&!CV.live&&!CV.autoLive&&!(e.target.closest&&e.target.closest('#bMic'))){CV.autoLive=true;toggleLive()}",'',1)
    assert 'CV.autoLive=true' not in h
    h=wake_patch(h)
    h=scope_patch(h,kind)
    h=h.replace('</style>',UICSS+'</style>',1)+UIJS
    open(out,'w').write(h)
    assets=set(re.findall(r'(?:img|audio)/[\w./-]+?\.(?:jpg|jpeg|png|webp|svg|mp4|mp3|gif)',h))
    assets|={'audio/'+v for v in nc.values()}
    assets={a for a in assets if os.path.exists(D+'/'+a)}
    json.dump(sorted(assets),open('/tmp/claude-0/-home-user-RACE-DNT/4183109d-cbc7-5f4b-a143-c33c17390141/scratchpad/v21/%s_files.json'%kind,'w'))
    print(kind,len(slides),'slides',len(nc),'clips',len(assets),'assets',sum(os.path.getsize(D+'/'+a) for a in assets)//1024,'KB')

build('race'); build('dnt')

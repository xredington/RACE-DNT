import re, json, os
D='/home/user/RACE-DNT/race-dnt-journey'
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
s_video=re.sub(r'\s*<div class="src abs">The film plays.*?</div>','',s_video)

def cover(kind):
    if kind=='race':
        say="This is RACE, the Redington AI Centre of Excellence. Three slides: what RACE is, the film, and where we stand against our peers. Ask any of us a question at any time."
        title='RACE'; sub='Redington AI Centre of Excellence'
        chips=[('i-hub','What RACE is'),('i-rocket','RACE in action'),('i-chart','Where we lead, where we move')]
        cls='slide home on cover'
    else:
        say="This is DNT, Digital Native Technologies. Why we renamed ISVs as DNTs, the market, how a DNT lifts off on CloudQuarks, and where it lands. Ask any of us a question at any time."
        title='DNT'; sub='Digital Native Technologies'
        chips=[('i-wind','Why DNT, and the market'),('i-rocket','Lift-off on CloudQuarks'),('i-globe','Categories and reach')]
        cls='slide dnt home on cover'
    ch=''.join('<span class="cchip"><span class="icw sm"><svg class="ic"><use href="#%s"/></svg></span>%s</span>'%c for c in chips)
    return ('<section class="%s" data-kind="home" data-agent="aira" data-say="%s">\n'
      '  <div class="bgv" style="--o:.28" aria-hidden="true"><video muted loop playsinline preload="none" data-src="img/v/home.mp4"></video></div>\n'
      '  <div class="cov">\n'
      '    <img class="rlogo big" src="img/redington-logo.svg" alt="Redington" draggable="false">\n'
      '    <div class="kick">EXTENDED GLOBAL LEADERSHIP TEAM</div>\n'
      '    <h1 class="covt">%s</h1>\n'
      '    <p class="covs">%s</p>\n'
      '    <div class="cchips">%s</div>\n'
      '    <div class="beginrow"><button class="begin" type="button" id="brand">Start <span>→</span></button></div>\n'
      '    <p class="covh">Your agents sit in the bar below. Say a name, click one, press ✋ or type a question, and they answer.</p>\n'
      '  </div>\n</section>\n')%(cls,say,title,sub,ch)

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
    slides=[cover(kind)]+([s_origin,s_video,s_dash] if kind=='race' else dnt)
    h=h[:start]+'<!-- ================= SLIDES ================= -->\n'+'\n\n'.join(slides)+'\n'+h[end:]
    h=R(h,'<title>RACE and DNT Journey</title>','<title>%s · Redington</title>'%('RACE' if kind=='race' else 'DNT'))
    h=R(h,'</style>',QCSS+'</style>')
    h=R(h,'<canvas id="bg" aria-hidden="true"></canvas>','<script>document.body.classList.add("quiet")</script>\n<canvas id="bg" aria-hidden="true"></canvas>')
    # engine patches
    h=R(h,'var cur=0,auto=false,voiceOn=true,timer=null,speakTok=0','var cur=0,auto=false,voiceOn=true,timer=null,speakTok=0,QUIET=document.body.classList.contains(\'quiet\'),narrOn=false')
    h=R(h,"var MODS=[","var MODS0=[")
    h=R(h,"function modById(id){","var MODS=MODS0.filter(function(m){return !!document.querySelector('.slide[data-mod=\"'+m.id+'\"]')});\nfunction modById(id){")
    h=R(h,"function narrate(s,from,lead){\n  var say=s.dataset.say||'';if(!say)return;",
          "var QHINT='<span class=\"qh\">Ask any agent: <b>say a name</b>, click one, press <b>✋</b> or type below.</span>';\nfunction narrate(s,from,lead){\n  if(QUIET&&!narrOn){NAR=null;setCap(QHINT);return}\n  var say=s.dataset.say||'';if(!say)return;")
    h=R(h,"  if(!opts.silent)narrate(s);\n}","  if(!opts.silent)narrate(s);\n  if(QUIET&&!narrOn&&s.dataset.hold==='video'&&!opts.keep)timer=setTimeout(function(){if(SL[cur]===s)playFilm(s)},900);\n}")
    h=R(h,"function split(){","function split(){if(QUIET){go(1);return}")
    h=R(h,"if(r.idx==null){next();return}","if(r.idx==null){if(!QUIET)next();return}")
    h=R(h,"acc+=pt.split(/\\s+/).length*330})","acc+=pt.split(/\\s+/).length*(QUIET&&!narrOn?70:330)})")
    h=R(h,"$('#bVoice').addEventListener('click',function(){",
          "$('#bVoice').addEventListener('click',function(){if(QUIET){narrOn=!narrOn;this.setAttribute('aria-pressed',narrOn?'true':'false');if(narrOn)narrate(SL[cur]);else{stopSpeech();setCap(QHINT)}return}")
    h=R(h,'id="bVoice" aria-label="Narration voice" aria-pressed="true" title="Narration voice"','id="bVoice" aria-label="Narrate the slides" aria-pressed="false" title="Narrate the slides (off by default)"')
    h=R(h,'in "The New Age Orchestra", Redington\\\'s live agentic presentation','in Redington\\\'s live presentation')
    h=R(h,"Click ORCHESTRA to begin.","Press Start.")
    h=R(h,"setCap('Press <b>Begin</b> to start.')","setCap('Press <b>Start</b>.')")
    h=R(h,'<span class="crl">YOUR AGENTS</span>','<span class="crl">AGENTS</span>')
    # move crew into the bottom bar
    h=R(h,"(function buildCrew(){","if(QUIET){var _hud=document.getElementById('hud'),_cr=document.getElementById('crew');if(_hud&&_cr)_hud.insertBefore(_cr,_hud.firstChild)}\n(function buildCrew(){")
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
    h=h[:m.start(2)]+json.dumps(nc,ensure_ascii=False,separators=(',',':'))+h[m.end(2):]
    out=D+'/%s.html'%kind
    open(out,'w').write(h)
    assets=set(re.findall(r'(?:img|audio)/[\w./-]+?\.(?:jpg|jpeg|png|webp|svg|mp4|mp3|gif)',h))
    assets|={'audio/'+v for v in nc.values()}
    assets={a for a in assets if os.path.exists(D+'/'+a)}
    json.dump(sorted(assets),open('/tmp/claude-0/-home-user-RACE-DNT/4183109d-cbc7-5f4b-a143-c33c17390141/scratchpad/v21/%s_files.json'%kind,'w'))
    print(kind,len(slides),'slides',len(nc),'clips',len(assets),'assets',sum(os.path.getsize(D+'/'+a) for a in assets)//1024,'KB')

build('race'); build('dnt')

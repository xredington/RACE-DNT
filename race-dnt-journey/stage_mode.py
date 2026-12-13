# Presenter ("stage") mode for the RACE and DNT decks: full-slide view, narration on,
# clicker keys, and instant spoken cues: "<Name>, wait" stops at once; "<Name>, go ahead" continues.
STAGECSS = '''
/* stage mode: the slide fills the screen; the bar slides up on mouse move */
body.quiet{--hud:18px}
body.quiet #viewport{bottom:0}
body.quiet #hud{height:112px;transform:translateY(100%);opacity:0;transition:transform .35s ease,opacity .35s ease}
body.quiet.hudon #hud,body.quiet #hud:focus-within{transform:none;opacity:1}
#spk{position:fixed;right:18px;top:14px;z-index:6;display:flex;align-items:center;gap:9px;padding:5px 14px 5px 5px;border-radius:999px;background:rgba(8,10,30,.78);border:1px solid var(--line);backdrop-filter:blur(6px);opacity:0;transform:translateY(-6px);transition:opacity .25s,transform .25s;pointer-events:none}
#spk.on{opacity:1;transform:none}
#spk i{width:28px;height:28px;border-radius:50%;display:grid;place-items:center;font:800 13px var(--f-display);font-style:normal;color:#fff}
#spk.talk i{animation:spk .6s ease-in-out infinite alternate}
#spk b{font:700 13px var(--f-display);color:#fff}
#spk span{font:700 10px var(--f-mono);letter-spacing:.12em;text-transform:uppercase;color:#aab0dd}
#spk.paused span{color:#E4C784}
#spk .lv{width:8px;height:8px;border-radius:50%;background:#5d6290;margin-left:2px}
body.live #spk .lv{background:#FF6B6B;box-shadow:0 0 8px #FF6B6B}
'''

QUICK_JS = r'''
/* ---- instant spoken cues: acted on the partial transcript, no thinking step ----
   Read from the END of what the mic heard (the room mic also hears the agent, so a cue often
   arrives glued to the agent's own words), and tolerant of misheard names and cue words
   ("certain weight" = "Sachin, wait"). */
var QALIAS={certain:'sachin',sachins:'sachin',satchin:'sachin',sachine:'sachin',suchin:'sachin',sachen:'sachin',sachan:'sachin',satin:'sachin',
  'such in':'sachin','sach in':'sachin','sa chin':'sachin','such an':'sachin','sat chin':'sachin','so chin':'sachin',
  mercy:'mansi',munsi:'mansi',mansy:'mansi',mancy:'mansi',mounsi:'mansi','man see':'mansi','mon see':'mansi','man si':'mansi',
  jhanvi:'janvi',jahnvi:'janvi',jahnavi:'janvi',janavi:'janvi',johnvi:'janvi','john v':'janvi','jan v':'janvi','jaan vi':'janvi','john we':'janvi',
  hardy:'hardik',hardick:'hardik',hardic:'hardik','hard ik':'hardik','heart ik':'hardik','hard dick':'hardik','hard eek':'hardik',
  satwick:'satvik',satwik:'satvik',satvick:'satvik','sat vik':'satvik','sat vic':'satvik','sat week':'satvik','sat wick':'satvik',
  era:'aira',ira:'aira',ayra:'aira',aria:'aira',ayira:'aira',aaira:'aira',
  shooty:'shruti',shorty:'shruti',shruthi:'shruti',sruti:'shruti',shrutee:'shruti','shoe tea':'shruti',
  rowan:'rohan',roan:'rohan',rohn:'rohan',
  mira:'meera',mera:'meera',myra:'meera',meara:'meera'};
var QW='wait|weight|weighed|wade|wate|waits|weights|hold on|hold up|hold it|hang on|hold|stop|pause|paws|one (minute|second|sec|moment)|just a (minute|second|sec|moment)|a (minute|second|sec|moment)';
var QG='go ahead|go head|goahead|go ahed|continue|carry on|go on|proceed|resume|keep going|you can (continue|go ahead|carry on|proceed|go)';
var RXQ_WAIT=new RegExp('^('+QW+')\\b');
var RXQ_GO=new RegExp('^((please|ok|okay|yes|yeah|alright|sure|right|now) )?('+QG+'|go(?!\\s+(to|back|through|into)\\b))\\b');
/* without a name the whole tail must be the cue, nothing else */
var RXB_WAIT=/^((please|ok|okay|sorry) )?(wait|weight|wade|hold on|hold up|hang on|stop|pause|one (minute|second|sec|moment)|just a (minute|second|sec|moment))( (please|for (a|one) (minute|second|sec|moment)))?$/;
var RXB_GO=new RegExp('^((please|ok|okay|yes|yeah|alright|sure|right|now) )?('+QG+'|go)( please)?$');
var RXQ_ANY=new RegExp('\\b('+QW+'|'+QG+')\\b','g');
function qName(w,i){var two=w[i+1]?w[i]+' '+w[i+1]:'';var k=two&&QALIAS[two];if(k&&AG[k])return {k:k,n:2};
  k=nameOf(w[i])||QALIAS[w[i]];if(k&&AG[k])return {k:k,n:1};return null}
/* named cue: the last agent name in the text that is followed by a cue word */
function qParse(t){var w=toks(t);for(var i=w.length-1;i>=0;i--){var m=qName(w,i);if(!m)continue;var post=w.slice(i+m.n).join(' ');
  if(RXQ_WAIT.test(post))return {k:m.k,c:'wait',post:post,tail:w.slice(i).join(' ')};
  if(RXQ_GO.test(post))return {k:m.k,c:'go',post:post,tail:w.slice(i).join(' ')}}return null}
/* bare cue: "go ahead" while paused, "wait" while an agent is talking */
function qBare(t){var w=toks(t);for(var n=1;n<=6&&n<=w.length;n++){var s=w.slice(-n).filter(function(x){return !FILL[x]}).join(' ');if(!s)continue;
    if(CV.mode==='paused'&&RXB_GO.test(s))return {k:CV.agent||speakerNow(),c:'go',post:s,tail:s};
    if(isSpeaking()&&RXB_WAIT.test(s)){var rec=recentText(5000);if(rec&&overlap(toks(s),rec)>=0.99)return null;
      return {k:(NAR&&NAR.s&&NAR.s.dataset.agent)||CV.agent||speakerNow(),c:'wait',post:s,tail:s}}}return null}
function quickCmd(all){var q=qParse(all);
  if(q){var rec=recentText(5000);if(isEcho(q.tail)||(rec&&overlap(toks(q.tail),rec)>=0.8))q=null}
  var b=qBare(all);if(b&&(!q||b.c!==q.c))q=b;if(!q)return false;
  var now=Date.now(),dup=CV.qCmd===q.c&&now-(CV.qAt||0)<2500;
  CV.qLock=true;CV.qAt=now;if(dup)return true;CV.qCmd=q.c;cancelAuto();
  if(q.c==='wait'){if(CV.mode==='paused'&&CV.agent===q.k)return true;doPause(q.k)}else doGo(q.k);return true}
/* what was said after the last cue word, so "Sachin, wait, what about X?" still gets asked */
function qAfter(t){var s=toks(t).join(' '),m,end=-1;RXQ_ANY.lastIndex=0;while((m=RXQ_ANY.exec(s)))end=m.index+m[0].length;
  if(end<0)return s;return s.slice(end).replace(/^\s*(for )?(a |one )?(minute|second|moment|sec)\b/,'').replace(/^\s*please\b/,'').trim()}
function doPause(k){interrupt();CV.mode='paused';CV.agent=k;convHide();HOLO.end();setHudAgent(k);var n=(AG[k]||AG.aira).name;toast(n+' paused. Say “go ahead” to continue.')}
function doGo(k){if(CV.resume||CV.mode!=='idle'){resumeTalk(k);return}if(!isSpeaking())narrate(SL[cur])}
'''

STAGE_UI_JS = r'''
/* stage mode: the bar shows on mouse move; a small pill shows who is speaking or listening */
if(QUIET){(function(){var hT=null;var show=function(){document.body.classList.add('hudon');clearTimeout(hT);hT=setTimeout(function(){var h=document.getElementById('hud');if(h&&(h.matches(':hover')||h.contains(document.activeElement)))return show();document.body.classList.remove('hudon')},2600)};
  addEventListener('mousemove',show,{passive:true});
  var p=document.createElement('div');p.id='spk';p.setAttribute('aria-live','polite');p.innerHTML='<i></i><b></b><span></span><em class="lv"></em>';document.body.appendChild(p);
  setInterval(function(){var sp=false;try{sp=isSpeaking()}catch(e){}var m=CV.mode,k=(m!=='idle'&&CV.agent)||(NAR&&NAR.s&&NAR.s.dataset.agent)||speakerNow();var a=AG[k]||AG.aira;
    var st=m==='paused'?'Paused':m==='think'?'Thinking':(m==='soft'||m==='hold')?'Listening':sp?'Speaking':(m==='answered'?'Done':'');
    p.className=(st?'on':'')+(sp?' talk':'')+(m==='paused'?' paused':'');p.querySelector('i').style.background=a.color;p.querySelector('i').textContent=a.name[0];p.querySelector('b').textContent=a.name;p.querySelector('span').textContent=st},250)})()}
function toggleFS(){try{if(document.fullscreenElement)document.exitFullscreen();else document.documentElement.requestFullscreen().catch(function(){toast('Full screen is blocked here. Use the browser full-screen key (F11).')})}catch(e){}}
'''

def stage(h, R):
    h = R(h, "narrOn=false", "narrOn=true")
    h = R(h, 'id="bVoice" aria-label="Narrate the slides" aria-pressed="false" title="Narrate the slides (off by default)"',
             'id="bVoice" aria-label="Narration" aria-pressed="true" title="Narration on (click to mute)"')
    h = R(h, '</style>', STAGECSS + '</style>')
    # clicker: F5 / F toggle full screen; first key or click turns the microphone on
    h = R(h, "addEventListener('keydown',function(e){\n  cancelAuto();",
             "addEventListener('keydown',function(e){\n  var inField=e.target.closest&&e.target.closest('input,textarea');\n  if(e.key==='F5'||(!inField&&(e.key==='f'||e.key==='F')&&!e.metaKey&&!e.ctrlKey)){e.preventDefault();toggleFS();return}\n  if(QUIET&&dict&&!CV.live&&!CV.autoLive){CV.autoLive=true;toggleLive()}\n  cancelAuto();")
    h = R(h, "document.addEventListener('pointerdown',function(e){",
             "document.addEventListener('pointerdown',function(e){if(QUIET&&dict&&!CV.live&&!CV.autoLive&&!(e.target.closest&&e.target.closest('#bMic'))){CV.autoLive=true;toggleLive()}")
    # agents speak about 9% faster
    h = R(h, "var CLIP_RATE=1.1;", "var CLIP_RATE=1.15;")
    h = R(h, "function rateFor(key){return RATE[key]||1.1}", "function rateFor(key){return RATE[key]||1.15}")
    # instant cues
    h = R(h, "function onFinal(e){CV.buf+=(e&&e.text)||'';", "function onFinal(e){CV.buf+=' '+((e&&e.text)||'');quickCmd(CV.buf.trim());")
    h = R(h, "function onPartial(e){", QUICK_JS + "function onPartial(e){")
    h = R(h, "var all=(CV.buf+' '+t).trim();showHeard(all);", "var all=(CV.buf+' '+t).trim();showHeard(all);if(quickCmd(all))return;if(CV.qLock)return;")
    h = R(h, "function flushBuf(){var t=CV.buf.trim();CV.buf='';showHeard('');",
             "function flushBuf(){var t=CV.buf.trim();CV.buf='';showHeard('');var qd=CV.qLock;CV.qLock=false;if(!qd&&t&&quickCmd(t)){CV.qLock=false;qd=true}if(qd){if(qAfter(t).split(' ').filter(Boolean).length<3)return}")
    h = R(h, "if(CV.mode==='soft')return false;", "if(CV.mode==='soft')return false;\n  if(CV.mode==='paused')return true;")
    h = R(h, "(continue|carry on|go on|resume|proceed|", "(go ahead|continue|carry on|go on|resume|proceed|")
    h = R(h, "CV.mode='answered';convState('wait');talking(false);HOLO.done();autoProceed(k)};",
             "CV.mode='answered';convState('wait');talking(false);HOLO.done();if(CV.pausedForAnswer)relive();autoProceed(k)};")
    h = R(h, "toast('Live. Say a name, for example “Mansi, a question”, or press Q or ✋ to stop any agent and ask.')",
             "(function(){var n=(AG[speakerNow()]||AG.aira).name;toast('Live. Say “'+n+', wait” to stop, “'+n+', go ahead” to continue, or ask any agent by name.')})()")
    h = R(h, "window.__deck=", STAGE_UI_JS + "window.__deck=")
    return h

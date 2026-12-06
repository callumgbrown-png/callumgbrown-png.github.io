import json
def T(inputs, body, extra=""):
    return "window.TOOL={inputs:" + json.dumps(inputs) + ",calc:function(v){" + body + "}};" + extra

TAP = r"""
window.TOOL={custom:true,init:function(form,out){
 form.innerHTML='<button type="button" class="pri" id="tap" style="width:100%;font-size:22px;padding:34px 10px">Tap here</button><p class="hint">Or press any key (space bar works well). Tap at least 4 times. It resets after 2 seconds without a tap.</p><div class="btns"><button type="button" id="rst">Reset</button></div>';
 var times=[];
 function show(){ if(times.length<2){ out.innerHTML='<div class="big-num">–</div><p class="center hint">BPM. Keep tapping…</p>'; return; }
  var d=[]; for(var i=1;i<times.length;i++) d.push(times[i]-times[i-1]); var recent=d.slice(-8), avg=recent.reduce(function(a,b){return a+b;},0)/recent.length, all=(times[times.length-1]-times[0])/(times.length-1);
  var bpm=60000/avg; out.innerHTML='<div class="big-num">'+Math.round(bpm)+'</div><p class="center hint">BPM</p><div class="kpis"><div class="kpi"><span>Precise</span><b>'+fmt(bpm,1)+'</b></div><div class="kpi"><span>Average of all taps</span><b>'+fmt(60000/all,1)+'</b></div><div class="kpi"><span>Taps</span><b>'+times.length+'</b></div><div class="kpi"><span>Half / double time</span><b>'+Math.round(bpm/2)+' / '+Math.round(bpm*2)+'</b></div></div>'; }
 function tap(){ var t=performance.now(); if(times.length && t-times[times.length-1]>2000) times=[]; times.push(t); show(); }
 $('#tap').addEventListener('mousedown',function(e){e.preventDefault();tap();}); $('#tap').addEventListener('touchstart',function(e){e.preventDefault();tap();},{passive:false});
 document.addEventListener('keydown',function(e){ if(e.target.tagName==='INPUT'||e.repeat) return; if(e.code==='Space') e.preventDefault(); tap(); });
 $('#rst').addEventListener('click',function(){times=[];show();}); show(); }};
"""

METRO = r"""
window.TOOL={custom:true,init:function(form,out){
 form.innerHTML='<label class="field"><span>Tempo <small>(BPM)</small></span><input type="range" id="bpmr" min="30" max="260" value="100" style="padding:0"><input type="number" id="bpm" value="100" min="30" max="260" style="margin-top:6px"></label>'+
  '<div class="row"><label class="field"><span>Beats per bar</span><select id="beats"><option>2</option><option>3</option><option selected>4</option><option>5</option><option>6</option><option>7</option><option>12</option></select></label><label class="field"><span>Subdivision</span><select id="sub"><option value="1">None</option><option value="2">Eighths</option><option value="3">Triplets</option><option value="4">Sixteenths</option></select></label></div>'+
  '<label class="chk"><input type="checkbox" id="acc" checked> Accent the first beat</label><label class="field"><span>Volume</span><input type="range" id="vol" min="0" max="100" value="70" style="padding:0"></label>'+
  '<div class="btns"><button type="button" class="pri" id="go" style="min-width:120px">Start</button><button type="button" id="m5">−5</button><button type="button" id="p5">+5</button></div>';
 out.innerHTML='<div id="dots" style="display:flex;gap:10px;justify-content:center;margin:20px 0"></div><div class="big-num" id="big">100</div><p class="center hint" id="name">BPM · Andante</p>';
 var ctx=null, running=false, next=0, beat=0, sub=0, timer=null;
 function names(b){ return b<60?'Largo':b<66?'Larghetto':b<76?'Adagio':b<108?'Andante':b<120?'Moderato':b<156?'Allegro':b<176?'Vivace':b<200?'Presto':'Prestissimo'; }
 function dots(){ var n=+$('#beats').value, h=''; for(var i=0;i<n;i++) h+='<span id="d'+i+'" style="width:22px;height:22px;border-radius:50%;background:var(--line);display:inline-block"></span>'; $('#dots').innerHTML=h; }
 function setB(b){ b=Math.max(30,Math.min(260,Math.round(b)||100)); $('#bpm').value=b; $('#bpmr').value=b; $('#big').textContent=b; $('#name').textContent='BPM · '+names(b); }
 function click(t,kind){ var o=ctx.createOscillator(), g=ctx.createGain(), vol=$('#vol').value/100; o.frequency.value=kind===0?1500:kind===1?1000:700; g.gain.setValueAtTime(vol*(kind===2?0.4:1),t); g.gain.exponentialRampToValueAtTime(0.0001,t+0.05); o.connect(g); g.connect(ctx.destination); o.start(t); o.stop(t+0.06);
  var b=beat, isMain=kind!==2; if(isMain) setTimeout(function(){ $$('#dots span').forEach(function(d,i){ d.style.background=i===b?(b===0&&$('#acc').checked?'var(--acc-d)':'var(--acc)'):'var(--line)'; }); }, Math.max(0,(t-ctx.currentTime)*1000)); }
 function sched(){ var spb=60/+$('#bpm').value, s=+$('#sub').value, n=+$('#beats').value;
  while(next<ctx.currentTime+0.12){ click(next, sub===0?(beat===0&&$('#acc').checked?0:1):2); next+=spb/s; sub++; if(sub>=s){ sub=0; beat=(beat+1)%n; } } }
 $('#go').addEventListener('click',function(){ if(!ctx) ctx=new (window.AudioContext||window.webkitAudioContext)(); if(running){ clearInterval(timer); running=false; this.textContent='Start'; return; }
  ctx.resume(); running=true; this.textContent='Stop'; beat=0; sub=0; next=ctx.currentTime+0.06; timer=setInterval(sched,25); sched(); });
 $('#bpmr').addEventListener('input',function(){setB(this.value);}); $('#bpm').addEventListener('change',function(){setB(this.value);});
 $('#m5').addEventListener('click',function(){setB(+$('#bpm').value-5);}); $('#p5').addEventListener('click',function(){setB(+$('#bpm').value+5);});
 $('#beats').addEventListener('change',function(){beat=0;dots();}); dots(); setB(100); }};
"""

NOTE = r"""
var NN=['C','C♯/D♭','D','D♯/E♭','E','F','F♯/G♭','G','G♯/A♭','A','A♯/B♭','B'];
function noteNum(s){ var m=String(s).trim().match(/^([A-Ga-g])([#♯b♭]?)(-?\d)$/); if(!m) return NaN; var base={C:0,D:2,E:4,F:5,G:7,A:9,B:11}[m[1].toUpperCase()]; var acc=m[2]==='#'||m[2]==='♯'?1:m[2]==='b'||m[2]==='♭'?-1:0; return (+m[3]+1)*12+base+acc; }
window.TOOL={inputs:[
 {id:'mode',label:'Convert',type:'sel',opts:[['n','Note name to frequency'],['f','Frequency to nearest note']],val:'n'},
 {group:[{id:'note',label:'Note',type:'text',val:'A4',hint:'Like C4, F#3 or Bb5. Middle C is C4.'},{id:'hz',label:'Frequency',unit:'Hz',val:445}]},
 {id:'a4',label:'Tuning (A4)',unit:'Hz',val:440}],
calc:function(v){ need(v.a4>0,'Enter the A4 tuning.'); var n,f;
 if(v.mode==='n'){ n=noteNum(v.note); need(!isNaN(n),'Type a note like A4, C#3 or Bb5.'); f=v.a4*Math.pow(2,(n-69)/12); }
 else { need(v.hz>0,'Enter a frequency.'); var x=69+12*Math.log2(v.hz/v.a4); n=Math.round(x); f=v.hz; }
 var exact=v.a4*Math.pow(2,(n-69)/12), cents=1200*Math.log2(f/exact), name=NN[((n%12)+12)%12]+(Math.floor(n/12)-1);
 var rows=[]; for(var i=n-3;i<=n+3;i++) rows.push([(i===n?'<b>':'')+NN[((i%12)+12)%12]+(Math.floor(i/12)-1)+(i===n?'</b>':''),fmt(v.a4*Math.pow(2,(i-69)/12),2)+' Hz',i]);
 return {kpis:[[v.mode==='n'?'Frequency':'Nearest note',v.mode==='n'?fmt(f,2)+' Hz':name,v.mode==='f'?(cents>=0?'+':'')+fmt(cents,1)+' cents ('+(Math.abs(cents)<5?'in tune':cents>0?'sharp':'flat')+')':'',1],['Note',name,'MIDI '+n],['Wavelength',fmt(343/f,3)+' m','in air at 20°C'],['Period',fmt(1000/f,3)+' ms','']],table:{h:['Note','Frequency','MIDI'],r:rows},
 html:'<div class="btns"><button type="button" id="play">▶ Play '+fmt(f,1)+' Hz</button></div>'}; },
after:function(out){ var b=$('#play',out); if(!b) return; b.onclick=function(){ var f=parseFloat(this.textContent.replace(/[^0-9.]/g,'')), c=new (window.AudioContext||window.webkitAudioContext)(), o=c.createOscillator(), g=c.createGain(); o.frequency.value=f; g.gain.setValueAtTime(0.25,c.currentTime); g.gain.exponentialRampToValueAtTime(0.0001,c.currentTime+1.2); o.connect(g); g.connect(c.destination); o.start(); o.stop(c.currentTime+1.3); }; }};
"""

SITE = {
 "order": 11, "slug": "temposketch", "name": "TempoSketch", "letter": "♪", "accent": "#c23a6b", "cat": "MultimediaApplication",
 "tag": "Music", "blurb": "Tap tempo BPM counter, online metronome, delay and reverb time calculator, and note frequency converter for musicians and producers.",
 "tools": [
 {"file": "index.html", "nav": "Tap tempo", "short": "Find the BPM of any song",
  "title": "Tap Tempo: BPM Counter (tap or press a key) | TempoSketch",
  "h1": "Tap tempo BPM counter",
  "desc": "Find the BPM of a song by tapping along. Tap the button or press any key in time with the beat to get the tempo in beats per minute.",
  "lede": "Tap along with the beat, on the button or any key, to find a song's tempo in beats per minute.",
  "inlabel": "Tap", "outlabel": "Tempo",
  "js": TAP,
  "guide": """<h2>How tap tempo works</h2>
<p>Each tap records the time. The BPM is 60,000 divided by the average gap between taps in milliseconds. The big number averages your last eight taps, so it settles quickly and follows changes; the second figure averages every tap since you started.</p>
<p>Tap on the main beat (the kick drum or where you'd clap). If the number looks too fast or too slow, you may be tapping half or double time. Most pop and dance music is between 90 and 130 BPM.</p>""",
  "faq": [("How do I find the BPM of a song?", "Tap along to the beat for 10–15 seconds. Eight or more taps give an accurate figure."),
          ("Why is my BPM double what it should be?", "You're probably tapping on every eighth note (both kick and snare). Tap only on the main pulse, or halve the number."),
          ("Can I use the keyboard?", "Yes. Any key works, and the space bar is easiest.")]},
 {"file": "metronome.html", "nav": "Metronome", "short": "Free online metronome",
  "title": "Online Metronome (free, with accents & subdivisions) | TempoSketch",
  "h1": "Online metronome",
  "desc": "Free online metronome from 30 to 260 BPM with time signatures, accented first beat and eighth, triplet and sixteenth subdivisions. Accurate timing in your browser.",
  "lede": "A simple, accurate metronome. Set the tempo, beats per bar and subdivisions, and press Start.",
  "inlabel": "Settings", "outlabel": "Beat",
  "js": METRO,
  "guide": """<h2>Practising with a metronome</h2>
<p>Start slow enough to play a passage perfectly, then raise the tempo by 4–5 BPM at a time. Subdivisions help you keep time on fast runs and long notes: eighths split each beat in two, triplets in three and sixteenths in four.</p>
<p>This metronome schedules every click with your browser's audio clock rather than a timer, so it stays steady even if the page is busy.</p>
<h3>Tempo markings</h3>
<table><tr><th>Marking</th><th>BPM (roughly)</th></tr><tr><td>Largo</td><td>40–60</td></tr><tr><td>Adagio</td><td>66–76</td></tr><tr><td>Andante</td><td>76–108</td></tr><tr><td>Moderato</td><td>108–120</td></tr><tr><td>Allegro</td><td>120–156</td></tr><tr><td>Vivace</td><td>156–176</td></tr><tr><td>Presto</td><td>168–200</td></tr></table>""",
  "faq": [("Does the metronome work on phones?", "Yes. Turn off silent mode on iPhone, as browsers follow the ringer switch for web audio."),
          ("What time signatures does it support?", "Any number of beats per bar from 2 to 12. For 6/8, choose 6 beats, or 2 beats with triplets."),
          ("What tempo should I practise at?", "The fastest tempo you can play without mistakes. Speed comes from playing accurately and then slowly raising the tempo.")]},
 {"file": "delay-calculator.html", "nav": "Delay & reverb", "short": "Delay and reverb times from BPM",
  "title": "BPM to ms: Delay & Reverb Time Calculator | TempoSketch",
  "h1": "Delay and reverb time calculator",
  "desc": "Convert BPM to milliseconds for delay and reverb settings. Note values from whole notes to 1/64, including dotted and triplet timings, plus pre-delay and decay.",
  "lede": "Turn a song's tempo into delay times in milliseconds for every note value, including dotted and triplet notes, so your echoes land in time.",
  "js": T([{"id": "bpm", "label": "Tempo", "unit": "BPM", "val": 120}],
   r"""need(v.bpm>0,'Enter the tempo.'); var q=60000/v.bpm, L=[['Whole (1/1)',4],['Half (1/2)',2],['Quarter (1/4)',1],['Eighth (1/8)',0.5],['Sixteenth (1/16)',0.25],['1/32',0.125],['1/64',0.0625]];
return {kpis:[['Quarter note',fmt(q,1)+' ms','1 beat',1],['Dotted eighth',fmt(q*0.75,1)+' ms','the classic "U2" delay'],['Eighth note',fmt(q/2,1)+' ms',''],['One bar of 4/4',fmt(q*4/1000,3)+' s','']],
table:{h:['Note','Straight (ms)','Dotted (ms)','Triplet (ms)','Hz'],r:L.map(function(x){var t=q*x[1];return [x[0],fmt(t,1),fmt(t*1.5,1),fmt(t*2/3,1),fmt(1000/t,2)];})},
html:'<p><b>Reverb starting points at '+v.bpm+' BPM:</b> pre-delay '+fmt(q/16,1)+'–'+fmt(q/8,1)+' ms (1/64 to 1/32 note); decay about '+fmt(q*2/1000,2)+' s (half note) for a tight sound or '+fmt(q*4/1000,2)+' s (one bar) for a big one.</p>'};"""),
  "guide": """<h2>BPM to milliseconds</h2>
<p>One beat (a quarter note) lasts 60,000 ÷ BPM milliseconds: 500 ms at 120 BPM. Halve it for eighth notes, quarter it for sixteenths. A dotted note is 1.5 times as long, and a triplet is two-thirds as long.</p>
<p>Setting a delay to a note value makes the echoes sit on the beat instead of cluttering the mix. The dotted eighth (375 ms at 120 BPM) gives the rolling, rhythmic delay heard on many guitar parts. For reverb, setting the pre-delay and decay to note values keeps the tail breathing in time with the song.</p>""",
  "faq": [("What is 120 BPM in milliseconds?", "500 ms per beat (quarter note), 250 ms per eighth note and 375 ms per dotted eighth."),
          ("How do I calculate delay time from BPM?", "Divide 60,000 by the BPM for a quarter note, then multiply by the note value: × 0.5 for an eighth, × 0.75 for a dotted eighth."),
          ("What is a dotted eighth delay?", "A delay three-quarters of a beat long. Played against straight eighths, it creates a galloping, sixteenth-note feel.")]},
 {"file": "note-frequency.html", "nav": "Note frequency", "short": "Notes to Hz and back",
  "title": "Note Frequency Calculator (Hz to Note & Note to Hz) | TempoSketch",
  "h1": "Note frequency calculator",
  "desc": "Convert musical notes to frequency in Hz and frequencies to the nearest note with cents, for any A4 tuning (440, 432, 442 Hz). Play the tone in your browser.",
  "lede": "Find the frequency of any note, or the nearest note and how many cents sharp or flat a frequency is. Change the tuning reference for 432 or 442 Hz.",
  "js": NOTE,
  "guide": """<h2>Notes and frequencies</h2>
<p>In equal temperament each semitone multiplies the frequency by the twelfth root of 2 (about 1.0595), so an octave doubles it. With A4 tuned to 440 Hz, f = 440 × 2^((n − 69) ÷ 12), where n is the MIDI note number (A4 is 69, middle C is 60).</p>
<p>Cents measure smaller differences: 100 cents to a semitone. Most people can hear about 5–10 cents out of tune when two notes play together.</p>
<table><tr><th>Note</th><th>Hz (A4 = 440)</th></tr><tr><td>C4 (middle C)</td><td>261.63</td></tr><tr><td>E2 (low E, guitar)</td><td>82.41</td></tr><tr><td>A4</td><td>440</td></tr><tr><td>E4 (high E, guitar)</td><td>329.63</td></tr></table>""",
  "faq": [("What frequency is middle C?", "261.63 Hz with A4 at 440 Hz."),
          ("What frequencies are the guitar strings?", "In standard tuning: E2 82.41, A2 110, D3 146.83, G3 196, B3 246.94 and E4 329.63 Hz."),
          ("What is 432 Hz tuning?", "Tuning A4 to 432 Hz instead of 440 Hz, about 32 cents lower. Change the tuning box to see every note at 432 Hz.")]},
 ]}

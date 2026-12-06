C = r"""
function rnd(n){ var a=new Uint32Array(1); crypto.getRandomValues(a); return a[0]%n; }
function shuffle(a){ a=a.slice(); for(var i=a.length-1;i>0;i--){ var j=rnd(i+1), t=a[i]; a[i]=a[j]; a[j]=t; } return a; }
function names(s){ return String(s).split(/\n|,/).map(function(x){return x.trim();}).filter(Boolean); }
"""

TEAMS = C + r"""
window.TOOL={inputs:[{id:'t',label:'Names (one per line or comma-separated)',type:'area',val:'Aoife\nBen\nCiara\nDaniel\nEimear\nFinn\nGráinne\nHarry\nIsla\nJack\nKate\nLiam'},
 {group:[{id:'by',label:'Split by',type:'sel',opts:[['n','Number of teams'],['s','People per team']],val:'n'},{id:'k',label:'How many',val:3}]},
 {html:'<div class="btns"><button type="button" class="pri" id="again">Shuffle again</button></div>'}],
calc:function(v){ var L=names(v.t); need(L.length>=2,'Enter at least two names.'); var k=Math.max(1,Math.round(v.k)||1), n=v.by==='n'?Math.min(k,L.length):Math.ceil(L.length/k), S=shuffle(L), T=[]; for(var i=0;i<n;i++) T.push([]); S.forEach(function(x,i){ T[i%n].push(x); });
 var COLS=['#e76f51','#2a9d8f','#e9c46a','#264653','#8e44ad','#3a86ff','#fb5607','#06d6a0'], plain=T.map(function(t,i){return 'Team '+(i+1)+': '+t.join(', ');}).join('\n');
 return {html:'<div class="kpis">'+T.map(function(t,i){return '<div class="kpi" style="border-top:5px solid '+COLS[i%8]+'"><span>Team '+(i+1)+' · '+t.length+'</span><b style="font-size:16px;line-height:1.5">'+t.map(esc).join('<br>')+'</b></div>';}).join('')+'</div><div class="btns"><button type="button" onclick="copyText(this.dataset.t,this)" data-t="'+esc(plain)+'">Copy teams</button></div>'}; },
setup:function(form,run){ form.addEventListener('click',function(e){ if(e.target.id==='again') run(); }); }};
"""

DICE = C + r"""
var PIPS={1:[[50,50]],2:[[28,28],[72,72]],3:[[25,25],[50,50],[75,75]],4:[[28,28],[72,28],[28,72],[72,72]],5:[[27,27],[73,27],[50,50],[27,73],[73,73]],6:[[28,24],[72,24],[28,50],[72,50],[28,76],[72,76]]};
function face(n,s){ if(s!==6) return '<div style="width:62px;height:62px;border-radius:12px;background:var(--acc);color:#fff;display:grid;place-items:center;font-weight:800;font-size:24px">'+n+'</div>';
 return '<svg width="62" height="62" viewBox="0 0 100 100"><rect x="3" y="3" width="94" height="94" rx="18" fill="#fff" stroke="var(--acc)" stroke-width="5"/>'+PIPS[n].map(function(p){return '<circle cx="'+p[0]+'" cy="'+p[1]+'" r="9" fill="var(--acc-d)"/>';}).join('')+'</svg>'; }
var HIST=[];
window.TOOL={inputs:[{group:[{id:'n',label:'Number of dice',val:2},{id:'s',label:'Sides',type:'sel',opts:[['4','d4'],['6','d6'],['8','d8'],['10','d10'],['12','d12'],['20','d20'],['100','d100']],val:'6'},{id:'mod',label:'Add to total',val:0}]},
 {html:'<div class="btns"><button type="button" class="pri" id="again" style="font-size:18px;padding:12px 26px">Roll</button></div><p class="hint">Or press R. Uses your browser\'s secure random numbers, so every roll is fair.</p>'}],
calc:function(v){ var n=Math.max(1,Math.min(50,Math.round(v.n)||1)), s=+v.s, R=[]; for(var i=0;i<n;i++) R.push(rnd(s)+1); var tot=R.reduce(function(a,b){return a+b;},0)+(v.mod||0);
 HIST.unshift(n+'d'+s+(v.mod?(v.mod>0?'+':'')+v.mod:'')+': '+R.join(' + ')+(v.mod?' '+(v.mod>0?'+':'−')+' '+Math.abs(v.mod):'')+' = '+tot); HIST=HIST.slice(0,10);
 return {html:'<div style="display:flex;flex-wrap:wrap;gap:10px;justify-content:center;margin:6px 0 10px">'+R.map(function(r){return face(r,s);}).join('')+'</div><div class="big-num">'+tot+'</div><p class="center hint">total'+(n>1?' · average roll '+fmt((n*(s+1)/2),1):'')+'</p><h3 style="margin:10px 0 4px;font-size:15px">History</h3><div class="mono" style="font-size:13px;color:var(--muted)">'+HIST.map(esc).join('<br>')+'</div>'}; },
setup:function(form,run){ form.addEventListener('click',function(e){ if(e.target.id==='again') run(); }); document.addEventListener('keydown',function(e){ if((e.key==='r'||e.key==='R')&&e.target.tagName!=='INPUT'&&e.target.tagName!=='TEXTAREA') run(); }); }};
"""

PICKER = C + r"""
window.TOOL={inputs:[{id:'t',label:'Names or options',type:'area',val:'Pizza\nCurry\nTacos\nSushi\nBurgers\nPasta'},
 {group:[{id:'k',label:'How many to pick',val:1},{id:'rm',label:'Remove picked names from the list',type:'chk',val:false}]},
 {html:'<div class="btns"><button type="button" class="pri" id="again" style="font-size:18px;padding:12px 26px">Pick</button></div>'}],
calc:function(v){ var L=names(v.t); need(L.length,'Enter some names or options.'); var k=Math.max(1,Math.min(L.length,Math.round(v.k)||1)), P=shuffle(L).slice(0,k);
 return {html:'<div class="big-num" style="font-size:'+(k>1?34:52)+'px">'+P.map(esc).join('<br>')+'</div><p class="center hint">picked from '+L.length+'</p>',picked:P}; },
after:function(out,r){ if(window._rm&&r.picked){ var ta=$('#t'), left=names(ta.value).filter(function(x){return r.picked.indexOf(x)<0;}); ta.value=left.join('\n'); } window._rm=false; },
setup:function(form,run){ form.addEventListener('click',function(e){ if(e.target.id==='again'){ window._rm=$('#rm').checked; run(); } }); }};
"""

SANTA = C + r"""
function enc(o){ return btoa(unescape(encodeURIComponent(JSON.stringify(o)))).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,''); }
function dec(s){ s=s.replace(/-/g,'+').replace(/_/g,'/'); while(s.length%4) s+='='; return JSON.parse(decodeURIComponent(escape(atob(s)))); }
window.TOOL={custom:true,init:function(form,out){
 var h=location.hash.match(/r=([^&]+)/);
 if(h){ try{ var o=dec(h[1]); form.innerHTML='<p>Hi <b>'+esc(o.g)+'</b>! 🎁 Tap the button to see who you\'re buying for. Don\'t let anyone see your screen.</p><div class="btns"><button type="button" class="pri" id="rev" style="font-size:18px;padding:12px 26px">Reveal</button></div>';
   out.innerHTML='<p class="hint">Your name is hidden until you tap Reveal.</p>'; $('#rev').onclick=function(){ out.innerHTML='<p class="center">You\'re buying a present for</p><div class="big-num">'+esc(o.r)+'</div>'+(o.b?'<p class="center">Budget: <b>'+esc(o.b)+'</b></p>':'')+(o.d?'<p class="center">Exchange: <b>'+esc(o.d)+'</b></p>':'')+(o.n?'<p class="center hint">'+esc(o.n)+'</p>':''); };
   return; }catch(e){} }
 form.innerHTML='<label class="field"><span>Names (one per line)</span><textarea id="nm">Mam\nDad\nSiobhán\nConor\nAoife\nGran</textarea></label><label class="field"><span>Who shouldn\'t draw whom? <small>(optional)</small></span><textarea id="ex" style="min-height:70px" placeholder="Mam ! Dad">Mam ! Dad</textarea><p class="hint">One pair per line, like "Mam ! Dad" for couples. Works both ways.</p></label>'+
  '<div class="row"><label class="field"><span>Budget</span><input id="bud" value="€25"></label><label class="field"><span>Exchange date</span><input id="dt" value="Christmas Day"></label></div><label class="field"><span>Note for everyone <small>(optional)</small></span><input id="note" placeholder="e.g. No socks!"></label><div class="btns"><button type="button" class="pri" id="draw">Draw names</button></div>';
 $('#draw').onclick=function(){ var L=names($('#nm').value.replace(/,/g,'\n')); if(L.length<3){ out.innerHTML='<p class="err">Enter at least three names.</p>'; return; }
  if(new Set(L.map(function(x){return x.toLowerCase();})).size!==L.length){ out.innerHTML='<p class="err">Two people have the same name. Add an initial to tell them apart.</p>'; return; }
  var X={}; $('#ex').value.split('\n').forEach(function(l){ var p=l.split('!').map(function(s){return s.trim().toLowerCase();}); if(p.length===2&&p[0]&&p[1]){ X[p[0]+'|'+p[1]]=1; X[p[1]+'|'+p[0]]=1; } });
  var R=null; for(var t=0;t<5000&&!R;t++){ var S=shuffle(L), ok=L.every(function(g,i){ var r=S[i]; return r!==g&&!X[g.toLowerCase()+'|'+r.toLowerCase()]; }); if(ok) R=S; }
  if(!R){ out.innerHTML='<p class="err">No draw is possible with those exclusions. Remove some.</p>'; return; }
  var base=location.origin+location.pathname, rows=L.map(function(g,i){ var link=base+'#r='+enc({g:g,r:R[i],b:$('#bud').value,d:$('#dt').value,n:$('#note').value}); return '<div class="it" style="display:flex;gap:8px;align-items:center;margin:6px 0"><b style="min-width:90px">'+esc(g)+'</b><input readonly class="mono" value="'+esc(link)+'" style="font-size:12px"><button type="button" onclick="copyText(this.previousSibling.value,this)">Copy link</button></div>'; }).join('');
  out.innerHTML='<p>Names drawn. Send each person <b>their own link</b>; it shows only who they\'re buying for. Don\'t open the links yourself if you want it to stay a surprise for you too.</p>'+rows+'<p class="hint">Nobody draws themselves or anyone you excluded. Draw again to get new links.</p>'; };
 out.innerHTML='<p class="hint">Enter the names and press Draw names.</p>'; }};
"""

SITE = {
 "order": 20, "slug": "partysketch", "name": "PartySketch", "letter": "🎲", "accent": "#e4572e",
 "tag": "Games & groups", "blurb": "Secret Santa generator with private links, random team generator, dice roller and random name picker.",
 "tools": [
 {"file": "index.html", "nav": "Secret Santa", "short": "Draw names with a private link each",
  "title": "Secret Santa Generator: Free Name Draw with Private Links | PartySketch",
  "h1": "Secret Santa generator",
  "desc": "Free Secret Santa name draw, no sign-up or emails needed. Add names and exclusions (like couples), set a budget, and send everyone a private link that shows only who they're buying for.",
  "lede": "Draw names for Secret Santa or Kris Kindle in seconds. Add exclusions so couples don't get each other, set a budget, and send each person a private link that reveals only their own match. No sign-up and no email addresses.",
  "inlabel": "Your group", "outlabel": "The draw",
  "js": SANTA,
  "guide": """<h2>How the draw works</h2>
<p>The names are shuffled with your browser's secure random number generator until everyone has someone, nobody has themselves, and no excluded pair is matched. Each person then gets a link with their match encoded in it, so it works without accounts, emails or a server, and nothing is stored anywhere.</p>
<h3>Tips</h3>
<ul><li>Send links by WhatsApp or text, one to each person.</li><li>If you're taking part too, don't open other people's links.</li><li>The link contains the answer in coded form, so someone determined could decode it. It's for fun among family and friends, not for prizes.</li></ul>""",
  "faq": [("Do people need to sign up or give an email address?", "No. You copy each person's link and send it however you like."),
          ("Can I stop couples from drawing each other?", "Yes. Add a line like 'Mam ! Dad' for each pair. It works both ways."),
          ("What is Kris Kindle?", "The Irish name for Secret Santa. Each person draws a name and buys a present for that person.")]},
 {"file": "team-generator.html", "nav": "Team generator", "short": "Split a list into random teams",
  "title": "Random Team Generator: Split Names into Teams | PartySketch",
  "h1": "Random team generator",
  "desc": "Split a list of names into random, evenly sized teams. Choose the number of teams or people per team, shuffle again, and copy the result.",
  "lede": "Paste a list of names and split them into random teams of even size. Pick the number of teams or the team size.",
  "inlabel": "Names", "outlabel": "Teams",
  "js": TEAMS,
  "guide": """<h2>Fair, random teams</h2>
<p>The list is shuffled with a cryptographically secure random number generator, then people are dealt into teams one at a time, like dealing cards. That keeps team sizes within one person of each other. 12 people in 3 teams gives three teams of 4; 13 people gives 5, 4 and 4.</p>
<p>Useful for five-a-side, quiz nights, classroom groups and workshop breakout rooms.</p>""",
  "faq": [("Are the teams really random?", "Yes. They use crypto.getRandomValues, the same random source browsers use for security."),
          ("Can I make teams of a set size?", "Yes. Choose 'People per team'. If the numbers don't divide evenly, some teams have one fewer."),
          ("Can I balance teams by skill?", "Not automatically. List the strongest players first and deal them out by hand, then shuffle the rest.")]},
 {"file": "dice-roller.html", "nav": "Dice roller", "short": "Roll d4 to d100, any number of dice",
  "title": "Online Dice Roller (d6, d20, d100) | PartySketch",
  "h1": "Dice roller",
  "desc": "Roll virtual dice online: up to 50 dice of 4, 6, 8, 10, 12, 20 or 100 sides with a modifier, a total and roll history. For board games and D&D.",
  "lede": "Roll any number of dice, from d4 to d100, with a modifier for role-playing games. Press R to roll again.",
  "inlabel": "Dice", "outlabel": "Roll",
  "js": DICE,
  "guide": """<h2>Dice notation</h2>
<p>Role-playing games write dice as NdS+M: roll N dice with S sides and add M. 2d6+3 means roll two six-sided dice and add 3, giving 5 to 15. The average of one die is (S + 1) ÷ 2, so 2d6 averages 7, and 7 is the most common total.</p>
<p>Every roll uses your browser's cryptographically secure random number generator, so there's no pattern or bias.</p>""",
  "faq": [("Is the dice roller fair?", "Yes. Each die is an independent, uniformly random number from crypto.getRandomValues."),
          ("What is a d20?", "A 20-sided die, used for most checks in Dungeons & Dragons."),
          ("What's the most likely total with two dice?", "7. Six of the 36 possible combinations add up to 7.")]},
 {"file": "name-picker.html", "nav": "Name picker", "short": "Pick a random name or option",
  "title": "Random Name Picker (pick a winner or decide) | PartySketch",
  "h1": "Random name picker",
  "desc": "Pick one or more random names from a list for raffles, giveaways, classroom questions or deciding what's for dinner. Option to remove each winner from the list.",
  "lede": "Pick a random name for a raffle, a giveaway or a classroom question, or let it decide what's for dinner.",
  "inlabel": "List", "outlabel": "Picked",
  "js": PICKER,
  "guide": """<h2>Picking fairly</h2>
<p>The list is shuffled with a cryptographically secure random generator and the first names are taken, so each name has an equal chance. Tick "remove picked names" to draw several winners in turn without repeats, or for classroom cold-calling so everyone gets a go.</p>
<p>For a public giveaway, share your screen or record the draw so entrants can see it's fair.</p>""",
  "faq": [("Can I pick more than one winner?", "Yes. Set how many to pick; nobody is picked twice in the same draw."),
          ("Does a name listed twice have double the chance?", "Yes. Each line is one entry, so list someone twice to give them two entries."),
          ("Is it random?", "Yes, using your browser's secure random number generator.")]},
 ]}

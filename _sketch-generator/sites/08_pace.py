import json
def T(inputs, body, extra=""):
    return "window.TOOL={inputs:" + json.dumps(inputs) + ",calc:function(v){" + body + "}};" + extra

C = r"""
function pt(s){ s=String(s||'').trim(); if(!s) return NaN; var p=s.split(':').map(Number); if(p.some(isNaN)) return NaN; return p.reduce(function(a,x){return a*60+x;},0); }
function ft(sec,dec){ if(!isFinite(sec)) return '–'; var neg=sec<0; sec=Math.abs(sec); var h=Math.floor(sec/3600), m=Math.floor(sec%3600/60), s=sec%60; s=dec?s.toFixed(1):Math.round(s); if(s>=60){s=dec?'0.0':0;m++;} if(m>=60){m=0;h++;}
 var ss=(+s<10?'0':'')+s; return (neg?'−':'')+(h?h+':'+(m<10?'0':'')+m:m)+':'+ss; }
var DIST={'5k':5,'10k':10,'half':21.0975,'mar':42.195,'mile':1.609344,'1500':1.5,'15k':15,'10mi':16.09344,'custom':0};
var DOPT=[['5k','5K'],['10k','10K'],['half','Half marathon'],['mar','Marathon'],['mile','1 mile'],['1500','1500 m'],['15k','15K'],['10mi','10 miles'],['custom','Other (km)']];
function dist(v,a,b){ return v[a]==='custom'?v[b]:DIST[v[a]]; }
"""
DOPT = [["5k", "5K"], ["10k", "10K"], ["half", "Half marathon"], ["mar", "Marathon"], ["mile", "1 mile"], ["1500", "1500 m"], ["15k", "15K"], ["10mi", "10 miles"], ["custom", "Other (km)"]]

SITE = {
 "order": 8, "slug": "pacesketch", "name": "PaceSketch", "letter": "P", "accent": "#e0533d", "cat": "HealthApplication",
 "tag": "Running", "blurb": "Running pace calculator, race time predictor, split times and treadmill speed converter for 5K to marathon.",
 "tools": [
 {"file": "index.html", "nav": "Pace", "short": "Pace, time or distance",
  "title": "Running Pace Calculator (min/km & min/mile) | PaceSketch",
  "h1": "Running pace calculator",
  "desc": "Free running pace calculator. Enter distance and time to get your pace per km and per mile, or work out finish time from a target pace, for 5K, 10K, half marathon and marathon.",
  "lede": "Enter any two of distance, time and pace to get the third. Works in minutes per kilometre and per mile, with speed in km/h and mph.",
  "js": T([
    {"id": "find", "label": "Work out", "type": "sel", "opts": [["pace", "Pace (from distance and time)"], ["time", "Finish time (from distance and pace)"], ["dist", "Distance (from time and pace)"]], "val": "pace"},
    {"group": [{"id": "d", "label": "Distance", "type": "sel", "opts": DOPT, "val": "10k"}, {"id": "dc", "label": "Other distance", "unit": "km", "val": ""}]},
    {"group": [{"id": "t", "label": "Time", "type": "text", "unit": "h:mm:ss", "val": "52:30"}, {"id": "p", "label": "Pace", "type": "text", "unit": "mm:ss", "val": "5:15"}]},
    {"id": "pu", "label": "Pace is per", "type": "sel", "opts": [["km", "kilometre"], ["mi", "mile"]], "val": "km"}],
   r"""var unit=v.pu==='mi'?1.609344:1, D, T, P;
if(v.find==='pace'){ D=dist(v,'d','dc'); T=pt(v.t); need(D>0,'Choose or enter a distance.'); need(T>0,'Enter a time like 52:30 or 1:45:00.'); P=T/D; }
else if(v.find==='time'){ D=dist(v,'d','dc'); P=pt(v.p)/unit; need(D>0,'Choose or enter a distance.'); need(P>0,'Enter a pace like 5:15.'); T=P*D; }
else { T=pt(v.t); P=pt(v.p)/unit; need(T>0&&P>0,'Enter a time and a pace.'); D=T/P; }
var kmh=D/(T/3600);
return {kpis:[[v.find==='pace'?'Pace':v.find==='time'?'Finish time':'Distance',v.find==='pace'?ft(P)+' /km':v.find==='time'?ft(T):fmt(D,2)+' km',v.find==='pace'?ft(P*1.609344)+' per mile':v.find==='dist'?fmt(D/1.609344,2)+' miles':'',1],
 ['Pace per km',ft(P),''],['Pace per mile',ft(P*1.609344),''],['Speed',fmt(kmh,2)+' km/h',fmt(kmh/1.609344,2)+' mph'],['Time',ft(T),fmt(D,2)+' km']],
 table:{h:['Distance','Time at this pace'],r:[['1 km',ft(P)],['1 mile',ft(P*1.609344)],['5K',ft(P*5)],['10K',ft(P*10)],['Half marathon',ft(P*21.0975)],['Marathon',ft(P*42.195)]]}};""", C),
  "guide": """<h2>Pace, speed and time</h2>
<p>Pace is time per distance (minutes per kilometre); speed is distance per time (km/h). They're the same thing upside down: a 5:00/km pace is 12 km/h. Finish time is pace × distance, so 5:15/km over 10 km is 52:30.</p>
<h3>Common target paces</h3>
<table><tr><th>Goal</th><th>Pace per km</th><th>Pace per mile</th></tr><tr><td>Sub-30 5K</td><td>6:00</td><td>9:39</td></tr><tr><td>Sub-25 5K</td><td>5:00</td><td>8:03</td></tr><tr><td>Sub-50 10K</td><td>5:00</td><td>8:03</td></tr><tr><td>Sub-2 half marathon</td><td>5:41</td><td>9:09</td></tr><tr><td>Sub-4 marathon</td><td>5:41</td><td>9:09</td></tr><tr><td>Sub-3 marathon</td><td>4:16</td><td>6:52</td></tr></table>""",
  "faq": [("What pace do I need for a sub-2 hour half marathon?", "5:41 per km, or 9:09 per mile. Aim a few seconds faster to allow for weaving and GPS drift."),
          ("What pace is a 4 hour marathon?", "5:41 per km, or 9:09 per mile."),
          ("How do I convert min/km to min/mile?", "Multiply by 1.609. A 5:00/km pace is 8:03 per mile.")]},
 {"file": "race-predictor.html", "nav": "Race predictor", "short": "Predict 5K to marathon times",
  "title": "Race Time Predictor (5K, 10K, Half, Marathon) | PaceSketch",
  "h1": "Race time predictor",
  "desc": "Predict your 5K, 10K, half marathon and marathon times from a recent race, using Riegel's formula, with pace for each distance.",
  "lede": "Enter a recent race result to predict your time at other distances using Peter Riegel's formula, the method most race predictors use.",
  "js": T([
    {"group": [{"id": "d", "label": "Race you ran", "type": "sel", "opts": DOPT, "val": "10k"}, {"id": "dc", "label": "Other distance", "unit": "km", "val": ""}]},
    {"id": "t", "label": "Your time", "type": "text", "unit": "h:mm:ss", "val": "50:00"},
    {"id": "k", "label": "Fatigue factor", "type": "sel", "opts": [["1.06", "1.06 (standard)"], ["1.04", "1.04 (very well trained for long races)"], ["1.08", "1.08 (less endurance training)"]], "val": "1.06"}],
   r"""var D=dist(v,'d','dc'), T=pt(v.t), k=+v.k; need(D>0,'Choose or enter a distance.'); need(T>0,'Enter your time like 50:00.');
var L=[['1 mile',1.609344],['5K',5],['10K',10],['15K',15],['10 miles',16.09344],['Half marathon',21.0975],['30K',30],['Marathon',42.195]];
var rows=L.map(function(x){var t=T*Math.pow(x[1]/D,k); return [x[0]+(Math.abs(x[1]-D)<1e-6?' (yours)':''),ft(t),ft(t/x[1])+' /km',ft(t/x[1]*1.609344)+' /mi'];});
var hm=T*Math.pow(21.0975/D,k), m=T*Math.pow(42.195/D,k);
return {kpis:[['Half marathon',ft(hm),ft(hm/21.0975)+' /km',1],['Marathon',ft(m),ft(m/42.195)+' /km'],['10K',ft(T*Math.pow(10/D,k)),''],['5K',ft(T*Math.pow(5/D,k)),'']],table:{h:['Distance','Predicted time','Pace /km','Pace /mile'],r:rows},
note:'T₂ = T₁ × (D₂ ÷ D₁)^'+k+'. Predictions assume you\'ve trained for the longer distance. Marathon predictions from short races are often optimistic.'};""", C),
  "guide": """<h2>Riegel's formula</h2>
<p>In 1977 the engineer Peter Riegel found that race times grow slightly faster than distance: T₂ = T₁ × (D₂ ÷ D₁)^1.06. Doubling the distance takes about 2.08 times as long, not twice as long, because pace slows a little as races get longer.</p>
<p>From a 50:00 10K, the formula predicts about 1:50:20 for a half marathon and 3:50:00 for a marathon.</p>
<h3>How accurate is it?</h3>
<p>It works best between 5K and the half marathon, and when the race you're predicting from is recent and run all-out. For the marathon it assumes proper long-run training. Many runners are 5–10 minutes slower than predicted on their first marathon, so a fatigue factor of 1.07–1.08 is more realistic for them.</p>""",
  "faq": [("What marathon time does a 50 minute 10K predict?", "About 3:50 with the standard formula. First-time marathoners often run 4:00–4:10."),
          ("What half marathon time does a 25 minute 5K predict?", "About 1:55."),
          ("Is the race predictor accurate?", "For similar distances, usually within a couple of minutes. The further apart the distances, and the less you've trained for the longer one, the less accurate it gets.")]},
 {"file": "splits.html", "nav": "Split times", "short": "Even and negative splits",
  "title": "Race Split Calculator (even & negative splits) | PaceSketch",
  "h1": "Race split calculator",
  "desc": "Make a split table for any race and goal time: even pace or a negative split, with time at every km or mile. Print it or copy it for race day.",
  "lede": "Turn a goal time into a split for every kilometre or mile, with even pacing or a negative split where you finish faster than you start.",
  "js": T([
    {"group": [{"id": "d", "label": "Race", "type": "sel", "opts": DOPT, "val": "half"}, {"id": "dc", "label": "Other distance", "unit": "km", "val": ""}]},
    {"id": "t", "label": "Goal time", "type": "text", "unit": "h:mm:ss", "val": "1:55:00"},
    {"group": [{"id": "u", "label": "Splits every", "type": "sel", "opts": [["km", "Kilometre"], ["mi", "Mile"], ["5", "5 km"]], "val": "km"}, {"id": "neg", "label": "Negative split", "unit": "% faster 2nd half", "val": 2}]}],
   r"""var D=dist(v,'d','dc'), T=pt(v.t); need(D>0,'Choose or enter a distance.'); need(T>0,'Enter a goal time like 1:55:00.');
var step=v.u==='mi'?1.609344:v.u==='5'?5:1, n=(v.neg||0)/100, p1=T/(D/2*(1+(1-n))), p2=p1*(1-n), rows=[], cum=0, x=0;
// p1 = first-half pace, p2 = second-half pace, so that D/2*p1 + D/2*p2 = T
p1=T/(D/2*(2-n)); p2=p1*(1-n);
while(x<D-1e-9){ var nx=Math.min(D,x+step), seg=0; var a=x,b=nx; if(b<=D/2) seg=(b-a)*p1; else if(a>=D/2) seg=(b-a)*p2; else seg=(D/2-a)*p1+(b-D/2)*p2; cum+=seg;
 rows.push([(v.u==='mi'?fmt(nx/1.609344,2)+' mi':fmt(nx,nx%1?2:0)+' km'),ft(seg),ft(cum)]); x=nx; }
var plain=rows.map(function(r){return r[0]+'\t'+r[1]+'\t'+r[2];}).join('\n');
return {kpis:[['Goal',ft(T),fmt(D,2)+' km',1],['First half pace',ft(p1)+' /km',ft(p1*1.609344)+' /mi'],['Second half pace',ft(p2)+' /km',ft(p2*1.609344)+' /mi'],['Halfway time',ft(D/2*p1),'']],
table:{h:['Split','Split time','Elapsed'],r:rows},html:'<div class="btns"><button type="button" onclick="copyText(this.dataset.t,this)" data-t="'+esc(plain)+'">Copy splits</button><button type="button" onclick="print()">Print</button></div>'};""", C),
  "guide": """<h2>Even or negative splits?</h2>
<p>Most coaches recommend running the second half of a race the same speed as or slightly faster than the first (a negative split). Going out too fast burns energy you need later, and the slowdown at the end usually costs more than you gained.</p>
<p>A 2% negative split for a 1:55 half marathon means a first half at about 5:30/km and a second half at about 5:24/km. Set it to 0 for perfectly even splits.</p>
<p>Courses with hills, and GPS watches that measure slightly long, make real splits drift. Use the elapsed times at each marker to check you're on target, rather than each individual split.</p>""",
  "faq": [("What is a negative split?", "Running the second half of a race faster than the first. It's the most efficient way to race distances from 5K to the marathon."),
          ("How much faster should the second half be?", "1–3% is typical. A bigger difference usually means the first half was too slow."),
          ("Can I print the splits?", "Yes. Use the Print button and fold the table into a pace band, or copy it into a spreadsheet.")]},
 {"file": "treadmill.html", "nav": "Treadmill", "short": "km/h and mph to pace",
  "title": "Treadmill Pace Converter (km/h, mph to min/km) | PaceSketch",
  "h1": "Treadmill pace converter",
  "desc": "Convert treadmill speed in km/h or mph to running pace per km and per mile, with an incline adjustment to match outdoor running.",
  "lede": "Convert a treadmill's speed to running pace, or a target pace to the speed to set. Add incline to see the equivalent flat-ground pace.",
  "js": T([
    {"group": [{"id": "s", "label": "Treadmill speed", "val": 10}, {"id": "u", "label": "Unit", "type": "sel", "opts": [["kmh", "km/h"], ["mph", "mph"]], "val": "kmh"}]},
    {"id": "inc", "label": "Incline", "unit": "%", "val": 1, "hint": "1% roughly makes up for having no wind resistance."}],
   r"""need(v.s>0,'Enter a speed.'); var kmh=v.u==='mph'?v.s*1.609344:v.s, P=3600/kmh, i=v.inc||0;
// rough metabolic adjustment (ACSM running equation): each 1% grade ~ adds 0.9*speed*0.01 /0.2 of horizontal cost
var eq=kmh*(1+0.9*i/100/0.2), Pe=3600/eq;
var rows=[]; for(var s=6;s<=20;s+=1){ rows.push([fmt(s,0)+' km/h',fmt(s/1.609344,1)+' mph',ft(3600/s)+' /km',ft(3600/s*1.609344)+' /mi']); }
return {kpis:[['Pace',ft(P)+' /km',ft(P*1.609344)+' per mile',1],['Speed',fmt(kmh,2)+' km/h',fmt(kmh/1.609344,2)+' mph'],['Same effort on a flat belt',ft(Pe)+' /km',i?'at '+i+'% incline':'no incline']],table:{h:['km/h','mph','Pace /km','Pace /mile'],r:rows},
note:'The flat-belt equivalent uses the ACSM running equation and is a rough guide. A 1% incline roughly makes up for the lack of air resistance indoors, so at 1% the pace shown at the top is close to the same pace outdoors.'};""", C),
  "guide": """<h2>Treadmill speed to pace</h2>
<p>Pace in minutes per km is 60 ÷ speed in km/h. 10 km/h is 6:00/km; 12 km/h is 5:00/km. For miles, use 60 ÷ mph: 6 mph is a 10:00 mile.</p>
<h3>Should I use an incline?</h3>
<p>Running outdoors you push through air and the ground doesn't move under you, so the same pace is a little harder. Research by Jones and Doust (1996) found a 1% incline makes treadmill running roughly equal to flat outdoor running at most training speeds.</p>""",
  "faq": [("What pace is 10 km/h?", "6:00 per km, or 9:39 per mile."),
          ("What pace is 6 mph?", "10:00 per mile, or 6:13 per km."),
          ("Is running on a treadmill easier?", "Slightly, because there's no air resistance. Setting a 1% incline is the usual way to even it out.")]},
 ]}

import json
def T(inputs, body, extra=""):
    return "window.TOOL={inputs:" + json.dumps(inputs) + ",calc:function(v){" + body + "}};" + extra

WH = [["2096", "700×23c road"], ["2105", "700×25c road"], ["2136", "700×28c road"], ["2155", "700×32c gravel/hybrid"], ["2168", "700×35c hybrid"], ["2200", "700×40c gravel"],
      ["2298", "29×2.2 MTB"], ["2180", "27.5×2.25 MTB"], ["2068", "26×2.1 MTB"], ["1515", "20×1.75 BMX/kids"], ["c", "Custom circumference"]]
C = r"""
function circ(v){ var c=v.wh==='c'?v.cc:+v.wh; need(c>0,'Enter the wheel circumference in mm.'); return c; }
function nums(s){ return String(s).split(/[^0-9.]+/).map(Number).filter(function(x){return x>0;}); }
"""

SITE = {
 "order": 9, "slug": "gearsketch", "name": "GearSketch", "letter": "G", "accent": "#0e7c9c", "cat": "HealthApplication",
 "tag": "Cycling", "blurb": "Bike gear calculator (gear inches, development, speed at cadence) and a climb gradient and power calculator.",
 "tools": [
 {"file": "index.html", "nav": "Gear calculator", "short": "Gear inches, development and speed for every gear",
  "title": "Bike Gear Calculator: Gear Inches, Ratios & Speed | GearSketch",
  "h1": "Bike gear calculator",
  "desc": "Free bicycle gear calculator. Enter your chainrings and cassette to get gear ratio, gear inches, metres of development and speed at any cadence for every gear.",
  "lede": "Enter your chainrings, cassette and wheel size to see the ratio, gear inches, development and speed at your cadence for every gear combination.",
  "wide": False,
  "js": T([
    {"id": "cr", "label": "Chainrings (teeth)", "type": "text", "val": "50, 34", "hint": "Separate with commas"},
    {"id": "cs", "label": "Cassette cogs (teeth)", "type": "text", "val": "11,12,13,14,15,17,19,21,24,28,32"},
    {"group": [{"id": "wh", "label": "Wheel and tyre", "type": "sel", "opts": WH, "val": "2105"}, {"id": "cc", "label": "Custom circumference", "unit": "mm", "val": ""}]},
    {"group": [{"id": "cad", "label": "Cadence", "unit": "rpm", "val": 90}, {"id": "show", "label": "Table shows", "type": "sel", "opts": [["gi", "Gear inches"], ["dev", "Development (m)"], ["kmh", "Speed (km/h)"], ["mph", "Speed (mph)"], ["ratio", "Ratio"]], "val": "kmh"}]}],
   r"""var C=circ(v), R=nums(v.cr), S=nums(v.cs).sort(function(a,b){return a-b;}); need(R.length&&S.length,'Enter at least one chainring and one cog.'); var dia=C/Math.PI/25.4;
function val(r,s){ var ratio=r/s; return {ratio:ratio,gi:ratio*dia,dev:ratio*C/1000,kmh:ratio*C/1e6*v.cad*60,mph:ratio*C/1e6*v.cad*60/1.609344}; }
var hi=val(Math.max.apply(0,R),S[0]), lo=val(Math.min.apply(0,R),S[S.length-1]), dp={gi:1,dev:2,kmh:1,mph:1,ratio:2}[v.show];
return {kpis:[['Highest gear',fmt(hi.gi,1)+' in',fmt(hi.kmh,1)+' km/h at '+v.cad+' rpm',1],['Lowest gear',fmt(lo.gi,1)+' in',fmt(lo.kmh,1)+' km/h · ratio '+fmt(lo.ratio,2)],['Range',fmt(hi.ratio/lo.ratio*100,0)+'%','highest ÷ lowest'],['Wheel',fmt(C,0)+' mm',fmt(dia,1)+' in diameter']],
table:{h:['Cog'].concat(R.map(function(r){return r+'T';})),r:S.map(function(s){return [s+'T'].concat(R.map(function(r){return fmt(val(r,s)[v.show],dp);}));})}};""", C),
  "guide": """<h2>Gear ratio, gear inches and development</h2>
<p><b>Gear ratio</b> is chainring teeth ÷ cog teeth: 50 × 11 is 4.55, so the wheel turns 4.55 times per pedal stroke. <b>Gear inches</b> multiplies that by the wheel diameter in inches, an old way of comparing gears across wheel sizes: 50 × 11 on a 700×25c wheel is about 120 inches. <b>Development</b> (or rollout) is how far the bike travels per pedal turn: ratio × wheel circumference, about 9.6 m for 50 × 11.</p>
<p>Speed is development × cadence: 9.6 m × 90 rpm × 60 = 52 km/h.</p>
<h3>Which gears do I need?</h3>
<table><tr><th>Riding</th><th>Low gear (gear inches)</th></tr><tr><td>Flat roads, fit rider</td><td>35–40</td></tr><tr><td>Rolling hills</td><td>28–32</td></tr><tr><td>Long climbs, touring with bags</td><td>20–25</td></tr><tr><td>Steep off-road</td><td>under 20</td></tr></table>""",
  "faq": [("What is a good low gear for climbing?", "Under about 30 gear inches for hilly roads, for example 34 × 32 on a road bike (about 28 in). Loaded touring bikes go below 20 in."),
          ("How fast is 50x11 at 90 rpm?", "About 52 km/h (32 mph) on a 700×25c wheel."),
          ("What tyre circumference should I use?", "The list covers common sizes. For the most accurate figure, roll the wheel one full turn on the ground with you sitting on the bike and measure the distance in mm.")]},
 {"file": "cadence-speed.html", "nav": "Cadence & speed", "short": "Speed at any cadence, or cadence for a speed",
  "title": "Cycling Cadence and Speed Calculator | GearSketch",
  "h1": "Cycling cadence and speed calculator",
  "desc": "Find your cycling speed for a gear and cadence, or the cadence needed to hold a target speed, for any chainring, cog and wheel.",
  "lede": "Find how fast you go in one gear at any cadence, or what cadence you need to hold a target speed.",
  "js": T([
    {"group": [{"id": "r", "label": "Chainring", "unit": "teeth", "val": 50}, {"id": "s", "label": "Cog", "unit": "teeth", "val": 17}]},
    {"group": [{"id": "wh", "label": "Wheel and tyre", "type": "sel", "opts": WH, "val": "2105"}, {"id": "cc", "label": "Custom circumference", "unit": "mm", "val": ""}]},
    {"group": [{"id": "cad", "label": "Cadence", "unit": "rpm", "val": 90}, {"id": "tgt", "label": "Target speed", "unit": "km/h", "val": 30}]}],
   r"""var C=circ(v); need(v.r>0&&v.s>0,'Enter the chainring and cog.'); var dev=v.r/v.s*C/1000, spd=dev*(v.cad||0)*60/1000, need_=v.tgt>0?v.tgt*1000/60/dev:NaN;
var rows=[60,70,80,90,100,110,120].map(function(c){return [c+' rpm',fmt(dev*c*60/1000,1)+' km/h',fmt(dev*c*60/1000/1.609344,1)+' mph'];});
return {kpis:[['Speed at '+v.cad+' rpm',fmt(spd,1)+' km/h',fmt(spd/1.609344,1)+' mph',1],['Cadence for '+fmt(v.tgt,1)+' km/h',fmt(need_,0)+' rpm',''],['Development',fmt(dev,2)+' m','per pedal turn']],table:{h:['Cadence','Speed','mph'],r:rows}};""", C),
  "guide": """<h2>Speed from cadence</h2>
<p>Speed (km/h) = development (m) × cadence (rpm) × 60 ÷ 1000. Development is chainring ÷ cog × wheel circumference. In 50 × 17 on a 700×25c wheel, development is 6.19 m, so 90 rpm gives 33.4 km/h.</p>
<p>Most riders are comfortable at 80–95 rpm on the flat. Lower cadences push harder on the muscles; higher cadences load the heart and lungs more.</p>""",
  "faq": [("What is a good cycling cadence?", "80–95 rpm is typical for road cycling. Climbing cadences are often 70–85 rpm."),
          ("What cadence do I need for 30 km/h?", "In 50 × 17 on a 700×25c wheel, about 81 rpm. In a bigger gear it's lower."),
          ("Does cadence matter?", "Spinning a lower gear faster usually feels easier on the legs over long rides, but the best cadence varies from rider to rider.")]},
 {"file": "climb.html", "nav": "Climb & power", "short": "Gradient, VAM and estimated watts",
  "title": "Climb Calculator: Gradient, VAM & Power (W/kg) | GearSketch",
  "h1": "Climb gradient and power calculator",
  "desc": "Work out a climb's average gradient, your climbing speed (VAM) and estimated power in watts and W/kg from distance, elevation gain, time and weight.",
  "lede": "Enter a climb's length and height gain to get its average gradient. Add your time and weight to estimate your power, W/kg and VAM.",
  "js": T([
    {"group": [{"id": "d", "label": "Climb length", "unit": "km", "val": 5}, {"id": "h", "label": "Elevation gain", "unit": "m", "val": 350}]},
    {"group": [{"id": "t", "label": "Your time", "type": "text", "unit": "mm:ss", "val": "22:30"}, {"id": "m", "label": "Rider weight", "unit": "kg", "val": 75}]},
    {"group": [{"id": "b", "label": "Bike and kit", "unit": "kg", "val": 9}, {"id": "pos", "label": "Position", "type": "sel", "opts": [["0.40", "On the hoods"], ["0.32", "On the drops"], ["0.50", "Upright / MTB"]], "val": "0.40"}]}],
   r"""need(v.d>0&&v.h>=0,'Enter the climb length and height.'); var g=v.h/(v.d*1000), k=[['Average gradient',fmt(g*100,1)+'%','',1]];
var s=String(v.t||'').split(':').map(Number).reduce(function(a,x){return a*60+x;},0);
if(s>0&&v.m>0){ var vel=v.d*1000/s, M=v.m+(v.b||0), th=Math.atan(g), grav=M*9.81*vel*(Math.sin(th)+0.005*Math.cos(th)), aero=0.5*1.225*(+v.pos)*Math.pow(vel,3), P=(grav+aero)/0.97;
 k.push(['Estimated power',fmt(P,0)+' W',fmt(P/v.m,2)+' W/kg']); k.push(['Speed',fmt(vel*3.6,1)+' km/h','']); k.push(['VAM',fmt(v.h/(s/3600),0)+' m/h','vertical metres per hour']);
 return {kpis:k,table:{h:['Where the power goes','Watts'],r:[['Lifting you and the bike',fmt(M*9.81*vel*Math.sin(th)/0.97,0)],['Rolling resistance',fmt(M*9.81*vel*0.005*Math.cos(th)/0.97,0)],['Air resistance',fmt(aero/0.97,0)]]},
 note:'An estimate with no wind, a good road surface (Crr 0.005) and 97% drivetrain efficiency. A power meter will differ by 5–10%.'}; }
return {kpis:k};"""),
  "guide": """<h2>Gradient, VAM and power</h2>
<p>Average gradient is height gained ÷ distance: 350 m over 5 km is 7%. VAM (velocità ascensionale media) is metres climbed per hour, a way of comparing climbs of different lengths. Amateur riders typically climb at 600–1,000 m/h; professionals manage 1,600–1,800 m/h.</p>
<h3>Estimating power</h3>
<p>On a climb, most of your power goes into lifting your total weight against gravity: mass × 9.81 × vertical speed. The rest overcomes rolling resistance and air drag. That's why W/kg (watts per kilogram of body weight) is the key number for climbing.</p>
<table><tr><th>W/kg for about an hour</th><th>Rider</th></tr><tr><td>2–2.5</td><td>Recreational</td></tr><tr><td>3–3.5</td><td>Fit club rider</td></tr><tr><td>4–4.5</td><td>Strong amateur racer</td></tr><tr><td>5.5–6+</td><td>Professional</td></tr></table>""",
  "faq": [("How do I calculate the gradient of a hill?", "Divide the height gained by the distance and multiply by 100. 100 m of climbing in 2 km is 5%."),
          ("What is a good W/kg?", "Around 3 W/kg for an hour is a fit club rider. 4 W/kg and above is strong amateur racing level."),
          ("How accurate is the power estimate?", "Usually within 5–10% of a power meter on a steady climb in calm conditions. Wind, rough roads and drafting make it less accurate.")]},
 ]}

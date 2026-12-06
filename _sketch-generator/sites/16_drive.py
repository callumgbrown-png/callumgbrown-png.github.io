import json
def T(inputs, body, extra=""):
    return "window.TOOL={inputs:" + json.dumps(inputs) + ",calc:function(v){" + body + "}};" + extra

C = r"""
function toL100(x,u){ return u==='l100'?x:u==='mpguk'?282.481/x:u==='mpgus'?235.215/x:100/x; }
"""
ECON = [["l100", "L/100 km"], ["mpguk", "mpg (UK gallons)"], ["mpgus", "mpg (US gallons)"], ["kml", "km per litre"]]

SITE = {
 "order": 16, "slug": "drivesketch", "name": "DriveSketch", "letter": "D", "accent": "#d97706",
 "tag": "Motoring", "blurb": "Trip fuel cost calculator, EV charging cost, fuel economy converter (mpg to L/100 km) and tyre size comparison.",
 "tools": [
 {"file": "index.html", "nav": "Trip fuel cost", "short": "Fuel cost of a journey, split between passengers",
  "title": "Fuel Cost Calculator for a Trip (L/100km or mpg) | DriveSketch",
  "h1": "Trip fuel cost calculator",
  "desc": "Work out the fuel cost of a car journey from distance, fuel economy (L/100 km or mpg) and price per litre. Return trips and splitting the cost between passengers included.",
  "lede": "Work out how much fuel a journey uses and what it costs, for one way or a return trip, and split it between everyone in the car.",
  "js": T([
    {"group": [{"id": "d", "label": "Distance", "val": 250}, {"id": "du", "label": "Unit", "type": "sel", "opts": [["km", "km"], ["mi", "miles"]], "val": "km"}]},
    {"id": "ret", "label": "Return trip (double the distance)", "type": "chk", "val": False},
    {"group": [{"id": "e", "label": "Fuel economy", "val": 6}, {"id": "eu", "label": "Unit", "type": "sel", "opts": ECON, "val": "l100"}]},
    {"group": [{"id": "p", "label": "Fuel price", "unit": "€ per litre", "val": 1.75}, {"id": "n", "label": "People sharing", "val": 1}]},
    {"id": "tolls", "label": "Tolls and parking", "unit": "€", "val": 0}],
   r"""need(v.d>0&&v.e>0&&v.p>0,'Enter distance, fuel economy and price.'); var km=v.d*(v.du==='mi'?1.609344:1)*(v.ret?2:1), l100=toL100(v.e,v.eu), L=km*l100/100, cost=L*v.p+(v.tolls||0), n=v.n>0?Math.round(v.n):1;
return {kpis:[['Trip cost',money(cost),fmt(km,0)+' km'+(v.ret?' return':''),1],['Fuel used',fmt(L,1)+' L',fmt(L/4.546,1)+' UK gallons'],['Per person',money(cost/n),n+' sharing'],['Cost per km',money(L*v.p/km).replace('€','€'),'fuel only'],['CO₂',fmt(L*2.31,0)+' kg','petrol (diesel ≈ '+fmt(L*2.68,0)+' kg)']]};""", C),
  "guide": """<h2>How trip fuel cost is worked out</h2>
<p>Fuel used = distance × consumption ÷ 100 when consumption is in litres per 100 km. A 250 km trip in a car using 6 L/100 km burns 15 litres; at €1.75 a litre that's €26.25. If you know your car's mpg instead, choose mpg and it's converted.</p>
<p>Real-world fuel use is often 10–20% worse than the official figure: motorway speeds above 110 km/h, roof boxes, cold weather and short trips all add to it. Your car's trip computer, or a brim-to-brim fill-up, gives the most accurate number.</p>""",
  "faq": [("How do I calculate fuel cost for a trip?", "Multiply the distance by your consumption (L/100 km) and divide by 100 for litres, then multiply by the price per litre."),
          ("How much fuel does 100 km use?", "Most small petrol cars use 5–7 litres per 100 km; larger SUVs 8–10 litres."),
          ("How should passengers split fuel costs?", "Divide the total by the number of people, or ask passengers to cover fuel while the driver covers tolls. The calculator splits fuel, tolls and parking equally.")]},
 {"file": "ev-charging-cost.html", "nav": "EV charging cost", "short": "Cost to charge and cost per 100 km",
  "title": "EV Charging Cost Calculator (home & public) | DriveSketch",
  "h1": "EV charging cost calculator",
  "desc": "How much does it cost to charge an electric car? Enter battery size, charge level and electricity price to get the cost per charge, per 100 km, and a petrol comparison.",
  "lede": "Find out what it costs to charge an electric car at home or at a public charger, the cost per 100 km, and how that compares with petrol.",
  "js": T([
    {"group": [{"id": "b", "label": "Battery size (usable)", "unit": "kWh", "val": 60}, {"id": "eff", "label": "Car's efficiency", "unit": "kWh/100 km", "val": 17}]},
    {"group": [{"id": "from", "label": "Charge from", "unit": "%", "val": 20}, {"id": "to", "label": "Charge to", "unit": "%", "val": 80}]},
    {"group": [{"id": "pr", "label": "Electricity price", "unit": "€ per kWh", "val": 0.2, "hint": "Night rate at home is often €0.10–0.20; fast chargers €0.50–0.70."}, {"id": "loss", "label": "Charging losses", "unit": "%", "val": 10}]},
    {"group": [{"id": "pet", "label": "Compare: petrol car", "unit": "L/100 km", "val": 6}, {"id": "pp", "label": "Petrol price", "unit": "€/L", "val": 1.75}]}],
   r"""need(v.b>0&&v.pr>=0&&v.eff>0,'Enter battery size, efficiency and price.'); need(v.to>v.from,'Charge to must be higher than charge from.');
var kwh=v.b*(v.to-v.from)/100, grid=kwh/(1-(v.loss||0)/100), cost=grid*v.pr, range=kwh/v.eff*100, per100=v.eff/(1-(v.loss||0)/100)*v.pr, petrol=(v.pet||0)*(v.pp||0);
var k=[['Cost of this charge',money(cost),fmt(kwh,1)+' kWh into the battery',1],['Range added',fmt(range,0)+' km',''],['Cost per 100 km',money(per100),''],['Full charge 0–100%',money(v.b/(1-(v.loss||0)/100)*v.pr),'']];
if(petrol>0){ k.push(['Petrol per 100 km',money(petrol),'saving '+money(petrol-per100)+' per 100 km']); k.push(['Saving over 15,000 km',money((petrol-per100)*150),'a year']); }
return {kpis:k};"""),
  "guide": """<h2>What it costs to charge an EV</h2>
<p>Energy added = battery size × the share you charge: 60 kWh from 20% to 80% is 36 kWh. Some energy is lost as heat while charging, typically 10% at home, so you pay for about 40 kWh. At €0.20/kWh that's €8 for about 210 km of range.</p>
<h3>Cost per 100 km</h3>
<p>Most EVs use 15–20 kWh per 100 km, more in winter and at motorway speeds. On a cheap night rate of about €0.15/kWh, 100 km costs around €2.50–3.30 (including charging losses), compared with about €10.50 for a petrol car using 6 L/100 km at €1.75. Public fast chargers cost several times more than home charging, which narrows the gap.</p>""",
  "faq": [("How much does it cost to fully charge an electric car at home?", "For a 60 kWh battery at €0.20/kWh with 10% losses, about €13. On a night rate of €0.12, about €8."),
          ("Why charge to 80%?", "Lithium batteries charge more slowly above 80% and last longer when not kept full. Most people charge to 80% day to day and 100% before long trips."),
          ("How many kWh does an EV use per 100 km?", "Typically 14–18 kWh for small cars and 18–24 kWh for large SUVs, more in cold weather.")]},
 {"file": "mpg-converter.html", "nav": "mpg ↔ L/100 km", "short": "Convert fuel economy units",
  "title": "MPG to L/100km Converter (UK & US mpg) | DriveSketch",
  "h1": "Fuel economy converter: mpg to L/100 km",
  "desc": "Convert fuel economy between UK mpg, US mpg, litres per 100 km and km per litre, with a conversion table.",
  "lede": "Convert fuel economy between UK and US miles per gallon, litres per 100 km and kilometres per litre.",
  "js": T([{"group": [{"id": "e", "label": "Fuel economy", "val": 50}, {"id": "u", "label": "Unit", "type": "sel", "opts": ECON, "val": "mpguk"}]}],
   r"""need(v.e>0,'Enter a number.'); var l=toL100(v.e,v.u);
var rows=[3,4,5,6,7,8,9,10,12,15].map(function(x){return [fmt(x,0)+' L/100 km',fmt(282.481/x,1),fmt(235.215/x,1),fmt(100/x,1)];});
return {kpis:[['L/100 km',fmt(l,2),'',v.u!=='l100'?1:0],['mpg (UK)',fmt(282.481/l,1),'imperial gallon, 4.546 L',v.u==='l100'?1:0],['mpg (US)',fmt(235.215/l,1),'US gallon, 3.785 L'],['km per litre',fmt(100/l,2),'']],table:{h:['L/100 km','mpg UK','mpg US','km/L'],r:rows}};""", C),
  "guide": """<h2>Converting mpg and L/100 km</h2>
<p>Miles per gallon measures distance per fuel; litres per 100 km measures fuel per distance, so one is the inverse of the other. L/100 km = 282.48 ÷ UK mpg, or 235.21 ÷ US mpg. 50 UK mpg is 5.65 L/100 km.</p>
<p>A UK (imperial) gallon is 4.546 litres and a US gallon is 3.785 litres, so the same car shows a higher mpg figure in the UK than in the US. Always check which gallon a figure uses.</p>""",
  "faq": [("What is 40 mpg in L/100km?", "7.1 L/100 km for UK mpg, or 5.9 L/100 km for US mpg."),
          ("What is 6 L/100km in mpg?", "47.1 UK mpg, or 39.2 US mpg."),
          ("Why are UK and US mpg different?", "The gallons are different sizes: 4.546 litres in the UK and 3.785 litres in the US.")]},
 {"file": "tyre-size.html", "nav": "Tyre size", "short": "Compare tyre sizes and speedo error",
  "title": "Tyre Size Calculator: Compare Sizes & Speedometer Error | DriveSketch",
  "h1": "Tyre size comparison calculator",
  "desc": "Compare two tyre sizes such as 205/55 R16 and 225/45 R17: diameter, sidewall height, width and circumference, and how much your speedometer reading changes.",
  "lede": "Compare your current tyres with a different size to see the change in diameter, sidewall and width, and how much your speedometer would be out.",
  "js": T([
    {"id": "a", "label": "Current tyre size", "type": "text", "val": "205/55 R16", "hint": "Width / profile R rim, as printed on the tyre"},
    {"id": "b", "label": "New tyre size", "type": "text", "val": "225/45 R17"},
    {"id": "spd", "label": "Speedometer reading", "unit": "km/h", "val": 100}],
   r"""function parse(s){ var m=String(s).replace(/\s/g,'').match(/(\d{3})\/(\d{2,3})Z?R?F?(\d{2}(?:\.\d)?)/i); need(m,'Write tyre sizes like 205/55 R16.'); var w=+m[1], p=+m[2], r=+m[3]; return {w:w,p:p,r:r,side:w*p/100,dia:r*25.4+2*w*p/100}; }
var A=parse(v.a), B=parse(v.b), ch=B.dia/A.dia-1, real=(v.spd||100)*B.dia/A.dia;
function row(l,a,b,u){ return [l,fmt(a,1)+u,fmt(b,1)+u,(b-a>=0?'+':'')+fmt(b-a,1)+u+' ('+(b-a>=0?'+':'')+fmt((b/a-1)*100,1)+'%)']; }
return {kpis:[['Diameter difference',(ch>=0?'+':'')+fmt(ch*100,2)+'%',Math.abs(ch)<=0.03?'within the usual ±3% guideline':'outside the usual ±3% guideline',1],['At '+fmt(v.spd||100,0)+' km/h on the speedo','you\'re doing '+fmt(real,1)+' km/h',''],['Revolutions per km',fmt(1e6/(Math.PI*A.dia),0)+' → '+fmt(1e6/(Math.PI*B.dia),0),'']],
table:{h:['','Current','New','Change'],r:[row('Overall diameter',A.dia,B.dia,' mm'),row('Sidewall height',A.side,B.side,' mm'),row('Width',A.w,B.w,' mm'),row('Circumference',Math.PI*A.dia,Math.PI*B.dia,' mm'),['Rim','R'+A.r,'R'+B.r,'']]},
note:'Check with your tyre fitter and the car\'s manual or certificate of conformity before changing size. Load and speed ratings must be at least the original, and insurers may need to be told.'};"""),
  "guide": """<h2>Reading a tyre size</h2>
<p>On a tyre marked 205/55 R16, 205 is the width in mm, 55 is the profile (the sidewall height as a percentage of the width, so 112.75 mm) and R16 means a radial tyre for a 16-inch rim. The overall diameter is rim + 2 × sidewall: 406.4 + 225.5 = 631.9 mm.</p>
<h3>Changing tyre size</h3>
<p>Going up a rim size with a lower profile (a "plus size", like 205/55 R16 to 225/45 R17) keeps the diameter almost the same, so the speedometer stays accurate. The usual guideline is to keep the overall diameter within about 3% of the original. A bigger tyre makes the speedometer read low, which can mean speeding without knowing it.</p>""",
  "faq": [("Can I fit 225/45 R17 instead of 205/55 R16?", "Diameter-wise yes: they're within 0.4% of each other. Check the wider tyre clears the suspension and arches, and that the car is approved for 17-inch wheels."),
          ("What does 205/55 R16 mean?", "205 mm wide, a sidewall 55% of the width high, radial construction, for a 16-inch rim."),
          ("Will bigger tyres affect my speedometer?", "Yes. Larger diameter tyres travel further per turn, so you go faster than the speedometer shows.")]},
 ]}

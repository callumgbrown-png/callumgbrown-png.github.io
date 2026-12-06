import json
def T(inputs, body, extra=""):
    return "window.TOOL={inputs:" + json.dumps(inputs) + ",calc:function(v){" + body + "}};" + extra

APPS = [["2000", "Electric heater (2 kW)"], ["3000", "Immersion heater (3 kW)"], ["2200", "Kettle (2.2 kW)"], ["2000", "Tumble dryer (2 kW, ~2.5 kWh/cycle)"], ["1000", "Dishwasher (~1 kWh/cycle)"],
        ["500", "Washing machine (~0.5–1 kWh/cycle)"], ["1500", "Oven (1.5 kW average)"], ["900", "Microwave (900 W)"], ["1000", "Hair dryer (1 kW)"], ["150", "Fridge-freezer (≈150 W while running)"],
        ["100", "TV (100 W)"], ["300", "Gaming PC (300 W)"], ["60", "Laptop (60 W)"], ["9", "LED bulb (9 W)"], ["60", "Old bulb (60 W)"], ["10", "Router (10 W)"], ["45", "Dehumidifier (45 W? small) "], ["c", "Custom"]]
APPS[16] = ["200", "Dehumidifier (200 W)"]
APPS = [[a if a == "c" else "%s|%d" % (a, i), b] for i, (a, b) in enumerate(APPS)]

SITE = {
 "order": 17, "slug": "wattsketch", "name": "WattSketch", "letter": "W", "accent": "#c48a00",
 "tag": "Home energy", "blurb": "Appliance running cost calculator, whole-home electricity estimate, and battery and power bank runtime calculator.",
 "tools": [
 {"file": "index.html", "nav": "Appliance cost", "short": "What one appliance costs to run",
  "title": "Appliance Running Cost Calculator (kWh & € per hour) | WattSketch",
  "h1": "Appliance running cost calculator",
  "desc": "How much does it cost to run a heater, dryer, TV or any appliance? Enter the wattage, hours of use and your electricity price for the cost per hour, day, month and year.",
  "lede": "Find out what an appliance costs to run per hour, day, month and year. Pick a common appliance or enter the wattage from its label.",
  "js": T([
    {"id": "app", "label": "Appliance", "type": "sel", "opts": APPS, "val": "2000|0"},
    {"group": [{"id": "w", "label": "Power (custom)", "unit": "watts", "val": ""}, {"id": "h", "label": "Hours used per day", "val": 3}]},
    {"group": [{"id": "days", "label": "Days used per week", "val": 7}, {"id": "p", "label": "Electricity price", "unit": "€ per kWh", "val": 0.35, "hint": "On your bill, including VAT."}]}],
   r"""var w=v.app==='c'?v.w:parseFloat(v.app); need(w>0,'Enter the wattage.'); need(v.h>=0&&v.p>0,'Enter hours and price.'); var kw=w/1000, perH=kw*v.p, day=kw*v.h, yr=day*(v.days>=0?v.days:7)*52.18;
return {kpis:[['Cost per year',money(yr*v.p),fmt(yr,0)+' kWh',1],['Per hour of use',money(perH),fmt(kw,3)+' kWh'],['Per day used',money(day*v.p),fmt(day,2)+' kWh'],['Per month',money(yr*v.p/12),'average'],['Per week',money(yr*v.p/52.18),'']],
note:'Kettles, ovens, fridges and washing machines cycle on and off or vary their power, so their real use is lower than wattage × time. Thermostats on heaters do the same once the room is warm.'};"""),
  "guide": """<h2>Working out running costs</h2>
<p>Electricity is sold by the kilowatt-hour (kWh): 1,000 watts running for one hour. Cost = watts ÷ 1,000 × hours × price per kWh. A 2 kW heater for 3 hours uses 6 kWh; at €0.35 per kWh that's €2.10 a day, or about €770 a year if used every day.</p>
<p>The wattage is on the appliance's rating plate or in its manual. For appliances that cycle, like fridges and dishwashers, the annual kWh on the energy label is more accurate than wattage × hours.</p>
<h3>Typical use</h3>
<table><tr><th>Appliance</th><th>Energy</th></tr><tr><td>Boiling a full kettle</td><td>about 0.1 kWh</td></tr><tr><td>Tumble dryer cycle</td><td>2–4.5 kWh (heat pump dryers about 1–1.5)</td></tr><tr><td>Washing machine at 40°C</td><td>0.5–1 kWh</td></tr><tr><td>Dishwasher eco cycle</td><td>0.7–1 kWh</td></tr><tr><td>Fridge-freezer per year</td><td>150–300 kWh</td></tr></table>""",
  "faq": [("How much does a 2kW heater cost to run per hour?", "At €0.35 per kWh, 70 cents an hour at full power."),
          ("How do I convert watts to kWh?", "Divide watts by 1,000 and multiply by hours of use. 500 W for 4 hours is 2 kWh."),
          ("Is it cheaper to run appliances at night?", "On a time-of-use or night-saver tariff, yes. Night rates are often half the day rate, so running the dishwasher, washing machine and EV charging overnight saves money.")]},
 {"file": "home-energy.html", "nav": "Whole home", "short": "Add up all your appliances",
  "title": "Home Electricity Usage Calculator (all appliances) | WattSketch",
  "h1": "Home electricity usage calculator",
  "desc": "List your appliances with watts and hours a day to estimate your home's daily, monthly and yearly electricity use and cost, and see which appliances cost most.",
  "lede": "List your appliances to estimate your total electricity use and bill, and see which ones cost the most to run.",
  "js": T([
    {"id": "t", "label": "Appliance, watts, hours per day", "type": "area", "mono": True, "val": "Fridge-freezer, 150, 8\nTV, 100, 4\nLights (10 LED), 90, 5\nKettle, 2200, 0.25\nWashing machine, 1000, 0.5\nTumble dryer, 2500, 0.4\nOven, 2000, 0.5\nLaptop, 60, 6\nRouter, 10, 24\nShower pump, 500, 0.3", "hint": "One per line. Use decimals for minutes: 0.25 is 15 minutes."},
    {"group": [{"id": "p", "label": "Electricity price", "unit": "€ per kWh", "val": 0.35}, {"id": "sc", "label": "Standing charge", "unit": "€ per day", "val": 0.75}]}],
   r"""var L=[]; v.t.split('\n').forEach(function(l){ if(!l.trim()) return; var p=l.split(/[,\t;]/).map(function(s){return s.trim();}), w=parseFloat(p[1]), h=parseFloat(p[2]); if(!(w>=0)||!(h>=0)) return; L.push({n:p[0],kwh:w*h/1000}); });
need(L.length,'Add lines like: TV, 100, 4'); need(v.p>0,'Enter your electricity price.'); var day=L.reduce(function(s,x){return s+x.kwh;},0), yr=day*365, sc=(v.sc||0)*365;
L.sort(function(a,b){return b.kwh-a.kwh;}); var bar=function(x){return '<span style="display:inline-block;height:8px;border-radius:4px;background:var(--acc);width:'+Math.round(x.kwh/L[0].kwh*100)+'px"></span>';};
return {kpis:[['Yearly bill estimate',money(yr*v.p+sc),'including standing charge',1],['Per year',fmt(yr,0)+' kWh',money(yr*v.p)+' in units'],['Per day',fmt(day,2)+' kWh',money(day*v.p)],['Per month',money((yr*v.p+sc)/12),'average']],
table:{h:['Appliance','kWh/day','€/year','Share',''],r:L.map(function(x){return [esc(x.n),fmt(x.kwh,2),money(x.kwh*365*v.p),fmt(x.kwh/day*100,0)+'%',bar(x)];})},
note:'The average Irish home uses about 4,200 kWh a year. Electric heating, an immersion or an EV can push that well over 6,000 kWh.'};"""),
  "guide": """<h2>Estimating your electricity use</h2>
<p>Each appliance uses watts × hours ÷ 1,000 kWh a day. Adding them up gives your daily use; × 365 gives the year. Your bill adds a standing charge, a fixed daily fee for the connection, on top of the units you use.</p>
<p>The biggest users in most homes are anything that heats: electric heaters, immersions, tumble dryers, ovens and electric showers. A fridge-freezer runs all day but its compressor is only on about a third of the time, so use around 8 hours at its running wattage.</p>
<p>To check the estimate, compare it with your meter readings or your bill's kWh total for the same period.</p>""",
  "faq": [("How much electricity does an average house use in Ireland?", "About 4,200 kWh a year, or roughly 11.5 kWh a day, for a home without electric heating."),
          ("What uses the most electricity in a home?", "Heating appliances: electric heaters, immersion heaters, tumble dryers, electric showers and ovens."),
          ("What is a standing charge?", "A fixed daily fee for being connected, charged whether or not you use any electricity.")]},
 {"file": "battery-runtime.html", "nav": "Battery runtime", "short": "How long a battery or power bank lasts",
  "title": "Battery Runtime Calculator (Ah, Wh, power banks) | WattSketch",
  "h1": "Battery runtime calculator",
  "desc": "How long will a battery last? Enter capacity in Ah, mAh or Wh, the voltage and the load in watts to get runtime for leisure batteries, power stations and power banks.",
  "lede": "Work out how long a leisure battery, portable power station or power bank will run a device, allowing for inverter losses and usable depth of discharge.",
  "js": T([
    {"group": [{"id": "cap", "label": "Capacity", "val": 100}, {"id": "cu", "label": "Unit", "type": "sel", "opts": [["ah", "Ah"], ["mah", "mAh"], ["wh", "Wh"]], "val": "ah"}]},
    {"id": "volt", "label": "Battery voltage", "unit": "V", "val": 12, "hint": "12 V leisure battery, 3.7 V for power bank cells, 3.85 V phones"},
    {"id": "chem", "label": "Battery type", "type": "sel", "opts": [["0.5", "Lead-acid / AGM (use 50%)"], ["0.9", "Lithium (LiFePO4) (use 90%)"], ["0.85", "Power bank (about 85% gets out)"], ["1", "Use all of it"]], "val": "0.5"},
    {"group": [{"id": "load", "label": "Load", "unit": "watts", "val": 60}, {"id": "inv", "label": "Through an inverter (230 V)", "type": "sel", "opts": [["0.88", "Yes (about 88% efficient)"], ["1", "No, DC / USB"]], "val": "1"}]}],
   r"""need(v.cap>0&&v.load>0,'Enter capacity and load.'); var wh=v.cu==='wh'?v.cap:(v.cu==='mah'?v.cap/1000:v.cap)*v.volt; need(wh>0,'Enter the battery voltage.');
var use=wh*(+v.chem)*(+v.inv), hrs=use/v.load; function hm(h){ return h<1?Math.round(h*60)+' min':Math.floor(h)+' h '+Math.round(h%1*60)+' min'; }
var rows=[5,10,20,50,100,300,500,1000].map(function(w){return [w+' W',hm(use/w)];});
return {kpis:[['Runtime',hm(hrs),fmt(hrs,1)+' hours',1],['Energy stored',fmt(wh,0)+' Wh',''],['Usable energy',fmt(use,0)+' Wh','after depth of discharge and losses'],['Phone charges (≈15 Wh)',fmt(use/15,1),'roughly']],table:{h:['Load','Runtime'],r:rows}};"""),
  "guide": """<h2>Ah, mAh and Wh</h2>
<p>Battery capacity in amp-hours (Ah) or milliamp-hours (mAh) only means something with the voltage. Watt-hours (Wh) = Ah × volts. A 100 Ah 12 V leisure battery stores 1,200 Wh. A 20,000 mAh power bank stores 20 × 3.7 = 74 Wh, because capacity is quoted at the internal cell voltage.</p>
<p>Runtime = usable Wh ÷ load in watts. Lead-acid batteries shouldn't be run below about half charge if you want them to last, while lithium (LiFePO4) can use 80–90%. An inverter to run 230 V appliances wastes about 10–15%, and a power bank loses about 15% converting to USB voltage.</p>""",
  "faq": [("How long will a 100Ah battery run a 60W load?", "About 10 hours from a 12 V lead-acid battery using half its capacity, or about 18 hours from a lithium battery."),
          ("How many phone charges is a 20,000mAh power bank?", "About 4: it holds 74 Wh, about 63 Wh gets out, and a phone battery is roughly 15 Wh."),
          ("Why can't I use all of a lead-acid battery?", "Discharging below about 50% shortens its life dramatically. Lithium batteries handle deep discharge much better.")]},
 ]}

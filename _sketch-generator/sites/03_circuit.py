import json
def T(inputs, body, extra=""):
    return "window.TOOL={inputs:" + json.dumps(inputs) + ",calc:function(v){" + body + "}};" + extra

E = r"""
var E12=[1,1.2,1.5,1.8,2.2,2.7,3.3,3.9,4.7,5.6,6.8,8.2], E24=[1,1.1,1.2,1.3,1.5,1.6,1.8,2,2.2,2.4,2.7,3,3.3,3.6,3.9,4.3,4.7,5.1,5.6,6.2,6.8,7.5,8.2,9.1];
function ohms(r){ if(!isFinite(r)) return '–'; if(r>=1e6) return sig(r/1e6,3)+' MΩ'; if(r>=1e3) return sig(r/1e3,3)+' kΩ'; return sig(r,3)+' Ω'; }
function eng(x,u){ if(!isFinite(x)) return '–'; var a=Math.abs(x); if(a===0) return '0 '+u; if(a>=1e6) return sig(x/1e6,4)+' M'+u; if(a>=1e3) return sig(x/1e3,4)+' k'+u; if(a>=1) return sig(x,4)+' '+u; if(a>=1e-3) return sig(x*1e3,4)+' m'+u; return sig(x*1e6,4)+' µ'+u; }
function nearest(r, series, up){ var d=Math.pow(10,Math.floor(Math.log10(r))), best=null; [d/10,d,d*10].forEach(function(dec){ series.forEach(function(m){ var x=Math.round(m*dec*1e6)/1e6; if(up && x<r*0.9999) return; if(best===null || Math.abs(Math.log(x/r))<Math.abs(Math.log(best/r))) best=x; }); }); return best; }
"""

COLOURS = ["black", "brown", "red", "orange", "yellow", "green", "blue", "violet", "grey", "white"]

RES_JS = r"""
var COL=[['black','#111'],['brown','#7b4a1e'],['red','#d62828'],['orange','#f77f00'],['yellow','#f6d300'],['green','#2a9d4b'],['blue','#1f5fd1'],['violet','#8338ec'],['grey','#8d99ae'],['white','#f5f5f5']];
var MULT=[['black',1],['brown',10],['red',100],['orange',1e3],['yellow',1e4],['green',1e5],['blue',1e6],['violet',1e7],['gold',0.1],['silver',0.01]];
var TOL=[['brown','±1%'],['red','±2%'],['green','±0.5%'],['blue','±0.25%'],['violet','±0.1%'],['grey','±0.05%'],['gold','±5%'],['silver','±10%']];
var HEX={gold:'#c9a227',silver:'#b8bec6'}; COL.forEach(function(c){HEX[c[0]]=c[1];});
function sel(id,list,val,f){ return '<label class="field"><span>'+id.label+'</span><select id="'+id.id+'">'+list.map(function(c,i){var v=f?f(c,i):i;return '<option value="'+v+'"'+(String(v)===String(val)?' selected':'')+'>'+c[0][0].toUpperCase()+c[0].slice(1)+(c[1]&&typeof c[1]==='string'&&c[1][0]==='±'?' ('+c[1]+')':'')+'</option>';}).join('')+'</select></label>'; }
window.TOOL={custom:true,init:function(form,out){
  form.innerHTML='<label class="field"><span>Number of bands</span><select id="nb"><option value="4">4 bands</option><option value="5">5 bands</option></select></label><div id="bands"></div>'+
   '<hr style="border:0;border-top:1px solid var(--line);margin:14px 0"><label class="field"><span>Or type a value to get its colours</span><input id="val" placeholder="e.g. 4.7k, 220, 1M"></label>';
  function bands(){ var n=+$('#nb').value, h='';
    h+=sel({id:'b1',label:'1st band (digit)'},COL,1); h+=sel({id:'b2',label:'2nd band (digit)'},COL,0);
    if(n==5) h+=sel({id:'b3',label:'3rd band (digit)'},COL,0);
    h+=sel({id:'bm',label:'Multiplier'},MULT,2,function(c,i){return i;}); h+=sel({id:'bt',label:'Tolerance'},TOL,6,function(c,i){return i;});
    $('#bands').innerHTML=h; calc(); }
  function draw(cols){ var x=70, s='<svg viewBox="0 0 360 90" style="max-width:420px"><line x1="0" y1="45" x2="360" y2="45" stroke="#999" stroke-width="5"/><rect x="50" y="18" width="260" height="54" rx="22" fill="#e9d8b4" stroke="#b79b67"/>';
    cols.forEach(function(c,i){ var xx = (i===cols.length-1)? 270 : x+i*36; s+='<rect x="'+xx+'" y="18" width="16" height="54" fill="'+HEX[c]+'" stroke="rgba(0,0,0,.15)"/>'; }); return s+'</svg>'; }
  function calc(){ var n=+$('#nb').value, d=[+$('#b1').value,+$('#b2').value]; if(n==5) d.push(+$('#b3').value);
    var m=MULT[+$('#bm').value], t=TOL[+$('#bt').value], base=+d.join(''), r=base*m[1], tol=parseFloat(t[1].slice(1))/100;
    var cols=d.map(function(i){return COL[i][0];}).concat([m[0],t[0]]);
    out.innerHTML=draw(cols)+'<div class="kpis"><div class="kpi big"><span>Resistance</span><b>'+ohms(r)+' '+t[1]+'</b></div><div class="kpi"><span>Range</span><b>'+ohms(r*(1-tol))+' – '+ohms(r*(1+tol))+'</b></div><div class="kpi"><span>Bands</span><b style="font-size:15px">'+cols.join(', ')+'</b></div></div>'; }
  function fromVal(){ var s=$('#val').value.trim().replace(/Ω|ohms?/ig,'').replace(',', '.'); if(!s) return;
    var m=s.match(/^([0-9]*\.?[0-9]+)\s*([rkKmM]?)\s*([0-9]*)$/); if(!m){ out.innerHTML='<p class="err">Type a value like 4.7k, 220 or 1M.</p>'; return; }
    var num=parseFloat(m[1]), mul={'':1,r:1,R:1,k:1e3,K:1e3,m:1e6,M:1e6}[m[2]]; if(m[3]) num=parseFloat(m[1]+'.'+m[3]); var r=num*mul;
    var n=+$('#nb').value, digits=n==5?3:2, e=Math.floor(Math.log10(r))-(digits-1), sigd=Math.round(r/Math.pow(10,e));
    if(sigd>=Math.pow(10,digits)){ sigd=Math.round(sigd/10); e++; }
    var mi=MULT.findIndex(function(x){return Math.abs(Math.log10(x[1])-e)<1e-9;}); if(mi<0){ out.innerHTML='<p class="err">That value is outside the colour code range.</p>'; return; }
    var ds=String(sigd); $('#b1').value=ds[0]; $('#b2').value=ds[1]; if(n==5) $('#b3').value=ds[2]; $('#bm').value=mi; calc(); }
  form.addEventListener('change',function(e){ if(e.target.id==='nb') bands(); else if(e.target.id!=='val') calc(); });
  $('#val',form).addEventListener('input',fromVal);
  bands(); }};
""" + E

SITE = {
 "order": 3, "slug": "circuitsketch", "name": "CircuitSketch", "letter": "Ω", "accent": "#3a5fc4",
 "tag": "Electronics", "blurb": "Ohm's law, resistor colour code, LED resistor and voltage divider calculators for hobby electronics and students.",
 "tools": [
 {"file": "index.html", "nav": "Ohm's law", "short": "Voltage, current, resistance and power",
  "title": "Ohm's Law Calculator (V, I, R, P) | CircuitSketch",
  "h1": "Ohm's law calculator",
  "desc": "Free Ohm's law calculator. Enter any two of voltage, current, resistance and power to get the other two, with the formulas shown.",
  "lede": "Enter any two of voltage, current, resistance and power. The calculator works out the other two and shows which formula it used.",
  "js": T([
    {"group": [{"id": "V", "label": "Voltage", "unit": "V", "val": 12}, {"id": "I", "label": "Current", "unit": "A", "val": ""}]},
    {"group": [{"id": "R", "label": "Resistance", "unit": "Ω", "val": 220}, {"id": "P", "label": "Power", "unit": "W", "val": ""}]},
    {"html": "<p class='hint'>Leave the two you want to find blank.</p>"}],
   r"""var k=['V','I','R','P'].filter(function(x){return !isNaN(v[x]);}); need(k.length===2,'Fill in exactly two boxes and leave the other two blank.');
var V=v.V,I=v.I,R=v.R,P=v.P,how; var key=k.join('');
if(key=='VI'){R=V/I;P=V*I;how=['R = V ÷ I','P = V × I'];}
else if(key=='VR'){I=V/R;P=V*V/R;how=['I = V ÷ R','P = V² ÷ R'];}
else if(key=='VP'){I=P/V;R=V*V/P;how=['I = P ÷ V','R = V² ÷ P'];}
else if(key=='IR'){V=I*R;P=I*I*R;how=['V = I × R','P = I² × R'];}
else if(key=='IP'){V=P/I;R=P/(I*I);how=['V = P ÷ I','R = P ÷ I²'];}
else if(key=='RP'){V=Math.sqrt(P*R);I=Math.sqrt(P/R);how=['V = √(P × R)','I = √(P ÷ R)'];}
need([V,I,R,P].every(isFinite),'Those values give a division by zero.');
return {kpis:[['Voltage',eng(V,'V')],['Current',eng(I,'A')],['Resistance',ohms(R)],['Power',eng(P,'W')]],html:'<div class="steps"><div class="eq">'+how.join('\n')+'</div></div>'};""", E),
  "guide": """<h2>Ohm's law and the power formula</h2>
<p>Ohm's law says the voltage across a resistor equals the current through it times its resistance: <code>V = I × R</code>. The power it turns into heat is <code>P = V × I</code>. Combining the two gives every other form: <code>P = I²R</code>, <code>P = V²/R</code>, <code>I = √(P/R)</code> and so on. Knowing any two of the four quantities gives the other two.</p>
<h3>Example</h3>
<p>A 220 Ω resistor across 12 V passes I = 12 ÷ 220 = 54.5 mA and dissipates P = 12² ÷ 220 = 0.65 W, so a standard ¼ W resistor would overheat. Use a 1 W part.</p>""",
  "faq": [("What is Ohm's law?", "Voltage equals current times resistance (V = IR). It holds for resistors and most conductors at a steady temperature."),
          ("How do I calculate power from voltage and resistance?", "P = V² ÷ R. For example, 5 V across 100 Ω is 0.25 W."),
          ("Does Ohm's law work for LEDs?", "Not directly, because an LED's voltage stays almost constant as current changes. Use the LED resistor calculator instead.")]},
 {"file": "resistor-colour-code.html", "nav": "Colour code", "short": "4 and 5 band resistor colours",
  "title": "Resistor Colour Code Calculator (4 & 5 band) | CircuitSketch",
  "h1": "Resistor colour code calculator",
  "desc": "Read 4-band and 5-band resistor colour codes, or type a value like 4.7k to see its colour bands. Includes tolerance and a picture of the resistor.",
  "lede": "Pick the colours of each band to read a resistor's value, or type a value such as 4.7k to see which colours it should have.",
  "inlabel": "Bands", "outlabel": "Resistor",
  "js": RES_JS,
  "guide": """<h2>How to read a resistor colour code</h2>
<p>Hold the resistor with the tolerance band (often gold or silver, and usually set apart) on the right. On a 4-band resistor the first two bands are digits, the third is the multiplier and the fourth is the tolerance. A 5-band resistor has three digit bands.</p>
<table><tr><th>Colour</th><th>Digit</th><th>Multiplier</th></tr><tr><td>Black</td><td>0</td><td>×1</td></tr><tr><td>Brown</td><td>1</td><td>×10</td></tr><tr><td>Red</td><td>2</td><td>×100</td></tr><tr><td>Orange</td><td>3</td><td>×1k</td></tr><tr><td>Yellow</td><td>4</td><td>×10k</td></tr><tr><td>Green</td><td>5</td><td>×100k</td></tr><tr><td>Blue</td><td>6</td><td>×1M</td></tr><tr><td>Violet</td><td>7</td><td>×10M</td></tr><tr><td>Grey</td><td>8</td><td></td></tr><tr><td>White</td><td>9</td><td></td></tr><tr><td>Gold</td><td></td><td>×0.1</td></tr><tr><td>Silver</td><td></td><td>×0.01</td></tr></table>
<p>A well-known mnemonic for the order of the digits 0–9 is "Better Be Right Or Your Great Big Venture Goes West". Example: yellow, violet, red, gold is 4, 7, ×100 = 4.7 kΩ ±5%.</p>""",
  "faq": [("What colour is a 10k resistor?", "Brown, black, orange (and gold for ±5%) on a 4-band resistor. On a 5-band resistor it's brown, black, black, red."),
          ("What colour is a 220 ohm resistor?", "Red, red, brown on a 4-band resistor, or red, red, black, black on a 5-band resistor."),
          ("Which end do I read from?", "Start from the end opposite the gold or silver tolerance band. The bands are usually bunched toward the starting end.")]},
 {"file": "led-resistor.html", "nav": "LED resistor", "short": "Series resistor for LEDs",
  "title": "LED Resistor Calculator (series resistor value & wattage) | CircuitSketch",
  "h1": "LED resistor calculator",
  "desc": "Find the right series resistor for an LED or a string of LEDs. Enter supply voltage, LED forward voltage and current to get the resistor value, nearest standard value and power rating.",
  "lede": "Work out the series resistor an LED needs so it doesn't burn out. The calculator also picks the nearest standard resistor and the power rating to buy.",
  "js": T([
    {"id": "vs", "label": "Supply voltage", "unit": "V", "val": 5},
    {"id": "col", "label": "LED colour", "type": "sel", "opts": [["2.0", "Red (about 2.0 V)"], ["2.1", "Yellow / orange (2.1 V)"], ["3.0", "Green (about 3.0 V)"], ["3.1", "Blue / white (3.1 V)"], ["c", "Custom"]], "val": "2.0"},
    {"group": [{"id": "vf", "label": "Forward voltage", "unit": "V", "val": "", "hint": "Only for Custom"}, {"id": "ma", "label": "LED current", "unit": "mA", "val": 20}]},
    {"id": "n", "label": "LEDs in series", "val": 1}],
   r"""var vf=v.col==='c'?v.vf:+v.col; need(vf>0,'Enter the LED forward voltage.'); var n=v.n>0?Math.round(v.n):1, i=v.ma/1000; need(i>0,'Enter the LED current.');
var drop=v.vs-vf*n; need(drop>0,'The supply voltage must be higher than the LEDs need ('+fmt(vf*n,2)+' V). Use fewer LEDs in series.');
var R=drop/i, r12=nearest(R,E12,true), r24=nearest(R,E24,true), P=drop*drop/r12, ia=drop/r12, rate=P<0.125?'⅛ W':P<0.25?'¼ W':P<0.5?'½ W':P<1?'1 W':P<2?'2 W':'more than 2 W';
return {kpis:[['Exact resistor',ohms(R),'',1],['Nearest E12 value (above)',ohms(r12),'gives '+fmt(ia*1000,1)+' mA'],['Nearest E24 value (above)',ohms(r24),''],['Power in resistor',eng(P,'W'),'use a '+rate+' resistor or bigger'],['LED power',eng(vf*ia*n,'W'),n+' LED'+(n>1?'s':'')]],
html:'<div class="steps"><div class="eq">R = (Vs − n × Vf) ÷ I = ('+v.vs+' − '+n+' × '+vf+') ÷ '+i+' = '+ohms(R)+'</div></div>',note:'Rounding up to the next standard value keeps the current slightly below your target, which is safer for the LED.'};""", E),
  "guide": """<h2>Why an LED needs a resistor</h2>
<p>An LED's voltage stays almost fixed once it lights, so it can't limit its own current. Connected straight to a supply it draws far too much and fails. A resistor in series takes up the leftover voltage and sets the current: <code>R = (Vs − Vf) ÷ I</code>.</p>
<h3>Example</h3>
<p>A red LED (2.0 V) on a 5 V supply at 20 mA needs (5 − 2) ÷ 0.02 = 150 Ω, which is a standard value. The resistor dissipates 3 V × 20 mA = 60 mW, so a ¼ W resistor is plenty.</p>
<p>For LEDs in series, add their forward voltages together. For LEDs in parallel, give each its own resistor, because no two LEDs share current evenly.</p>""",
  "faq": [("What resistor do I need for an LED on 5V?", "About 150 Ω for a red LED and 100 Ω for blue or white, at 20 mA."),
          ("What resistor for an LED on 12V?", "At 20 mA, a red LED needs 500 Ω (use the standard 560 Ω) and a blue or white LED needs about 445 Ω (use 470 Ω). The resistor dissipates about 0.2 W, so use a ½ W part to keep it cool."),
          ("Can I use one resistor for several LEDs in parallel?", "It's not recommended. Small differences between LEDs mean one hogs the current. Use one resistor per LED, or wire them in series.")]},
 {"file": "voltage-divider.html", "nav": "Voltage divider", "short": "Output voltage and resistor choice",
  "title": "Voltage Divider Calculator | CircuitSketch",
  "h1": "Voltage divider calculator",
  "desc": "Free voltage divider calculator. Find the output voltage of two resistors, or the R2 needed for a target voltage, with the nearest standard values.",
  "lede": "Find the output of a two-resistor voltage divider, or choose a target voltage to get the R2 value you need.",
  "js": T([
    {"id": "mode", "label": "Find", "type": "sel", "opts": [["out", "Output voltage from R1 and R2"], ["r2", "R2 for a target output"]], "val": "out"},
    {"id": "vin", "label": "Input voltage", "unit": "V", "val": 12},
    {"group": [{"id": "r1", "label": "R1 (top)", "unit": "Ω", "val": 10000}, {"id": "r2", "label": "R2 (bottom)", "unit": "Ω", "val": 4700}]},
    {"id": "vt", "label": "Target output (for R2 mode)", "unit": "V", "val": 3.3}],
   r"""need(v.vin>0&&v.r1>0,'Enter the input voltage and R1.');
if(v.mode==='r2'){ need(v.vt>0&&v.vt<v.vin,'The target must be between 0 and the input voltage.'); var R2=v.r1*v.vt/(v.vin-v.vt), a=nearest(R2,E24,false), vo=v.vin*a/(v.r1+a);
 return {kpis:[['R2 needed',ohms(R2),'',1],['Nearest E24',ohms(a),'gives '+fmt(vo,3)+' V'],['Current',eng(v.vin/(v.r1+R2),'A'),'through the divider']],html:'<div class="steps"><div class="eq">R2 = R1 × Vout ÷ (Vin − Vout)</div></div>'}; }
need(v.r2>0,'Enter R2.'); var vo=v.vin*v.r2/(v.r1+v.r2), i=v.vin/(v.r1+v.r2);
return {kpis:[['Output voltage',fmt(vo,3)+' V','',1],['Ratio',fmt(v.r2/(v.r1+v.r2),4),''],['Current',eng(i,'A'),''],['Power in R1 / R2',eng(i*i*v.r1,'W')+' / '+eng(i*i*v.r2,'W'),'']],
html:'<div class="steps"><div class="eq">Vout = Vin × R2 ÷ (R1 + R2) = '+v.vin+' × '+v.r2+' ÷ '+(v.r1+v.r2)+'</div></div>',note:'This assumes nothing draws current from the output. A load in parallel with R2 lowers the voltage, so keep the load at least 10 times R2.'};""", E),
  "guide": """<h2>How a voltage divider works</h2>
<p>Two resistors in series share the input voltage in proportion to their resistance. The output, taken across the bottom resistor, is <code>Vout = Vin × R2 ÷ (R1 + R2)</code>. To hit a target voltage, rearrange: <code>R2 = R1 × Vout ÷ (Vin − Vout)</code>.</p>
<p>Dividers are good for scaling a voltage down for a microcontroller's analogue input, for example 12 V down to 3.3 V. They're no good for powering anything, because the output sags as soon as current is drawn. Use a regulator for that.</p>""",
  "faq": [("How do I get 3.3V from 5V with resistors?", "Use R1 = 10 kΩ and R2 = 20 kΩ (about 3.33 V), or 1 kΩ and 2 kΩ. Fine for logic signals, not for powering a circuit."),
          ("Why does my divider voltage drop when I connect a load?", "The load is in parallel with R2, which lowers its effective resistance. Use smaller resistors, a buffer op-amp or a voltage regulator."),
          ("What resistor values should I use?", "For sensing, 10 kΩ to 100 kΩ keeps the current small. Lower values are stiffer but waste more power.")]},
 ]}

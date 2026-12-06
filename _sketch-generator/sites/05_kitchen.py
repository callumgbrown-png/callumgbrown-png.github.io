import json
def T(inputs, body, extra=""):
    return "window.TOOL={inputs:" + json.dumps(inputs) + ",calc:function(v){" + body + "}};" + extra

DENS = [("plain", "Plain / all-purpose flour", 125), ("sr", "Self-raising flour", 125), ("bread", "Strong bread flour", 130), ("wm", "Wholemeal flour", 120),
        ("caster", "Caster sugar", 200), ("gran", "Granulated sugar", 200), ("brown", "Brown sugar (packed)", 220), ("icing", "Icing sugar", 120),
        ("butter", "Butter", 227), ("cocoa", "Cocoa powder", 85), ("oats", "Rolled oats", 90), ("rice", "Rice (uncooked)", 185),
        ("honey", "Honey / golden syrup", 340), ("milk", "Milk", 240), ("water", "Water", 237), ("oil", "Vegetable oil", 218),
        ("almond", "Ground almonds", 96), ("choc", "Chocolate chips", 170), ("raisin", "Raisins / sultanas", 150), ("cheese", "Grated cheese", 100),
        ("corn", "Cornflour", 120), ("salt", "Table salt", 288), ("yog", "Yoghurt", 245), ("cream", "Cream", 240)]

SCALE_JS = r"""
var UF={'½':.5,'⅓':1/3,'⅔':2/3,'¼':.25,'¾':.75,'⅛':.125,'⅜':.375,'⅝':.625,'⅞':.875,'⅕':.2};
function parseQty(s){ s=s.trim(); var m=s.match(/^(\d+)\s+(\d+)\/(\d+)/); if(m) return [+m[1]+m[2]/m[3], m[0].length];
  m=s.match(/^(\d+)?\s*([½⅓⅔¼¾⅛⅜⅝⅞⅕])/); if(m) return [(m[1]?+m[1]:0)+UF[m[2]], m[0].length];
  m=s.match(/^(\d+)\/(\d+)/); if(m) return [m[1]/m[2], m[0].length];
  m=s.match(/^(\d+(?:[.,]\d+)?)(\s*[-–]\s*(\d+(?:[.,]\d+)?))?/); if(m) return [parseFloat(m[1].replace(',','.')), m[0].length, m[3]?parseFloat(m[3].replace(',','.')):null];
  return null; }
function nice(x){ if(x>=10) return fmt(Math.round(x*2)/2,1); var w=Math.floor(x), f=x-w, F=[[0,''],[.125,'⅛'],[.25,'¼'],[1/3,'⅓'],[.5,'½'],[2/3,'⅔'],[.75,'¾'],[1,'']], b=F[0];
  F.forEach(function(p){ if(Math.abs(p[0]-f)<Math.abs(b[0]-f)) b=p; }); if(b[0]===1){w++; b=[0,''];}
  if(Math.abs(b[0]-f)>0.04) return fmt(x,2); return (w?w:'')+(b[1]?(w?' ':'')+b[1]:'')||'0'; }
window.TOOL={inputs:[
 {group:[{id:'from',label:'Recipe serves',val:4},{id:'to',label:'You want to serve',val:6}]},
 {id:'txt',label:'Ingredients, one per line',type:'area',val:'500 g plain flour\n2 eggs\n1 1/2 tsp baking powder\n¾ cup milk\n100g butter, melted\nPinch of salt'},
 {id:'metric',label:'Round grams and ml to sensible amounts',type:'chk',val:true}],
calc:function(v){ need(v.from>0&&v.to>0,'Enter both serving numbers.'); var f=v.to/v.from, rows=[];
 v.txt.split('\n').forEach(function(line){ if(!line.trim()){return;} var lead=line.match(/^\s*/)[0], s=line.slice(lead.length), q=parseQty(s);
   if(!q){ rows.push([esc(line),'<span style="color:var(--muted)">'+esc(line)+'</span>']); return; }
   var rest=s.slice(q[1]), unitG=/^\s*(g|kg|ml|l|grams?|millilitres?)\b/i.test(rest), val=q[0]*f, out;
   if(unitG && v.metric) out=fmt(val>=100?Math.round(val/5)*5:Math.round(val),0); else out=nice(val);
   if(q[2]) out+= '–' + (unitG&&v.metric?fmt(Math.round(q[2]*f),0):nice(q[2]*f));
   rows.push([esc(line),'<b>'+out+'</b>'+esc(rest)]); });
 need(rows.length,'Type or paste some ingredients.');
 var plain=rows.map(function(r){return r[1].replace(/<[^>]+>/g,'');}).join('\n');
 return {kpis:[['Scale factor','× '+fmt(f,3),v.from+' → '+v.to+' servings',1]],table:{h:['Original','Scaled'],r:rows},html:'<div class="btns"><button type="button" onclick="copyText(this.dataset.t,this)" data-t="'+esc(plain)+'">Copy scaled list</button></div>',
 note:'Eggs: round to whole eggs, or beat the eggs and weigh them (about 50 g each without the shell). Baking times change less than quantities, so check early.'}; }};
"""

TIN_JS = r"""
function tinArea(s,a,b){ return s==='round'?Math.PI*a*a/4:(s==='square'?a*a:a*b); }
window.TOOL={inputs:[
 {html:'<p class="hint" style="margin-top:0"><b>Recipe tin</b></p>'},
 {group:[{id:'s1',label:'Shape',type:'sel',opts:[['round','Round'],['square','Square'],['rect','Rectangle']],val:'round'},{id:'a1',label:'Diameter / side',unit:'cm',val:20},{id:'b1',label:'Other side',unit:'cm',val:''}]},
 {html:'<p class="hint"><b>Your tin</b></p>'},
 {group:[{id:'s2',label:'Shape',type:'sel',opts:[['round','Round'],['square','Square'],['rect','Rectangle']],val:'square'},{id:'a2',label:'Diameter / side',unit:'cm',val:23},{id:'b2',label:'Other side',unit:'cm',val:''}]},
 {id:'same',label:'Keep the cake the same depth (scale the recipe)',type:'chk',val:true}],
calc:function(v){ need(v.a1>0&&v.a2>0,'Enter both tin sizes.'); if(v.s1==='rect') need(v.b1>0,'Enter the other side of the recipe tin.'); if(v.s2==='rect') need(v.b2>0,'Enter the other side of your tin.');
 var A1=tinArea(v.s1,v.a1,v.b1), A2=tinArea(v.s2,v.a2,v.b2), f=A2/A1;
 var k=[['Recipe tin area',fmt(A1,0)+' cm²',''],['Your tin area',fmt(A2,0)+' cm²','']];
 if(v.same){ k.unshift(['Multiply every ingredient by','× '+fmt(f,2),f>1?'your tin is bigger':'your tin is smaller',1]); }
 else { k.unshift(['Cake depth will be','× '+fmt(1/f,2),'of the original',1]); }
 var eggs=[1,2,3,4,5,6].map(function(e){return [e+' egg'+(e>1?'s':''), fmt(e*f,2)+' → '+Math.max(1,Math.round(e*f))];});
 return {kpis:k,table:v.same?{h:['Eggs in recipe','Scaled (rounded)'],r:eggs}:null,note:v.same?'Same depth means roughly the same baking time, but start checking 5–10 minutes early for a big change in size.':'A deeper cake needs a lower oven (about 10–20°C less) and a longer bake; a shallower one bakes faster.'}; }};
"""

OVEN_JS = r"""
var GAS=[[0.25,110,225],[0.5,130,250],[1,140,275],[2,150,300],[3,170,325],[4,180,350],[5,190,375],[6,200,400],[7,220,425],[8,230,450],[9,240,475]];
window.TOOL={inputs:[
 {group:[{id:'t',label:'Temperature',val:180},{id:'u',label:'Unit',type:'sel',opts:[['c','°C conventional'],['fan','°C fan'],['f','°F'],['gas','Gas mark']],val:'c'}]}],
calc:function(v){ need(!isNaN(v.t),'Enter a temperature.'); var c;
 if(v.u==='c') c=v.t; else if(v.u==='fan') c=v.t+20; else if(v.u==='f') c=(v.t-32)*5/9; else { var g=GAS.filter(function(x){return Math.abs(x[0]-v.t)<1e-9;})[0]; need(g,'Gas marks run ¼, ½ and 1 to 9.'); c=g[1]; }
 var near=GAS.reduce(function(b,x){return Math.abs(x[1]-c)<Math.abs(b[1]-c)?x:b;});
 return {kpis:[['Conventional',fmt(Math.round(c),0)+' °C','',1],['Fan oven',fmt(Math.round(c-20),0)+' °C',''],['Fahrenheit',fmt(Math.round(c*9/5+32),0)+' °F',''],['Gas mark',(near[0]<1?(near[0]===0.5?'½':'¼'):near[0]),Math.abs(near[1]-c)>8?'nearest':'']],
 table:{h:['Gas mark','°C','Fan °C','°F','Description'],r:GAS.map(function(g){return [g[0]<1?(g[0]===0.5?'½':'¼'):g[0],g[1],g[1]-20,g[2],g[1]<=140?'Very cool':g[1]<=160?'Cool':g[1]<=180?'Moderate':g[1]<=200?'Moderately hot':g[1]<=220?'Hot':'Very hot'];})}}; }};
"""

SITE = {
 "order": 5, "slug": "kitchensketch", "name": "KitchenSketch", "letter": "K", "accent": "#c2562b",
 "tag": "Cooking & baking", "blurb": "Recipe scaler, cake tin size converter, cups to grams and oven temperature conversion for home cooks and bakers.",
 "tools": [
 {"file": "index.html", "nav": "Recipe scaler", "short": "Scale any recipe up or down",
  "title": "Recipe Scaler: Scale Any Recipe Up or Down | KitchenSketch",
  "h1": "Recipe scaler",
  "desc": "Paste a recipe's ingredients and scale them for any number of servings. Handles fractions like 1 1/2 and ¾, rounds grams sensibly, and copies the scaled list.",
  "lede": "Paste an ingredient list, say how many it serves and how many you're cooking for. Every quantity is scaled, including fractions like 1 ½ and ¾.",
  "js": SCALE_JS,
  "guide": """<h2>How recipe scaling works</h2>
<p>Every quantity is multiplied by the number you're cooking for divided by the number the recipe serves. Going from 4 to 6 servings is × 1.5, so 500 g of flour becomes 750 g and ¾ cup of milk becomes 1 ⅛ cups. Cup and spoon amounts are rounded to the nearest common fraction; grams and millilitres are rounded to the nearest gram, or the nearest 5 g over 100 g.</p>
<h3>What doesn't scale neatly</h3>
<p>Baking powder, yeast and salt scale well for small changes, but for doubling or more, use slightly less than double. Cooking time depends on the size of the dish, not the amount of food: two trays bake in about the same time as one, while one deeper dish takes longer. Spices are best scaled a little under and adjusted to taste.</p>""",
  "faq": [("How do I halve a recipe with 3 eggs?", "Use 1 egg plus half of a second beaten egg (about 25 g), or just 2 small eggs. Beaten egg can be weighed: about 50 g per medium egg without the shell."),
          ("Does cooking time change when I double a recipe?", "Not much if you use two dishes the same size as the original. In one bigger, deeper dish it takes longer, so check with a thermometer or skewer."),
          ("Which units does the scaler understand?", "Any number at the start of a line, including decimals, ranges like 2–3, fractions like 1/2 and 1 1/2, and symbols like ½ and ¾. The rest of the line is kept as it is.")]},
 {"file": "cake-tin-converter.html", "nav": "Tin size converter", "short": "Swap round, square and rectangle tins",
  "title": "Cake Tin Size Converter (round to square & more) | KitchenSketch",
  "h1": "Cake tin size converter",
  "desc": "Convert a recipe to a different cake tin size or shape. Round to square, 20 cm to 23 cm, rectangle traybakes: get the factor to multiply ingredients by.",
  "lede": "Baking in a different tin to the recipe? Enter both tins to get the number to multiply every ingredient by, so the cake comes out the same depth.",
  "js": TIN_JS,
  "guide": """<h2>Converting between cake tins</h2>
<p>What matters is the area of the tin's base. A round tin's area is π × diameter² ÷ 4, so a 20 cm round tin is 314 cm² and a 23 cm round tin is 415 cm²: about a third bigger, so multiply the recipe by 1.32. A 20 cm square tin is 400 cm², close to a 23 cm round.</p>
<table><tr><th>Round tin</th><th>Similar square tin</th></tr><tr><td>18 cm</td><td>16 cm</td></tr><tr><td>20 cm</td><td>18 cm</td></tr><tr><td>23 cm</td><td>20 cm</td></tr><tr><td>25 cm</td><td>22 cm</td></tr></table>
<p>If you keep the recipe the same instead, the cake will be shallower in a bigger tin and bake faster, or deeper in a smaller tin and need longer at a slightly lower temperature.</p>""",
  "faq": [("Can I use a square tin instead of a round one?", "Yes. A square tin about 2 cm smaller than the round one holds about the same, for example a 20 cm square for a 23 cm round."),
          ("How do I convert a 20cm cake recipe to a 23cm tin?", "Multiply all ingredients by 1.32, or use about a third more of everything."),
          ("Does baking time change with tin size?", "If the cake is the same depth, only slightly. Start checking a few minutes early in a bigger tin.")]},
 {"file": "cups-to-grams.html", "nav": "Cups to grams", "short": "Flour, sugar, butter and more",
  "title": "Cups to Grams Converter (flour, sugar, butter...) | KitchenSketch",
  "h1": "Cups to grams converter",
  "desc": "Convert US cups, tablespoons and teaspoons to grams for flour, sugar, butter and 20 other ingredients, or grams back to cups.",
  "lede": "American recipes measure by volume; scales measure weight. Pick the ingredient and convert cups, tablespoons and teaspoons to grams, or the other way round.",
  "js": T([
    {"id": "ing", "label": "Ingredient", "type": "sel", "opts": [[k, n] for k, n, g in DENS], "val": "plain"},
    {"group": [{"id": "q", "label": "Amount", "val": 1}, {"id": "u", "label": "Unit", "type": "sel", "opts": [["cup", "Cups"], ["tbsp", "Tablespoons"], ["tsp", "Teaspoons"], ["ml", "Millilitres"], ["g", "Grams"]], "val": "cup"}]}],
   "var D=" + json.dumps({k: g for k, n, g in DENS}) + ",N=" + json.dumps({k: n for k, n, g in DENS}) + r""";need(v.q>0,'Enter an amount.'); var gpc=D[v.ing], ml={cup:236.6,tbsp:14.79,tsp:4.93,ml:1}, cups=v.u==='g'?v.q/gpc:v.q*ml[v.u]/236.6, g=cups*gpc;
return {kpis:[['Grams',fmt(g,g<10?1:0)+' g',N[v.ing],1],['Cups',fmt(cups,2),''],['Tablespoons',fmt(cups*16,1),''],['Millilitres',fmt(cups*236.6,0)+' ml','']],
table:{h:['Cups','Grams of '+N[v.ing].toLowerCase()],r:[['¼ cup',fmt(gpc/4,0)],['⅓ cup',fmt(gpc/3,0)],['½ cup',fmt(gpc/2,0)],['⅔ cup',fmt(gpc*2/3,0)],['¾ cup',fmt(gpc*3/4,0)],['1 cup',fmt(gpc,0)]]},
note:'Uses US cups (236.6 ml) with flour spooned and levelled. A packed or scooped cup of flour can weigh 20% more, which is why weighing is more reliable.'};"""),
  "guide": """<h2>Why cups to grams depends on the ingredient</h2>
<p>A cup is a volume (236.6 ml in US recipes), so its weight depends on how dense the ingredient is. A cup of plain flour weighs about 125 g, a cup of sugar 200 g, a cup of butter 227 g and a cup of honey about 340 g.</p>
<h3>Common conversions</h3>
<table><tr><th>1 US cup of</th><th>Grams</th></tr><tr><td>Plain flour</td><td>125</td></tr><tr><td>Caster or granulated sugar</td><td>200</td></tr><tr><td>Brown sugar, packed</td><td>220</td></tr><tr><td>Icing sugar</td><td>120</td></tr><tr><td>Butter</td><td>227 (2 sticks)</td></tr><tr><td>Cocoa powder</td><td>85</td></tr><tr><td>Rolled oats</td><td>90</td></tr><tr><td>Milk</td><td>240</td></tr></table>
<p>Australian cups are 250 ml and old UK cups 284 ml, so for those recipes add about 6% or 20% respectively.</p>""",
  "faq": [("How many grams is 1 cup of flour?", "About 125 g of plain (all-purpose) flour, spooned into the cup and levelled. Scooped straight from the bag it can be 140–150 g."),
          ("How many grams is a cup of sugar?", "About 200 g of granulated or caster sugar, 220 g of packed brown sugar, or 120 g of icing sugar."),
          ("How many grams in a tablespoon of butter?", "About 14 g. A US stick of butter is 113 g, which is 8 tablespoons or half a cup.")]},
 {"file": "oven-temperature.html", "nav": "Oven temperatures", "short": "°C, fan, °F and gas mark",
  "title": "Oven Temperature Converter: °C, Fan, °F & Gas Mark | KitchenSketch",
  "h1": "Oven temperature converter",
  "desc": "Convert oven temperatures between Celsius, fan oven, Fahrenheit and gas mark, with a full conversion chart.",
  "lede": "Convert any oven temperature between conventional °C, fan oven °C, Fahrenheit and gas mark.",
  "js": OVEN_JS,
  "guide": """<h2>Fan ovens and conventional ovens</h2>
<p>A fan oven blows hot air around the food, so it cooks faster at the same setting. The usual rule is to set a fan oven 20°C lower than a conventional (top and bottom heat) recipe. 180°C conventional becomes 160°C fan. If a recipe gives only one temperature, it's usually conventional unless it says "fan".</p>
<p>Fahrenheit to Celsius is (°F − 32) × 5 ÷ 9, so 350°F is 177°C, which recipes round to 180°C, or gas mark 4.</p>""",
  "faq": [("What is 180°C in a fan oven?", "160°C."),
          ("What gas mark is 180°C?", "Gas mark 4."),
          ("What is 350°F in °C?", "177°C, usually rounded to 180°C (160°C fan, gas mark 4).")]},
 ]}

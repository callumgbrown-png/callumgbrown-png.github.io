import json
def T(inputs, body, extra=""):
    return "window.TOOL={inputs:" + json.dumps(inputs) + ",calc:function(v){" + body + "}};" + extra

SITE = {
 "order": 4, "slug": "plotsketch", "name": "PlotSketch", "letter": "P", "accent": "#3f8f3a",
 "tag": "Gardening", "blurb": "Garden calculators: raised bed soil, plant spacing, rainwater harvesting and lawn seed, in litres, bags and kilograms.",
 "tools": [
 {"file": "index.html", "nav": "Raised bed soil", "short": "Litres, bags and tonnes to fill a bed",
  "title": "Raised Bed Soil Calculator (litres, bags, m³) | PlotSketch",
  "h1": "Raised bed soil calculator",
  "desc": "How much soil or compost do I need for a raised bed? Enter the bed size to get litres, cubic metres, bulk bags and 40, 50, 60 or 70 litre bags.",
  "lede": "Work out how much soil and compost it takes to fill one or more raised beds, in litres, cubic metres, bags and bulk bags.",
  "js": T([
    {"id": "shape", "label": "Bed shape", "type": "sel", "opts": [["rect", "Rectangular"], ["round", "Round"]], "val": "rect"},
    {"group": [{"id": "l", "label": "Length (or diameter)", "unit": "cm", "val": 240}, {"id": "w", "label": "Width", "unit": "cm", "val": 120}]},
    {"group": [{"id": "d", "label": "Depth to fill", "unit": "cm", "val": 30}, {"id": "n", "label": "Number of beds", "val": 1}]},
    {"id": "settle", "label": "Extra for settling", "unit": "%", "val": 15, "hint": "Fresh soil and compost sink by 10–20% in the first season."},
    {"group": [{"id": "bag", "label": "Bag size", "type": "sel", "opts": [["40", "40 L"], ["50", "50 L"], ["60", "60 L"], ["70", "70 L"]], "val": "60"}, {"id": "price", "label": "Price per bag", "unit": "€", "val": ""}]},
    {"id": "mix", "label": "Mix", "type": "sel", "opts": [["60/40", "60% topsoil, 40% compost"], ["50/50", "50% topsoil, 50% compost"], ["100/0", "All one product"]], "val": "60/40"}],
   r"""need(v.l>0&&v.d>0,'Enter the bed size and depth.'); var n=v.n>0?v.n:1;
var area=v.shape==='round'?Math.PI*Math.pow(v.l/200,2):v.l*v.w/1e4; need(area>0,'Enter the bed width.');
var m3=area*v.d/100*n*(1+(v.settle||0)/100), L=m3*1000, bag=+v.bag, bags=Math.ceil(L/bag-1e-9), p=v.mix.split('/').map(Number);
var k=[['Soil and compost',fmt(L,0)+' L',fmt(m3,2)+' m³',1],[v.bag+' L bags',bags+' bags',''],['Bulk bags (about 0.75 m³)',fmt(Math.ceil(m3/0.75*10)/10,1),'or about '+fmt(m3*1.3,1)+' t of topsoil']];
if(v.price>0)k.push(['Cost in bags',money(bags*v.price),'']);
var t=p[1]?{h:['Product','Litres',v.bag+' L bags'],r:[['Topsoil ('+p[0]+'%)',fmt(L*p[0]/100,0),Math.ceil(L*p[0]/100/bag-1e-9)],['Compost ('+p[1]+'%)',fmt(L*p[1]/100,0),Math.ceil(L*p[1]/100/bag-1e-9)]]}:null;
return {kpis:k,table:t};"""),
  "guide": """<h2>How much soil for a raised bed?</h2>
<p>Volume is length × width × depth. A 240 × 120 cm bed filled 30 cm deep holds 2.4 × 1.2 × 0.3 = 0.86 m³, or 864 litres. Fresh soil settles, so add 10–20%: about 1,000 litres, or seventeen 60 L bags.</p>
<h3>Saving on deep beds</h3>
<p>For beds deeper than about 40 cm, the bottom layer doesn't need to be good soil. Fill it with logs, branches, turf turned upside down or cardboard (the "hügelkultur" approach), and top with 30 cm of growing mix. Most vegetables root in the top 30 cm.</p>
<h3>What to fill it with</h3>
<p>A common mix is about 60% screened topsoil to 40% peat-free compost. Above about 1 m³, bulk bags of topsoil are much cheaper than small bags. A bulk bag holds roughly 0.7–0.8 m³.</p>""",
  "faq": [("How many bags of compost for a raised bed?", "A 120 × 240 cm bed filled 30 cm deep needs about 1,000 litres with settling, which is seventeen 60 L bags or twenty-five 40 L bags."),
          ("How deep should a raised bed be?", "20–30 cm is enough for most vegetables. Root crops like carrots and parsnips like 30–40 cm."),
          ("How much does a cubic metre of topsoil weigh?", "About 1.2–1.5 tonnes depending on moisture, so a 1 m³ bulk bag is heavy. Have it dropped close to the beds.")]},
 {"file": "plant-spacing.html", "nav": "Plant spacing", "short": "How many plants fit in a bed",
  "title": "Plant Spacing Calculator (square & triangular) | PlotSketch",
  "h1": "Plant spacing calculator",
  "desc": "Work out how many plants fit in a bed or border at a given spacing, in a square grid or a triangular (staggered) pattern, for hedges, bulbs, ground cover and vegetables.",
  "lede": "Find out how many plants you need for a bed, border or hedge at a given spacing. Staggered (triangular) planting fits about 15% more plants and covers ground faster.",
  "js": T([
    {"id": "mode", "label": "Planting", "type": "sel", "opts": [["area", "A bed or border (area)"], ["row", "A row or hedge (length)"]], "val": "area"},
    {"group": [{"id": "l", "label": "Length", "unit": "m", "val": 3}, {"id": "w", "label": "Width (beds only)", "unit": "m", "val": 1.2}]},
    {"group": [{"id": "s", "label": "Spacing between plants", "unit": "cm", "val": 30}, {"id": "rows", "label": "Rows (hedge only)", "val": 1}]},
    {"id": "price", "label": "Price per plant", "unit": "€", "val": ""}],
   r"""need(v.l>0&&v.s>0,'Enter the length and spacing.'); var s=v.s/100, k;
if(v.mode==='row'){ var r=v.rows>0?Math.round(v.rows):1, per=Math.floor(v.l/s+1e-9)+1, tot=per*r;
  k=[['Plants needed',tot,r+' row'+(r>1?'s':'')+' of '+per,1],['Per metre',fmt(r/s,1),'']]; }
else { need(v.w>0,'Enter the bed width.'); var a=v.l*v.w, sq=Math.round(a/(s*s)), tri=Math.round(a/(s*s*0.8660254));
  var cols=Math.floor(v.l/s+1e-9), rws=Math.floor(v.w/s+1e-9);
  k=[['Square grid',sq+' plants',fmt(1/(s*s),1)+' per m²',1],['Staggered (triangular)',tri+' plants',fmt(1/(s*s*0.866),1)+' per m²'],['Bed area',fmt(a,2)+' m²',''],['Grid inset half a spacing',cols*rws+' plants',cols+' × '+rws+' with a gap at the edges']];
  tot=sq; }
if(v.price>0) k.push(['Cost',money(tot*v.price),'']);
return {kpis:k};"""),
  "guide": """<h2>Plants per square metre</h2>
<p>In a square grid each plant takes up spacing × spacing, so plants per m² = 1 ÷ spacing² (in metres). At 30 cm that's 11 plants per m². A staggered, triangular layout puts each row halfway between the plants of the last, so each plant takes only 0.866 of that area. That's about 15% more plants, with even gaps all round.</p>
<h3>Typical spacings</h3>
<table><tr><th>Planting</th><th>Spacing</th></tr><tr><td>Ground cover, bedding</td><td>20–30 cm</td></tr><tr><td>Perennials</td><td>30–45 cm</td></tr><tr><td>Small shrubs</td><td>60–90 cm</td></tr><tr><td>Single-row bare-root hedge</td><td>3–5 per metre</td></tr><tr><td>Double staggered hedge</td><td>5–7 per metre</td></tr></table>
<p>For a hedge, put the length in, choose a row, and set the spacing. A 10 m hedge at 30 cm needs 34 plants per row.</p>""",
  "faq": [("How many plants per square metre at 30cm spacing?", "About 11 in a square grid and about 13 in a staggered (triangular) layout."),
          ("How many hedging plants per metre?", "3–5 per metre in a single row, or 5–7 per metre in a staggered double row for a thick hedge."),
          ("Is triangular spacing better?", "For ground cover and borders, yes. It gives even gaps between all plants and covers the soil faster. Square grids are easier for vegetable rows.")]},
 {"file": "rainwater.html", "nav": "Rainwater", "short": "How much a roof can collect",
  "title": "Rainwater Harvesting Calculator (litres per year) | PlotSketch",
  "h1": "Rainwater harvesting calculator",
  "desc": "How much rainwater can your roof collect? Enter roof area and rainfall for litres per year and per month, and a suggested water butt or tank size.",
  "lede": "Estimate how much rainwater your roof, shed or greenhouse can collect each year, and what size water butt or tank makes sense.",
  "js": T([
    {"group": [{"id": "l", "label": "Roof length", "unit": "m", "val": 8}, {"id": "w", "label": "Roof width (on plan)", "unit": "m", "val": 5}]},
    {"id": "rain", "label": "Annual rainfall", "unit": "mm", "val": 1000, "hint": "Dublin is about 750 mm, Cork and Belfast about 1,000 mm, the west of Ireland 1,200–1,600 mm, London about 600 mm."},
    {"id": "roof", "label": "Roof type", "type": "sel", "opts": [["0.85", "Pitched tiles or slate (85%)"], ["0.8", "Metal sheet (80%)"], ["0.75", "Flat felt (75%)"], ["0.5", "Gravel or green roof (50%)"]], "val": "0.85"},
    {"id": "use", "label": "Water used per day", "unit": "litres", "val": 40, "hint": "Garden watering, car washing, toilet flushing..."}],
   r"""need(v.l>0&&v.w>0&&v.rain>0,'Enter the roof size and rainfall.'); var a=v.l*v.w, f=+v.roof, yr=a*v.rain*f*0.9, mo=yr/12;
var tank=Math.min(yr*18/365, (v.use>0?v.use*18:Infinity));
return {kpis:[['Water per year',fmt(Math.round(yr/100)*100,0)+' L',fmt(yr/1000,1)+' m³',1],['Per month (average)',fmt(Math.round(mo/10)*10,0)+' L',''],['Per 10 mm of rain',fmt(a*10*f*0.9,0)+' L',''],['Suggested store',fmt(Math.round(tank/50)*50,0)+' L','about 18 days of supply or use']],
note:'Uses roof area on plan (the footprint, not the sloping surface), a run-off factor for the roof type and a 90% filter efficiency. Yield (L) = area (m²) × rainfall (mm) × run-off × 0.9.'};"""),
  "guide": """<h2>How much water can a roof collect?</h2>
<p>One millimetre of rain on one square metre is one litre. So a roof's yield is its plan area (the footprint, not the sloping surface) times the rainfall in mm, reduced for splash, evaporation and the first flush: about 85% on tiles and slate, less on flat and green roofs. A filter loses another 10% or so.</p>
<p>A 40 m² roof in a 1,000 mm area collects about 30,000 litres a year, far more than a 200 L water butt can hold. That's why a single heavy shower overfills a butt.</p>
<h3>Sizing a tank</h3>
<p>A common rule is to store about 18 days of either the yearly yield or your daily use, whichever is smaller. For garden use only, one or two linked 200–300 L butts on each downpipe is usually enough.</p>""",
  "faq": [("How much water does 1mm of rain give?", "One litre per square metre of roof, before losses."),
          ("How big a water butt do I need?", "For a shed or greenhouse, 100–200 L. For a house roof used for the garden, 200–500 L, or a buried tank of several thousand litres if you also flush toilets."),
          ("What is the annual rainfall in Ireland?", "Roughly 750 mm in Dublin and the east, about 1,000 mm in Cork and the midlands, and 1,200–1,600 mm or more in the west.")]},
 {"file": "lawn-seed.html", "nav": "Lawn seed", "short": "Grass seed for new lawns and overseeding",
  "title": "Grass Seed Calculator: How Much Lawn Seed? | PlotSketch",
  "h1": "Grass seed calculator",
  "desc": "How much grass seed do I need? Enter your lawn area for kilograms of seed for a new lawn or overseeding, plus boxes and lawn feed.",
  "lede": "Work out how much grass seed to buy for a new lawn or for patching and overseeding an existing one.",
  "js": T([
    {"group": [{"id": "l", "label": "Lawn length", "unit": "m", "val": 10}, {"id": "w", "label": "Lawn width", "unit": "m", "val": 6}]},
    {"id": "job", "label": "Job", "type": "sel", "opts": [["35", "New lawn from bare soil (35 g/m²)"], ["50", "New lawn, heavy-wear or fast cover (50 g/m²)"], ["20", "Overseeding a thin lawn (20 g/m²)"], ["50p", "Patching bare spots (50 g/m²)"]], "val": "35"},
    {"group": [{"id": "box", "label": "Box size", "unit": "kg", "val": 1}, {"id": "price", "label": "Price per box", "unit": "€", "val": ""}]}],
   r"""need(v.l>0&&v.w>0,'Enter the lawn size.'); var a=v.l*v.w, rate=parseFloat(v.job), kg=a*rate/1000, boxes=v.box>0?Math.ceil(kg/v.box-1e-9):0;
var k=[['Seed needed',fmt(kg,2)+' kg',fmt(rate,0)+' g per m²',1],['Lawn area',fmt(a,1)+' m²',''],['Boxes',boxes+' × '+fmt(v.box,2)+' kg',''],['Pre-seed fertiliser',fmt(a*35/1000,1)+' kg','at about 35 g/m²']];
if(v.price>0)k.push(['Cost',money(boxes*v.price),'']); return {kpis:k,note:'Sow half the seed in one direction and half at right angles for even cover. Keep the soil damp until the grass is about 5 cm tall.'};"""),
  "guide": """<h2>How much grass seed per square metre?</h2>
<p>Most lawn seed is sown at 30–50 g/m² for a new lawn and 15–25 g/m² for overseeding a thin lawn. Using much more doesn't make a better lawn: the seedlings crowd each other out and are more prone to disease. Check the rate on your box and adjust.</p>
<p>A 10 m × 6 m lawn (60 m²) needs about 2.1 kg of seed at 35 g/m².</p>
<h3>When to sow</h3>
<p>In Ireland and the UK, the best times are late August to September, when the soil is warm and the autumn rain keeps it moist, and April to May. Rake the soil to a fine tilth, sow, rake lightly, and water if it doesn't rain.</p>""",
  "faq": [("How much grass seed for 100 square metres?", "About 3.5 kg for a new lawn at 35 g/m², or 2 kg for overseeding."),
          ("Can I put down too much grass seed?", "Yes. Overcrowded seedlings compete for light and water, and the lawn ends up weaker and more prone to disease."),
          ("How long does grass seed take to grow?", "7–21 days to germinate in warm, moist soil, and 6–8 weeks before the first light mow.")]},
 ]}

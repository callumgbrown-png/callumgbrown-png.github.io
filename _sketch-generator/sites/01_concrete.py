COMMON = r"""
function concreteOut(vol, v){
  var waste = isNaN(v.waste) ? 0 : v.waste;
  need(vol > 0, 'Enter sizes greater than zero.');
  var total = vol * (1 + waste/100);
  var bagY = v.bagy/1000; need(bagY > 0, 'Enter the yield per bag.');
  var bags = Math.ceil(total / bagY);
  var dry = total * 1.54, parts = 6; // 1:2:3 by volume, dry volume factor 1.54
  var cement = dry/parts*1440, sand = dry*2/parts*1600, gravel = dry*3/parts*1500;
  var ready = Math.ceil(total*4)/4;
  return {
    kpis: [
      ['Concrete needed', fmt(total, 3) + ' m³', fmt(vol,3) + ' m³ + ' + fmt(waste,0) + '% waste', 1],
      ['Ready-mix to order', fmt(ready, 2) + ' m³', 'rounded up to 0.25 m³'],
      ['Premix bags', bags + ' × ' + v.bagkg + ' kg', fmt(v.bagy,1) + ' L per bag'],
      ['Weight of concrete', fmt(total*2400/1000, 2) + ' t', 'at about 2,400 kg/m³']
    ],
    table: {h: ['Mixing your own (1 : 2 : 3)', 'Amount'], r: [
      ['Cement', Math.ceil(cement/25) + ' bags of 25 kg (' + fmt(cement,0) + ' kg)'],
      ['Sharp sand', fmt(sand/1000, 2) + ' t'],
      ['Gravel / 20 mm aggregate', fmt(gravel/1000, 2) + ' t'],
      ['Water', 'roughly ' + fmt(cement*0.5, 0) + ' L (water/cement ratio 0.5)']
    ]}
  };
}
"""
BAG = [
  {"group": [{"id": "bagkg", "label": "Premix bag size", "type": "sel", "opts": [["20", "20 kg"], ["25", "25 kg"], ["30", "30 kg"]], "val": "25"},
             {"id": "bagy", "label": "Yield per bag", "unit": "litres", "val": 11, "hint": "Printed on the bag. A 25 kg bag gives about 11 L."}]},
  {"id": "waste", "label": "Extra for waste and uneven ground", "unit": "%", "val": 10},
]
import json
def tool_js(inputs, body):
    return "window.TOOL={inputs:" + json.dumps(inputs) + ",calc:function(v){" + body + "}};" + COMMON

GUIDE_MIX = """<h3>Premix bags or mixing your own</h3>
<p>For a small job, bags of ready-to-use concrete premix are easiest: add water and mix. The yield per bag is printed on it, usually around 11 litres for a 25 kg bag, so a cubic metre takes roughly 90 bags. Past about half a cubic metre, it's normally cheaper to order ready-mix from a supplier or to mix your own with cement, sharp sand and gravel.</p>
<p>The own-mix figures use a general-purpose 1 : 2 : 3 mix (cement : sand : gravel by volume). Dry materials shrink by about a third when water is added, so the dry volume is 1.54 times the wet volume.</p>"""

SITE = {
 "order": 1, "slug": "concretesketch", "name": "ConcreteSketch", "letter": "C", "accent": "#7a6a55", "cat": "UtilitiesApplication",
 "tag": "DIY & building", "blurb": "Concrete calculators for slabs, fence post holes and strip footings: cubic metres, premix bags, ready-mix and your own cement, sand and gravel.",
 "tools": [
 {"file": "index.html", "nav": "Slab", "short": "Patios, bases and shed floors",
  "title": "Concrete Slab Calculator (m³, bags, cement, sand, gravel) | ConcreteSketch",
  "h1": "Concrete slab calculator",
  "desc": "Free concrete slab calculator. Enter length, width and thickness to get cubic metres, premix bags, ready-mix to order, and cement, sand and gravel for a 1:2:3 mix.",
  "lede": "Work out how much concrete a patio, shed base or driveway slab needs. Enter the size and depth to get cubic metres, how many premix bags to buy, and the cement, sand and gravel to mix your own.",
  "js": tool_js([
     {"group": [{"id": "l", "label": "Length", "unit": "m", "val": 3}, {"id": "w", "label": "Width", "unit": "m", "val": 2.4}]},
     {"group": [{"id": "t", "label": "Thickness", "unit": "mm", "val": 100}, {"id": "n", "label": "Number of slabs", "val": 1}]},
  ] + BAG, "need(v.l>0&&v.w>0&&v.t>0,'Enter length, width and thickness.');var n=isNaN(v.n)?1:v.n;var r=concreteOut(v.l*v.w*v.t/1000*n,v);r.kpis.splice(1,0,['Area',fmt(v.l*v.w*n,2)+' m²',n>1?n+' slabs':'']);return r;"),
  "guide": """<h2>How the slab calculation works</h2>
<p>Volume is length × width × thickness, with the thickness converted from millimetres to metres. A 3 m × 2.4 m base at 100 mm thick is 3 × 2.4 × 0.1 = 0.72 m³. Then 5–10% is added for spillage, a slightly uneven sub-base and the concrete left in the mixer.</p>
<h3>How thick should a slab be?</h3>
<table><tr><th>Use</th><th>Typical thickness</th></tr>
<tr><td>Garden shed base, paths</td><td>75–100 mm</td></tr><tr><td>Patio, hot tub base</td><td>100–150 mm</td></tr>
<tr><td>Garage floor, driveway</td><td>100–150 mm, with mesh</td></tr><tr><td>Heavy vehicles</td><td>150 mm+, ask an engineer</td></tr></table>
<p>Most slabs also sit on about 100 mm of compacted hardcore, which isn't included here. Check local building rules for anything structural.</p>""" + GUIDE_MIX,
  "faq": [("How many bags of concrete do I need for 1 m³?", "With 25 kg premix bags yielding about 11 litres each, 1 m³ needs about 91 bags. Check the yield printed on your bag and enter it in the calculator."),
          ("How much concrete for a 3 m x 3 m slab?", "At 100 mm thick, a 3 m × 3 m slab is 0.9 m³, or just under 1 m³ with 10% extra for waste."),
          ("Should I order ready-mix?", "Past about 0.5 m³, ready-mix is usually cheaper and much less work than bags. Suppliers often sell in steps of 0.25 or 0.5 m³, so the calculator rounds up to the nearest 0.25 m³.")]},
 {"file": "post-holes.html", "nav": "Fence post holes", "short": "Postcrete and concrete for fence posts",
  "title": "Fence Post Concrete Calculator (bags per post) | ConcreteSketch",
  "h1": "Fence post concrete calculator",
  "desc": "How much concrete or postcrete do your fence posts need? Enter the number of posts, hole size and post size to get the volume and bags per post.",
  "lede": "Work out how much concrete or postcrete you need to set fence posts, gate posts or clothesline poles. The post's own volume is taken out of each hole.",
  "js": tool_js([
     {"group": [{"id": "n", "label": "Number of posts", "val": 10}, {"id": "dia", "label": "Hole diameter", "unit": "mm", "val": 300}]},
     {"id": "depth", "label": "Hole depth", "unit": "mm", "val": 600, "hint": "A common rule is a quarter of the post's length in the ground."},
     {"group": [{"id": "shape", "label": "Post shape", "type": "sel", "opts": [["sq", "Square"], ["rd", "Round"]], "val": "sq"}, {"id": "ps", "label": "Post size", "unit": "mm", "val": 100}]},
     {"group": [{"id": "bagkg", "label": "Bag size", "type": "sel", "opts": [["20", "20 kg"], ["25", "25 kg"], ["30", "30 kg"]], "val": "20"},
                {"id": "bagy", "label": "Yield per bag", "unit": "litres", "val": 10, "hint": "Printed on the bag. A 20 kg postcrete bag gives about 10 L."}]},
     {"id": "waste", "label": "Extra for waste", "unit": "%", "val": 5}],
   "need(v.n>0&&v.dia>0&&v.depth>0,'Enter the number of posts and the hole size.');var hole=Math.PI*Math.pow(v.dia/2000,2)*v.depth/1000;var post=v.shape=='sq'?Math.pow(v.ps/1000,2)*v.depth/1000:Math.PI*Math.pow(v.ps/2000,2)*v.depth/1000;need(post<hole,'The post is bigger than the hole.');var per=hole-post;var r=concreteOut(per*v.n,v);r.kpis.splice(1,0,['Per post',fmt(per*1000,1)+' L',fmt((per*1000*(1+v.waste/100))/v.bagy,2)+' bags each']);r.kpis.splice(2,1);return r;"),
  "guide": """<h2>How much concrete does a fence post need?</h2>
<p>Each hole is a cylinder, so its volume is π × radius² × depth. The part of the hole filled by the post is taken off. A 100 mm square post in a 300 mm hole 600 mm deep needs about 36 litres of concrete, which is roughly three and a half 20 kg bags of postcrete.</p>
<h3>Rules of thumb</h3>
<p>Make the hole about three times the width of the post, and put about a quarter of the post's total length in the ground, so a 2.4 m post goes 600 mm deep for a 1.8 m fence. Put a few centimetres of gravel in the bottom of the hole for drainage, and slope the top of the concrete away from the post so rain runs off.</p>
<h3>Postcrete or normal concrete?</h3>
<p>Rapid-set postcrete is poured dry into a hole half-filled with water and sets in minutes, which makes a fence a one-person job. Normal concrete is cheaper for lots of posts and gate posts, but the post needs propping while it cures.</p>""",
  "faq": [("How many bags of postcrete per fence post?", "Usually one to two 20 kg bags for a 75 mm post in a 150–200 mm hole, and three or more for a 100 mm post in a 300 mm hole. Enter your sizes to get an exact figure."),
          ("How deep should a fence post hole be?", "About a quarter of the post's length: 600 mm for a 2.4 m post. Gate posts and windy, exposed sites need deeper holes."),
          ("How wide should the hole be?", "About three times the post width, so 225–300 mm for a 75–100 mm post.")]},
 {"file": "strip-footing.html", "nav": "Strip footing", "short": "Trench foundations for garden walls",
  "title": "Strip Footing Concrete Calculator for Walls | ConcreteSketch",
  "h1": "Strip footing concrete calculator",
  "desc": "Concrete calculator for strip footings and trench foundations under garden walls. Enter trench length, width and depth for cubic metres, bags and mix quantities.",
  "lede": "Work out the concrete for a strip footing or trench foundation under a garden wall, raised bed or small extension. Enter the total trench length, its width and the concrete depth.",
  "js": tool_js([
     {"id": "l", "label": "Total trench length", "unit": "m", "val": 8, "hint": "Add up every side of the wall."},
     {"group": [{"id": "w", "label": "Trench width", "unit": "mm", "val": 450}, {"id": "d", "label": "Concrete depth", "unit": "mm", "val": 225}]},
  ] + BAG, "need(v.l>0&&v.w>0&&v.d>0,'Enter trench length, width and depth.');return concreteOut(v.l*v.w*v.d/1e6,v);"),
  "guide": """<h2>Sizing a strip footing</h2>
<p>For a garden wall, a common rule is a footing two to three times as wide as the wall and at least 150–225 mm deep. A single-skin brick wall (100 mm) usually sits on a 300 mm wide footing and a double-skin wall on 450 mm. The trench is dug down to firm ground, below the frost line (about 450 mm in Ireland and the UK).</p>
<p>Volume is length × width × depth. A 450 mm × 225 mm footing works out at about 0.1 m³ per metre of wall.</p>
<p>Walls that hold back soil, walls over about 1 m high, and anything that's part of a building need a proper design, so ask a builder or engineer.</p>""" + GUIDE_MIX,
  "faq": [("How deep should a garden wall footing be?", "The concrete is typically 150–225 mm deep, set in a trench dug to firm ground below the frost line, often 450–600 mm down in total."),
          ("How wide should a footing be?", "Two to three times the wall's thickness: around 300 mm for a single-skin wall and 450 mm for a double-skin wall."),
          ("Does this include the blocks or bricks?", "No, only the concrete in the trench.")]},
 ]}

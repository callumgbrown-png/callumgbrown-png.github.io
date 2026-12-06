import json
def T(inputs, body, extra=""):
    return "window.TOOL={inputs:" + json.dumps(inputs) + ",calc:function(v){" + body + "}};" + extra

SITE = {
 "order": 2, "slug": "roomsketch", "name": "RoomSketch", "letter": "R", "accent": "#2f7f8f",
 "tag": "Decorating", "blurb": "Paint, flooring, tile and wallpaper calculators. Enter your room size and see how many tins, packs, boxes and rolls to buy.",
 "tools": [
 {"file": "index.html", "nav": "Paint", "short": "Litres and tins for walls and ceilings",
  "title": "Paint Calculator: How Much Paint Do I Need? (litres & tins) | RoomSketch",
  "h1": "Paint calculator",
  "desc": "Free paint calculator. Enter your room size, doors, windows and number of coats to see how many litres and tins of paint you need for the walls and ceiling.",
  "lede": "Find out how much paint a room needs. Enter the room size, then take off doors and windows, choose the number of coats and see the litres and tins to buy.",
  "js": T([
    {"group": [{"id": "l", "label": "Room length", "unit": "m", "val": 4}, {"id": "w", "label": "Room width", "unit": "m", "val": 3.5}, {"id": "h", "label": "Wall height", "unit": "m", "val": 2.4}]},
    {"group": [{"id": "doors", "label": "Doors", "val": 1, "hint": "About 1.9 m² each"}, {"id": "wins", "label": "Windows", "val": 1}, {"id": "wina", "label": "Window size", "unit": "m²", "val": 1.5}]},
    {"id": "ceil", "label": "Paint the ceiling too", "type": "chk", "val": False},
    {"group": [{"id": "coats", "label": "Coats", "type": "sel", "opts": ["1", "2", "3"], "val": "2"}, {"id": "cov", "label": "Coverage", "unit": "m² per litre", "val": 12}]},
    {"group": [{"id": "tin", "label": "Tin size", "type": "sel", "opts": [["1", "1 L"], ["2.5", "2.5 L"], ["5", "5 L"], ["10", "10 L"]], "val": "2.5"}, {"id": "price", "label": "Price per tin", "unit": "€", "val": ""}]}],
   """need(v.l>0&&v.w>0&&v.h>0,'Enter the room length, width and height.');need(v.cov>0,'Enter the coverage from the tin.');
var walls=2*(v.l+v.w)*v.h, off=(v.doors||0)*1.9+(v.wins||0)*(v.wina||0), wallA=Math.max(0,walls-off), c=+v.coats;
var wallL=wallA*c/v.cov, ceilA=v.l*v.w, ceilL=v.ceil?ceilA*c/v.cov:0, tot=wallL+ceilL, tin=+v.tin, n=Math.ceil(tot/tin-1e-9);
var k=[['Paint needed',fmt(tot,1)+' L',c+' coat'+(c>1?'s':''),1],['Tins to buy',n+' × '+v.tin+' L',fmt(n*tin-tot,1)+' L left over'],['Wall area',fmt(wallA,1)+' m²','after doors and windows']];
if(v.ceil)k.push(['Ceiling area',fmt(ceilA,1)+' m²',fmt(ceilL,1)+' L for the ceiling']);
if(v.price>0)k.push(['Cost',money(n*v.price),'']);
return {kpis:k,table:{h:['Surface','Area','Litres ('+c+' coats)'],r:[['Walls',fmt(wallA,1)+' m²',fmt(wallL,1)]].concat(v.ceil?[['Ceiling',fmt(ceilA,1)+' m²',fmt(ceilL,1)]]:[])},
note:'Use the tin\\'s own coverage figure. New plaster soaks up paint, so give it a thinned mist coat first, which adds about 20%. Strong colour changes often need a third coat.'};"""),
  "guide": """<h2>How much paint do I need?</h2>
<p>Wall area is the room's perimeter times its height: 2 × (length + width) × height. Take off about 1.9 m² for each door and the actual size of each window. Multiply by the number of coats and divide by the coverage on the tin.</p>
<p>A 4 m × 3.5 m room with 2.4 m walls has 36 m² of wall. Take off one door and one window and that's about 32.6 m², which needs about 5.4 litres for two coats of emulsion at 12 m² per litre.</p>
<h3>Typical coverage</h3>
<table><tr><th>Paint</th><th>Coverage per litre</th></tr><tr><td>Matt or silk emulsion</td><td>10–14 m²</td></tr><tr><td>Satinwood, eggshell</td><td>14–16 m²</td></tr><tr><td>Gloss</td><td>15–17 m²</td></tr><tr><td>Masonry paint (rough render)</td><td>3–6 m²</td></tr></table>""",
  "faq": [("How much paint for a 4 x 4 room?", "With 2.4 m walls, a 4 m × 4 m room has about 38 m² of wall, or about 35 m² after a door and a window. That's about 6 litres for two coats of emulsion, so two 2.5 L tins plus a 1 L tin, or one 5 L and one 1 L."),
          ("How many coats of paint do I need?", "Two coats is standard. A third helps when you go from dark to light or use a strong colour. New plaster needs a mist coat first."),
          ("How much does 1 litre of paint cover?", "Usually 10–14 m² for one coat of emulsion. The exact figure is on the tin.")]},
 {"file": "flooring.html", "nav": "Flooring", "short": "Laminate, wood and vinyl packs",
  "title": "Flooring Calculator: Laminate & Wood Packs Needed | RoomSketch",
  "h1": "Flooring calculator",
  "desc": "Work out how many packs of laminate, engineered wood or vinyl flooring you need, with waste, underlay rolls and total cost.",
  "lede": "Work out how many packs of laminate, wood or vinyl flooring to buy. Enter the room size and the area each pack covers, and add underlay and cost if you like.",
  "js": T([
    {"group": [{"id": "l", "label": "Room length", "unit": "m", "val": 4.2}, {"id": "w", "label": "Room width", "unit": "m", "val": 3.6}]},
    {"id": "xa", "label": "Extra area (alcoves, hall)", "unit": "m²", "val": 0},
    {"id": "lay", "label": "Laying pattern", "type": "sel", "opts": [["7", "Straight, simple room (7%)"], ["10", "Straight, several corners (10%)"], ["15", "Diagonal (15%)"], ["20", "Herringbone (20%)"]], "val": "10"},
    {"group": [{"id": "pack", "label": "Pack coverage", "unit": "m²", "val": 2.22}, {"id": "price", "label": "Price per pack", "unit": "€", "val": ""}]},
    {"group": [{"id": "ul", "label": "Underlay roll", "unit": "m²", "val": 15}, {"id": "uprice", "label": "Price per roll", "unit": "€", "val": ""}]}],
   """need(v.l>0&&v.w>0,'Enter the room size.');need(v.pack>0,'Enter how many m² each pack covers.');
var a=v.l*v.w+(v.xa||0), w=+v.lay, need_=a*(1+w/100), p=Math.ceil(need_/v.pack-1e-9), u=v.ul>0?Math.ceil(a/v.ul-1e-9):0;
var k=[['Packs to buy',p+' packs',fmt(p*v.pack,2)+' m² of flooring',1],['Floor area',fmt(a,2)+' m²',''],['With '+w+'% waste',fmt(need_,2)+' m²',''],['Underlay',u+' roll'+(u==1?'':'s'),fmt(v.ul,0)+' m² per roll']];
var cost=(v.price>0?p*v.price:0)+(v.uprice>0?u*v.uprice:0); if(cost>0)k.push(['Total cost',money(cost),'']);
return {kpis:k,note:'Leave a 10 mm expansion gap round the edges for laminate and wood. Buy every pack from the same batch, and keep a spare for repairs if the waste allows.'};"""),
  "guide": """<h2>How much flooring to buy</h2>
<p>Multiply the room's length by its width for the floor area, then add waste for offcuts. A straightforward rectangular room laid in straight rows needs about 7–10% extra, a diagonal layout about 15%, and herringbone about 20%. Divide by the pack coverage, which is printed on the box, and round up.</p>
<p>For an L-shaped room, split it into two rectangles and put the second one in the extra area box. Underlay goes under the whole floor with no waste allowance, because it's butted up edge to edge.</p>""",
  "faq": [("How much extra flooring should I buy?", "About 10% for a straight lay in a normal room, 15% for diagonal and 20% for herringbone or rooms with lots of corners."),
          ("How many packs of laminate for a 4 x 4 room?", "16 m² plus 10% is 17.6 m². With packs covering 2.22 m², that's 8 packs."),
          ("Do I need underlay?", "Most laminate and engineered wood needs underlay unless it comes pre-attached. Use one with a damp-proof membrane on concrete floors.")]},
 {"file": "tiles.html", "nav": "Tiles", "short": "Tiles, boxes, adhesive and grout",
  "title": "Tile Calculator: Tiles, Boxes, Adhesive & Grout | RoomSketch",
  "h1": "Tile calculator",
  "desc": "Free tile calculator for walls and floors. Enter the area and tile size to get the number of tiles, boxes, tile adhesive and grout, with a waste allowance.",
  "lede": "Work out how many tiles you need for a wall or floor, plus how many boxes to buy and roughly how much adhesive and grout.",
  "js": T([
    {"group": [{"id": "aw", "label": "Area width", "unit": "m", "val": 2.4}, {"id": "ah", "label": "Area height or length", "unit": "m", "val": 2.0}]},
    {"id": "sub", "label": "Take off (bath, window)", "unit": "m²", "val": 0},
    {"group": [{"id": "tw", "label": "Tile width", "unit": "mm", "val": 300}, {"id": "th", "label": "Tile height", "unit": "mm", "val": 600}, {"id": "tt", "label": "Tile thickness", "unit": "mm", "val": 9}]},
    {"group": [{"id": "gap", "label": "Grout gap", "unit": "mm", "val": 3}, {"id": "waste", "label": "Waste", "unit": "%", "val": 10}]},
    {"group": [{"id": "box", "label": "Tiles per box", "val": 6}, {"id": "price", "label": "Price per box", "unit": "€", "val": ""}]},
    {"id": "adh", "label": "Adhesive per m²", "unit": "kg", "val": 4, "hint": "Around 3 kg/m² for small wall tiles, 5–6 kg/m² for large floor tiles."}],
   """need(v.aw>0&&v.ah>0,'Enter the area to tile.');need(v.tw>0&&v.th>0,'Enter the tile size.');
var a=Math.max(0,v.aw*v.ah-(v.sub||0)), g=v.gap||0, tileA=(v.tw+g)*(v.th+g)/1e6, raw=a/tileA, n=Math.ceil(raw*(1+(v.waste||0)/100)-1e-9);
var boxes=v.box>0?Math.ceil(n/v.box-1e-9):0, grout=(v.tw+v.th)/(v.tw*v.th)*g*(v.tt||8)*1.6*a*1.1, adh=a*(v.adh||0);
var k=[['Tiles needed',n+' tiles',fmt(raw,1)+' + '+fmt(v.waste,0)+'% waste',1],['Boxes',boxes?boxes+' boxes':'–',v.box?v.box+' tiles per box':''],['Area',fmt(a,2)+' m²',''],['Tile adhesive',fmt(adh,1)+' kg',Math.ceil(adh/20)+' × 20 kg bag'],['Grout',fmt(grout,1)+' kg','including 10% extra']];
if(v.price>0&&boxes)k.push(['Cost',money(boxes*v.price),'']);
return {kpis:k,note:'Grout = (tile width + tile height) ÷ (width × height) × joint width × joint depth × 1.6 kg/m² (mm). Large-format and patterned tiles may need 15% waste.'};"""),
  "guide": """<h2>How the tile calculation works</h2>
<p>Each tile covers its own size plus half a grout joint on every side, so a 300 × 600 mm tile with 3 mm joints takes up 303 × 603 mm. Divide the area by that and add 10% for cuts and breakages, or 15% for diagonal layouts, patterned tiles or awkward rooms.</p>
<h3>Grout and adhesive</h3>
<p>Grout uses the standard manufacturers' formula: (A + B) ÷ (A × B) × C × D × 1.6, where A and B are the tile's sides, C is the joint width and D is the joint depth (the tile thickness), all in mm. The answer is in kg per m². Adhesive depends on the trowel notch: about 3 kg/m² for small wall tiles and 5–6 kg/m² for large or uneven floor tiles.</p>""",
  "faq": [("How many tiles do I need for 1 m²?", "For 300 × 600 mm tiles with 3 mm joints, about 5.5 tiles per m² before waste, so 6–7 with 10% extra. For 600 × 600 mm tiles, about 2.8 per m²."),
          ("How much extra tile should I buy?", "10% for a straight layout and 15% for diagonal, herringbone or large-format tiles. Keep a few spares for future repairs."),
          ("How much grout do I need?", "For 300 × 600 mm tiles, 9 mm thick with 3 mm joints, about 0.2 kg per m². Smaller tiles and wider joints use much more.")]},
 {"file": "wallpaper.html", "nav": "Wallpaper", "short": "Rolls needed, with pattern repeat",
  "title": "Wallpaper Calculator: How Many Rolls Do I Need? | RoomSketch",
  "h1": "Wallpaper calculator",
  "desc": "Free wallpaper roll calculator. Enter room size, wall height, roll size and pattern repeat to find how many rolls of wallpaper to buy.",
  "lede": "Find out how many rolls of wallpaper a room or feature wall needs. The calculator counts whole drops, so it allows for trimming and pattern matching.",
  "js": T([
    {"id": "mode", "label": "Papering", "type": "sel", "opts": [["room", "The whole room"], ["wall", "One feature wall"]], "val": "room"},
    {"group": [{"id": "l", "label": "Length or wall width", "unit": "m", "val": 4}, {"id": "w", "label": "Room width", "unit": "m", "val": 3.5}]},
    {"id": "h", "label": "Wall height", "unit": "m", "val": 2.4},
    {"group": [{"id": "rw", "label": "Roll width", "unit": "m", "val": 0.53}, {"id": "rl", "label": "Roll length", "unit": "m", "val": 10.05}]},
    {"id": "rep", "label": "Pattern repeat", "unit": "cm", "val": 0, "hint": "0 for plain or free-match paper. It's on the label."},
    {"id": "price", "label": "Price per roll", "unit": "€", "val": ""}],
   """need(v.l>0&&v.h>0,'Enter the wall size.');need(v.rw>0&&v.rl>0,'Enter the roll size.');
var per=v.mode=='room'?2*(v.l+(v.w||0)):v.l, rep=(v.rep||0)/100, drop=v.h+0.1+rep, perRoll=Math.floor(v.rl/drop+1e-9);
need(perRoll>=1,'The roll is shorter than one drop.');var drops=Math.ceil(per/v.rw-1e-9), rolls=Math.ceil(drops/perRoll-1e-9);
var k=[['Rolls to buy',rolls+' rolls','plus one spare is wise',1],['Drops (strips)',drops,fmt(per,2)+' m of wall'],['Drops per roll',perRoll,'each '+fmt(drop,2)+' m long']];
if(v.price>0)k.push(['Cost',money(rolls*v.price),'']);
return {kpis:k,note:'Doors and windows aren\\'t taken off, because the offcuts around them rarely save a whole drop. Check every roll has the same batch number.'};"""),
  "guide": """<h2>How many rolls of wallpaper?</h2>
<p>Wallpaper goes on in vertical drops. Each drop is the wall height plus about 10 cm for trimming top and bottom, plus one pattern repeat so the pattern lines up. The number of whole drops you get from a roll is the roll length divided by that and rounded down. A standard 10.05 m roll gives four drops on a 2.4 m wall with plain paper.</p>
<p>The number of drops needed is the length of wall to cover divided by the roll width (0.53 m on a standard roll), rounded up. Divide by drops per roll and round up again for the number of rolls.</p>""",
  "faq": [("How many rolls of wallpaper for a 4 x 4 room?", "With 2.4 m walls and standard 10.05 m × 0.53 m rolls, the 16 m perimeter needs 31 drops. At four drops per roll that's 8 rolls with plain paper, and more with a big pattern repeat."),
          ("What is a pattern repeat?", "The vertical distance before the pattern starts again. Each drop has to be shifted to match the last, which wastes up to one repeat per drop."),
          ("What size is a standard roll of wallpaper?", "In Ireland and the UK, 10.05 m long and 0.53 m wide, about 5.3 m². Wide rolls are 0.7 m or 1.06 m.")]},
 ]}

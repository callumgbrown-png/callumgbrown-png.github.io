import json
def T(inputs, body, extra=""):
    return "window.TOOL={inputs:" + json.dumps(inputs) + ",calc:function(v){" + body + "}};" + extra

C = r"""
function shutter(s){ s=String(s).trim().replace(/s$/,''); if(/^1\/\d+(\.\d+)?$/.test(s)) return 1/parseFloat(s.slice(2)); var x=parseFloat(s); return x>0?x:NaN; }
function showT(t){ if(t<0.5) { var d=Math.round(1/t); return '1/'+d+' s'; } if(t<60) return fmt(t,1)+' s'; var m=Math.floor(t/60), s=Math.round(t%60); if(t<3600) return m+' min '+s+' s'; return Math.floor(t/3600)+' h '+Math.round(t%3600/60)+' min'; }
function gcd(a,b){ return b?gcd(b,a%b):a; }
"""
SENS = [["0.030", "Full frame (35 mm)"], ["0.020", "APS-C (Nikon, Sony, Fuji)"], ["0.019", "APS-C (Canon)"], ["0.015", "Micro Four Thirds"], ["0.011", "1-inch sensor"], ["0.050", "Medium format 645"]]

SITE = {
 "order": 10, "slug": "lenssketch", "name": "LensSketch", "letter": "L", "accent": "#b5642d", "cat": "PhotographyApplication",
 "tag": "Photography", "blurb": "Depth of field and hyperfocal calculator, ND filter exposure times, print size and DPI, and aspect ratio calculator for photographers.",
 "tools": [
 {"file": "index.html", "nav": "Depth of field", "short": "Near, far and hyperfocal distance",
  "title": "Depth of Field Calculator & Hyperfocal Distance | LensSketch",
  "h1": "Depth of field calculator",
  "desc": "Free depth of field calculator. Enter focal length, aperture, focus distance and sensor size to get the near and far limits of sharpness and the hyperfocal distance.",
  "lede": "See how much of your scene will be sharp. Enter the lens, aperture, focus distance and sensor size for the near and far limits and the hyperfocal distance.",
  "js": T([
    {"group": [{"id": "f", "label": "Focal length", "unit": "mm", "val": 50}, {"id": "n", "label": "Aperture", "unit": "f/", "val": 4}]},
    {"id": "s", "label": "Focus distance", "unit": "m", "val": 3},
    {"id": "c", "label": "Sensor", "type": "sel", "opts": SENS, "val": "0.030"}],
   r"""need(v.f>0&&v.n>0&&v.s>0,'Enter focal length, aperture and distance.'); var f=v.f/1000, c=+v.c/1000, s=v.s, H=f*f/(v.n*c)+f;
var near=s*(H-f)/(H+s-2*f), far=s<H?s*(H-f)/(H-s):Infinity, tot=far-near;
function m(x){ return !isFinite(x)?'infinity':x<1?fmt(x*100,1)+' cm':fmt(x,2)+' m'; }
var rows=[1.4,2,2.8,4,5.6,8,11,16,22].map(function(N){var h=f*f/(N*c)+f, nr=s*(h-f)/(h+s-2*f), fr=s<h?s*(h-f)/(h-s):Infinity; return ['f/'+N,m(nr),m(fr),isFinite(fr)?m(fr-nr):'infinite',m(h)];});
return {kpis:[['Depth of field',isFinite(tot)?m(tot):'to infinity',isFinite(tot)?fmt((s-near)/tot*100,0)+'% in front, '+fmt((far-s)/tot*100,0)+'% behind':'',1],['Near limit',m(near),''],['Far limit',m(far),''],['Hyperfocal distance',m(H),'focus here for near-to-infinity sharpness']],
table:{h:['Aperture','Near','Far','Total','Hyperfocal'],r:rows}};""", C),
  "guide": """<h2>What controls depth of field</h2>
<p>Depth of field is the zone in front of and behind the point you focus on that still looks sharp. It gets deeper with a smaller aperture (higher f-number), a shorter focal length and a greater focus distance, and shallower with a wide aperture, a long lens and close focus.</p>
<p>"Sharp enough" is set by the circle of confusion: the largest blur spot that still looks like a point in a normal-sized print. It's about 0.03 mm on a full-frame sensor and smaller on smaller sensors.</p>
<h3>Hyperfocal distance</h3>
<p>Focus at the hyperfocal distance and everything from half that distance to infinity is acceptably sharp. It's the landscape photographer's trick for getting the foreground and horizon sharp together. H = f² ÷ (N × c) + f. A 24 mm lens at f/8 on full frame has a hyperfocal distance of about 2.4 m, so focus there and everything from 1.2 m to infinity is sharp.</p>""",
  "faq": [("How do I get a blurry background?", "Use a wider aperture (lower f-number), a longer lens, get closer to the subject, and put more distance between the subject and the background."),
          ("What aperture gives the most depth of field?", "The smallest (highest f-number), such as f/16. Past about f/11 on full frame, diffraction starts to soften the whole image, so f/8–f/11 is often the sharpest compromise."),
          ("Does sensor size change depth of field?", "At the same framing and f-number, a smaller sensor gives more depth of field, because you use a shorter lens or stand further back.")]},
 {"file": "nd-filter.html", "nav": "ND filter", "short": "Long-exposure times with ND filters",
  "title": "ND Filter Calculator: Long Exposure Times | LensSketch",
  "h1": "ND filter exposure calculator",
  "desc": "Work out the shutter speed with an ND filter. Enter your metered shutter speed and the filter strength (ND8, ND64, ND1000, 6, 10 or 15 stops) for the long-exposure time.",
  "lede": "Meter without the filter, then enter that shutter speed and the filter strength to get your long-exposure time.",
  "js": T([
    {"id": "t", "label": "Shutter speed without the filter", "type": "text", "val": "1/60", "hint": "Like 1/125, 1/4 or 2"},
    {"id": "nd", "label": "Filter", "type": "sel", "opts": [["1", "ND2 (1 stop)"], ["2", "ND4 (2 stops)"], ["3", "ND8 (3 stops)"], ["4", "ND16 (4 stops)"], ["6", "ND64 (6 stops)"], ["10", "ND1000 (10 stops)"], ["15", "ND32000 (15 stops)"], ["c", "Custom stops"]], "val": "10"},
    {"group": [{"id": "cs", "label": "Custom stops", "val": ""}, {"id": "extra", "label": "Stack a second filter", "unit": "stops", "val": 0}]}],
   r"""var t=shutter(v.t); need(t>0,'Enter a shutter speed like 1/60 or 2.'); var st=(v.nd==='c'?v.cs:+v.nd)+(v.extra||0); need(st>=0,'Enter the filter strength in stops.');
var T=t*Math.pow(2,st), rows=[]; [1/4000,1/2000,1/1000,1/500,1/250,1/125,1/60,1/30,1/15,1/8,1/4,1/2,1].forEach(function(b){rows.push([showT(b),showT(b*Math.pow(2,st))]);});
return {kpis:[['Exposure with filter',showT(T),fmt(T,1)+' seconds',1],['Filter strength',st+' stops','ND'+fmt(Math.pow(2,st),0)+' · optical density '+fmt(st*0.301,1)],['Light let through',fmt(100/Math.pow(2,st),st>9?4:2)+'%','']],table:{h:['Without filter','With '+st+' stops'],r:rows},
note:T>30?'Over 30 seconds you need Bulb mode and a remote release or timer. Cover the viewfinder to stop stray light.':'Use a tripod and the self-timer or a remote release to avoid shake.'};""", C),
  "guide": """<h2>How ND filters change exposure</h2>
<p>A neutral density filter cuts the light by a set number of stops. Each stop halves the light, so the shutter must stay open twice as long. The new time is the old time × 2^stops. A 10-stop filter (ND1000) multiplies the exposure by 1,024: 1/60 s becomes about 17 seconds.</p>
<table><tr><th>Name</th><th>Stops</th><th>Factor</th></tr><tr><td>ND8</td><td>3</td><td>×8</td></tr><tr><td>ND64</td><td>6</td><td>×64</td></tr><tr><td>ND1000</td><td>10</td><td>×1,000</td></tr><tr><td>ND32000</td><td>15</td><td>×32,000</td></tr></table>
<p>Stacking filters adds their stops together. Long exposures smooth water and blur clouds, and in bright daylight they let you shoot video at a wide aperture.</p>""",
  "faq": [("How long is 1/125 with a 10 stop ND filter?", "About 8 seconds (1/125 × 1,024)."),
          ("What does ND1000 mean?", "It lets through 1/1000th of the light, which is 10 stops (2¹⁰ = 1,024)."),
          ("Can I meter through an ND filter?", "Up to about 6 stops, usually. With 10 or more stops, autofocus and metering struggle, so meter and focus first, then add the filter and use this calculator.")]},
 {"file": "print-size.html", "nav": "Print size & DPI", "short": "How big you can print a photo",
  "title": "Print Size & DPI Calculator: How Big Can I Print? | LensSketch",
  "h1": "Print size and DPI calculator",
  "desc": "How big can you print a photo? Enter the image's pixel size to see the print size at 300, 240 and 150 DPI, and the DPI for standard print sizes from 6x4 to A2.",
  "lede": "Enter your image's size in pixels to see how big it prints well, and what resolution you'd get at standard print sizes.",
  "js": T([
    {"group": [{"id": "w", "label": "Image width", "unit": "pixels", "val": 6000}, {"id": "h", "label": "Image height", "unit": "pixels", "val": 4000}]},
    {"id": "dpi", "label": "Print resolution", "unit": "DPI", "val": 300, "hint": "300 for close viewing, 150–200 for posters seen from a distance."}],
   r"""need(v.w>0&&v.h>0&&v.dpi>0,'Enter the image size and DPI.'); var L=Math.max(v.w,v.h), S=Math.min(v.w,v.h);
var sizes=[['6×4 in (15×10 cm)',6,4],['7×5 in',7,5],['10×8 in',10,8],['A4 (29.7×21 cm)',11.69,8.27],['12×8 in',12,8],['A3 (42×29.7 cm)',16.54,11.69],['16×12 in',16,12],['20×16 in',20,16],['A2 (59.4×42 cm)',23.39,16.54],['30×20 in',30,20],['A1 (84.1×59.4 cm)',33.11,23.39]];
var rows=sizes.map(function(z){var d=Math.min(L/z[1],S/z[2]); return [z[0],fmt(d,0)+' DPI',d>=300?'Excellent':d>=240?'Very good':d>=150?'Good from a distance':'Low'];});
return {kpis:[['Print size at '+v.dpi+' DPI',fmt(v.w/v.dpi*2.54,1)+' × '+fmt(v.h/v.dpi*2.54,1)+' cm',fmt(v.w/v.dpi,1)+' × '+fmt(v.h/v.dpi,1)+' in',1],['Megapixels',fmt(v.w*v.h/1e6,1)+' MP',''],['Aspect ratio',(function(){var g=gcd(v.w,v.h);return (v.w/g)+':'+(v.h/g);})(),'']],
table:{h:['Print size','Resolution','Quality'],r:rows},note:'Print sizes with a different shape from your image will be cropped; the DPI shown fills the print.'};""", C),
  "guide": """<h2>Pixels, DPI and print size</h2>
<p>Print size = pixels ÷ DPI. A 6000 × 4000 pixel photo (24 MP) at 300 DPI prints at 20 × 13.3 inches (50.8 × 33.9 cm). Printed bigger, the DPI drops, which is fine for posters and canvases viewed from across a room.</p>
<table><tr><th>DPI</th><th>Good for</th></tr><tr><td>300</td><td>Photo prints and books held in the hand</td></tr><tr><td>200–240</td><td>Framed prints on a wall</td></tr><tr><td>100–150</td><td>Large posters and canvases viewed from 1.5 m or more</td></tr></table>
<p>Changing the DPI setting in an image file doesn't add any detail; only the pixel count matters.</p>""",
  "faq": [("How big can I print a 12 megapixel photo?", "About 13 × 10 inches (A4 plus) at 300 DPI, and A3 at about 240 DPI, which looks very good on a wall."),
          ("How many pixels do I need for an A4 print?", "About 3508 × 2480 pixels for 300 DPI, which is roughly 8.7 megapixels."),
          ("Is 72 DPI bad for printing?", "The DPI number stored in a file doesn't matter. What matters is how many pixels the image has compared to the print size.")]},
 {"file": "aspect-ratio.html", "nav": "Aspect ratio", "short": "Resize and crop to a ratio",
  "title": "Aspect Ratio Calculator (resize & crop, 16:9, 4:3, 3:2) | LensSketch",
  "h1": "Aspect ratio calculator",
  "desc": "Find an image's aspect ratio, resize it while keeping the ratio, or work out the biggest crop at 16:9, 4:3, 3:2, 1:1, 4:5 or 9:16.",
  "lede": "Find the aspect ratio of an image or video, work out a new size that keeps the shape, or see the biggest crop at another ratio.",
  "js": T([
    {"group": [{"id": "w", "label": "Width", "unit": "px", "val": 6000}, {"id": "h", "label": "Height", "unit": "px", "val": 4000}]},
    {"id": "nw", "label": "New width (to resize)", "unit": "px", "val": 1920},
    {"id": "r", "label": "Crop to ratio", "type": "sel", "opts": [["16:9", "16:9 (video, YouTube)"], ["4:3", "4:3"], ["3:2", "3:2 (35 mm)"], ["1:1", "1:1 (square)"], ["4:5", "4:5 (Instagram portrait)"], ["9:16", "9:16 (Reels, TikTok, Stories)"], ["2:1", "2:1 (panorama)"]], "val": "16:9"}],
   r"""need(v.w>0&&v.h>0,'Enter the width and height.'); var g=gcd(Math.round(v.w),Math.round(v.h)), rw=v.w/g, rh=v.h/g, k=[['Aspect ratio',rw+':'+rh,'= '+fmt(v.w/v.h,4)+' : 1',1]];
if(v.nw>0) k.push(['Resized',fmt(v.nw,0)+' × '+fmt(Math.round(v.nw*v.h/v.w),0)+' px','same shape']);
var p=v.r.split(':').map(Number), tr=p[0]/p[1], cw, ch; if(v.w/v.h>tr){ ch=v.h; cw=Math.round(ch*tr); } else { cw=v.w; ch=Math.round(cw/tr); }
k.push(['Biggest '+v.r+' crop',cw+' × '+ch+' px',fmt(cw*ch/(v.w*v.h)*100,0)+'% of the image kept']);
var rows=[['16:9',1920,1080],['16:9',3840,2160],['4:3',1600,1200],['3:2',3000,2000],['1:1',1080,1080],['4:5',1080,1350],['9:16',1080,1920]];
return {kpis:k,table:{h:['Common size','Width','Height'],r:rows.map(function(x){return [x[0],x[1],x[2]];})}};""", C),
  "guide": """<h2>Aspect ratios</h2>
<p>An aspect ratio is width compared to height, reduced to the smallest whole numbers. 6000 × 4000 is 3:2, the shape of most DSLR and mirrorless photos; 1920 × 1080 is 16:9, the shape of HD video. To resize without stretching, keep the ratio: new height = new width × height ÷ width.</p>
<h3>Common ratios</h3>
<table><tr><th>Ratio</th><th>Used for</th></tr><tr><td>3:2</td><td>Most interchangeable-lens cameras, 6×4 prints</td></tr><tr><td>4:3</td><td>Phones, Micro Four Thirds, tablets</td></tr><tr><td>16:9</td><td>TV, YouTube, laptops</td></tr><tr><td>1:1</td><td>Square posts</td></tr><tr><td>4:5</td><td>Instagram portrait posts</td></tr><tr><td>9:16</td><td>Stories, Reels, TikTok, Shorts</td></tr></table>""",
  "faq": [("What aspect ratio is 1920x1080?", "16:9."),
          ("How do I resize an image without stretching it?", "Change the width and work out the height as width × original height ÷ original width, or lock the aspect ratio in your editor."),
          ("What size is a 4:5 Instagram post?", "1080 × 1350 pixels.")]},
 ]}

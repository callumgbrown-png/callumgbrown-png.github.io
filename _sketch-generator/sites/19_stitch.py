import json
def T(inputs, body, extra=""):
    return "window.TOOL={inputs:" + json.dumps(inputs) + ",calc:function(v){" + body + "}};" + extra

EVEN = r"""
function groups(N,k){ var q=Math.floor(N/k), r=N%k; return {q:q,r:r}; }
function seq(parts){ return parts.filter(function(p){return p[1]>0;}).map(function(p){ return p[1]===1?p[0]:'('+p[0]+') '+p[1]+' times'; }).join(', '); }
window.TOOL={inputs:[
 {group:[{id:'n',label:'Stitches on needle now',val:84},{id:'k',label:'Stitches to add or remove',val:10}]},
 {group:[{id:'m',label:'Do',type:'sel',opts:[['inc','Increase'],['dec','Decrease']],val:'inc'},{id:'w',label:'Working',type:'sel',opts:[['flat','Flat (rows)'],['round','In the round']],val:'flat'}]},
 {id:'how',label:'Increase as',type:'sel',opts:[['M1','M1 (make one)'],['kfb','kfb (knit front and back)'],['yo','yo (yarn over)']],val:'M1'}],
calc:function(v){ var N=Math.round(v.n), k=Math.round(v.k); need(N>0&&k>0,'Enter the stitch count and how many to change.'); var txt, end;
 if(v.m==='inc'){ var I=v.how;
  if(I==='kfb'){ need(k<=N,'kfb can add at most one stitch per stitch.'); var span=v.w==='flat'?N:N, gg=groups(span,k);
    txt=seq([['K'+(gg.q-1)+', kfb',gg.r?k-gg.r:k],['K'+gg.q+', kfb',gg.r]]).replace(/K0, /g,''); }
  else if(v.w==='round'){ var g1=groups(N,k); txt=seq([['K'+(g1.q+1)+', '+I,g1.r],['K'+g1.q+', '+I,k-g1.r]]); }
  else { var g2=groups(N,k+1), first=g2.q+(g2.r?1:0), restR=Math.max(0,g2.r-1); txt='K'+first+', '+seq([[I+', K'+(g2.q+1),restR],[I+', K'+g2.q,k-restR]]); }
  end=N+k; }
 else { need(k*2<=N,'You can remove at most half the stitches with k2tog.');
  if(v.w==='round'){ var g3=groups(N,k); need(g3.q>=2,'Too many decreases for this many stitches.'); txt=seq([['K'+(g3.q-1)+', k2tog',g3.r],['K'+(g3.q-2)+', k2tog',k-g3.r]]).replace(/K0, /g,''); }
  else { var M=N-2, g4=groups(M,k); need(g4.q>=2,'Too many decreases for this many stitches.'); txt='K1, '+seq([['K'+(g4.q-1)+', k2tog',g4.r],['K'+(g4.q-2)+', k2tog',k-g4.r]]).replace(/K0, /g,'')+', K1'; }
  end=N-k; }
 return {kpis:[['Instructions',txt,'',1],['Stitches after',end,(v.m==='inc'?'+':'−')+k],['One change about every',fmt(N/k,1)+' stitches','']],
 html:'<div class="btns"><button type="button" onclick="copyText(this.dataset.t,this)" data-t="'+esc(txt)+'">Copy instructions</button></div>',
 note:'K = knit (or work in pattern). Groups with one extra stitch come first; you can mix them in instead to spread them out more evenly.'}; }};
"""

SITE = {
 "order": 19, "slug": "stitchsketch", "name": "StitchSketch", "letter": "S", "accent": "#a24f8f",
 "tag": "Knitting & crochet", "blurb": "Knitting gauge calculator, increase and decrease evenly calculator, and yarn quantity and substitution calculator.",
 "tools": [
 {"file": "index.html", "nav": "Gauge", "short": "Cast-on stitches and rows from your swatch",
  "title": "Knitting Gauge Calculator: Stitches to Cast On | StitchSketch",
  "h1": "Knitting gauge calculator",
  "desc": "Use your swatch gauge to work out how many stitches to cast on and rows to knit for any width and length, or adjust a pattern when your gauge doesn't match. Works for crochet too.",
  "lede": "Turn your swatch into numbers: how many stitches to cast on for a given width, how many rows for a length, and how to adjust a pattern when your gauge is different.",
  "js": T([
    {"group": [{"id": "sts", "label": "Stitches in swatch", "val": 22}, {"id": "rows", "label": "Rows in swatch", "val": 30}]},
    {"group": [{"id": "over", "label": "Measured over", "val": 10}, {"id": "u", "label": "Unit", "type": "sel", "opts": [["cm", "cm"], ["in", "inches"]], "val": "cm"}]},
    {"group": [{"id": "w", "label": "Width to knit", "val": 50}, {"id": "l", "label": "Length to knit", "val": 60}]},
    {"group": [{"id": "pst", "label": "Pattern gauge: stitches (optional)", "val": ""}, {"id": "pn", "label": "Pattern says cast on", "val": ""}]}],
   r"""need(v.sts>0&&v.rows>0&&v.over>0,'Enter your swatch counts and size.'); var spu=v.sts/v.over, rpu=v.rows/v.over, k=[];
if(v.w>0){ var co=v.w*spu; k.push(['Cast on',Math.round(co)+' stitches',fmt(co,1)+' exactly · even: '+(2*Math.round(co/2)),1]); }
if(v.l>0) k.push(['Rows to knit',Math.round(v.l*rpu)+' rows','for '+v.l+' '+v.u]);
k.push(['Your gauge',fmt(spu*(v.u==='cm'?10:4),1)+' sts × '+fmt(rpu*(v.u==='cm'?10:4),1)+' rows','per '+(v.u==='cm'?'10 cm':'4 in')]);
if(v.pst>0&&v.pn>0){ var adj=v.pn*v.sts/v.pst, size=v.pn/v.pst*v.over; k.push(['Pattern cast-on adjusted',Math.round(adj)+' stitches','instead of '+v.pn+', to keep the same size']); k.push(['Pattern width',fmt(size,1)+' '+v.u,'with your gauge unadjusted: '+fmt(v.pn/spu,1)+' '+v.u]); }
return {kpis:k,note:'Measure the swatch after washing and blocking it the way you\'ll treat the finished piece, away from the edges.'};"""),
  "guide": """<h2>Why gauge matters</h2>
<p>Gauge (or tension) is how many stitches and rows fit in a set width, usually 10 cm or 4 inches. Two knitters with the same yarn and needles can get different gauges, and a difference of one stitch per 10 cm changes a 100 cm sweater by about 5 cm.</p>
<h3>The calculation</h3>
<p>Stitches per cm = stitches in the swatch ÷ swatch width. Multiply by the width you want: at 22 stitches per 10 cm, a 50 cm panel needs 50 × 2.2 = 110 stitches. If a pattern is written for 22 stitches and you get 20, either go up a needle size, or scale the stitch counts: 110 × 20 ÷ 22 = 100.</p>
<p>The same maths works for crochet: count stitches across and rows down.</p>""",
  "faq": [("How do I measure knitting gauge?", "Knit a swatch at least 15 cm square, wash and block it, then count stitches and rows across 10 cm in the middle, away from the edges."),
          ("What if my gauge is too tight?", "You have more stitches per 10 cm than the pattern, so the piece will come out small. Try a larger needle."),
          ("Does row gauge matter?", "Less than stitch gauge for most patterns, because lengths are often given in cm. It matters for colourwork, raglans and anything counted in rows.")]},
 {"file": "increase-evenly.html", "nav": "Increase evenly", "short": "Spread increases or decreases across a row",
  "title": "Increase Evenly Calculator (knitting & crochet) | StitchSketch",
  "h1": "Increase or decrease evenly calculator",
  "desc": "Work out how to increase or decrease stitches evenly across a row or round, with ready-to-follow instructions like (K7, M1) 4 times, (K6, M1) 6 times.",
  "lede": "Pattern says \"increase 10 stitches evenly across\"? Enter your stitches and get exact instructions for a row or a round.",
  "js": EVEN,
  "guide": """<h2>Spacing increases evenly</h2>
<p>When working flat, increases go between stitches, not at the edges, so the row is split into one more section than the number of increases. 84 stitches with 10 increases makes 11 sections of about 7.6 stitches. Some sections get 8 stitches and the rest 7.</p>
<p>In the round there's no edge, so the stitches split into exactly as many sections as increases. Decreases work the same way, but each k2tog uses two stitches; when working flat, one stitch is kept at each edge so seams stay neat.</p>
<p>Want it even smoother? Alternate the longer and shorter groups instead of doing all the longer ones first.</p>""",
  "faq": [("What does M1 mean?", "Make one: lift the bar between two stitches and knit into it to add a stitch without a hole (knit through the back loop)."),
          ("Should I use kfb or M1?", "M1 is almost invisible. Kfb is easy but leaves a small bar, which is fine on ribbing or the purl side. Yarn overs leave a decorative hole."),
          ("Does it work for crochet?", "Yes. Read 'K' as single or double crochet into the next stitches, M1 as two stitches in one, and k2tog as a decrease.")]},
 {"file": "yarn-calculator.html", "nav": "Yarn amount", "short": "Balls of yarn and substitutions",
  "title": "Yarn Calculator: How Many Balls? (and substituting yarn) | StitchSketch",
  "h1": "Yarn quantity and substitution calculator",
  "desc": "Work out how many balls or skeins to buy when substituting yarn, from the pattern's yarn length, or estimate yarn for a blanket or scarf from your swatch.",
  "lede": "Substituting a different yarn? Convert the pattern's yarn to balls of yours by length (not weight). Or estimate yarn for a blanket or scarf from a weighed swatch.",
  "js": T([
    {"id": "mode", "label": "I want to", "type": "sel", "opts": [["sub", "Substitute a yarn (pattern → my yarn)"], ["est", "Estimate from my swatch"]], "val": "sub"},
    {"html": "<p class='hint' style='margin:0 0 6px'><b>Substitution</b></p>"},
    {"group": [{"id": "pb", "label": "Pattern: balls", "val": 8}, {"id": "pm", "label": "Pattern: m per ball", "val": 100}]},
    {"id": "ym", "label": "Your yarn: m per ball", "val": 133},
    {"html": "<p class='hint' style='margin:6px 0'><b>Swatch estimate</b></p>"},
    {"group": [{"id": "sg", "label": "Swatch weight", "unit": "g", "val": 12}, {"id": "sa", "label": "Swatch size", "unit": "cm × cm", "type": "text", "val": "15 x 15"}]},
    {"group": [{"id": "ta", "label": "Finished piece", "unit": "cm × cm", "type": "text", "val": "100 x 130"}, {"id": "bg", "label": "Ball weight", "unit": "g", "val": 100}]},
    {"id": "extra", "label": "Extra for seams, swatch and safety", "unit": "%", "val": 10}],
   r"""var x=1+(v.extra||0)/100;
if(v.mode==='sub'){ need(v.pb>0&&v.pm>0&&v.ym>0,'Enter the pattern balls, metres per ball and your yarn\'s metres per ball.'); var m=v.pb*v.pm, n=m*x/v.ym;
 return {kpis:[['Balls of your yarn',Math.ceil(n-1e-9)+' balls',fmt(n,2)+' exactly',1],['Yarn the pattern uses',fmt(m,0)+' m',fmt(m*1.0936,0)+' yards'],['With '+(v.extra||0)+'% extra',fmt(m*x,0)+' m','']],note:'Substitute by length, not weight. Check your yarn knits to the pattern\'s gauge too.'}; }
function area(s){ var p=String(s).toLowerCase().split(/[x×*, ]+/).map(parseFloat).filter(function(z){return z>0;}); need(p.length===2,'Write sizes like 100 x 130.'); return p[0]*p[1]; }
need(v.sg>0&&v.bg>0,'Enter the swatch and ball weights.'); var g=v.sg/area(v.sa)*area(v.ta)*x, b=g/v.bg;
return {kpis:[['Balls needed',Math.ceil(b-1e-9)+' balls',fmt(b,2)+' exactly',1],['Yarn weight',fmt(g,0)+' g','including '+(v.extra||0)+'% extra'],['Grams per 100 cm²',fmt(v.sg/area(v.sa)*100,2),'from your swatch']],note:'Works for flat, even fabric like blankets, scarves and shawls. Weigh the swatch on kitchen scales, ideally after cutting it free with its tails trimmed.'};"""),
  "guide": """<h2>Substituting yarn: go by length</h2>
<p>Different yarns of the same weight class can have very different lengths per ball, so always convert by metres (or yards), not grams. A pattern using 8 balls of 100 m needs 800 m. If your yarn has 133 m per ball, that's 6.02 balls; with 10% extra, buy 7.</p>
<h3>Estimating from a swatch</h3>
<p>For a flat piece like a blanket, weigh a swatch knitted in the same stitch. Grams per cm² × finished area gives the total weight. A 15 × 15 cm swatch weighing 12 g means a 100 × 130 cm blanket needs about 693 g, plus 10% extra: 8 balls of 100 g.</p>
<p>Buy all your yarn from the same dye lot, as shades can differ between batches.</p>""",
  "faq": [("How many balls of yarn do I need for a blanket?", "Weigh a swatch and use the swatch estimate. A baby blanket in DK usually takes 300–500 g; a throw in chunky yarn 1–1.5 kg."),
          ("Can I substitute yarn by weight?", "No. Two 100 g balls can have very different lengths. Use metres or yards per ball."),
          ("How many metres is 1 yard?", "0.9144 metres. One metre is 1.094 yards.")]},
 ]}

import json
def T(inputs, body, extra=""):
    return "window.TOOL={inputs:" + json.dumps(inputs) + ",calc:function(v){" + body + "}};" + extra

FRAC = r"""
function g(a,b){ a=Math.abs(a); b=Math.abs(b); while(b){ var t=b; b=a%b; a=t; } return a||1; }
function F(n,d){ need(d!==0,'A fraction can\'t have 0 on the bottom.'); if(d<0){n=-n;d=-d;} var k=g(n,d); return {n:n/k,d:d/k}; }
function pf(s){ s=String(s).trim(); var m;
 if((m=s.match(/^(-?)(\d+)\s+(\d+)\/(\d+)$/))) return F((m[1]?-1:1)*(+m[2]*+m[4]+ +m[3]),+m[4]);
 if((m=s.match(/^(-?\d+)\s*\/\s*(-?\d+)$/))) return F(+m[1],+m[2]);
 if((m=s.match(/^-?\d+(\.\d+)?$/))){ var dp=(m[1]||'').length-1; dp=dp<0?0:dp; var p=Math.pow(10,dp); return F(Math.round(parseFloat(s)*p),p); }
 fail('Write fractions like 3/4, 1 1/2 or 0.25.'); }
function show(f){ return f.d===1?String(f.n):f.n+'/'+f.d; }
function mixed(f){ if(f.d===1||Math.abs(f.n)<f.d) return show(f); var w=Math.trunc(f.n/f.d), r=Math.abs(f.n%f.d); return w+' '+r+'/'+f.d; }
window.TOOL={inputs:[{group:[{id:'a',label:'First fraction',type:'text',val:'3/4'},{id:'op',label:'Operation',type:'sel',opts:[['+','+ add'],['-','− subtract'],['*','× multiply'],['/','÷ divide']],val:'+'},{id:'b',label:'Second fraction',type:'text',val:'1 2/3'}]}],
calc:function(v){ var a=pf(v.a), b=pf(v.b), r, st;
 if(v.op==='+'||v.op==='-'){ var L=a.d*b.d/g(a.d,b.d), an=a.n*L/a.d, bn=b.n*L/b.d; r=F(v.op==='+'?an+bn:an-bn,L); st=show(a)+' '+v.op+' '+show(b)+' = '+an+'/'+L+' '+v.op+' '+bn+'/'+L+' = '+(v.op==='+'?an+bn:an-bn)+'/'+L; }
 else if(v.op==='*'){ r=F(a.n*b.n,a.d*b.d); st=show(a)+' × '+show(b)+' = ('+a.n+' × '+b.n+')/('+a.d+' × '+b.d+') = '+(a.n*b.n)+'/'+(a.d*b.d); }
 else { need(b.n!==0,'You can\'t divide by zero.'); r=F(a.n*b.d,a.d*b.n); st=show(a)+' ÷ '+show(b)+' = '+show(a)+' × '+b.d+'/'+b.n+' = '+(a.n*b.d)+'/'+(a.d*b.n); }
 return {kpis:[['Answer',show(r),'simplest form',1],['Mixed number',mixed(r),''],['Decimal',sig(r.n/r.d,10),''],['Percentage',fmt(r.n/r.d*100,4)+'%','']],html:'<div class="steps"><div class="eq">'+st+'\n= '+show(r)+(show(r)!==mixed(r)?' = '+mixed(r):'')+'</div></div>'}; }};
"""

SITE = {
 "order": 18, "slug": "mathsketch", "name": "MathSketch", "letter": "%", "accent": "#0b8a6f", "cat": "EducationalApplication",
 "tag": "Maths", "blurb": "Percentage calculator, fraction calculator with working, quadratic equation solver and ratio calculator.",
 "tools": [
 {"file": "index.html", "nav": "Percentage", "short": "Percent of, percentage change and more",
  "title": "Percentage Calculator: % of, % Change, % Increase | MathSketch",
  "h1": "Percentage calculator",
  "desc": "Free percentage calculator. Find X% of a number, what percentage one number is of another, percentage increase or decrease, and add or take a percentage off, with the working shown.",
  "lede": "Every common percentage question in one place: a percentage of a number, what percent one number is of another, percentage change, and adding or taking off a percentage.",
  "js": T([
    {"id": "m", "label": "Question", "type": "sel", "opts": [["of", "What is A% of B?"], ["is", "A is what % of B?"], ["chg", "% change from A to B"], ["add", "B plus A%"], ["sub", "B minus A%"], ["rev", "B is A% of what?"]], "val": "of"},
    {"group": [{"id": "a", "label": "A", "val": 15}, {"id": "b", "label": "B", "val": 80}]}],
   r"""need(!isNaN(v.a)&&!isNaN(v.b),'Enter both numbers.'); var a=v.a,b=v.b,r,s,l;
switch(v.m){ case 'of': r=a/100*b; l=a+'% of '+b; s=a+' ÷ 100 × '+b+' = '+sig(r,10); break;
 case 'is': need(b!==0,'B can\'t be 0.'); r=a/b*100; l=a+' as a % of '+b; s=a+' ÷ '+b+' × 100 = '+sig(r,10)+'%'; break;
 case 'chg': need(a!==0,'A can\'t be 0 for a percentage change.'); r=(b-a)/Math.abs(a)*100; l='Change from '+a+' to '+b; s='('+b+' − '+a+') ÷ '+Math.abs(a)+' × 100 = '+sig(r,10)+'%'; break;
 case 'add': r=b*(1+a/100); l=b+' + '+a+'%'; s=b+' × (1 + '+a+'/100) = '+sig(r,10); break;
 case 'sub': r=b*(1-a/100); l=b+' − '+a+'%'; s=b+' × (1 − '+a+'/100) = '+sig(r,10); break;
 case 'rev': need(a!==0,'A can\'t be 0.'); r=b/(a/100); l=b+' is '+a+'% of'; s=b+' ÷ ('+a+'/100) = '+sig(r,10); break; }
var pc=v.m==='is'||v.m==='chg';
return {kpis:[[l,(pc?fmt(r,4)+'%':fmt(r,6)),v.m==='chg'?(r>=0?'increase':'decrease'):'',1]],html:'<div class="steps"><div class="eq">'+s+'</div></div>'};"""),
  "guide": """<h2>Percentage formulas</h2>
<table><tr><th>Question</th><th>Formula</th><th>Example</th></tr>
<tr><td>What is A% of B?</td><td>A ÷ 100 × B</td><td>15% of 80 = 12</td></tr>
<tr><td>A is what % of B?</td><td>A ÷ B × 100</td><td>12 is 15% of 80</td></tr>
<tr><td>% change from A to B</td><td>(B − A) ÷ A × 100</td><td>80 → 92 is +15%</td></tr>
<tr><td>B plus A%</td><td>B × (1 + A/100)</td><td>80 + 15% = 92</td></tr>
<tr><td>B minus A%</td><td>B × (1 − A/100)</td><td>80 − 15% = 68</td></tr>
<tr><td>B is A% of what?</td><td>B ÷ (A/100)</td><td>12 is 15% of 80</td></tr></table>
<h3>A common trap</h3>
<p>A rise and a fall of the same percentage don't cancel out. 100 up 50% is 150, but 150 down 50% is 75. To undo a percentage increase, divide by (1 + rate) rather than subtracting it, which is also how you take VAT off a price.</p>""",
  "faq": [("How do I calculate a percentage of a number?", "Divide the percentage by 100 and multiply by the number. 20% of 45 is 0.2 × 45 = 9."),
          ("How do I work out percentage increase?", "Subtract the old value from the new one, divide by the old value and multiply by 100. From 40 to 50 is a 25% increase."),
          ("What is the difference between percent and percentage points?", "If a rate goes from 10% to 12%, it rose by 2 percentage points, which is a 20% increase.")]},
 {"file": "fraction-calculator.html", "nav": "Fractions", "short": "Add, subtract, multiply and divide fractions",
  "title": "Fraction Calculator with Steps (mixed numbers) | MathSketch",
  "h1": "Fraction calculator",
  "desc": "Add, subtract, multiply and divide fractions and mixed numbers, with the answer simplified, as a mixed number and as a decimal, and the working shown.",
  "lede": "Add, subtract, multiply or divide fractions and mixed numbers. The answer is simplified and the working is shown step by step.",
  "js": FRAC,
  "guide": """<h2>How fraction arithmetic works</h2>
<p><b>Adding and subtracting:</b> put both fractions over a common denominator (the lowest common multiple of the two bottoms), then add or subtract the tops. 3/4 + 2/3 = 9/12 + 8/12 = 17/12 = 1 5/12.</p>
<p><b>Multiplying:</b> multiply tops together and bottoms together: 3/4 × 2/3 = 6/12 = 1/2.</p>
<p><b>Dividing:</b> flip the second fraction and multiply: 3/4 ÷ 2/3 = 3/4 × 3/2 = 9/8 = 1 1/8.</p>
<p>Mixed numbers like 1 2/3 are turned into improper fractions first (5/3), and the answer is simplified by dividing top and bottom by their greatest common divisor.</p>""",
  "faq": [("How do I write a mixed number?", "Put a space between the whole number and the fraction, like 2 1/4."),
          ("Can I use decimals?", "Yes. 0.25 is read as 1/4, so you can mix decimals and fractions."),
          ("How do I simplify a fraction?", "Divide the top and bottom by their greatest common divisor. 18/24 ÷ 6 = 3/4.")]},
 {"file": "quadratic-solver.html", "nav": "Quadratic", "short": "Solve ax² + bx + c = 0 with steps",
  "title": "Quadratic Equation Solver with Steps | MathSketch",
  "h1": "Quadratic equation solver",
  "desc": "Solve ax² + bx + c = 0 with the quadratic formula. Shows the discriminant, real or complex roots, the vertex, and the working, plus a graph of the parabola.",
  "lede": "Enter a, b and c to solve ax² + bx + c = 0. You get the roots (real or complex), the discriminant, the vertex and a graph, with the working shown.",
  "js": T([{"group": [{"id": "a", "label": "a", "val": 1}, {"id": "b", "label": "b", "val": -3}, {"id": "c", "label": "c", "val": -10}]}],
   r"""need(!isNaN(v.a)&&!isNaN(v.b)&&!isNaN(v.c),'Enter a, b and c.'); need(v.a!==0,'a can\'t be 0, otherwise it isn\'t a quadratic.'); var a=v.a,b=v.b,c=v.c,D=b*b-4*a*c, vx=-b/(2*a), vy=a*vx*vx+b*vx+c, roots, k;
function n(x){ return sig(Math.abs(x)<1e-12?0:x,8); }
if(D>0){ var r1=(-b-Math.sqrt(D))/(2*a), r2=(-b+Math.sqrt(D))/(2*a); roots=[Math.min(r1,r2),Math.max(r1,r2)]; k=[['Roots','x = '+n(roots[0])+' and x = '+n(roots[1]),'two real roots',1]]; }
else if(D===0){ roots=[vx]; k=[['Root','x = '+n(vx),'one repeated root',1]]; }
else { var re=-b/(2*a), im=Math.sqrt(-D)/(2*Math.abs(a)); roots=[]; k=[['Roots','x = '+n(re)+' ± '+n(im)+'i','two complex roots',1]]; }
k.push(['Discriminant b² − 4ac',n(D),D>0?'positive':D===0?'zero':'negative'],['Vertex','('+n(vx)+', '+n(vy)+')',a>0?'minimum':'maximum'],['Axis of symmetry','x = '+n(vx),'']);
if(D>=0&&roots.length===2) k.push(['Factored',(a!==1?n(a):'')+'(x '+(roots[0]<0?'+ '+n(-roots[0]):'− '+n(roots[0]))+')(x '+(roots[1]<0?'+ '+n(-roots[1]):'− '+n(roots[1]))+')','']);
var span=Math.max(4,Math.abs(D>=0&&roots.length?roots[roots.length-1]-roots[0]:0)*0.8+2), x0=vx-span, x1=vx+span, pts=[], ys=[]; for(var i=0;i<=80;i++){ var x=x0+(x1-x0)*i/80, y=a*x*x+b*x+c; pts.push([x,y]); ys.push(y); }
var ymin=Math.min.apply(0,ys.concat([0])), ymax=Math.max.apply(0,ys.concat([0])), W=420, H=240, sx=function(x){return (x-x0)/(x1-x0)*W;}, sy=function(y){return H-(y-ymin)/(ymax-ymin||1)*H;};
var svg='<svg viewBox="-10 -10 '+(W+20)+' '+(H+20)+'" style="width:100%;max-width:460px"><line x1="0" x2="'+W+'" y1="'+sy(0)+'" y2="'+sy(0)+'" stroke="#999"/>'+(x0<0&&x1>0?'<line y1="0" y2="'+H+'" x1="'+sx(0)+'" x2="'+sx(0)+'" stroke="#999"/>':'')+'<polyline fill="none" stroke="var(--acc)" stroke-width="2.5" points="'+pts.map(function(p){return sx(p[0]).toFixed(1)+','+sy(p[1]).toFixed(1);}).join(' ')+'"/>'+roots.map(function(r){return '<circle cx="'+sx(r)+'" cy="'+sy(0)+'" r="4" fill="var(--acc-d)"/>';}).join('')+'</svg>';
return {kpis:k,html:'<div class="steps"><div class="eq">x = (−b ± √(b² − 4ac)) ÷ 2a\n  = ('+n(-b)+' ± √('+n(b*b)+(4*a*c<0?' + '+n(-4*a*c):' − '+n(4*a*c))+')) ÷ '+n(2*a)+'\n  = ('+n(-b)+' ± √'+n(D)+') ÷ '+n(2*a)+'</div></div>'+svg};"""),
  "guide": """<h2>The quadratic formula</h2>
<p>Any equation ax² + bx + c = 0 (with a ≠ 0) is solved by x = (−b ± √(b² − 4ac)) ÷ 2a. The part under the square root, b² − 4ac, is the <b>discriminant</b>, and its sign tells you what kind of roots there are:</p>
<ul><li>Positive: two different real roots (the parabola crosses the x-axis twice).</li><li>Zero: one repeated root (it touches the axis).</li><li>Negative: no real roots, but two complex roots p ± qi.</li></ul>
<p>Example: x² − 3x − 10 = 0 has D = 9 + 40 = 49, so x = (3 ± 7) ÷ 2, giving x = 5 and x = −2. That factorises as (x − 5)(x + 2).</p>
<p>The vertex, the turning point of the parabola, is at x = −b ÷ 2a.</p>""",
  "faq": [("What if a is 0?", "Then it's a linear equation bx + c = 0, with the single answer x = −c ÷ b."),
          ("What does a negative discriminant mean?", "The parabola never crosses the x-axis, so there are no real solutions, only complex ones."),
          ("How do I solve a quadratic by factorising?", "Find two numbers that multiply to ac and add to b. For x² − 3x − 10, those are −5 and 2, giving (x − 5)(x + 2).")]},
 {"file": "ratio-calculator.html", "nav": "Ratio", "short": "Solve and scale ratios",
  "title": "Ratio Calculator: Solve A:B = C:D and Split Amounts | MathSketch",
  "h1": "Ratio calculator",
  "desc": "Solve ratios (A:B = C:?), simplify a ratio, and divide an amount in a given ratio, with the working shown.",
  "lede": "Find the missing number in a ratio, simplify a ratio, or split an amount in a ratio such as 2:3.",
  "js": T([
    {"id": "m", "label": "Question", "type": "sel", "opts": [["solve", "Solve A : B = C : ?"], ["split", "Divide an amount in the ratio A : B"], ["simp", "Simplify A : B"]], "val": "solve"},
    {"group": [{"id": "a", "label": "A", "val": 3}, {"id": "b", "label": "B", "val": 4}, {"id": "c", "label": "C or amount", "val": 15}]}],
   r"""need(v.a>0&&v.b>0,'Enter A and B (greater than 0).'); var a=v.a,b=v.b;
function gcd(x,y){ x=Math.abs(x); y=Math.abs(y); while(y>1e-9){ var t=y; y=x%y; x=t; } return x; }
if(v.m==='solve'){ need(!isNaN(v.c),'Enter C.'); var d=v.c*b/a; return {kpis:[['Missing value',sig(d,10),a+' : '+b+' = '+v.c+' : '+sig(d,10),1]],html:'<div class="steps"><div class="eq">? = C × B ÷ A = '+v.c+' × '+b+' ÷ '+a+' = '+sig(d,10)+'</div></div>'}; }
if(v.m==='split'){ need(v.c>0,'Enter the amount to split.'); var t=a+b; return {kpis:[['Share A',sig(v.c*a/t,10),fmt(a/t*100,2)+'%',1],['Share B',sig(v.c*b/t,10),fmt(b/t*100,2)+'%']],html:'<div class="steps"><div class="eq">'+t+' parts in total; one part = '+v.c+' ÷ '+t+' = '+sig(v.c/t,10)+'</div></div>'}; }
var p=Math.pow(10,Math.max((String(a).split('.')[1]||'').length,(String(b).split('.')[1]||'').length)), A=Math.round(a*p), B=Math.round(b*p), k=gcd(A,B);
return {kpis:[['Simplest form',(A/k)+' : '+(B/k),'',1],['As 1 : n','1 : '+sig(b/a,6),''],['As n : 1',sig(a/b,6)+' : 1',''],['A as a share',fmt(a/(a+b)*100,2)+'%','']]};"""),
  "guide": """<h2>Working with ratios</h2>
<p>A ratio compares quantities: 3 : 4 means for every 3 of the first there are 4 of the second. Equivalent ratios scale both sides by the same number, so to solve 3 : 4 = 15 : ?, multiply 4 by 15 ÷ 3 = 5, giving 20.</p>
<p>To split an amount in a ratio, add the parts to get the total number of shares, find one share, and multiply. €150 split 2 : 3 is 5 shares of €30: €60 and €90.</p>
<p>To simplify, divide both sides by their greatest common divisor: 18 : 24 becomes 3 : 4.</p>""",
  "faq": [("How do I split money in a ratio?", "Add the ratio parts, divide the amount by that total, then multiply by each part."),
          ("How do I simplify a ratio with decimals?", "Multiply both sides by 10 or 100 to clear the decimals, then divide by the greatest common divisor. 1.5 : 2 becomes 15 : 20, which is 3 : 4."),
          ("What is a 16:9 ratio?", "16 units wide for every 9 tall, the standard shape of TV and video.")]},
 ]}

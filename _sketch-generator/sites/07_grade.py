import json
def T(inputs, body, extra=""):
    return "window.TOOL={inputs:" + json.dumps(inputs) + ",calc:function(v){" + body + "}};" + extra

GR = [["", "—"]] + [["H%d" % i, "H%d" % i] for i in range(1, 9)] + [["O%d" % i, "O%d" % i] for i in range(1, 9)]
CAO_INPUTS = [{"group": [{"id": "s1", "label": "Maths", "type": "sel", "opts": GR, "val": "H4"}, {"id": "s2", "label": "English", "type": "sel", "opts": GR, "val": "H3"}]},
              {"group": [{"id": "s3", "label": "Irish", "type": "sel", "opts": GR, "val": "H4"}, {"id": "s4", "label": "Subject 4", "type": "sel", "opts": GR, "val": "H2"}]},
              {"group": [{"id": "s5", "label": "Subject 5", "type": "sel", "opts": GR, "val": "H3"}, {"id": "s6", "label": "Subject 6", "type": "sel", "opts": GR, "val": "H5"}]},
              {"group": [{"id": "s7", "label": "Subject 7", "type": "sel", "opts": GR, "val": "O2"}, {"id": "s8", "label": "Subject 8", "type": "sel", "opts": GR, "val": ""}]},
              {"id": "lcvp", "label": "LCVP Link Modules", "type": "sel", "opts": [["", "Not taken"], ["66", "Distinction (66)"], ["46", "Merit (46)"], ["28", "Pass (28)"]], "val": ""}]

SITE = {
 "order": 7, "slug": "gradesketch", "name": "GradeSketch", "letter": "G", "accent": "#7048b8", "cat": "EducationalApplication",
 "tag": "Students", "blurb": "CAO points calculator, final exam grade calculator and weighted module average (QCA/GPA-style) for Irish and UK students.",
 "tools": [
 {"file": "index.html", "nav": "CAO points", "short": "Leaving Cert points from your grades",
  "title": "CAO Points Calculator (Leaving Cert, with Maths Bonus) | GradeSketch",
  "h1": "CAO points calculator",
  "desc": "Free CAO points calculator. Enter your Leaving Cert grades (H1–H8, O1–O8) to get your points from your best six subjects, including the 25 bonus points for Higher Level Maths and LCVP.",
  "lede": "Enter your Leaving Certificate grades to see your CAO points. Your best six results count, Higher Level Maths at H6 or above earns 25 bonus points, and LCVP Link Modules can count as a subject.",
  "outlabel": "Your points",
  "js": T(CAO_INPUTS, r"""var P={H1:100,H2:88,H3:77,H4:66,H5:56,H6:46,H7:37,H8:0,O1:56,O2:46,O3:37,O4:28,O5:20,O6:12,O7:0,O8:0}, list=[];
for(var i=1;i<=8;i++){ var g=v['s'+i]; if(!g) continue; var p=P[g], bonus=(i===1&&['H1','H2','H3','H4','H5','H6'].indexOf(g)>=0)?25:0; list.push({n:i===1?'Maths':i===2?'English':i===3?'Irish':'Subject '+i,g:g,p:p+bonus,b:bonus}); }
if(v.lcvp) list.push({n:'LCVP Link Modules',g:v.lcvp==='66'?'Distinction':v.lcvp==='46'?'Merit':'Pass',p:+v.lcvp,b:0});
need(list.length,'Choose at least one grade.'); var sorted=list.slice().sort(function(a,b){return b.p-a.p;}), best=sorted.slice(0,6), tot=best.reduce(function(s,x){return s+x.p;},0);
return {kpis:[['CAO points',tot,'best '+best.length+' of '+list.length+' results',1],['Maths bonus',list[0]&&list[0].b?'+25':'none',''],['Highest possible',625,'six H1s with Higher Maths']],
table:{h:['Subject','Grade','Points','Counts?'],r:sorted.map(function(x,i){return [x.n,x.g,x.p+(x.b?' (incl. 25 bonus)':''),i<6?'✓':'—'];})},
note:list.length<6?'Only '+list.length+' results entered. CAO points use your best six.':'Courses also have minimum entry requirements (for example a H4 in a subject), which the points total doesn\'t check.'};"""),
  "guide": """<h2>How CAO points are calculated</h2>
<p>Each Leaving Certificate grade is worth a set number of points. Only your best six subjects count, from one sitting of the exam.</p>
<table><tr><th>Grade</th><th>Higher</th><th>Ordinary</th></tr><tr><td>1 (90–100%)</td><td>100</td><td>56</td></tr><tr><td>2 (80–89%)</td><td>88</td><td>46</td></tr><tr><td>3 (70–79%)</td><td>77</td><td>37</td></tr><tr><td>4 (60–69%)</td><td>66</td><td>28</td></tr><tr><td>5 (50–59%)</td><td>56</td><td>20</td></tr><tr><td>6 (40–49%)</td><td>46</td><td>12</td></tr><tr><td>7 (30–39%)</td><td>37</td><td>0</td></tr><tr><td>8 (0–29%)</td><td>0</td><td>0</td></tr></table>
<h3>Bonus points for Maths</h3>
<p>Higher Level Maths at H6 or above earns 25 bonus points, so a H6 counts as 71 and a H1 as 125. The bonus only helps if Maths is one of your best six, which it usually is. The maximum is 625 points.</p>
<h3>LCVP</h3>
<p>The Leaving Cert Vocational Programme Link Modules count as a subject for points: Distinction 66, Merit 46 and Pass 28. They can be one of your best six.</p>""",
  "faq": [("What is the maximum number of CAO points?", "625: six H1s (600) plus the 25 bonus points for Higher Level Maths."),
          ("How many points is a H5?", "56 points. A H5 is 50–59% at Higher Level."),
          ("Do the maths bonus points count if I fail?", "No. The 25 bonus points apply only to a H6 (40%) or above in Higher Level Maths. A H7 gets 37 points with no bonus."),
          ("Do Foundation Level subjects get points?", "Foundation Level Maths and Irish don't earn CAO points, although some colleges accept them to meet minimum entry requirements.")]},
 {"file": "final-grade.html", "nav": "Final exam grade", "short": "What you need on the final exam",
  "title": "Final Exam Grade Calculator: What Do I Need? | GradeSketch",
  "h1": "Final exam grade calculator",
  "desc": "What grade do you need on your final exam? Enter your current mark, how much the final is worth and your target grade to find the score you need.",
  "lede": "Enter your grade so far, how much the final exam is worth and the overall grade you want. The calculator shows the exam mark you need.",
  "js": T([
    {"id": "cur", "label": "Current grade (continuous assessment so far)", "unit": "%", "val": 64},
    {"id": "w", "label": "Final exam is worth", "unit": "% of the module", "val": 60},
    {"id": "tgt", "label": "Overall grade I want", "unit": "%", "val": 70}],
   r"""need(v.cur>=0&&v.w>0&&v.w<=100&&v.tgt>=0,'Fill in all three boxes.'); var w=v.w/100, need_=(v.tgt-v.cur*(1-w))/w;
var rows=[40,50,60,70,80].map(function(t){var n=(t-v.cur*(1-w))/w; return [t+'%', n<=0?'already there':n>100?'not possible':fmt(n,1)+'%'];});
var msg=need_<=0?'You already have it, even with 0 on the final.':need_>100?'Not possible: even 100% on the final gives '+fmt(v.cur*(1-w)+100*w,1)+'% overall.':'';
return {kpis:[['You need on the final',need_>100?'over 100%':need_<=0?'0%':fmt(need_,1)+'%',msg,1],['Locked in so far',fmt(v.cur*(1-w),1)+'%','of the module'],['With 100% on the final',fmt(v.cur*(1-w)+100*w,1)+'%','']],
table:{h:['Target overall','Final exam mark needed'],r:rows},html:'<div class="steps"><div class="eq">needed = (target − current × (1 − weight)) ÷ weight\n       = ('+v.tgt+' − '+v.cur+' × '+fmt(1-w,2)+') ÷ '+fmt(w,2)+' = '+fmt(need_,1)+'%</div></div>'};"""),
  "guide": """<h2>How the final grade calculation works</h2>
<p>Your overall grade is a weighted average: overall = current × (1 − w) + final × w, where w is the exam's share of the module. Rearranging gives the exam mark you need: final = (target − current × (1 − w)) ÷ w.</p>
<p>If you're on 64% from coursework and the exam is worth 60%, coursework already gives you 64 × 0.4 = 25.6 marks. To reach 70% you need 44.4 more from the exam, which is 44.4 ÷ 0.6 = 74%.</p>""",
  "faq": [("What do I need on my final to pass?", "Put your pass mark (often 40%) in as the target. With 50% from coursework worth 40% of the module, you need 33.3% on the exam."),
          ("What if my coursework is split into several parts?", "Work out your weighted average for everything done so far, using the weighted average calculator, and enter that as your current grade."),
          ("Why does it say not possible?", "Even full marks on the final wouldn't lift your overall grade to the target, because your current marks are weighted too heavily.")]},
 {"file": "weighted-average.html", "nav": "Weighted average", "short": "Credit-weighted mark and degree class",
  "title": "Weighted Average Grade Calculator (credits & degree class) | GradeSketch",
  "h1": "Weighted average grade calculator",
  "desc": "Work out your credit-weighted average mark across modules, see your degree classification (1st, 2.1, 2.2, 3rd), and what you need in remaining modules.",
  "lede": "List your modules with their credits and marks to get your weighted average and degree classification. Add modules you haven't sat yet without a mark to see what you need in them.",
  "js": T([
    {"id": "txt", "label": "Modules: name, credits, mark (%)", "type": "area", "mono": True, "val": "Mechanics, 10, 68\nMaths 2, 5, 74\nThermodynamics, 10, 61\nDesign Project, 15, 72\nMaterials, 5, \nFluids, 10, ", "hint": "One per line. Leave the mark blank for modules still to come."},
    {"id": "tgt", "label": "Target average", "unit": "%", "val": 70}],
   r"""var done=[],todo=[]; v.txt.split('\n').forEach(function(l){ if(!l.trim())return; var p=l.split(/[,\t;]/).map(function(s){return s.trim();}); var c=parseFloat(p[1]), m=parseFloat(p[2]);
 if(isNaN(c)) { if(p.length===2 && !isNaN(parseFloat(p[1]))) {} return; } if(isNaN(m)) todo.push({n:p[0],c:c}); else done.push({n:p[0],c:c,m:m}); });
need(done.length,'Enter at least one module with credits and a mark, like: Maths, 5, 72');
var C=done.reduce(function(s,x){return s+x.c;},0), S=done.reduce(function(s,x){return s+x.c*x.m;},0), avg=S/C, Ct=todo.reduce(function(s,x){return s+x.c;},0);
function cls(a){ return a>=70?'First class (1st)':a>=60?'Upper second (2.1)':a>=50?'Lower second (2.2)':a>=40?'Third / pass':'Below pass'; }
var k=[['Weighted average',fmt(avg,2)+'%',cls(avg),1],['Credits counted',fmt(C,1),done.length+' modules'],['Simple (unweighted) average',fmt(done.reduce(function(s,x){return s+x.m;},0)/done.length,2)+'%','']];
if(Ct>0&&v.tgt>0){ var n=(v.tgt*(C+Ct)-S)/Ct; k.push(['Needed in remaining '+fmt(Ct,1)+' credits',n>100?'not possible':n<=0?'already there':fmt(n,1)+'%','to average '+v.tgt+'%']); }
return {kpis:k,table:{h:['Module','Credits','Mark','Weight'],r:done.map(function(x){return [esc(x.n),fmt(x.c,1),fmt(x.m,1)+'%',fmt(x.c/C*100,1)+'%'];}).concat(todo.map(function(x){return [esc(x.n),fmt(x.c,1),'to come','—'];}))},
note:'Degree bands used: 70%+ first, 60–69% 2.1, 50–59% 2.2, 40–49% third or pass. Many universities weight final-year modules more heavily and round at the boundary, so check your own marks and standards.'};"""),
  "guide": """<h2>Weighted average marks</h2>
<p>A 10-credit module counts twice as much as a 5-credit one. The weighted average is Σ(credits × mark) ÷ Σ(credits). With 68% in a 10-credit module and 74% in a 5-credit one, the weighted average is (680 + 370) ÷ 15 = 70%, not the simple average of 71%.</p>
<h3>Degree classifications in Ireland and the UK</h3>
<table><tr><th>Average</th><th>Award</th></tr><tr><td>70% and over</td><td>First class honours (1.1)</td></tr><tr><td>60–69%</td><td>Second class honours, grade 1 (2.1)</td></tr><tr><td>50–59%</td><td>Second class honours, grade 2 (2.2)</td></tr><tr><td>40–49%</td><td>Third class honours or pass</td></tr></table>
<p>Irish universities also use QCA or GPA on a 0–4 scale. Those are calculated the same way, but with grade points instead of percentages.</p>""",
  "faq": [("How do I calculate a weighted average of grades?", "Multiply each mark by its credits, add them up, and divide by the total credits."),
          ("What average do I need for a 2.1?", "60% or above at most Irish and UK universities, although some round up from 59.5% or use borderline rules."),
          ("Does every year count towards my degree?", "Usually not equally. Many courses count only the last two years, often weighted something like 30:70 or 40:60. Use the modules from the years that count.")]},
 ]}

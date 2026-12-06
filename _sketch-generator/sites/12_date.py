C = r"""
function iso(d){ return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); }
function pd(s){ var m=String(s||'').match(/^(\d{4})-(\d{2})-(\d{2})$/); return m?new Date(+m[1],+m[2]-1,+m[3]):null; }
function addD(d,n){ var x=new Date(d); x.setDate(x.getDate()+n); return x; }
function days(a,b){ return Math.round((Date.UTC(b.getFullYear(),b.getMonth(),b.getDate())-Date.UTC(a.getFullYear(),a.getMonth(),a.getDate()))/864e5); }
function long(d){ return d.toLocaleDateString('en-IE',{weekday:'long',day:'numeric',month:'long',year:'numeric'}); }
var TODAY=new Date(); TODAY.setHours(0,0,0,0);
function easter(y){ var a=y%19,b=Math.floor(y/100),c=y%100,d=Math.floor(b/4),e=b%4,f=Math.floor((b+8)/25),g=Math.floor((b-f+1)/3),h=(19*a+b-d-g+15)%30,i=Math.floor(c/4),k=c%4,l=(32+2*e+2*i-h-k)%7,m=Math.floor((a+11*h+22*l)/451),mo=Math.floor((h+l-7*m+114)/31),da=((h+l-7*m+114)%31)+1; return new Date(y,mo-1,da); }
function firstMon(y,m){ var d=new Date(y,m,1); while(d.getDay()!==1) d.setDate(d.getDate()+1); return d; }
function lastMon(y,m){ var d=new Date(y,m+1,0); while(d.getDay()!==1) d.setDate(d.getDate()-1); return d; }
function irishHols(y){ var L=[], taken={};
 function add(d,n){ L.push([d,n]); taken[iso(d)]=1; }
 function fixed(m,dd,n){ var d=new Date(y,m,dd); if(d.getDay()===0||d.getDay()===6){ L.push([d,n+' (weekend)']); var s=new Date(d); do { s.setDate(s.getDate()+1); } while(s.getDay()===0||s.getDay()===6||taken[iso(s)]); add(s,n+' (day off in lieu)'); } else add(d,n); }
 fixed(0,1,"New Year's Day");
 if(y>=2023){ var f1=new Date(y,1,1); add(f1.getDay()===5?f1:firstMon(y,1),"St Brigid's Day"); }
 fixed(2,17,"St Patrick's Day"); add(addD(easter(y),1),'Easter Monday'); add(firstMon(y,4),'May bank holiday'); add(firstMon(y,5),'June bank holiday');
 add(firstMon(y,7),'August bank holiday'); add(lastMon(y,9),'October bank holiday'); fixed(11,25,'Christmas Day'); fixed(11,26,"St Stephen's Day");
 return L.sort(function(a,b){return a[0]-b[0];}); }
function holSet(y1,y2){ var s={}; for(var y=y1;y<=y2;y++) irishHols(y).forEach(function(h){ if(h[1].indexOf('(weekend)')<0) s[iso(h[0])]=h[1]; }); return s; }
"""

BETWEEN = C + r"""
window.TOOL={inputs:[{group:[{id:'a',label:'Start date',type:'date',val:iso(TODAY)},{id:'b',label:'End date',type:'date',val:iso(new Date(TODAY.getFullYear(),11,25))}]},
 {id:'inc',label:'Include the end date (count both days)',type:'chk',val:false}],
calc:function(v){ var a=pd(v.a), b=pd(v.b); need(a&&b,'Choose both dates.'); var sw=b<a; if(sw){var t=a;a=b;b=t;} var n=days(a,b)+(v.inc?1:0);
 var wd=0; for(var d=new Date(a); d<b || (v.inc&&+d===+b); d.setDate(d.getDate()+1)){ if(d.getDay()%6) wd++; }
 var y=b.getFullYear()-a.getFullYear(), m=b.getMonth()-a.getMonth(), dd=b.getDate()-a.getDate(); if(dd<0){ m--; dd+=new Date(b.getFullYear(),b.getMonth(),0).getDate(); } if(m<0){ y--; m+=12; }
 return {kpis:[['Days',fmt(n,0),sw?'(dates were swapped)':'',1],['Weeks',fmt(Math.floor(n/7),0)+' weeks '+(n%7)+' days',fmt(n/7,2)+' weeks'],['Months and days',(y?y+' yr ':'')+m+' mo '+dd+' d',''],['Weekdays (Mon–Fri)',fmt(wd,0),'see working days for bank holidays'],['Hours',fmt(n*24,0),''],['Seconds',fmt(n*86400,0),'']]}; }};
"""

WORK = C + r"""
window.TOOL={inputs:[{group:[{id:'a',label:'Start date',type:'date',val:iso(TODAY)},{id:'b',label:'End date',type:'date',val:iso(addD(TODAY,60))}]},
 {id:'reg',label:'Public holidays',type:'sel',opts:[['ie','Ireland bank holidays'],['none','Weekends only']],val:'ie'},
 {id:'extra',label:'Extra days off (annual leave, office closure)',unit:'days',val:0}],
calc:function(v){ var a=pd(v.a), b=pd(v.b); need(a&&b,'Choose both dates.'); need(b>=a,'The end date must be after the start date.');
 var hs=v.reg==='ie'?holSet(a.getFullYear(),b.getFullYear()):{}, wd=0, hol=[], we=0;
 for(var d=new Date(a); d<=b; d.setDate(d.getDate()+1)){ var w=d.getDay()%6!==0, k=iso(d); if(!w) we++; else if(hs[k]) hol.push([long(d),hs[k]]); else wd++; }
 var net=Math.max(0,wd-(v.extra||0));
 return {kpis:[['Working days',fmt(net,0),'counting both start and end dates',1],['Calendar days',fmt(days(a,b)+1,0),''],['Weekend days',fmt(we,0),''],['Bank holidays on weekdays',hol.length,'']],
 table:hol.length?{h:['Bank holiday in this period','Holiday'],r:hol}:null}; }};
"""

ADD = C + r"""
window.TOOL={inputs:[{id:'a',label:'Start date',type:'date',val:iso(TODAY)},
 {group:[{id:'op',label:'Add or subtract',type:'sel',opts:[['1','Add'],['-1','Subtract']],val:'1'},{id:'n',label:'Amount',val:30}]},
 {group:[{id:'u',label:'Unit',type:'sel',opts:[['d','Calendar days'],['wd','Working days (Ireland)'],['w','Weeks'],['m','Months'],['y','Years']],val:'d'},{id:'x',label:'',type:'sel',opts:[['0','Count from the start date'],['1','Count the start date as day 1']],val:'0'}]}],
calc:function(v){ var a=pd(v.a); need(a,'Choose a start date.'); need(v.n>=0,'Enter a number.'); var s=+v.op, n=Math.round(v.n), r=new Date(a);
 if(v.u==='d') r=addD(a,s*(n-(+v.x&&n>0?1:0))); else if(v.u==='w') r=addD(a,s*7*n);
 else if(v.u==='m'||v.u==='y'){ var mm=n*(v.u==='y'?12:1)*s, t=new Date(a.getFullYear(),a.getMonth()+mm,1), last=new Date(t.getFullYear(),t.getMonth()+1,0).getDate(); r=new Date(t.getFullYear(),t.getMonth(),Math.min(a.getDate(),last)); }
 else { var hs=holSet(a.getFullYear()-2,a.getFullYear()+3), c=0; r=new Date(a); while(c<n){ r.setDate(r.getDate()+s); if(r.getDay()%6!==0 && !hs[iso(r)]) c++; } }
 return {kpis:[['Result',long(r),'',1],['Date',r.toLocaleDateString('en-IE'),iso(r)],['Days from start',fmt(days(a,r),0),''],['Days from today',fmt(days(TODAY,r),0),'']]}; }};
"""

AGE = C + r"""
window.TOOL={inputs:[{id:'b',label:'Date of birth',type:'date',val:'2000-01-01'},{id:'on',label:'Age on this date',type:'date',val:iso(TODAY)}],
calc:function(v){ var a=pd(v.b), b=pd(v.on); need(a&&b,'Choose both dates.'); need(b>=a,'The date of birth must be before the other date.');
 var y=b.getFullYear()-a.getFullYear(), m=b.getMonth()-a.getMonth(), d=b.getDate()-a.getDate(); if(d<0){ m--; d+=new Date(b.getFullYear(),b.getMonth(),0).getDate(); } if(m<0){ y--; m+=12; }
 var nb=new Date(b.getFullYear(),a.getMonth(),a.getDate()); if(nb<b) nb=new Date(b.getFullYear()+1,a.getMonth(),a.getDate()); if(+nb===+b) nb=b; var td=days(a,b);
 return {kpis:[['Age',y+' years',m+' months, '+d+' days',1],['Total days',fmt(td,0),''],['Total weeks',fmt(Math.floor(td/7),0),''],['Total months',fmt(y*12+m,0),''],['Next birthday',+nb===+b?'Today 🎉':fmt(days(b,nb),0)+' days',long(nb)],['Born on a',a.toLocaleDateString('en-IE',{weekday:'long'}),'']]}; }};
"""

HOL_GUIDE = """<h2>Bank holidays in Ireland</h2>
<p>Ireland has ten public holidays: New Year's Day, St Brigid's Day (the first Monday in February, or 1 February when that falls on a Friday), St Patrick's Day, Easter Monday, the first Mondays of May, June and August, the last Monday in October, Christmas Day and St Stephen's Day. When one of the fixed-date holidays falls on a weekend, most employers give the next working day off, and this calculator does the same.</p>
<p>Good Friday isn't a public holiday in Ireland, although many businesses close.</p>"""

SITE = {
 "order": 12, "slug": "datesketch", "name": "DateSketch", "letter": "D", "accent": "#2d6cb5",
 "tag": "Dates & deadlines", "blurb": "Days between dates, working days with Irish bank holidays, add or subtract days, and an exact age calculator.",
 "tools": [
 {"file": "index.html", "nav": "Days between", "short": "Days, weeks and months between dates",
  "title": "Days Between Dates Calculator | DateSketch",
  "h1": "Days between dates calculator",
  "desc": "Count the days between two dates, with weeks, months, weekdays, hours and seconds. Choose whether to include the end date.",
  "lede": "Count the days between any two dates, and see the gap in weeks, months, weekdays and hours.",
  "js": BETWEEN,
  "guide": """<h2>Counting days between dates</h2>
<p>The count is the number of midnights between the two dates: from 1 March to 2 March is 1 day. Tick "include the end date" when you're counting days of an event that runs on both dates, for example a holiday from Monday to Friday is 5 days, not 4.</p>
<p>The calculator uses the dates on your device's calendar and isn't thrown by clock changes for summer time. Leap years are handled automatically.</p>""",
  "faq": [("How many days until Christmas?", "The calculator opens with today and 25 December, so the answer is at the top. Change the dates for any other countdown."),
          ("Does it count the start date?", "It counts the days from the start date to the end date. Tick the box to include the end date as well, which adds one."),
          ("How many weekdays are between two dates?", "It's shown as weekdays (Monday to Friday). For bank holidays as well, use the working days calculator.")]},
 {"file": "working-days.html", "nav": "Working days", "short": "Business days with Irish bank holidays",
  "title": "Working Days Calculator Ireland (with Bank Holidays) | DateSketch",
  "h1": "Working days calculator (Ireland)",
  "desc": "Count working days between two dates in Ireland, excluding weekends and Irish bank holidays including St Brigid's Day. Lists every bank holiday in the period.",
  "lede": "Count the business days between two dates, leaving out weekends and Irish bank holidays. Every bank holiday in the period is listed.",
  "js": WORK,
  "guide": HOL_GUIDE + """<h3>How working days are counted</h3>
<p>Both the start and end dates are counted if they're working days, so Monday to Friday of a normal week is 5 working days. Take off annual leave or office closures in the extra days box.</p>""",
  "faq": [("How many working days are in a year in Ireland?", "About 250–251: 260 or 261 weekdays minus 10 public holidays (or their days off in lieu)."),
          ("Is Good Friday a bank holiday in Ireland?", "No. Banks and some businesses close, but it isn't a public holiday."),
          ("When is St Brigid's Day bank holiday?", "The first Monday in February, except when 1 February is a Friday, when the holiday is on 1 February itself.")]},
 {"file": "add-days.html", "nav": "Add days", "short": "Date after or before a number of days",
  "title": "Add or Subtract Days from a Date (incl. working days) | DateSketch",
  "h1": "Add or subtract days from a date",
  "desc": "Find the date a number of days, working days, weeks, months or years after or before any date. Useful for deadlines, notice periods and due dates.",
  "lede": "Find the date a given number of days, working days, weeks, months or years from any date, for deadlines and notice periods.",
  "js": ADD,
  "guide": """<h2>Adding days, months and working days</h2>
<p>Adding days is straightforward: 30 days from 1 March is 31 March. Months are trickier because they differ in length: one month after 31 January is 28 or 29 February, so the calculator moves to the last day of the month when the day doesn't exist.</p>
<p>Working days skip Saturdays, Sundays and Irish bank holidays, which is how many notice periods, delivery times and payment terms are counted. Check the wording of your contract: "within 30 days" usually means calendar days.</p>""",
  "faq": [("What date is 90 days from today?", "Choose Add, 90, Calendar days. The result appears straight away."),
          ("How do I count 10 working days?", "Choose Working days. Weekends and Irish bank holidays are skipped."),
          ("What is one month after 31 January?", "28 February, or 29 February in a leap year.")]},
 {"file": "age-calculator.html", "nav": "Age", "short": "Exact age in years, months and days",
  "title": "Age Calculator: Exact Age in Years, Months & Days | DateSketch",
  "h1": "Age calculator",
  "desc": "Work out exact age in years, months and days from a date of birth, plus total days and weeks lived, the day of the week you were born, and days to your next birthday.",
  "lede": "Enter a date of birth to get the exact age in years, months and days, the total days lived, and the countdown to the next birthday.",
  "js": AGE,
  "guide": """<h2>How age is calculated</h2>
<p>Age in years is the number of birthdays passed. The months and days are counted on from the last birthday, borrowing the length of the previous month where needed. Someone born on 29 February has their birthday on 28 February or 1 March in other years, depending on the country; this calculator uses 1 March.</p>""",
  "faq": [("How old am I in days?", "Enter your date of birth. Total days is shown, along with weeks and months."),
          ("What day of the week was I born?", "It's shown under 'Born on a'."),
          ("Can I find an age on a past or future date?", "Yes. Change the second date to any day, for example to check an age for an exam entry date.")]},
 ]}

import json
def T(inputs, body, extra=""):
    return "window.TOOL={inputs:" + json.dumps(inputs) + ",calc:function(v){" + body + "}};" + extra

PAY_JS = r"""
var Y={2026:{band:{single:44000,parent:48000,m1:53000,m2:53000},inc:35000,pers:2000,empl:2000,spcc:1900,rent:[1000,2000],usc:[12012,28700,70044],prsi:[0.042,0.0435]},
       2027:{band:{single:46500,parent:50500,m1:55500,m2:55500},inc:37500,pers:2125,empl:2125,spcc:1900,rent:[1150,2300],usc:[12012,30300,70044],prsi:[0.0435,0.045]}};
var AGE={u30:.15,'30':.2,'40':.25,'50':.3,'55':.35,'60':.4};
function usc(g,y,reduced){ if(g<=13000) return 0; var b=y.usc;
  if(reduced && g<=60000) return Math.min(g,b[0])*0.005+Math.max(0,g-b[0])*0.02;
  return Math.min(g,b[0])*0.005+Math.max(0,Math.min(g,b[1])-b[0])*0.02+Math.max(0,Math.min(g,b[2])-b[1])*0.03+Math.max(0,g-b[2])*0.08; }
function prsiWeek(w,rate){ if(w<=352) return 0; var c=w<=424?Math.max(0,12-(w-352.01)/6):0; return Math.max(0,w*rate-c); }
function prsi(g,y){ var w=g/52; return 39*prsiWeek(w,y.prsi[0])+13*prsiWeek(w,y.prsi[1]); }
function pens(g,v){ var pct=(v.pen||0)/100; if(!pct) return 0; return Math.min(g*pct, AGE[v.age]*Math.min(g,115000)); }
window.TOOL={inputs:[
 {group:[{id:'yr',label:'Tax year',type:'sel',opts:[['2026','2026'],['2027','2027 (Budget 2027)']],val:'2026'},{id:'st',label:'Status',type:'sel',opts:[['single','Single'],['parent','Single parent'],['m1','Married, one income'],['m2','Married, two incomes']],val:'single'}]},
 {id:'g',label:'Gross salary',unit:'€ per year',val:50000},
 {id:'g2',label:"Spouse's gross salary (two incomes only)",unit:'€ per year',val:''},
 {group:[{id:'pen',label:'Pension contribution',unit:'% of salary',val:0},{id:'age',label:'Your age',type:'sel',opts:[['u30','Under 30'],['30','30–39'],['40','40–49'],['50','50–54'],['55','55–59'],['60','60 or over']],val:'30'}]},
 {id:'rent',label:'Claim the rent tax credit (renting privately)',type:'chk',val:false},
 {id:'red',label:'Medical card holder or aged 70+ (reduced USC)',type:'chk',val:false}],
calc:function(v){ var y=Y[v.yr]; need(v.g>0,'Enter your gross salary.'); var two=v.st==='m2', g2=two?(v.g2||0):0;
 if(two) need(g2>0,"Enter your spouse's salary, or choose 'Married, one income'.");
 var p1=pens(v.g,v), p2=two?pens(g2,v):0, tx1=v.g-p1, tx2=g2-p2, taxable=tx1+tx2;
 var band=y.band[v.st]+(two?Math.min(y.inc,Math.min(tx1,tx2)):0);
 var gross_tax=Math.min(taxable,band)*0.2+Math.max(0,taxable-band)*0.4;
 var married=v.st==='m1'||two, credits=(married?2*y.pers:y.pers)+Math.min(y.empl,0.2*v.g)+(two?Math.min(y.empl,0.2*g2):0)+(v.st==='parent'?y.spcc:0)+(v.rent?(married?y.rent[1]:y.rent[0]):0);
 var tax=Math.max(0,gross_tax-credits), u=usc(v.g,y,v.red)+(two?usc(g2,y,v.red):0), pr=prsi(v.g,y)+(two?prsi(g2,y):0);
 var gross=v.g+g2, pen=p1+p2, net=gross-pen-tax-u-pr, ded=tax+u+pr;
 var marg=(taxable>band?40:20)+(v.g>y.usc[2]?8:v.g>y.usc[1]?3:v.g>y.usc[0]?2:0.5)+(v.g/52>352?y.prsi[1]*100:0);
 function r(lbl,x){ return [lbl,money(x),money(x/12),money(x/52)]; }
 var rows=[r('Gross pay',gross)]; if(pen) rows.push(r('Pension contribution',-pen)); rows.push(r('Income tax (PAYE)',-tax),r('USC',-u),r('PRSI',-pr),['<b>Take-home pay</b>','<b>'+money(net)+'</b>','<b>'+money(net/12)+'</b>','<b>'+money(net/52)+'</b>']);
 return {kpis:[['Take-home pay',money(net/12)+'<small style="font-size:16px;font-weight:600"> a month</small>',money(net)+' a year · '+money(net/52)+' a week',1],['Income tax',money(tax),'after '+money(credits)+' credits'],['USC',money(u),''],['PRSI',money(pr),''],['Total deductions',fix(ded/gross*100,1)+'%','of gross pay'],['Marginal rate',fix(marg,2)+'%','on your next euro']],
 table:{h:['','Year','Month','Week'],r:rows},
 note:v.yr==='2026'?'2026: 20% band €'+fmt(band,0)+', USC 2% band to €28,700, PRSI 4.2% until 30 September then 4.35%. Estimates only; your payslip may differ if you have other credits (home carer, dependent relative, medical) or benefits in kind.':'2027 uses Budget 2027: 20% band €'+fmt(band,0)+', credits €2,125, USC 2% band to €30,300, PRSI 4.35% then 4.5% from 1 October 2027. Estimates only.'}; }};
"""

SITE = {
 "order": 6, "slug": "paysketch", "name": "PaySketch", "letter": "€", "accent": "#1f7a5a", "cat": "FinanceApplication",
 "tag": "Ireland: pay & VAT", "blurb": "Irish take-home pay calculator for 2026 and 2027 (PAYE, USC, PRSI), an Irish VAT calculator and an hourly-to-salary converter.",
 "tools": [
 {"file": "index.html", "nav": "Take-home pay", "short": "PAYE, USC and PRSI for 2026 and 2027",
  "title": "Irish Salary Calculator 2026 & 2027: Take-Home Pay After Tax | PaySketch",
  "h1": "Irish take-home pay calculator 2026 & 2027",
  "desc": "Free Irish salary calculator for 2026 and 2027. Enter your gross pay to see take-home pay after income tax, USC and PRSI, per year, month and week, for single, married and single-parent workers.",
  "lede": "See what you take home from your salary in Ireland after PAYE income tax, USC and PRSI. Covers single, single-parent and married workers, pension contributions and the rent tax credit, for 2026 and Budget 2027.",
  "outlabel": "Your pay",
  "js": PAY_JS,
  "guide": """<h2>How Irish tax on salary is worked out</h2>
<h3>1. Income tax (PAYE)</h3>
<p>Income up to the standard rate band is taxed at 20% and the rest at 40%. Tax credits are then taken off the tax bill (not off your income). In 2026 a single person's band is €44,000 and most employees get a €2,000 personal credit and a €2,000 employee (PAYE) credit. Budget 2027 raises the single band to €46,500 and each credit to €2,125 from 1 January 2027.</p>
<table><tr><th>Status</th><th>20% band 2026</th><th>20% band 2027</th></tr><tr><td>Single</td><td>€44,000</td><td>€46,500</td></tr><tr><td>Single parent</td><td>€48,000</td><td>€50,500</td></tr><tr><td>Married, one income</td><td>€53,000</td><td>€55,500</td></tr><tr><td>Married, two incomes</td><td>up to €88,000</td><td>up to €93,000</td></tr></table>
<h3>2. Universal Social Charge (USC)</h3>
<p>USC applies to gross income (pension contributions don't reduce it). Nobody earning €13,000 or less pays it. In 2026 the rates are 0.5% on the first €12,012, 2% up to €28,700, 3% up to €70,044 and 8% above that. In 2027 the 2% band rises to €30,300.</p>
<h3>3. PRSI</h3>
<p>Most employees pay Class A PRSI on all their earnings once they earn over €352 a week, with a small tapering credit between €352 and €424. The rate was 4.2% until 30 September 2026 and is 4.35% from 1 October 2026, rising to 4.5% from 1 October 2027.</p>
<h3>Worked example</h3>
<p>A single employee on €50,000 in 2026 pays income tax of 20% × €44,000 + 40% × €6,000 − €4,000 credits = €7,200, USC of about €1,033 and PRSI of about €2,119, taking home about €39,650 a year (€3,304 a month).</p>
<p>These are estimates for PAYE employees. Self-employed people pay the same income tax but use the earned income credit instead of the employee credit, plus Class S PRSI and a higher USC rate on income over €100,000.</p>""",
  "faq": [("How much tax do I pay on €50,000 in Ireland?", "In 2026, a single PAYE worker on €50,000 pays about €7,200 income tax, €1,033 USC and €2,119 PRSI, taking home about €39,650 a year or €3,304 a month."),
          ("What is the tax-free allowance in Ireland?", "Ireland uses tax credits rather than an allowance. With the €2,000 personal and €2,000 employee credits in 2026, a single employee pays no income tax on the first €20,000 they earn (€21,250 in 2027)."),
          ("When does the 40% tax rate start?", "In 2026, above €44,000 for a single person, €48,000 for a single parent and €53,000 for a married couple with one income. Budget 2027 raises each by €2,500."),
          ("Does a pension contribution reduce USC and PRSI?", "No. Personal pension contributions get relief from income tax only, up to an age-related limit of 15–40% of earnings (capped at €115,000).")]},
 {"file": "vat-calculator.html", "nav": "VAT calculator", "short": "Add or remove Irish VAT",
  "title": "Irish VAT Calculator: Add or Remove VAT (23%, 13.5%, 9%) | PaySketch",
  "h1": "Irish VAT calculator",
  "desc": "Add VAT to a net price or remove VAT from a gross price at any Irish rate: 23%, 13.5%, 9%, 4.8% or 0%. Includes the 9% hospitality rate from July 2026.",
  "lede": "Add VAT to a price, or work backwards from a VAT-inclusive price to the amount before VAT, at any Irish VAT rate.",
  "js": T([
    {"id": "mode", "label": "I have", "type": "sel", "opts": [["add", "A price before VAT (add VAT)"], ["rem", "A price including VAT (remove VAT)"]], "val": "add"},
    {"id": "amt", "label": "Amount", "unit": "€", "val": 100},
    {"id": "rate", "label": "VAT rate", "type": "sel", "opts": [["23", "23% standard"], ["13.5", "13.5% reduced"], ["9", "9% second reduced"], ["4.8", "4.8% livestock"], ["0", "0% zero rate"], ["c", "Other rate"]], "val": "23"},
    {"id": "cr", "label": "Other rate", "unit": "%", "val": ""}],
   r"""need(v.amt>0,'Enter an amount.'); var r=v.rate==='c'?v.cr:+v.rate; need(r>=0,'Enter the VAT rate.'); var net,vat,gross;
if(v.mode==='add'){ net=v.amt; vat=net*r/100; gross=net+vat; } else { gross=v.amt; net=gross/(1+r/100); vat=gross-net; }
return {kpis:[['Price including VAT',money(gross),'',v.mode==='add'?1:0],['VAT at '+r+'%',money(vat),''],['Price before VAT',money(net),'',v.mode==='rem'?1:0]],
html:'<div class="steps"><div class="eq">'+(v.mode==='add'?'VAT = '+money(net)+' × '+r+'% = '+money(vat):'Net = '+money(gross)+' ÷ '+fmt(1+r/100,4)+' = '+money(net))+'</div></div>',
note:'To remove VAT, divide by (1 + rate), not subtract the rate. €123 including 23% VAT is €100 before VAT, not €94.71.'};"""),
  "guide": """<h2>Irish VAT rates</h2>
<table><tr><th>Rate</th><th>Applies to (examples)</th></tr>
<tr><td>23%</td><td>Most goods and services: electronics, clothing for adults, alcohol, soft drinks, professional services</td></tr>
<tr><td>13.5%</td><td>Building and construction services, fuel, hotel accommodation, repairs</td></tr>
<tr><td>9%</td><td>Newspapers, sports facilities, electricity and gas, and from 1 July 2026 restaurant and catering food and hairdressing</td></tr>
<tr><td>4.8%</td><td>Livestock and greyhounds</td></tr>
<tr><td>0%</td><td>Most food, children's clothes and shoes, books, oral medicines</td></tr></table>
<p>Rates and what they cover change in budgets, so check Revenue's VAT rates database for a specific item.</p>
<h3>Adding and removing VAT</h3>
<p>To add VAT, multiply by (1 + rate): €100 + 23% = €123. To remove it, divide by (1 + rate): €123 ÷ 1.23 = €100. Taking 23% off €123 gives €94.71, which is wrong, because the VAT was calculated on the smaller, net price.</p>""",
  "faq": [("How do I remove 23% VAT from a price?", "Divide by 1.23. For example, €246 including VAT is €200 before VAT, with €46 VAT."),
          ("What is the VAT rate on restaurant food in Ireland?", "9% from 1 July 2026 (it was 13.5% before then). Alcohol and soft drinks stay at 23%."),
          ("Do I need to register for VAT?", "In Ireland, once turnover is likely to exceed the registration threshold: €85,000 for goods or €42,500 for services the thresholds since 1 January 2025. Check Revenue for the current figures.")]},
 {"file": "hourly-to-salary.html", "nav": "Hourly ↔ salary", "short": "Convert an hourly rate to a salary",
  "title": "Hourly Rate to Salary Converter (Ireland) | PaySketch",
  "h1": "Hourly rate to salary converter",
  "desc": "Convert an hourly wage to an annual, monthly and weekly salary, or a salary back to an hourly rate. Includes the 2026 Irish minimum wage.",
  "lede": "Turn an hourly rate into a yearly, monthly and weekly salary, or work out what a salary is worth per hour.",
  "js": T([
    {"id": "mode", "label": "Convert", "type": "sel", "opts": [["h", "Hourly rate to salary"], ["s", "Annual salary to hourly rate"]], "val": "h"},
    {"id": "amt", "label": "Hourly rate or salary", "unit": "€", "val": 18},
    {"group": [{"id": "hpw", "label": "Hours per week", "val": 39}, {"id": "wpy", "label": "Paid weeks per year", "val": 52, "hint": "52 for salaried jobs (holidays are paid)."}]}],
   r"""need(v.amt>0&&v.hpw>0&&v.wpy>0,'Enter the amount, hours and weeks.'); var hr=v.mode==='h'?v.amt:v.amt/(v.hpw*v.wpy), yr=hr*v.hpw*v.wpy;
return {kpis:[[v.mode==='h'?'Annual salary':'Hourly rate',v.mode==='h'?money(yr):money(hr),'gross, before tax',1],['Monthly',money(yr/12),''],['Weekly',money(yr/v.wpy),''],['Daily (5-day week)',money(hr*v.hpw/5),''],['Hourly',money(hr),'']],
note:hr<14.15?'That is below the 2026 Irish national minimum wage of €14.15 an hour for adult workers.':'To see what you take home after tax, use the <a href="./">take-home pay calculator</a>.'};"""),
  "guide": """<h2>Converting an hourly wage to a salary</h2>
<p>Annual salary = hourly rate × hours per week × paid weeks per year. A full-time job in Ireland is usually 39 hours a week, so €18 an hour is €18 × 39 × 52 = €36,504 a year, or €3,042 a month. Paid annual leave and public holidays are part of those 52 weeks.</p>
<p>The national minimum wage for adult workers in Ireland is €14.15 an hour from 1 January 2026, which is about €28,700 a year for a 39-hour week.</p>""",
  "faq": [("What is €20 an hour as a salary?", "About €40,560 a year for a 39-hour week, or €41,600 for 40 hours."),
          ("What is the minimum wage in Ireland in 2026?", "€14.15 an hour for adult workers from 1 January 2026."),
          ("How many working hours are in a year?", "About 2,028 for a 39-hour week over 52 weeks, including paid holidays.")]},
 ]}

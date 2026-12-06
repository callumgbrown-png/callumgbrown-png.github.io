import json
def T(inputs, body, extra=""):
    return "window.TOOL={inputs:" + json.dumps(inputs) + ",calc:function(v){" + body + "}};" + extra

C = r"""
function outBox(t, name){ return '<textarea readonly class="mono" style="min-height:180px">'+esc(t)+'</textarea><div class="btns"><button type="button" onclick="copyText(this.parentNode.previousSibling.value,this)">Copy</button><button type="button" onclick="download(\''+(name||'text.txt')+'\',this.parentNode.previousSibling.value)">Download .txt</button></div>'; }
"""
SAMPLE = "Paste or type your text here. The counts update as you type.\n\nThis second paragraph is here so you can see the paragraph count change. Reading time assumes about 238 words a minute, the average for adults reading English non-fiction."

SITE = {
 "order": 13, "slug": "textsketch", "name": "TextSketch", "letter": "T", "accent": "#5b5f97",
 "tag": "Writing", "blurb": "Word and character counter, case converter, duplicate line remover and line sorter, and URL slug generator.",
 "tools": [
 {"file": "index.html", "nav": "Word counter", "short": "Words, characters, reading time",
  "title": "Word Counter & Character Counter (with reading time) | TextSketch",
  "h1": "Word and character counter",
  "desc": "Free word counter. Count words, characters with and without spaces, sentences, paragraphs, reading and speaking time, and the most used words. Nothing is uploaded.",
  "lede": "Paste or type your text to count words, characters, sentences and paragraphs, with reading time and your most used words. It all happens in your browser, so nothing is uploaded.",
  "inlabel": "Your text", "outlabel": "Counts",
  "js": T([{"id": "t", "label": "Text", "type": "area", "val": SAMPLE},
           {"group": [{"id": "lim", "label": "Word limit", "val": ""}, {"id": "clim", "label": "Character limit", "val": ""}]}],
   r"""var t=v.t||'', words=(t.match(/[\p{L}\p{N}][\p{L}\p{N}'’\-]*/gu)||[]), n=words.length, chars=Array.from(t).length, ns=Array.from(t.replace(/\s/g,'')).length;
var sent=(t.match(/[^.!?…]+[.!?…]+(\s|$)/g)||[]).length||(n?1:0), paras=t.split(/\n\s*\n/).filter(function(p){return p.trim();}).length, lines=t?t.split('\n').length:0;
var STOP={the:1,a:1,an:1,and:1,or:1,of:1,to:1,in:1,is:1,it:1,for:1,on:1,that:1,this:1,with:1,as:1,are:1,be:1,at:1,by:1,so:1,you:1,i:1,was:1,can:1,your:1,here:1,about:1,see:1};
var freq={}; words.forEach(function(w){ w=w.toLowerCase(); if(STOP[w]||w.length<3) return; freq[w]=(freq[w]||0)+1; });
var top=Object.keys(freq).sort(function(a,b){return freq[b]-freq[a];}).slice(0,8), rt=n/238, st=n/150;
function mm(x){ var s=Math.round(x*60); return s<60?s+' sec':Math.floor(s/60)+' min '+(s%60)+' sec'; }
var k=[['Words',fmt(n,0),v.lim>0?(n>v.lim?fmt(n-v.lim,0)+' over the limit':fmt(v.lim-n,0)+' left'):'',1],['Characters',fmt(chars,0),v.clim>0?(chars>v.clim?fmt(chars-v.clim,0)+' over':fmt(v.clim-chars,0)+' left'):'with spaces'],['Without spaces',fmt(ns,0),''],['Sentences',fmt(sent,0),n&&sent?fmt(n/sent,1)+' words each':''],['Paragraphs',fmt(paras,0),fmt(lines,0)+' lines'],['Reading time',mm(rt),'speaking: '+mm(st)]];
return {kpis:k,table:top.length?{h:['Most used words','Times','%'],r:top.map(function(w){return [esc(w),freq[w],fmt(freq[w]/n*100,1)+'%'];})}:null};"""),
  "guide": """<h2>How words and characters are counted</h2>
<p>A word is any run of letters or numbers, including apostrophes and hyphens inside it, so "don't" and "well-known" count as one word each. Characters include spaces and punctuation; the second count leaves out spaces, line breaks and tabs. Emoji count as one character each.</p>
<p>Reading time assumes 238 words a minute, the average adult silent reading speed for non-fiction found in a 2019 review of 190 studies. Speaking time uses 150 words a minute, a typical pace for a talk or presentation.</p>
<h3>Common limits</h3>
<table><tr><th>Where</th><th>Limit</th></tr><tr><td>X (Twitter) post</td><td>280 characters</td></tr><tr><td>Meta description</td><td>about 155 characters</td></tr><tr><td>Page title</td><td>about 60 characters</td></tr><tr><td>Instagram caption</td><td>2,200 characters</td></tr><tr><td>LinkedIn post</td><td>3,000 characters</td></tr></table>""",
  "faq": [("Is my text uploaded anywhere?", "No. The counting runs in your browser and nothing is sent to a server."),
          ("How long does it take to read 1,000 words?", "About 4 minutes 12 seconds at an average 238 words per minute, and about 6 minutes 40 seconds to say aloud."),
          ("Does it match Microsoft Word's word count?", "It's usually the same or within a word or two. Word counts some symbols and dashes differently.")]},
 {"file": "case-converter.html", "nav": "Case converter", "short": "UPPER, lower, Title, Sentence case",
  "title": "Case Converter: Upper, Lower, Title & Sentence Case | TextSketch",
  "h1": "Case converter",
  "desc": "Convert text to UPPER CASE, lower case, Title Case, Sentence case, camelCase, snake_case, kebab-case and more. Paste, convert and copy.",
  "lede": "Change text to upper case, lower case, title case or sentence case, or to the naming styles programmers use, like camelCase and snake_case.",
  "inlabel": "Your text", "outlabel": "Converted",
  "js": T([{"id": "t", "label": "Text", "type": "area", "val": "the quick brown fox JUMPS over the lazy dog. it was a sunny day in dublin."},
           {"id": "c", "label": "Convert to", "type": "sel", "opts": [["up", "UPPER CASE"], ["low", "lower case"], ["title", "Title Case"], ["sent", "Sentence case"], ["camel", "camelCase"], ["pascal", "PascalCase"], ["snake", "snake_case"], ["kebab", "kebab-case"], ["const", "CONSTANT_CASE"], ["alt", "aLtErNaTiNg"], ["inv", "iNVERT cASE"]], "val": "title"}],
   r"""var t=v.t||'', r; var SMALL=/^(a|an|and|as|at|but|by|for|if|in|nor|of|on|or|so|the|to|up|yet|via|vs)$/i;
function wordsOf(s){ return s.replace(/([a-z0-9])([A-Z])/g,'$1 $2').split(/[^\p{L}\p{N}]+/u).filter(Boolean); }
switch(v.c){
 case 'up': r=t.toUpperCase(); break; case 'low': r=t.toLowerCase(); break;
 case 'title': r=t.toLowerCase().replace(/[\p{L}\p{N}][^\s\-]*/gu,function(w,i){ return (i>0 && SMALL.test(w) && !/[.:!?]\s*$/.test(t.slice(0,i).trim()))?w:w.charAt(0).toUpperCase()+w.slice(1); }); break;
 case 'sent': r=t.toLowerCase().replace(/(^\s*\p{L}|[.!?]\s+\p{L})/gu,function(m){return m.toUpperCase();}).replace(/\bi\b/g,'I'); break;
 case 'camel': r=wordsOf(t).map(function(w,i){w=w.toLowerCase();return i?w.charAt(0).toUpperCase()+w.slice(1):w;}).join(''); break;
 case 'pascal': r=wordsOf(t).map(function(w){w=w.toLowerCase();return w.charAt(0).toUpperCase()+w.slice(1);}).join(''); break;
 case 'snake': r=wordsOf(t).join('_').toLowerCase(); break; case 'kebab': r=wordsOf(t).join('-').toLowerCase(); break; case 'const': r=wordsOf(t).join('_').toUpperCase(); break;
 case 'alt': var i=0; r=t.replace(/\p{L}/gu,function(ch){return (i++%2)?ch.toUpperCase():ch.toLowerCase();}); break;
 case 'inv': r=t.replace(/\p{L}/gu,function(ch){return ch===ch.toUpperCase()?ch.toLowerCase():ch.toUpperCase();}); break; }
return {html:outBox(r,'converted.txt'),note:v.c==='sent'?'Sentence case can\'t know which words are names, so capitalise proper nouns (like Dublin) yourself.':''};""", C),
  "guide": """<h2>Which case to use</h2>
<table><tr><th>Style</th><th>Example</th><th>Used for</th></tr>
<tr><td>Title Case</td><td>The Lord of the Rings</td><td>Headlines and titles (small words like "of" and "the" stay lower case)</td></tr>
<tr><td>Sentence case</td><td>The lord of the rings</td><td>Normal text, and most headings on websites</td></tr>
<tr><td>camelCase</td><td>firstName</td><td>JavaScript and Java variables</td></tr>
<tr><td>snake_case</td><td>first_name</td><td>Python, databases</td></tr>
<tr><td>kebab-case</td><td>first-name</td><td>URLs and CSS classes</td></tr>
<tr><td>CONSTANT_CASE</td><td>MAX_SIZE</td><td>Constants in code</td></tr></table>""",
  "faq": [("How do I fix text typed with caps lock on?", "Choose Sentence case, then capitalise any names. Or choose iNVERT cASE if only the caps lock was wrong."),
          ("Which words stay lower case in title case?", "Short articles, conjunctions and prepositions such as a, an, the, and, but, of, in and to, unless they're the first word."),
          ("Does it work with accented letters?", "Yes. Irish fadas and other accents are converted correctly.")]},
 {"file": "line-tools.html", "nav": "Line tools", "short": "Remove duplicates, sort, trim lines",
  "title": "Remove Duplicate Lines, Sort & Clean a List | TextSketch",
  "h1": "Remove duplicate lines and sort a list",
  "desc": "Paste a list to remove duplicate lines, remove blank lines, trim spaces, sort A–Z, Z–A or by length, shuffle, reverse, or add numbers. Nothing is uploaded.",
  "lede": "Clean up a list: remove duplicates and blank lines, trim spaces, sort, shuffle or number it. Pick the options and copy the result.",
  "inlabel": "Your list", "outlabel": "Cleaned list",
  "js": T([{"id": "t", "label": "One item per line", "type": "area", "mono": True, "val": "banana\napple\n  cherry\nApple\n\nbanana\ndate\n"},
           {"id": "dup", "label": "Remove duplicate lines", "type": "chk", "val": True},
           {"id": "ci", "label": "Ignore case when finding duplicates", "type": "chk", "val": True},
           {"id": "blank", "label": "Remove blank lines", "type": "chk", "val": True},
           {"id": "trim", "label": "Trim spaces from each line", "type": "chk", "val": True},
           {"group": [{"id": "sort", "label": "Order", "type": "sel", "opts": [["none", "Keep original order"], ["az", "A → Z"], ["za", "Z → A"], ["num", "Numbers, low → high"], ["len", "Shortest first"], ["rev", "Reverse"], ["shuf", "Shuffle"]], "val": "az"},
                      {"id": "num", "label": "Prefix", "type": "sel", "opts": [["none", "None"], ["1", "1. 2. 3."], ["b", "• bullets"]], "val": "none"}]}],
   r"""var L=(v.t||'').split(/\r?\n/), n0=L.length; if(v.trim) L=L.map(function(s){return s.trim();}); if(v.blank) L=L.filter(function(s){return s.trim()!=='';});
var removed=0; if(v.dup){ var seen={}; L=L.filter(function(s){ var k=v.ci?s.toLowerCase():s; if(seen[k]){removed++;return false;} seen[k]=1; return true; }); }
var col=new Intl.Collator('en',{sensitivity:'base',numeric:true});
if(v.sort==='az') L.sort(col.compare); else if(v.sort==='za') L.sort(function(a,b){return col.compare(b,a);}); else if(v.sort==='num') L.sort(function(a,b){return (parseFloat(a)||0)-(parseFloat(b)||0);});
else if(v.sort==='len') L.sort(function(a,b){return a.length-b.length;}); else if(v.sort==='rev') L.reverse(); else if(v.sort==='shuf'){ for(var i=L.length-1;i>0;i--){ var j=Math.floor(Math.random()*(i+1)), x=L[i]; L[i]=L[j]; L[j]=x; } }
if(v.num==='1') L=L.map(function(s,i){return (i+1)+'. '+s;}); else if(v.num==='b') L=L.map(function(s){return '• '+s;});
return {kpis:[['Lines',L.length,'from '+n0],['Duplicates removed',removed,'']],html:outBox(L.join('\n'),'list.txt')};""", C),
  "guide": """<h2>Cleaning up a list</h2>
<p>Paste anything with one item per line: email addresses, names, keywords, product codes. The steps run in order: trim spaces, remove blank lines, remove duplicates, sort, then number.</p>
<p>With "ignore case" on, "Apple" and "apple" count as the same, and the first one is kept. A → Z sorting puts numbers in natural order (item 2 before item 10) and ignores capital letters and accents.</p>""",
  "faq": [("How do I remove duplicates from a list?", "Paste the list with one item per line and keep 'Remove duplicate lines' ticked. The first copy of each line is kept."),
          ("Can I keep the original order?", "Yes. Choose 'Keep original order' and only the duplicates and blank lines are removed."),
          ("Is there a limit on list size?", "Only your browser's memory. Lists of tens of thousands of lines work fine.")]},
 {"file": "slug-generator.html", "nav": "Slug generator", "short": "Clean URLs from titles",
  "title": "URL Slug Generator (SEO-friendly) | TextSketch",
  "h1": "URL slug generator",
  "desc": "Turn titles into clean, SEO-friendly URL slugs: lower case, hyphens, no accents or special characters, optional stop-word removal. Works on one title or a whole list.",
  "lede": "Turn page titles into clean web addresses (slugs). Accents are converted, symbols removed and spaces turned into hyphens. Paste one title per line to do a batch.",
  "js": T([{"id": "t", "label": "Titles, one per line", "type": "area", "val": "10 Best Walks in Co. Wicklow (2026 Guide)\nCafé & Bakery Opening Hours\nWhat's the Difference Between a 2.1 and a 2.2?"},
           {"group": [{"id": "sep", "label": "Separator", "type": "sel", "opts": [["-", "Hyphen -"], ["_", "Underscore _"]], "val": "-"}, {"id": "max", "label": "Max length", "unit": "characters", "val": 60}]},
           {"id": "stop", "label": "Remove small words (a, the, of, and...)", "type": "chk", "val": False}],
   r"""var SW=/^(a|an|the|and|or|but|of|in|on|at|to|for|with|by|is|are|was|what|s)$/;
var out=(v.t||'').split('\n').filter(function(l){return l.trim();}).map(function(l){
 var s=l.normalize('NFKD').replace(/[̀-ͯ]/g,'').replace(/ß/g,'ss').replace(/æ/g,'ae').replace(/ø/g,'o').replace(/&/g,' and ').toLowerCase().replace(/['’]/g,'');
 var w=s.split(/[^a-z0-9]+/).filter(Boolean); if(v.stop){ var f=w.filter(function(x){return !SW.test(x);}); if(f.length) w=f; }
 var r=w.join(v.sep); if(v.max>0&&r.length>v.max){ r=r.slice(0,v.max); var c=r.lastIndexOf(v.sep); if(c>v.max*0.6) r=r.slice(0,c); } return r; });
need(out.length,'Type a title.'); return {table:{h:['Slug'],r:out.map(function(s){return ['<code>'+esc(s)+'</code>'];})},html:outBox(out.join('\n'),'slugs.txt')};""", C),
  "guide": """<h2>What makes a good URL slug</h2>
<p>A slug is the readable part of a web address after the domain, like <code>/best-walks-wicklow</code>. Good slugs are short, lower case, use hyphens between words (Google treats hyphens as spaces, but underscores join words together), and leave out accents and symbols that turn into ugly codes like <code>%C3%A9</code>.</p>
<p>Keep the words people search for and drop filler. Avoid putting dates or years in a slug if you'll update the page later, because changing a URL loses links unless you redirect it.</p>""",
  "faq": [("Should I use hyphens or underscores in URLs?", "Hyphens. Google reads a hyphen as a word separator, so 'blue-shoes' matches 'blue shoes'."),
          ("Should I remove stop words from slugs?", "Often, yes, to keep slugs short. But keep them where the meaning changes, for example 'to-be-or-not-to-be'."),
          ("What happens to accents like é or á?", "They're converted to plain letters, so 'café' becomes 'cafe' and 'fáilte' becomes 'failte'.")]},
 ]}

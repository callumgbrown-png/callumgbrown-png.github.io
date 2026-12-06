import json
def T(inputs, body, extra=""):
    return "window.TOOL={inputs:" + json.dumps(inputs) + ",calc:function(v){" + body + "}};" + extra

C = r"""
function outBox(t, name){ return '<textarea readonly class="mono" style="min-height:150px">'+esc(t)+'</textarea><div class="btns"><button type="button" onclick="copyText(this.parentNode.previousSibling.value,this)">Copy</button></div>'; }
function b64enc(s){ var b=new TextEncoder().encode(s), bin=''; for(var i=0;i<b.length;i+=0x8000) bin+=String.fromCharCode.apply(null,b.subarray(i,i+0x8000)); return btoa(bin); }
function b64dec(s){ s=s.replace(/\s/g,'').replace(/-/g,'+').replace(/_/g,'/'); while(s.length%4) s+='='; var bin=atob(s), b=new Uint8Array(bin.length); for(var i=0;i<bin.length;i++) b[i]=bin.charCodeAt(i); return new TextDecoder('utf-8',{fatal:false}).decode(b); }
"""

HASH = r"""
window.TOOL={custom:true,init:function(form,out){
 form.innerHTML='<label class="field"><span>Text to hash</span><textarea id="t" class="mono" spellcheck="false">hello world</textarea></label><label class="field"><span>Or choose a file</span><input type="file" id="f"></label><label class="field"><span>Output</span><select id="fmt"><option value="hex">Hex (lower case)</option><option value="HEX">Hex (upper case)</option><option value="b64">Base64</option></select></label><label class="field"><span>Compare with (optional)</span><input id="cmp" class="mono" placeholder="Paste an expected hash to check it"></label>';
 var buf=null, name='';
 async function run(){ var data=buf||new TextEncoder().encode($('#t').value), f=$('#fmt').value, cmp=$('#cmp').value.trim().toLowerCase(), h='';
  if(!(window.crypto&&crypto.subtle)){ out.innerHTML='<p class="err">Your browser can only hash on a secure (https) page.</p>'; return; }
  for(const a of ['SHA-1','SHA-256','SHA-384','SHA-512']){ var d=new Uint8Array(await crypto.subtle.digest(a,data)), s;
   if(f==='b64'){ s=btoa(String.fromCharCode.apply(null,d)); } else { s=Array.from(d).map(function(x){return x.toString(16).padStart(2,'0');}).join(''); if(f==='HEX') s=s.toUpperCase(); }
   var ok=cmp&&s.toLowerCase()===cmp; h+='<div class="field"><span style="font-size:13.5px;font-weight:650">'+a+(ok?' <span class="pill">✓ matches</span>':'')+'</span><div style="display:flex;gap:6px"><input readonly class="mono" value="'+s+'"><button type="button" onclick="copyText(this.previousSibling.value,this)">Copy</button></div></div>'; }
  if(cmp&&h.indexOf('matches')<0) h+='<p class="err">The hash you pasted doesn\'t match any of these.</p>';
  out.innerHTML=(buf?'<p class="hint">File: '+esc(name)+' ('+fmt(buf.byteLength,0)+' bytes)</p>':'')+h; }
 $('#t').addEventListener('input',function(){ buf=null; $('#f').value=''; run(); }); $('#fmt').addEventListener('change',run); $('#cmp').addEventListener('input',run);
 $('#f').addEventListener('change',function(){ var file=this.files[0]; if(!file) return; name=file.name; file.arrayBuffer().then(function(b){ buf=b; run(); }); });
 run(); }};
"""

UUID = r"""
window.TOOL={inputs:[{group:[{id:'n',label:'How many',val:5},{id:'ver',label:'Version',type:'sel',opts:[['4','v4 (random)'],['7','v7 (time-ordered)']],val:'4'}]},
 {group:[{id:'up',label:'Upper case',type:'chk',val:false},{id:'nod',label:'No hyphens',type:'chk',val:false}]},{html:'<div class="btns"><button type="button" class="pri" id="again">Generate new</button></div>'}],
calc:function(v){ var n=Math.max(1,Math.min(1000,Math.round(v.n)||1)), L=[];
 for(var i=0;i<n;i++){ var b=crypto.getRandomValues(new Uint8Array(16));
  if(v.ver==='7'){ var ms=Date.now()+i; for(var j=5;j>=0;j--){ b[j]=ms%256; ms=Math.floor(ms/256);} b[6]=(b[6]&0x0f)|0x70; } else b[6]=(b[6]&0x0f)|0x40;
  b[8]=(b[8]&0x3f)|0x80; var h=Array.from(b).map(function(x){return x.toString(16).padStart(2,'0');}).join(''), s=v.nod?h:h.slice(0,8)+'-'+h.slice(8,12)+'-'+h.slice(12,16)+'-'+h.slice(16,20)+'-'+h.slice(20); L.push(v.up?s.toUpperCase():s); }
 return {html:outBox(L.join('\n'))}; },
setup:function(form,run){ form.addEventListener('click',function(e){ if(e.target.id==='again') run(); }); }};
""" + C

TS = r"""
window.TOOL={inputs:[{id:'ts',label:'Unix timestamp',type:'text',val:String(Math.floor(Date.now()/1000)),hint:'Seconds or milliseconds. Leave blank and use the date box to go the other way.'},
 {group:[{id:'d',label:'Or a date',type:'date',val:''},{id:'tm',label:'Time',type:'text',unit:'HH:MM:SS',val:'12:00:00'}]},{id:'z',label:'Date is in',type:'sel',opts:[['local','My time zone'],['utc','UTC']],val:'local'}],
calc:function(v){ var t; if(v.d){ var p=v.d.split('-').map(Number), q=(v.tm||'0:0:0').split(':').map(Number); t=v.z==='utc'?Date.UTC(p[0],p[1]-1,p[2],q[0]||0,q[1]||0,q[2]||0):new Date(p[0],p[1]-1,p[2],q[0]||0,q[1]||0,q[2]||0).getTime(); }
 else { var s=String(v.ts).trim(); need(/^-?\d+(\.\d+)?$/.test(s),'Enter a timestamp made of digits, like 1767225600.'); var x=parseFloat(s); t=Math.abs(x)>=1e11?x:x*1000; }
 var d=new Date(t); need(!isNaN(d),'That timestamp is out of range.'); var rel=Math.round((t-Date.now())/1000), ar=Math.abs(rel), rs=ar<60?ar+(ar===1?' second':' seconds'):ar<3600?Math.round(ar/60)+' minutes':ar<86400?fmt(ar/3600,1)+' hours':fmt(ar/86400,1)+' days';
 return {kpis:[['Unix time (seconds)',String(Math.floor(t/1000)),'',1],['Milliseconds',String(Math.round(t)),''],['Your time zone',d.toLocaleString('en-IE',{dateStyle:'full',timeStyle:'long'}),''],['UTC',d.toUTCString(),''],['ISO 8601',d.toISOString(),''],['Relative',rel>=0?'in '+rs:rs+' ago','']]}; }};
"""

SITE = {
 "order": 14, "slug": "devsketch", "name": "DevSketch", "letter": "{", "accent": "#24292f", "cat": "DeveloperApplication",
 "tag": "Developers", "blurb": "Base64 and URL encoders, SHA hash generator, UUID generator and Unix timestamp converter. Everything runs locally in your browser.",
 "tools": [
 {"file": "index.html", "nav": "Base64", "short": "Encode and decode Base64 (UTF-8)",
  "title": "Base64 Encode & Decode Online (UTF-8, URL-safe) | DevSketch",
  "h1": "Base64 encoder and decoder",
  "desc": "Encode text to Base64 or decode Base64 to text, with full UTF-8 support and URL-safe Base64. Runs in your browser; nothing is uploaded.",
  "lede": "Encode text to Base64 or decode it back, with proper UTF-8 handling for accents and emoji, and a URL-safe option. Runs entirely in your browser.",
  "inlabel": "Input", "outlabel": "Output",
  "js": T([{"id": "mode", "label": "Mode", "type": "sel", "opts": [["enc", "Encode text → Base64"], ["dec", "Decode Base64 → text"]], "val": "enc"},
           {"id": "t", "label": "Input", "type": "area", "mono": True, "val": "Fáilte! Hello, world 👋"},
           {"id": "url", "label": "URL-safe (- and _ instead of + and /, no padding)", "type": "chk", "val": False}],
   r"""var t=v.t||'', r; if(v.mode==='enc'){ r=b64enc(t); if(v.url) r=r.replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,''); }
else { try{ r=b64dec(t); }catch(e){ fail('That isn\'t valid Base64. Check for missing characters or stray symbols.'); } }
return {html:outBox(r),note:'Input '+fmt(new TextEncoder().encode(t).length,0)+' bytes → output '+fmt(new TextEncoder().encode(r).length,0)+' bytes.'};""", C),
  "guide": """<h2>What Base64 is for</h2>
<p>Base64 turns any data into 64 safe characters (A–Z, a–z, 0–9, + and /) so it can travel through systems built for text: email attachments, JSON, data URLs, and HTTP Basic authentication headers. Every 3 bytes become 4 characters, so encoded data is about a third bigger.</p>
<p>Base64 isn't encryption. Anyone can decode it, so never use it to hide passwords or secrets.</p>
<h3>UTF-8 and URL-safe Base64</h3>
<p>The browser's built-in <code>btoa()</code> fails on characters outside Latin-1, like emoji. This tool encodes text as UTF-8 bytes first, which is what servers and other languages expect. URL-safe Base64 (RFC 4648) swaps + and / for - and _, so the result can go in URLs and file names; JWTs use it.</p>""",
  "faq": [("Is Base64 encryption?", "No. It's an encoding that anyone can reverse. Use real encryption for secrets."),
          ("Why does my Base64 end with = signs?", "They're padding, added so the length is a multiple of four. URL-safe Base64 usually leaves them off."),
          ("Can I decode a JWT here?", "Yes. Paste the middle part of the token (between the two dots) and decode it to read the payload. The signature isn't checked.")]},
 {"file": "url-encode.html", "nav": "URL encode", "short": "Percent-encode and decode",
  "title": "URL Encode & Decode Online (percent-encoding) | DevSketch",
  "h1": "URL encoder and decoder",
  "desc": "Percent-encode text for URLs and query strings, or decode %20-style URLs back to text. Choose component or full-URL encoding.",
  "lede": "Percent-encode text so it's safe in a URL or query string, or decode an encoded URL back to readable text.",
  "inlabel": "Input", "outlabel": "Output",
  "js": T([{"id": "mode", "label": "Mode", "type": "sel", "opts": [["enc", "Encode a value (query string part)"], ["encu", "Encode a whole URL (keep :/?&=#)"], ["dec", "Decode"]], "val": "enc"},
           {"id": "t", "label": "Input", "type": "area", "mono": True, "val": "café & bar / 50% off?"},
           {"id": "plus", "label": "Spaces as + (HTML form style)", "type": "chk", "val": False}],
   r"""var t=v.t||'', r; if(v.mode==='enc') r=encodeURIComponent(t); else if(v.mode==='encu') r=encodeURI(t); else { try{ r=decodeURIComponent((v.plus?t.replace(/\+/g,' '):t)); }catch(e){ fail('That text has a broken % sequence, so it can\'t be decoded.'); } }
if(v.mode!=='dec'&&v.plus) r=r.replace(/%20/g,'+'); var qs='';
if(v.mode==='dec'&&/\?/.test(r)){ try{ var u=new URL(r,'https://x.invalid'); var rows=[]; u.searchParams.forEach(function(val,key){rows.push([esc(key),esc(val)]);}); if(rows.length) qs=tableHTML({h:['Parameter','Value'],r:rows}); }catch(e){} }
return {html:outBox(r)+qs};""", C),
  "guide": """<h2>Percent-encoding</h2>
<p>URLs can only contain a limited set of characters. Anything else, including spaces, accents and symbols with special meaning like &amp; and ?, is written as % followed by its UTF-8 bytes in hex. A space becomes <code>%20</code> and é becomes <code>%C3%A9</code>.</p>
<p>Use "encode a value" for anything going inside a query string or path segment; it also encodes &amp;, =, / and ?, so they can't break the URL. Use "encode a whole URL" when you have a complete address and only want to fix spaces and accents. HTML forms encode spaces as + instead of %20.</p>""",
  "faq": [("What is %20 in a URL?", "A space."),
          ("What's the difference between encodeURI and encodeURIComponent?", "encodeURIComponent encodes everything except letters, digits and - _ . ! ~ * ' ( ). encodeURI leaves characters that structure a URL, like : / ? & = #, alone."),
          ("Why does my URL have %2520 in it?", "It was encoded twice: % became %25. Decode it twice to get the original.")]},
 {"file": "hash-generator.html", "nav": "Hash", "short": "SHA-1, SHA-256, SHA-512 of text or files",
  "title": "SHA-256 Hash Generator (text & files) | DevSketch",
  "h1": "SHA hash generator",
  "desc": "Generate SHA-1, SHA-256, SHA-384 and SHA-512 hashes of text or files, and check a file against a published checksum. Files never leave your computer.",
  "lede": "Get the SHA-256 (and SHA-1, SHA-384, SHA-512) hash of text or a file, and paste a published checksum to check a download. Files are hashed on your computer, not uploaded.",
  "inlabel": "Input", "outlabel": "Hashes",
  "js": HASH,
  "guide": """<h2>What a hash is</h2>
<p>A cryptographic hash turns any input into a fixed-length fingerprint. The same input always gives the same hash, and changing a single bit changes it completely. SHA-256 of "hello world" is <code>b94d27b9…cde9</code>.</p>
<h3>Checking a download</h3>
<p>Software sites often publish a SHA-256 checksum next to the download. Choose the downloaded file here, paste the published checksum into "Compare with" and look for the match. If it doesn't match, the file is damaged or has been changed.</p>
<p>SHA-1 is broken for security purposes and is shown only for older checksums. Don't use plain hashes to store passwords; use a slow password hash like bcrypt or Argon2. MD5 isn't offered because browsers don't support it and it's insecure.</p>""",
  "faq": [("Are my files uploaded?", "No. Files are read and hashed by your browser using the Web Crypto API, on your own computer."),
          ("Can a hash be reversed?", "No. But short or common inputs can be found by guessing, which is why passwords need a special slow hash with a salt."),
          ("What is the SHA-256 of an empty string?", "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855.")]},
 {"file": "uuid-generator.html", "nav": "UUID", "short": "Random v4 and time-ordered v7 UUIDs",
  "title": "UUID Generator (v4 & v7, bulk) | DevSketch",
  "h1": "UUID generator",
  "desc": "Generate random UUID v4 or time-ordered UUID v7 identifiers, one or up to 1,000 at a time, using your browser's secure random number generator.",
  "lede": "Generate random version 4 UUIDs, or time-ordered version 7 UUIDs that sort by creation time, one at a time or in bulk.",
  "inlabel": "Options", "outlabel": "UUIDs",
  "js": UUID,
  "guide": """<h2>UUID v4 and v7</h2>
<p>A UUID is a 128-bit identifier written as 32 hex digits in five groups, like <code>f47ac10b-58cc-4372-a567-0e02b2c3d479</code>. <b>Version 4</b> is 122 random bits: the chance of two ever clashing is negligible. <b>Version 7</b> (RFC 9562, 2024) starts with a millisecond timestamp, so new IDs sort after old ones. That keeps database indexes compact and fast, which makes v7 a good default for primary keys.</p>
<p>These UUIDs come from <code>crypto.getRandomValues</code>, the browser's cryptographically secure generator.</p>""",
  "faq": [("Are these UUIDs unique?", "For practical purposes, yes. You'd need to generate billions per second for many years before a v4 collision became likely."),
          ("Should I use UUID v4 or v7?", "v7 for database keys and anything you'll sort or index; v4 when the ID mustn't reveal when it was created."),
          ("Is a GUID the same as a UUID?", "Yes. GUID is Microsoft's name for the same format.")]},
 {"file": "unix-timestamp.html", "nav": "Timestamp", "short": "Unix time to date and back",
  "title": "Unix Timestamp Converter (epoch to date & back) | DevSketch",
  "h1": "Unix timestamp converter",
  "desc": "Convert a Unix timestamp (epoch seconds or milliseconds) to a readable date in UTC and your time zone, or a date to a timestamp. Shows ISO 8601 and relative time.",
  "lede": "Convert Unix epoch time to a readable date in UTC and your own time zone, or turn a date into a timestamp.",
  "js": TS,
  "guide": """<h2>What Unix time is</h2>
<p>Unix time counts the seconds since midnight UTC on 1 January 1970, ignoring leap seconds. It's the same everywhere in the world at a given moment, which makes it handy for storing times. JavaScript and many APIs use milliseconds instead; this converter treats any number over 100 billion as milliseconds.</p>
<p>Systems that store Unix time as a signed 32-bit number run out on 19 January 2038 at 03:14:07 UTC (timestamp 2147483647). Modern systems use 64 bits.</p>""",
  "faq": [("What is the current Unix timestamp?", "The converter opens with the current time in seconds."),
          ("Is the timestamp in seconds or milliseconds?", "Ten digits is seconds (until the year 2286); thirteen digits is milliseconds."),
          ("Does Unix time depend on time zone?", "No. It's always counted from UTC. Only how it's displayed changes.")]},
 ]}

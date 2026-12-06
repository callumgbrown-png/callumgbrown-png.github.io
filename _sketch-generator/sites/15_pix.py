C = r"""
function loadImg(file, cb){ var u=URL.createObjectURL(file), im=new Image(); im.onload=function(){ cb(im); }; im.onerror=function(){ alert('That file could not be opened as an image.'); }; im.src=u; }
function dropZone(){ return '<label class="field"><span>Image</span><input type="file" id="file" accept="image/*"></label><p class="hint">Or drag an image onto this page, or paste one with Ctrl+V. Images stay on your device.</p>'; }
function hookFile(cb){ $('#file').addEventListener('change',function(){ if(this.files[0]) cb(this.files[0]); });
 document.addEventListener('dragover',function(e){e.preventDefault();}); document.addEventListener('drop',function(e){ e.preventDefault(); var f=e.dataTransfer.files[0]; if(f&&/^image\//.test(f.type)) cb(f); });
 document.addEventListener('paste',function(e){ var it=[].slice.call((e.clipboardData||{}).items||[]).filter(function(x){return /^image\//.test(x.type);})[0]; if(it) cb(it.getAsFile()); }); }
function kb(n){ return n<1024*1024?fmt(n/1024,1)+' KB':fmt(n/1048576,2)+' MB'; }
function demo(){ var c=document.createElement('canvas'); c.width=1200; c.height=800; var x=c.getContext('2d'), g=x.createLinearGradient(0,0,1200,800); g.addColorStop(0,'#2f7f8f'); g.addColorStop(.5,'#f4a261'); g.addColorStop(1,'#e76f51'); x.fillStyle=g; x.fillRect(0,0,1200,800);
 x.fillStyle='rgba(255,255,255,.9)'; x.beginPath(); x.arc(600,400,170,0,7); x.fill(); x.fillStyle='#264653'; x.font='bold 120px system-ui,Arial'; x.textAlign='center'; x.textBaseline='middle'; x.fillText('Px',600,410); return c; }
"""

RESIZE = C + r"""
window.TOOL={custom:true,init:function(form,out){
 form.innerHTML=dropZone()+'<div class="row"><label class="field"><span>Width <small>(px)</small></span><input type="number" id="w"></label><label class="field"><span>Height <small>(px)</small></span><input type="number" id="h"></label></div><label class="chk"><input type="checkbox" id="lock" checked> Keep proportions</label>'+
  '<div class="row"><label class="field"><span>Format</span><select id="fmt"><option value="image/jpeg">JPG</option><option value="image/webp">WebP</option><option value="image/png">PNG</option></select></label><label class="field"><span>Quality <small id="ql">80</small></span><input type="range" id="q" min="10" max="100" value="80" style="padding:0"></label></div>'+
  '<label class="field"><span>Quick sizes</span><select id="pre"><option value="">Choose…</option><option value="1920">1920 px wide (full HD)</option><option value="1200">1200 px (web, blogs)</option><option value="1080">1080 px (Instagram)</option><option value="800">800 px</option><option value="50">50%</option><option value="25">25%</option></select></label><div class="btns"><button type="button" class="pri" id="dl" disabled>Download</button></div>';
 var src=null, name='image', blob=null, timer=null;
 function setSrc(s,n){ src=s; name=(n||'image').replace(/\.[^.]+$/,''); $('#w').value=s.width||s.naturalWidth; $('#h').value=s.height||s.naturalHeight; src.ow=+$('#w').value; src.oh=+$('#h').value; src.size=s.fsize||0; go(); }
 function go(){ clearTimeout(timer); timer=setTimeout(render,120); }
 function render(){ if(!src) return; var w=Math.max(1,Math.round(+$('#w').value)), h=Math.max(1,Math.round(+$('#h').value)); if(w*h>50e6){ out.innerHTML='<p class="err">That size is too large for the browser.</p>'; return; }
  var c=document.createElement('canvas'); c.width=w; c.height=h; var x=c.getContext('2d'); x.imageSmoothingQuality='high'; var f=$('#fmt').value; if(f==='image/jpeg'){ x.fillStyle='#fff'; x.fillRect(0,0,w,h); } x.drawImage(src,0,0,w,h);
  c.toBlob(function(b){ blob=b; $('#dl').disabled=false; var u=URL.createObjectURL(b);
   out.innerHTML='<img src="'+u+'" style="max-width:100%;border-radius:8px;border:1px solid var(--line)"><div class="kpis"><div class="kpi big"><span>New file</span><b>'+kb(b.size)+'</b><em>'+w+' × '+h+' px · '+f.split('/')[1].toUpperCase()+'</em></div><div class="kpi"><span>Original</span><b>'+src.ow+' × '+src.oh+'</b><em>'+(src.size?kb(src.size):'')+'</em></div>'+(src.size?'<div class="kpi"><span>Change</span><b>'+(b.size<src.size?'−':'+')+fmt(Math.abs(1-b.size/src.size)*100,0)+'%</b></div>':'')+'</div>'; }, f, $('#q').value/100); }
 hookFile(function(file){ loadImg(file,function(im){ im.fsize=file.size; setSrc(im,file.name); }); });
 $('#w').addEventListener('input',function(){ if($('#lock').checked&&src) $('#h').value=Math.round(this.value*src.oh/src.ow); go(); });
 $('#h').addEventListener('input',function(){ if($('#lock').checked&&src) $('#w').value=Math.round(this.value*src.ow/src.oh); go(); });
 $('#q').addEventListener('input',function(){ $('#ql').textContent=this.value; go(); }); $('#fmt').addEventListener('change',go);
 $('#pre').addEventListener('change',function(){ if(!src||!this.value) return; var p=+this.value; if(p<=50){ $('#w').value=Math.round(src.ow*p/100); $('#h').value=Math.round(src.oh*p/100); } else { $('#w').value=p; $('#h').value=Math.round(p*src.oh/src.ow); } go(); });
 $('#dl').addEventListener('click',function(){ if(blob) download(name+'-'+$('#w').value+'x'+$('#h').value+'.'+({'image/jpeg':'jpg','image/webp':'webp','image/png':'png'})[$('#fmt').value],blob); });
 var d=demo(); setSrc(d,'example'); }};
"""

FAV = C + r"""
function pngBytes(c){ return new Promise(function(r){ c.toBlob(function(b){ b.arrayBuffer().then(function(a){ r(new Uint8Array(a)); }); },'image/png'); }); }
function ico(list){ var n=list.length, head=6+16*n, tot=head+list.reduce(function(s,x){return s+x.d.length;},0), b=new Uint8Array(tot), dv=new DataView(b.buffer), off=head;
 dv.setUint16(2,1,true); dv.setUint16(4,n,true); list.forEach(function(x,i){ var p=6+16*i; b[p]=x.s>=256?0:x.s; b[p+1]=x.s>=256?0:x.s; dv.setUint16(p+4,1,true); dv.setUint16(p+6,32,true); dv.setUint32(p+8,x.d.length,true); dv.setUint32(p+12,off,true); b.set(x.d,off); off+=x.d.length; }); return b; }
window.TOOL={custom:true,init:function(form,out){
 form.innerHTML=dropZone()+'<p class="hint" style="margin-top:-4px">Or make a text icon:</p><div class="row"><label class="field"><span>Letters or emoji</span><input id="txt" value="CB" maxlength="3"></label><label class="field"><span>Shape</span><select id="shape"><option value="r">Rounded square</option><option value="s">Square</option><option value="c">Circle</option></select></label></div><div class="row"><label class="field"><span>Background</span><input type="color" id="bg" value="#2f7f8f" style="height:40px;padding:3px"></label><label class="field"><span>Text colour</span><input type="color" id="fg" value="#ffffff" style="height:40px;padding:3px"></label></div><div class="btns"><button type="button" class="pri" id="zip">Download favicon.ico + PNGs</button></div>';
 var img=null, SIZES=[16,32,48,180,192,512];
 function draw(s){ var c=document.createElement('canvas'); c.width=c.height=s; var x=c.getContext('2d'); x.imageSmoothingQuality='high';
  if(img){ var m=Math.min(img.naturalWidth,img.naturalHeight); x.drawImage(img,(img.naturalWidth-m)/2,(img.naturalHeight-m)/2,m,m,0,0,s,s); return c; }
  var sh=$('#shape').value; x.fillStyle=$('#bg').value; x.beginPath(); if(sh==='c') x.arc(s/2,s/2,s/2,0,7); else if(sh==='r'&&x.roundRect) x.roundRect(0,0,s,s,s*0.22); else x.rect(0,0,s,s); x.fill();
  var t=$('#txt').value||'?'; x.fillStyle=$('#fg').value; x.textAlign='center'; x.textBaseline='middle'; var fs=s*(Array.from(t).length>2?0.42:Array.from(t).length>1?0.52:0.66); x.font='bold '+fs+'px system-ui,Segoe UI,Arial'; x.fillText(t,s/2,s/2+s*0.04); return c; }
 function render(){ var h='<div style="display:flex;gap:14px;align-items:flex-end;flex-wrap:wrap">'; SIZES.forEach(function(s){ var c=draw(s), d=Math.min(s,128); h+='<div class="center"><img src="'+c.toDataURL()+'" width="'+d+'" height="'+d+'" style="image-rendering:'+(s<64?'pixelated':'auto')+';border:1px solid var(--line);border-radius:4px"><div class="hint">'+s+'×'+s+'</div></div>'; });
  out.innerHTML=h+'</div><p class="hint">Download gives favicon.ico (16, 32, 48), apple-touch-icon.png (180), and icon-192.png and icon-512.png for web app manifests, plus the HTML to paste.</p><textarea readonly class="mono" style="min-height:90px">&lt;link rel="icon" href="/favicon.ico" sizes="any"&gt;\n&lt;link rel="apple-touch-icon" href="/apple-touch-icon.png"&gt;\n&lt;link rel="manifest" href="/site.webmanifest"&gt;</textarea>'; }
 hookFile(function(f){ loadImg(f,function(im){ img=im; render(); }); });
 ['txt','shape','bg','fg'].forEach(function(id){ $('#'+id).addEventListener('input',function(){ img=null; render(); }); });
 $('#zip').addEventListener('click',async function(){ var parts=[]; for(const s of [16,32,48]) parts.push({s:s,d:await pngBytes(draw(s))}); download('favicon.ico',new Blob([ico(parts)],{type:'image/x-icon'}));
  var names={180:'apple-touch-icon.png',192:'icon-192.png',512:'icon-512.png'}; for(const s of [180,192,512]){ var d=await pngBytes(draw(s)); await new Promise(function(r){setTimeout(r,350);}); download(names[s],new Blob([d],{type:'image/png'})); } });
 render(); }};
"""

PICK = C + r"""
function hex(r,g,b){ return '#'+[r,g,b].map(function(x){return x.toString(16).padStart(2,'0');}).join(''); }
function hsl(r,g,b){ r/=255;g/=255;b/=255; var mx=Math.max(r,g,b), mn=Math.min(r,g,b), h=0, s=0, l=(mx+mn)/2; if(mx!==mn){ var d=mx-mn; s=l>0.5?d/(2-mx-mn):d/(mx+mn); h=mx===r?(g-b)/d+(g<b?6:0):mx===g?(b-r)/d+2:(r-g)/d+4; h*=60; } return 'hsl('+Math.round(h)+', '+Math.round(s*100)+'%, '+Math.round(l*100)+'%)'; }
window.TOOL={custom:true,init:function(form,out){
 form.innerHTML=dropZone()+'<p class="hint">Click or tap anywhere on the image to pick that colour. The main colours of the image are listed too.</p><canvas id="cv" style="width:100%;cursor:crosshair;border-radius:8px;border:1px solid var(--line)"></canvas>';
 var cv=$('#cv'), x=cv.getContext('2d',{willReadFrequently:true}), picks=[];
 function show(){ var pal=palette(); out.innerHTML=(picks.length?'<h3 style="margin:0">Picked</h3>'+picks.map(row).join(''):'<p class="hint">Click the image to pick a colour.</p>')+'<h3 style="margin:14px 0 0">Main colours in the image</h3>'+pal.map(row).join(''); }
 function row(c){ var hx=hex(c[0],c[1],c[2]); return '<div class="it" style="display:flex;gap:10px;align-items:center;margin:6px 0"><span class="swatch" style="background:'+hx+'"></span><code style="min-width:70px">'+hx+'</code><code style="font-size:13px">rgb('+c[0]+', '+c[1]+', '+c[2]+')</code><code style="font-size:13px">'+hsl(c[0],c[1],c[2])+'</code><button type="button" onclick="copyText(\''+hx+'\',this)">Copy</button></div>'; }
 function palette(){ var d=x.getImageData(0,0,cv.width,cv.height).data, B={}, step=Math.max(1,Math.floor(d.length/4/20000));
  for(var i=0;i<d.length;i+=4*step){ if(d[i+3]<128) continue; var k=(d[i]>>4)+','+(d[i+1]>>4)+','+(d[i+2]>>4); var b=B[k]||(B[k]=[0,0,0,0]); b[0]+=d[i]; b[1]+=d[i+1]; b[2]+=d[i+2]; b[3]++; }
  return Object.keys(B).map(function(k){var b=B[k];return [Math.round(b[0]/b[3]),Math.round(b[1]/b[3]),Math.round(b[2]/b[3]),b[3]];}).sort(function(a,b){return b[3]-a[3];}).filter(function(c,i,a){ return a.slice(0,i).every(function(o){return Math.abs(o[0]-c[0])+Math.abs(o[1]-c[1])+Math.abs(o[2]-c[2])>60;}); }).slice(0,6); }
 function setImg(src){ var w=src.naturalWidth||src.width, h=src.naturalHeight||src.height, s=Math.min(1,1600/Math.max(w,h)); cv.width=Math.round(w*s); cv.height=Math.round(h*s); x.drawImage(src,0,0,cv.width,cv.height); picks=[]; show(); }
 cv.addEventListener('click',function(e){ var r=cv.getBoundingClientRect(), px=Math.floor((e.clientX-r.left)*cv.width/r.width), py=Math.floor((e.clientY-r.top)*cv.height/r.height), p=x.getImageData(px,py,1,1).data; picks.unshift([p[0],p[1],p[2]]); picks=picks.slice(0,8); show(); });
 hookFile(function(f){ loadImg(f,setImg); }); setImg(demo()); }};
"""

SITE = {
 "order": 15, "slug": "pixsketch", "name": "PixSketch", "letter": "P", "accent": "#d0466b", "cat": "MultimediaApplication",
 "tag": "Images", "blurb": "Resize, compress and convert images to JPG, WebP or PNG, make a favicon.ico, and pick colours from any picture. No uploads.",
 "tools": [
 {"file": "index.html", "nav": "Resize & compress", "short": "Resize, compress, convert to JPG/WebP/PNG",
  "title": "Resize & Compress Images Online (JPG, WebP, PNG), No Upload | PixSketch",
  "h1": "Image resizer and compressor",
  "desc": "Resize, compress and convert images to JPG, WebP or PNG in your browser. Set exact pixel sizes or a percentage, adjust quality and see the file size before you download. No uploads.",
  "lede": "Shrink photos for email, websites or social media. Set a size, choose JPG, WebP or PNG, adjust the quality and see the new file size. Your images never leave your device.",
  "inlabel": "Image and settings", "outlabel": "Preview",
  "js": RESIZE,
  "guide": """<h2>Making images smaller</h2>
<p>Two things shrink an image file: fewer pixels, and stronger compression. A 12-megapixel phone photo is about 4000 × 3000 pixels, far more than a website or email needs. Resizing it to 1600 or 1920 pixels wide and saving as JPG at quality 80 usually cuts it from several megabytes to 200–400 KB with no visible loss.</p>
<h3>Which format?</h3>
<table><tr><th>Format</th><th>Best for</th></tr><tr><td>JPG</td><td>Photos, emails, anything that must open everywhere</td></tr><tr><td>WebP</td><td>Websites: 25–35% smaller than JPG at the same quality, with transparency</td></tr><tr><td>PNG</td><td>Screenshots, logos, graphics with text or sharp edges, transparency</td></tr></table>
<p>JPG has no transparency, so transparent areas are filled with white. Photos lose their EXIF data (including GPS location) when resized here, which is good for privacy.</p>""",
  "faq": [("Are my photos uploaded?", "No. Resizing and compression happen in your browser with the HTML canvas. Nothing is sent anywhere."),
          ("What quality setting should I use?", "75–85 for JPG and WebP is a good balance. Below about 60, blocky artefacts start to show."),
          ("Does resizing remove location data?", "Yes. The new file is drawn fresh, so EXIF metadata like GPS location and camera details isn't copied.")]},
 {"file": "favicon-generator.html", "nav": "Favicon", "short": "favicon.ico and app icons",
  "title": "Favicon Generator: favicon.ico from Image or Text | PixSketch",
  "h1": "Favicon generator",
  "desc": "Make a favicon.ico (16, 32, 48 px), apple-touch-icon and 192/512 px app icons from an image or from letters or an emoji, with the HTML to paste. Free, in your browser.",
  "lede": "Turn an image, letters or an emoji into a full set of website icons: favicon.ico, the Apple touch icon, and the PNGs a web app manifest needs.",
  "inlabel": "Source", "outlabel": "Icons",
  "js": FAV,
  "guide": """<h2>Which favicon files you need</h2>
<p>For a modern site, three or four files cover every browser and device: <code>favicon.ico</code> (with 16, 32 and 48 px images inside, for browser tabs and old software), <code>apple-touch-icon.png</code> (180 × 180, for iPhone and iPad home screens), and 192 and 512 px PNGs listed in a web app manifest for Android. Put them in your site's root folder and add the link tags.</p>
<p>Simple designs work best: at 16 pixels, detail disappears. One or two bold letters, a single shape or an emoji reads far better than a full logo. Square images work best; others are cropped to the centre.</p>""",
  "faq": [("What size should a favicon be?", "The .ico file should contain 16, 32 and 48 px versions. Also provide a 180 px Apple touch icon and 192 and 512 px PNGs."),
          ("Where do I put favicon.ico?", "In your website's root folder, so it loads from /favicon.ico. Browsers check there even without a link tag."),
          ("Can I use an emoji as a favicon?", "Yes. Type it in the letters box. It's drawn with your system's emoji font, which differs between Windows, Mac and Android.")]},
 {"file": "colour-picker.html", "nav": "Colour picker", "short": "Pick colours from any image",
  "title": "Image Colour Picker: Get HEX & RGB from a Picture | PixSketch",
  "h1": "Image colour picker",
  "desc": "Pick colours from any image to get HEX, RGB and HSL codes, and see the image's main colour palette. Drop in a photo or screenshot; nothing is uploaded.",
  "lede": "Open a photo, screenshot or logo and click on it to get the exact colour in HEX, RGB and HSL. The image's main colours are picked out automatically too.",
  "inlabel": "Image", "outlabel": "Colours",
  "js": PICK,
  "guide": """<h2>HEX, RGB and HSL</h2>
<p>All three describe the same colour. <b>RGB</b> gives the amount of red, green and blue from 0 to 255. <b>HEX</b> writes those three numbers in base 16 after a #, so rgb(47, 127, 143) is #2f7f8f; it's the form most design tools and CSS use. <b>HSL</b> gives hue (0–360° around the colour wheel), saturation and lightness, which is easier for making lighter or darker versions of a colour.</p>
<p>The palette groups similar pixels together and lists the most common distinct colours. For brand colours, pick from a flat area of a logo rather than a photo, since photos have noise and shading.</p>""",
  "faq": [("How do I find the HEX code of a colour in a picture?", "Open the image here and click on the colour. The HEX code appears with a copy button."),
          ("Can I pick a colour from a screenshot?", "Yes. Take a screenshot, then paste it with Ctrl+V (Cmd+V on a Mac) or drop the file onto the page."),
          ("Is my image uploaded?", "No. The image is drawn onto a canvas in your browser and read there.")]},
 ]}

/* Shared engine for the *Sketch tool sites. Everything runs in the browser. */
var CONFIG = { kofiUrl: "" };
(function(){
  var k = document.querySelector('.kofi');
  if (k && CONFIG.kofiUrl) { k.href = CONFIG.kofiUrl; k.classList.add('show'); }
})();

function $(s, r){ return (r||document).querySelector(s); }
function $$(s, r){ return Array.prototype.slice.call((r||document).querySelectorAll(s)); }
function esc(s){ return String(s).replace(/[&<>"']/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); }
function round(n, dp){ var p = Math.pow(10, dp||0); return Math.round(n*p)/p; }
function fmt(n, dp){
  if (n === null || n === undefined || isNaN(n)) return '–';
  if (!isFinite(n)) return '∞';
  dp = (dp === undefined) ? 2 : dp;
  return Number(n).toLocaleString('en-IE', {minimumFractionDigits: 0, maximumFractionDigits: dp});
}
function fix(n, dp){ if (isNaN(n)||!isFinite(n)) return '–'; return Number(n).toLocaleString('en-IE', {minimumFractionDigits: dp, maximumFractionDigits: dp}); }
function money(n, cur){ if (isNaN(n)||!isFinite(n)) return '–'; return (n<0?'−':'') + (cur===undefined?'€':cur) + Math.abs(n).toLocaleString('en-IE', {minimumFractionDigits: 2, maximumFractionDigits: 2}); }
function sig(n, s){ if (!isFinite(n) || n === 0) return String(n); return Number(n.toPrecision(s||4)).toLocaleString('en-IE', {maximumFractionDigits: 12}); }
function fail(msg){ var e = new Error(msg); e.user = true; throw e; }
function need(cond, msg){ if (!cond) fail(msg); }
function copyText(t, btn){
  var done = function(){ if (btn){ var o = btn.textContent; btn.textContent = 'Copied'; setTimeout(function(){ btn.textContent = o; }, 1200); } };
  if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(t).then(done, function(){ fallbackCopy(t); done(); });
  else { fallbackCopy(t); done(); }
}
function fallbackCopy(t){ var a = document.createElement('textarea'); a.value = t; document.body.appendChild(a); a.select(); try{ document.execCommand('copy'); }catch(e){} document.body.removeChild(a); }
function download(name, data, type){
  var blob = data instanceof Blob ? data : new Blob([data], {type: type || 'text/plain'});
  var a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name;
  document.body.appendChild(a); a.click(); setTimeout(function(){ URL.revokeObjectURL(a.href); a.remove(); }, 500);
}
function tableHTML(t){
  var h = '<div class="tablewrap"><table class="res">';
  if (t.h) h += '<tr>' + t.h.map(function(c){ return '<th>' + c + '</th>'; }).join('') + '</tr>';
  (t.r||[]).forEach(function(r){ h += '<tr>' + r.map(function(c){ return '<td>' + c + '</td>'; }).join('') + '</tr>'; });
  return h + '</table></div>';
}

/* Form-based calculators: window.TOOL = {inputs:[...], calc:function(v){...}} */
(function(){
  var T = window.TOOL; if (!T) return;
  var form = $('#form'), out = $('#out');
  if (T.custom) { T.init(form, out); return; }
  var params = new URLSearchParams(location.search);
  var html = '';
  T.inputs.forEach(function(f){
    if (f.html) { html += f.html; return; }
    if (f.group) { html += '<div class="' + (f.group.length === 3 ? 'row3' : 'row') + '">' + f.group.map(field).join('') + '</div>'; return; }
    html += field(f);
  });
  form.innerHTML = html + '<div class="btns"><button type="button" id="share">Copy link to these values</button><button type="button" id="reset">Reset</button></div>';
  function field(f){
    var v = params.has(f.id) ? params.get(f.id) : (f.val === undefined ? '' : f.val);
    var lab = '<span>' + f.label + (f.unit ? ' <small>(' + f.unit + ')</small>' : '') + '</span>';
    var hint = f.hint ? '<p class="hint">' + f.hint + '</p>' : '';
    if (f.type === 'sel') return '<label class="field">' + lab + '<select id="' + f.id + '">' + f.opts.map(function(o){ o = Array.isArray(o) ? o : [o, o]; return '<option value="' + esc(o[0]) + '"' + (String(o[0]) === String(v) ? ' selected' : '') + '>' + o[1] + '</option>'; }).join('') + '</select>' + hint + '</label>';
    if (f.type === 'chk') { var on = params.has(f.id) ? params.get(f.id) === '1' : !!f.val; return '<label class="chk"><input type="checkbox" id="' + f.id + '"' + (on ? ' checked' : '') + '> ' + f.label + '</label>' + hint; }
    if (f.type === 'area') return '<label class="field">' + lab + '<textarea id="' + f.id + '" class="' + (f.mono ? 'mono' : '') + '" spellcheck="false" placeholder="' + esc(f.ph||'') + '">' + esc(v) + '</textarea>' + hint + '</label>';
    var t = f.type === 'text' ? 'text' : (f.type === 'date' ? 'date' : (f.type === 'time' ? 'text' : 'number'));
    return '<label class="field">' + lab + '<input id="' + f.id + '" type="' + t + '"' + (t === 'number' ? ' inputmode="decimal" step="' + (f.step || 'any') + '"' : '') + (f.min !== undefined ? ' min="' + f.min + '"' : '') + ' value="' + esc(v) + '" placeholder="' + esc(f.ph||'') + '">' + hint + '</label>';
  }
  function ids(){ var a = []; T.inputs.forEach(function(f){ if (f.group) a = a.concat(f.group); else if (f.id) a.push(f); }); return a; }
  function values(){
    var v = {};
    ids().forEach(function(f){
      var el = document.getElementById(f.id); if (!el) return;
      if (f.type === 'chk') v[f.id] = el.checked;
      else if (f.type === 'sel' || f.type === 'text' || f.type === 'area' || f.type === 'date' || f.type === 'time') v[f.id] = el.value;
      else v[f.id] = el.value.trim() === '' ? NaN : parseFloat(el.value.replace(',', '.'));
    });
    return v;
  }
  function run(){
    var r;
    try { r = T.calc(values()); }
    catch(e){ if (!e.user) console.error(e); out.innerHTML = '<p class="err">' + esc(e.message) + '</p>'; return; }
    var h = '';
    if (r.kpis) h += '<div class="kpis">' + r.kpis.map(function(k){ return '<div class="kpi' + (k[3] ? ' big' : '') + '"><span>' + k[0] + '</span><b>' + k[1] + '</b>' + (k[2] ? '<em>' + k[2] + '</em>' : '') + '</div>'; }).join('') + '</div>';
    if (r.table) h += tableHTML(r.table);
    if (r.html) h += r.html;
    if (r.note) h += '<p class="note">' + r.note + '</p>';
    out.innerHTML = h;
    if (T.after) T.after(out, r);
  }
  form.addEventListener('input', run); form.addEventListener('change', run);
  $('#share').addEventListener('click', function(){
    var v = values(), p = new URLSearchParams();
    ids().forEach(function(f){ var x = v[f.id]; if (f.type === 'chk') x = x ? '1' : '0'; if (x !== undefined && !(typeof x === 'number' && isNaN(x))) p.set(f.id, x); });
    var url = location.origin + location.pathname + '?' + p.toString();
    history.replaceState(null, '', url); copyText(url, this);
  });
  $('#reset').addEventListener('click', function(){ location.href = location.pathname; });
  if (T.setup) T.setup(form, run);
  run();
})();

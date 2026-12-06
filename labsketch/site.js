/* LabSketch shared engine. Everything runs in the browser; nothing is uploaded. */
(function () {
  'use strict';

  // ---- Settings: paste a Ko-fi (or similar) link here to show the Support button on every page.
  var CONFIG = { kofiUrl: '' };

  var TOOLS = [
    ['tensile.html', 'Tensile test', '📈', "Young's modulus, 0.2% proof stress, UTS and elongation from load-extension data."],
    ['torsion-test.html', 'Torsion test', '🌀', 'Shear modulus G from torque vs angle of twist readings.'],
    ['strain-gauge.html', 'Strain gauge bridge', '⚡', 'Quarter, half and full Wheatstone bridge: voltage to strain to stress.'],
    ['rubber-shear.html', 'Rubber block shear', '🧱', 'Shear modulus of rubber from load vs shear deflection.'],
    ['beam-test.html', 'Beam deflection test', '📏', "Measured vs theoretical deflection and E from a loaded beam."],
    ['charpy.html', 'Charpy impact', '🔨', 'Absorbed energy from pendulum angles, impact strength and transition curve.'],
    ['thin-cylinder.html', 'Thin cylinder', '🛢️', 'Hoop and longitudinal stress and strain: theory vs strain-gauge readings.'],
    ['damping.html', 'Free vibration damping', '〰️', 'Logarithmic decrement, damping ratio and natural frequency from peaks.'],
    ['linear-fit.html', 'Linear fit + errors', '📐', 'Least-squares slope and intercept with standard errors and R².'],
    ['uncertainty.html', 'Uncertainty propagation', '±', 'Propagate measurement errors through any formula, plus % error.']
  ];
  var BASE = 'https://callumgbrown-png.github.io/labsketch/';

  // ---------- number formatting ----------
  function fmt(v, sig) {
    if (v === null || v === undefined || !isFinite(v)) return '—';
    sig = sig || 4;
    if (v === 0) return '0';
    var a = Math.abs(v);
    if (a >= 1e6 || a < 1e-3) {
      var e = Math.floor(Math.log10(a));
      var m = v / Math.pow(10, e);
      m = parseFloat(m.toPrecision(sig));
      if (Math.abs(m) >= 10) { m /= 10; e += 1; }
      return m + '×10' + sup(e);
    }
    return String(parseFloat(v.toPrecision(sig)));
  }
  function sup(n) {
    var map = { '-': '⁻', '0': '⁰', '1': '¹', '2': '²', '3': '³', '4': '⁴', '5': '⁵', '6': '⁶', '7': '⁷', '8': '⁸', '9': '⁹' };
    return String(n).split('').map(function (c) { return map[c] || c; }).join('');
  }
  function plain(v, sig) { // for CSV/TSV: no unicode exponent
    if (!isFinite(v)) return '';
    return String(parseFloat(v.toPrecision(sig || 6)));
  }

  // ---------- data parsing ----------
  function parseTable(text, minCols) {
    minCols = minCols || 2;
    var rows = [];
    String(text || '').split(/\r?\n/).forEach(function (line) {
      line = line.trim();
      if (!line || line.charAt(0) === '#') return;
      // allow decimal commas only when separated by tabs/semicolons
      var parts;
      if (/[\t;]/.test(line)) parts = line.split(/[\t;]+/).map(function (p) { return p.trim().replace(/^(-?\d+),(\d+)$/, '$1.$2'); });
      else parts = line.split(/[\s,]+/);
      var nums = parts.filter(function (p) { return p !== ''; }).map(Number);
      if (nums.length >= minCols && nums.slice(0, minCols).every(isFinite)) rows.push(nums);
    });
    return rows;
  }
  function col(rows, i) { return rows.map(function (r) { return r[i]; }); }

  // ---------- statistics ----------
  function linfit(x, y, origin) {
    var n = x.length, i;
    if (n < 2) return null;
    var res = { n: n, origin: !!origin };
    if (origin) {
      var sxy = 0, sxx = 0;
      for (i = 0; i < n; i++) { sxy += x[i] * y[i]; sxx += x[i] * x[i]; }
      if (sxx === 0) return null;
      res.m = sxy / sxx; res.c = 0;
      var ss = 0;
      for (i = 0; i < n; i++) ss += Math.pow(y[i] - res.m * x[i], 2);
      res.s = n > 1 ? Math.sqrt(ss / (n - 1)) : NaN;
      res.sm = res.s / Math.sqrt(sxx); res.sc = 0;
    } else {
      var mx = 0, my = 0;
      for (i = 0; i < n; i++) { mx += x[i]; my += y[i]; }
      mx /= n; my /= n;
      var Sxx = 0, Sxy = 0;
      for (i = 0; i < n; i++) { Sxx += (x[i] - mx) * (x[i] - mx); Sxy += (x[i] - mx) * (y[i] - my); }
      if (Sxx === 0) return null;
      res.m = Sxy / Sxx; res.c = my - res.m * mx;
      var sr = 0;
      for (i = 0; i < n; i++) sr += Math.pow(y[i] - res.m * x[i] - res.c, 2);
      res.s = n > 2 ? Math.sqrt(sr / (n - 2)) : NaN;
      res.sm = res.s / Math.sqrt(Sxx);
      var sx2 = 0; for (i = 0; i < n; i++) sx2 += x[i] * x[i];
      res.sc = res.s * Math.sqrt(sx2 / (n * Sxx));
    }
    var ym = y.reduce(function (a, b) { return a + b; }, 0) / n, sst = 0, sse = 0;
    for (i = 0; i < n; i++) { sst += Math.pow(y[i] - ym, 2); sse += Math.pow(y[i] - res.m * x[i] - res.c, 2); }
    res.r2 = sst > 0 ? 1 - sse / sst : NaN;
    return res;
  }
  function mean(a) { return a.reduce(function (s, v) { return s + v; }, 0) / a.length; }
  function stdev(a) { var m = mean(a); return Math.sqrt(a.reduce(function (s, v) { return s + (v - m) * (v - m); }, 0) / (a.length - 1)); }

  // ---------- SVG plot ----------
  function niceTicks(lo, hi, count) {
    if (lo === hi) { lo -= 1; hi += 1; }
    var span = hi - lo, step = Math.pow(10, Math.floor(Math.log10(span / count)));
    var err = (count / span) * step;
    if (err <= 0.15) step *= 10; else if (err <= 0.35) step *= 5; else if (err <= 0.75) step *= 2;
    var t0 = Math.floor(lo / step) * step, t1 = Math.ceil(hi / step) * step, ticks = [];
    for (var t = t0; t <= t1 + step * 0.5; t += step) ticks.push(parseFloat(t.toPrecision(12)));
    return ticks;
  }
  var COLORS = ['#0f9d84', '#2563eb', '#d9480f', '#7048e8', '#c2255c'];
  function plot(el, opt) {
    // opt: {series:[{x:[],y:[],mode:'points'|'line'|'both',label,color,dash}], xlabel, ylabel, xzero, yzero}
    var W = 720, H = 430, L = 74, R = 18, T = 18, B = 58;
    var xs = [], ys = [];
    opt.series.forEach(function (s) { s.x.forEach(function (v, i) { if (isFinite(v) && isFinite(s.y[i])) { xs.push(v); ys.push(s.y[i]); } }); });
    if (!xs.length) { el.innerHTML = '<p class="hint">Enter some readings to see the graph.</p>'; return; }
    var x0 = Math.min.apply(null, xs), x1 = Math.max.apply(null, xs), y0 = Math.min.apply(null, ys), y1 = Math.max.apply(null, ys);
    if (opt.xzero !== false) { x0 = Math.min(0, x0); x1 = Math.max(0, x1); }
    if (opt.yzero !== false) { y0 = Math.min(0, y0); y1 = Math.max(0, y1); }
    if (x0 < 0 && x1 > 0 && -x0 < 0.03 * (x1 - x0)) x0 = 0;
    if (y0 < 0 && y1 > 0 && -y0 < 0.03 * (y1 - y0)) y0 = 0;
    var xt = niceTicks(x0, x1, 7), yt = niceTicks(y0, y1, 6);
    x0 = xt[0]; x1 = xt[xt.length - 1]; y0 = yt[0]; y1 = yt[yt.length - 1];
    function X(v) { return L + (v - x0) / (x1 - x0) * (W - L - R); }
    function Y(v) { return H - B - (v - y0) / (y1 - y0) * (H - T - B); }
    var s = '<svg viewBox="0 0 ' + W + ' ' + H + '" xmlns="http://www.w3.org/2000/svg" role="img" font-family="system-ui,sans-serif" font-size="12">';
    s += '<rect x="0" y="0" width="' + W + '" height="' + H + '" fill="#fff"/>';
    xt.forEach(function (t) { s += '<line x1="' + X(t) + '" x2="' + X(t) + '" y1="' + T + '" y2="' + (H - B) + '" stroke="#edf1f3"/><text x="' + X(t) + '" y="' + (H - B + 17) + '" text-anchor="middle" fill="#5a6b78">' + fmt(t, 4) + '</text>'; });
    yt.forEach(function (t) { s += '<line x1="' + L + '" x2="' + (W - R) + '" y1="' + Y(t) + '" y2="' + Y(t) + '" stroke="#edf1f3"/><text x="' + (L - 8) + '" y="' + (Y(t) + 4) + '" text-anchor="end" fill="#5a6b78">' + fmt(t, 4) + '</text>'; });
    s += '<rect x="' + L + '" y="' + T + '" width="' + (W - L - R) + '" height="' + (H - T - B) + '" fill="none" stroke="#9aa9b2"/>';
    if (y0 < 0 && y1 > 0) s += '<line x1="' + L + '" x2="' + (W - R) + '" y1="' + Y(0) + '" y2="' + Y(0) + '" stroke="#9aa9b2"/>';
    s += '<text x="' + ((L + W - R) / 2) + '" y="' + (H - 14) + '" text-anchor="middle" font-size="13.5" font-weight="600" fill="#14232e">' + esc(opt.xlabel || '') + '</text>';
    s += '<text transform="translate(18 ' + ((T + H - B) / 2) + ') rotate(-90)" text-anchor="middle" font-size="13.5" font-weight="600" fill="#14232e">' + esc(opt.ylabel || '') + '</text>';
    var legend = [], cid = 'c' + Math.random().toString(36).slice(2, 8);
    s += '<clipPath id="' + cid + '"><rect x="' + L + '" y="' + T + '" width="' + (W - L - R) + '" height="' + (H - T - B) + '"/></clipPath><g clip-path="url(#' + cid + ')">';
    opt.series.forEach(function (se, k) {
      var c = se.color || COLORS[k % COLORS.length], mode = se.mode || 'points';
      var pts = se.x.map(function (v, i) { return [v, se.y[i]]; }).filter(function (p) { return isFinite(p[0]) && isFinite(p[1]); });
      if (mode !== 'points' && pts.length > 1) {
        s += '<polyline fill="none" stroke="' + c + '" stroke-width="2"' + (se.dash ? ' stroke-dasharray="6 5"' : '') + ' points="' + pts.map(function (p) { return X(p[0]).toFixed(1) + ',' + Y(p[1]).toFixed(1); }).join(' ') + '"/>';
      }
      if (mode !== 'line') pts.forEach(function (p) { s += '<circle cx="' + X(p[0]).toFixed(1) + '" cy="' + Y(p[1]).toFixed(1) + '" r="4" fill="' + c + '" fill-opacity=".85"/>'; });
      if (se.label) legend.push([se.label, c, mode, se.dash]);
    });
    s += '</g>';
    legend.forEach(function (l, i) {
      var ly = T + 14 + i * 18, lx = L + 12;
      s += l[2] === 'points' ? '<circle cx="' + (lx + 8) + '" cy="' + (ly - 4) + '" r="4" fill="' + l[1] + '"/>' : '<line x1="' + lx + '" x2="' + (lx + 18) + '" y1="' + (ly - 4) + '" y2="' + (ly - 4) + '" stroke="' + l[1] + '" stroke-width="2"' + (l[3] ? ' stroke-dasharray="5 3"' : '') + '/>';
      s += '<text x="' + (lx + 25) + '" y="' + ly + '" fill="#14232e">' + esc(l[0]) + '</text>';
    });
    s += '</svg>';
    el.innerHTML = s + '<div class="btns"><button type="button" data-png>Download graph (PNG)</button></div>';
    el.querySelector('[data-png]').onclick = function () { svgToPng(el.querySelector('svg'), (opt.file || 'labsketch-graph') + '.png'); };
  }
  function svgToPng(svg, name) {
    var data = new XMLSerializer().serializeToString(svg);
    var img = new Image(), scale = 2;
    img.onload = function () {
      var c = document.createElement('canvas'); c.width = 720 * scale; c.height = 430 * scale;
      var g = c.getContext('2d'); g.scale(scale, scale); g.drawImage(img, 0, 0);
      c.toBlob(function (b) { download(b, name); });
    };
    img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(data);
  }
  function download(blob, name) {
    var a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name;
    document.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 500);
  }

  // ---------- results table ----------
  function table(el, headers, rows, file) {
    var h = '<div class="tablewrap"><table class="res"><thead><tr>' + headers.map(function (x) { return '<th>' + esc(x) + '</th>'; }).join('') + '</tr></thead><tbody>';
    rows.forEach(function (r) { h += '<tr>' + r.map(function (v) { return '<td>' + (typeof v === 'number' ? fmt(v, 4) : esc(v)) + '</td>'; }).join('') + '</tr>'; });
    h += '</tbody></table></div><div class="btns"><button type="button" data-copy>Copy table (paste into Word/Excel)</button><button type="button" data-csv>Download CSV</button></div>';
    el.innerHTML = h;
    function cell(v) { return typeof v === 'number' ? plain(v, 6) : String(v); }
    el.querySelector('[data-copy]').onclick = function (e) {
      var tsv = [headers].concat(rows).map(function (r) { return r.map(cell).join('\t'); }).join('\n');
      var b = e.target;
      (navigator.clipboard ? navigator.clipboard.writeText(tsv) : Promise.reject()).then(function () { b.textContent = 'Copied ✓'; setTimeout(function () { b.textContent = 'Copy table (paste into Word/Excel)'; }, 1600); }, function () { window.prompt('Copy this:', tsv); });
    };
    el.querySelector('[data-csv]').onclick = function () {
      var csv = [headers].concat(rows).map(function (r) { return r.map(function (v) { var t = cell(v); return /[",\n]/.test(t) ? '"' + t.replace(/"/g, '""') + '"' : t; }).join(','); }).join('\n');
      download(new Blob([csv], { type: 'text/csv' }), (file || 'labsketch-results') + '.csv');
    };
  }
  function kpis(el, items) {
    el.innerHTML = items.map(function (k) { return '<div class="kpi"><b>' + k[1] + '</b><span>' + k[0] + '</span></div>'; }).join('');
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function num(id) { var el = document.getElementById(id); return el ? parseFloat(String(el.value).replace(',', '.')) : NaN; }

  // ---------- page chrome ----------
  function chrome() {
    var here = location.pathname.split('/').pop() || 'index.html';
    var logo = '<svg width="28" height="28" viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="8" fill="#0f9d84"/><path d="M12 6h8M14 6v8l-6 11a2 2 0 0 0 2 3h12a2 2 0 0 0 2-3l-6-11V6" fill="none" stroke="#fff" stroke-width="2.2" stroke-linejoin="round"/><path d="M10.5 21h11" stroke="#ffd166" stroke-width="2.2"/></svg>';
    var top = document.getElementById('top');
    if (top) {
      top.className = 'top';
      top.innerHTML = '<div class="in"><a class="brand" href="./">' + logo + 'LabSketch</a><nav>' +
        TOOLS.map(function (t) { return '<a href="' + t[0] + '"' + (t[0] === here ? ' class="on"' : '') + '>' + t[1] + '</a>'; }).join('') +
        '</nav><a class="kofi" id="kofi" target="_blank" rel="noopener">☕ Support LabSketch</a></div>';
    }
    var more = document.getElementById('more');
    if (more) more.innerHTML = TOOLS.filter(function (t) { return t[0] !== here; }).map(function (t) { return '<a href="' + t[0] + '"><b>' + t[2] + ' ' + t[1] + '</b><span>' + t[3] + '</span></a>'; }).join('') +
      '<a href="../beamsketch/"><b>📊 BeamSketch</b><span>Shear force, bending moment, torsion, Mohr\'s circle and buckling calculators.</span></a>';
    var foot = document.getElementById('foot');
    if (foot) foot.innerHTML = '<div class="in"><span>LabSketch: free lab calculators for engineering students. Everything runs in your browser; your readings never leave your device.</span><span><a href="./">All tools</a> · <a href="../">More free tools</a></span></div>';
    if (CONFIG.kofiUrl) document.querySelectorAll('#kofi,.kofi').forEach(function (a) { a.href = CONFIG.kofiUrl; a.classList.add('show'); });
  }

  // Wire up inputs to a recalc function, with a debounce.
  function live(fn) {
    var t; function go() { clearTimeout(t); t = setTimeout(function () { try { fn(); } catch (e) { console.error(e); } }, 120); }
    document.querySelectorAll('input,select,textarea').forEach(function (el) { el.addEventListener('input', go); el.addEventListener('change', go); });
    fn();
  }

  function val(id) { var el = document.getElementById(id); return el ? el.value : ''; }
  var LOAD = { N: 1, kN: 1000, kg: 9.80665, g: 0.00980665 };
  function steps(list) { document.getElementById('steps').innerHTML = list.map(function (s) { return s.charAt(0) === '=' ? '<div class="eq">' + esc(s.slice(1)) + '</div>' : '<p>' + s + '</p>'; }).join(''); }
  function fail(msg) {
    document.getElementById('kpis').innerHTML = '';
    document.getElementById('plot').innerHTML = '<p class="err">' + esc(msg) + '</p>';
    document.getElementById('table').innerHTML = '';
    document.getElementById('steps').innerHTML = '';
  }

  window.LS = { val: val, LOAD: LOAD, steps: steps, fail: fail, fmt: fmt, plain: plain, parseTable: parseTable, col: col, linfit: linfit, mean: mean, stdev: stdev, plot: plot, table: table, kpis: kpis, esc: esc, num: num, live: live, TOOLS: TOOLS, BASE: BASE, CONFIG: CONFIG };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', chrome); else chrome();
})();

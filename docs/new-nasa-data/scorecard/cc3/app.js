// Stage scorecard (xy card) -- view layer. Serves BOTH machines from one file: everything is read
// from scorecard-data.json (window.__SCORECARD_DATA__ when a bundler inlines it). This front end
// only RENDERS the honesty flags the data carries -- it never decides them, and it never hard-codes
// a number or a machine name. The measured series is the anchor; the model is scored against it.
let DATA = null;

function fmt(x, d) { if (x === null || x === undefined || Number.isNaN(x)) return '—'; return Number(x).toFixed(d === undefined ? 3 : d); }
function esc(s) {
  if (s === null || s === undefined) return '';
  return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}
function cssVar(name) { return getComputedStyle(document.documentElement).getPropertyValue(name).trim() || '#888'; }

// ---- theme toggle: SELECTED, not an automatic flip (dataviz palette.md) ----
(function initTheme() {
  const btn = document.getElementById('themeToggle');
  const root = document.documentElement;
  const saved = localStorage.getItem('xy-scorecard-theme');
  if (saved) root.setAttribute('data-theme', saved);
  btn.addEventListener('click', () => {
    const cur = root.getAttribute('data-theme');
    const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
    const curEffective = cur || (prefersDark ? 'dark' : 'light');
    const next = curEffective === 'dark' ? 'light' : 'dark';
    root.setAttribute('data-theme', next);
    localStorage.setItem('xy-scorecard-theme', next);
    redraw();
  });
})();

// ---------------------------------------------------------------- state
let selectedPanelKey = null;   // key into DATA.panels
let selectedRowIndex = 0;      // index into the selected panel's rows[]

function panel() { return DATA.panels[selectedPanelKey]; }
function panelKeys() { return Object.keys(DATA.panels); }
function panelLabel(key) { const p = DATA.panels[key]; return (p && p.label) || key.replace(/_/g, ' '); }

// Is this panel scored against a real measured band, or is the band diagnostic-only?
// If NO row is scoreable "yes", the band is a visual reference (never a pass/fail band).
function panelHasMeasuredBand(p) { return p.rows.some(r => r.scoreable === 'yes'); }

// ================================================================= header
function buildHeader() {
  document.getElementById('cardTitle').textContent = `${DATA.machine} stage scorecard`;
  document.title = `${DATA.machine} stage scorecard`;
  document.getElementById('topbarMeta').textContent = 'generated from: ' + (DATA.generated_from || 'n/a');
  const meta = [
    ['machine', DATA.machine],
    ['measurand', DATA.measurand],
    ['model', DATA.model],
    ['source', DATA.source],
  ];
  document.getElementById('headerMeta').innerHTML =
    meta.map(([k, v]) => `<dt>${esc(k)}</dt><dd>${esc(v)}</dd>`).join('');

  const L = DATA.legend || {};
  const items = [
    ['band', L.band],
    ['honesty', L.honesty],
  ].filter(([, v]) => v !== undefined && v !== null);
  document.getElementById('legendStrings').innerHTML = items.map(([k, v]) =>
    `<div class="ls-item"><span class="ls-key">${esc(k)}</span><span class="ls-val">${esc(v)}</span></div>`
  ).join('');
}

// ================================================================= tabs + verdict
function buildTabs() {
  const keys = panelKeys();
  const tabs = document.getElementById('panelTabs');
  if (keys.length < 2) { tabs.innerHTML = ''; return; }  // single panel -> no tab strip
  tabs.innerHTML = keys.map(key => {
    const p = DATA.panels[key];
    const sel = key === selectedPanelKey;
    return `<button type="button" class="tab" role="tab" data-key="${esc(key)}" aria-selected="${sel}">
      <span>${esc(panelLabel(key))}</span><span class="tab-sub">${p.rows.length} points</span></button>`;
  }).join('');
  tabs.querySelectorAll('.tab').forEach(btn => {
    btn.addEventListener('click', () => selectPanel(btn.dataset.key));
  });
}

// Choose the verdict accent from its own text -- honest to what the string says.
function verdictClass(v) {
  const t = String(v || '').toUpperCase();
  if (t.startsWith('FALSIFIED')) return 'is-falsified';
  if (t.startsWith('DIAGNOSTIC')) return 'is-diagnostic';
  return 'is-mixed';  // e.g. "N/M within band"
}
function renderVerdict() {
  const p = panel();
  const el = document.getElementById('verdict');
  el.className = 'verdict ' + verdictClass(p.verdict);
  el.innerHTML = `<span class="verdict-tag">Verdict</span>${esc(p.verdict)}`;
}

// ================================================================= main xy chart
function drawXY() {
  const p = panel();
  const wrap = document.getElementById('xyWrap');
  const rows = p.rows;
  const ax = p.axis || {};
  const measuredBand = panelHasMeasuredBand(p);

  document.getElementById('chartHeading').innerHTML =
    `${esc(DATA.ordinate_label)} vs ${esc(DATA.abscissa_label)}`;

  const nModel = rows.filter(r => r.y_model !== null && r.y_model !== undefined).length;
  const nWithin = rows.filter(r => r.within_band).length;
  document.getElementById('mainChartNote').innerHTML = measuredBand
    ? `Measured points (blue, the anchor) carry vertical &plusmn;band error bars. Model points (red rings) `
      + `are drawn where a model value exists. The connector shows &Delta;: <span style="color:var(--good)">green</span> `
      + `when the model lands inside the band, <span style="color:var(--critical)">red</span> when it falls outside. `
      + `<b>${nWithin}/${rows.length}</b> model points are within band.`
    : `Measured points (blue) are shown with a <b>faint dashed reference ribbon</b> &mdash; this band is `
      + `<b>NOT a measured uncertainty</b> and is never a pass/fail gate. Model points (red rings) over/under-shoot; `
      + `connectors are drawn neutral because this panel can only fail or be inconclusive, never pass.`;

  const W = 920, H = 400, M = { l: 66, r: 22, t: 20, b: 50 };

  // ---- data extent: honour axis{} but always enclose every drawn mark (incl. band + model) ----
  const measLo = Math.min(...rows.map(r => r.y_meas - (r.band || 0)));
  const measHi = Math.max(...rows.map(r => r.y_meas + (r.band || 0)));
  const modelVals = rows.filter(r => r.y_model !== null && r.y_model !== undefined).map(r => r.y_model);
  const xs = rows.map(r => r.x);
  const xLoData = Math.min(ax.x_min ?? Math.min(...xs), ...xs);
  const xHiData = Math.max(ax.x_max ?? Math.max(...xs), ...xs);
  const yLoData = Math.min(ax.y_min ?? measLo, measLo, ...(modelVals.length ? modelVals : [measLo]));
  const yHiData = Math.max(ax.y_max ?? measHi, measHi, ...(modelVals.length ? modelVals : [measHi]));
  const xPad = (xHiData - xLoData) * 0.06 || 0.5;
  const yPad = (yHiData - yLoData) * 0.08 || 0.05;
  const x0 = xLoData - xPad, x1 = xHiData + xPad, y0 = yLoData - yPad, y1 = yHiData + yPad;
  const sx = v => M.l + (v - x0) / (x1 - x0) * (W - M.l - M.r);
  const sy = v => H - M.b - (v - y0) / (y1 - y0) * (H - M.t - M.b);

  const measColor = cssVar('--series-1');
  const modelColor = cssVar('--series-8');
  const goodColor = cssVar('--good');
  const critColor = cssVar('--critical');

  let svg = `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(DATA.ordinate_label)} versus ${esc(DATA.abscissa_label)}">`;
  // gridlines + y labels
  const nY = 5;
  for (let i = 0; i <= nY; i++) {
    const yv = y0 + (y1 - y0) * i / nY;
    svg += `<line class="gridline" x1="${M.l}" x2="${W - M.r}" y1="${sy(yv).toFixed(1)}" y2="${sy(yv).toFixed(1)}" />`;
    svg += `<text class="axis-label" x="${M.l - 6}" y="${(sy(yv) + 3).toFixed(1)}" text-anchor="end">${yv.toFixed(2)}</text>`;
  }
  svg += `<line class="axisline" x1="${M.l}" x2="${W - M.r}" y1="${H - M.b}" y2="${H - M.b}" />`;
  svg += `<line class="axisline" x1="${M.l}" x2="${M.l}" y1="${M.t}" y2="${H - M.b}" />`;
  const nX = 6;
  for (let i = 0; i <= nX; i++) {
    const xv = x0 + (x1 - x0) * i / nX;
    svg += `<text class="axis-label" x="${sx(xv).toFixed(1)}" y="${H - M.b + 16}" text-anchor="middle">${xv.toFixed(2)}</text>`;
  }
  svg += `<text class="axis-title" x="${(M.l + W - M.r) / 2}" y="${H - 8}" text-anchor="middle">${esc(DATA.abscissa_label)}</text>`;
  svg += `<text class="axis-title" transform="translate(16 ${(M.t + H - M.b) / 2}) rotate(-90)" text-anchor="middle">${esc(DATA.ordinate_label)}</text>`;

  // ---- measured/model connecting lines, grouped by point label (same speed only) ----
  const groups = {};
  rows.forEach(r => { (groups[r.label] = groups[r.label] || []).push(r); });
  for (const key of Object.keys(groups)) {
    const g = groups[key].slice().sort((a, b) => a.x - b.x);
    if (g.length >= 2) {
      svg += `<polyline points="${g.map(r => `${sx(r.x).toFixed(1)},${sy(r.y_meas).toFixed(1)}`).join(' ')}" `
        + `fill="none" stroke="${measColor}" stroke-width="2" opacity="0.9" />`;
      const gm = g.filter(r => r.y_model !== null && r.y_model !== undefined);
      if (gm.length >= 2) {
        svg += `<polyline points="${gm.map(r => `${sx(r.x).toFixed(1)},${sy(r.y_model).toFixed(1)}`).join(' ')}" `
          + `fill="none" stroke="${modelColor}" stroke-width="2" stroke-dasharray="6 4" opacity="0.9" />`;
      }
    }
  }

  // ---- per-point marks: band ribbon/error bars, delta connector, then markers on top ----
  for (const r of rows) {
    const x = sx(r.x), b = r.band || 0;
    const hasModel = r.y_model !== null && r.y_model !== undefined;
    const yMeas = sy(r.y_meas), yTop = sy(r.y_meas + b), yBot = sy(r.y_meas - b);

    // band: a solid measured error bar when scoreable; a faint dashed reference tick otherwise
    if (measuredBand) {
      svg += `<line x1="${x}" x2="${x}" y1="${yTop.toFixed(1)}" y2="${yBot.toFixed(1)}" stroke="${measColor}" stroke-width="1.6" />`;
      svg += `<line x1="${x - 5}" x2="${x + 5}" y1="${yTop.toFixed(1)}" y2="${yTop.toFixed(1)}" stroke="${measColor}" stroke-width="1.6" />`;
      svg += `<line x1="${x - 5}" x2="${x + 5}" y1="${yBot.toFixed(1)}" y2="${yBot.toFixed(1)}" stroke="${measColor}" stroke-width="1.6" />`;
    } else {
      svg += `<line x1="${x}" x2="${x}" y1="${yTop.toFixed(1)}" y2="${yBot.toFixed(1)}" stroke="${measColor}" stroke-width="1.2" `
        + `stroke-dasharray="2 3" opacity="0.5" />`;
    }

    // delta connector measured->model. Coloured by within_band ONLY when the band is real.
    if (hasModel) {
      const yModel = sy(r.y_model);
      const cc = !measuredBand ? cssVar('--text-muted') : (r.within_band ? goodColor : critColor);
      svg += `<line x1="${x}" x2="${x}" y1="${yMeas.toFixed(1)}" y2="${yModel.toFixed(1)}" stroke="${cc}" `
        + `stroke-width="2" opacity="0.75" />`;
    }
  }

  // selection ring under the selected measured marker
  const selRow = rows[selectedRowIndex];
  if (selRow) {
    svg += `<circle cx="${sx(selRow.x).toFixed(1)}" cy="${sy(selRow.y_meas).toFixed(1)}" r="9" fill="none" `
      + `stroke="${cssVar('--text-primary')}" stroke-width="2" />`;
  }

  // measured markers (filled dots -- the anchor) and model markers (open rings -- distinct shape too)
  for (const r of rows) {
    const x = sx(r.x);
    svg += `<circle class="pt" cx="${x}" cy="${sy(r.y_meas).toFixed(1)}" r="5.5" fill="${measColor}" `
      + `stroke="var(--surface-1)" stroke-width="1.5" data-idx="${r.__idx}" data-series="meas" />`;
  }
  for (const r of rows) {
    if (r.y_model === null || r.y_model === undefined) continue;
    const offColor = !measuredBand ? modelColor : (r.within_band ? modelColor : critColor);
    svg += `<circle class="pt" cx="${sx(r.x).toFixed(1)}" cy="${sy(r.y_model).toFixed(1)}" r="5.5" fill="none" `
      + `stroke="${offColor}" stroke-width="2.4" data-idx="${r.__idx}" data-series="model" />`;
  }
  svg += `</svg>`;
  wrap.innerHTML = svg;

  // legend -- identity is never colour-alone (shape + label)
  let legend =
    `<div class="item"><span class="dot" style="background:${measColor}"></span>measured ${esc(DATA.measurand)} (record)</div>`
    + (measuredBand
        ? `<div class="item"><span class="band" style="background:${measColor}"></span>&plusmn;band (measured uncertainty)</div>`
        : `<div class="item" style="color:${measColor}"><span class="refband"></span>&plusmn;band &mdash; reference only, NOT a measured uncertainty</div>`)
    + `<div class="item"><span class="ring" style="color:${modelColor}"></span>${esc(DATA.model)}</div>`;
  legend += measuredBand
    ? `<div class="item"><span class="connect-on"></span>&Delta; within band</div>`
      + `<div class="item"><span class="connect-off"></span>&Delta; outside band</div>`
    : `<div class="item"><span class="line" style="color:var(--text-muted)"></span>&Delta; (diagnostic, no pass/fail)</div>`;
  document.getElementById('xyLegend').innerHTML = legend;

  wireChartHover(wrap, 'xyTooltip', (el) => {
    const r = rows[Number(el.dataset.idx)];
    if (el.dataset.series === 'meas') {
      return `${esc(r.label)} · x = ${fmt(r.x)}<br>`
        + `y meas = ${fmt(r.y_meas)} ± ${fmt(r.band)}`
        + (panelHasMeasuredBand(p) ? '' : ' <i>(reference band)</i>');
    }
    return `${esc(r.label)} · x = ${fmt(r.x)}<br>y model = ${fmt(r.y_model)}`
      + `<br>Δ = ${fmt(r.delta)} · k = ${fmt(r.k, 2)}`
      + `<br>within band: ${r.within_band ? 'yes' : 'no'} · scoreable: ${esc(r.scoreable)}`;
  }, (el) => selectRow(Number(el.dataset.idx)));
}

// ================================================================= row table
function buildTable() {
  const p = panel();
  document.getElementById('thX').textContent = DATA.abscissa_label || 'x';
  document.getElementById('tableNote').innerHTML =
    `One row per point. A non-converged point shows the actual solver exception, never a blank; `
    + `<b>y model = —</b> means no model value. <b>k = |&Delta;| / band</b>; &Delta; = y meas &minus; y model. `
    + `Click a row to highlight its point on the chart.`;

  const tbody = document.getElementById('rowTbody');
  tbody.innerHTML = p.rows.map((r, i) => {
    const statusBadge = r.status === 'converged'
      ? `<span class="badge badge-converged">converged</span>`
      : `<span class="badge badge-error">${esc(r.status)}</span>`;

    const scoreBadge = r.scoreable === 'yes'
      ? `<span class="badge badge-scoreable">scoreable</span>`
      : (r.scoreable === 'no_band'
          ? `<span class="badge badge-noband">no band</span>`
          : `<span class="badge badge-nomodel">${esc((r.scoreable || 'no model').replace(/_/g, ' '))}</span>`);

    // within band: only a pass/fail colour when the band is a real measured one.
    let within;
    if (r.scoreable !== 'yes') {
      within = `<span class="within-na">${r.within_band ? 'yes' : 'no'} (n/a)</span>`;
    } else if (r.within_band === null || r.within_band === undefined) {
      within = `<span class="muted">—</span>`;
    } else {
      within = r.within_band ? `<span class="within-yes">yes</span>` : `<span class="within-no">no</span>`;
    }

    // why / error: never blank on a failure -- surface the solver exception instead.
    let why = esc(r.why || '');
    if (r.status !== 'converged' && r.error) why = `<span class="err">${esc(r.error)}</span>`;
    else if (r.error) why += ` <span class="err">${esc(r.error)}</span>`;

    const yModel = (r.y_model === null || r.y_model === undefined) ? `<span class="muted">—</span>` : fmt(r.y_model);
    const sel = i === selectedRowIndex ? ' row-selected' : '';
    return `<tr class="${sel}" data-idx="${i}">`
      + `<td class="num">${fmt(r.x)}</td>`
      + `<td>${esc(r.label)}</td>`
      + `<td class="num">${fmt(r.y_meas)} ± ${fmt(r.band)}</td>`
      + `<td class="num">${yModel}</td>`
      + `<td class="num">${fmt(r.delta)}</td>`
      + `<td class="num">${fmt(r.k, 2)}</td>`
      + `<td>${statusBadge}</td>`
      + `<td>${within}</td>`
      + `<td>${scoreBadge}</td>`
      + `<td class="why">${why}</td>`
      + `</tr>`;
  }).join('');
  tbody.querySelectorAll('tr').forEach(tr => {
    tr.addEventListener('click', () => selectRow(Number(tr.dataset.idx)));
  });
}

function highlightTableRow() {
  document.querySelectorAll('#rowTable tr.row-selected').forEach(tr => tr.classList.remove('row-selected'));
  const tr = document.querySelector(`#rowTable tr[data-idx="${selectedRowIndex}"]`);
  if (tr) tr.classList.add('row-selected');
}

// ================================================================= shared hover wiring
function wireChartHover(wrap, tooltipId, htmlFn, clickFn) {
  const tip = document.getElementById(tooltipId);
  wrap.querySelectorAll('.pt').forEach(el => {
    el.addEventListener('mouseenter', () => { tip.style.display = 'block'; tip.innerHTML = htmlFn(el); });
    el.addEventListener('mousemove', (e) => {
      const rect = wrap.getBoundingClientRect();
      let left = e.clientX - rect.left + 14;
      if (left > rect.width - 210) left = e.clientX - rect.left - 210;
      tip.style.left = Math.max(0, left) + 'px';
      tip.style.top = (e.clientY - rect.top + 12) + 'px';
    });
    el.addEventListener('mouseleave', () => { tip.style.display = 'none'; });
    if (clickFn) el.addEventListener('click', () => clickFn(el));
  });
}

// ================================================================= selection + redraw
function selectPanel(key) {
  if (!DATA.panels[key]) return;
  selectedPanelKey = key;
  selectedRowIndex = 0;
  document.querySelectorAll('#panelTabs .tab').forEach(btn => {
    btn.setAttribute('aria-selected', String(btn.dataset.key === key));
  });
  renderVerdict();
  buildTable();
  drawXY();
}

function selectRow(i) {
  selectedRowIndex = i;
  highlightTableRow();
  drawXY();
}

function redraw() { drawXY(); }

// ================================================================= bootstrap
async function main() {
  try {
    DATA = window.__SCORECARD_DATA__ || await (await fetch('scorecard-data.json')).json();
  } catch (e) {
    document.body.innerHTML = `<div class="page"><div class="panel">
      <h2>Could not load the scorecard data</h2>
      <p class="mono" style="color:var(--critical);">${esc(e.message)}</p>
      <p>Serve this directory (e.g. <code>python3 -m http.server</code>) so app.js can fetch
      <code>scorecard-data.json</code>.</p></div></div>`;
    return;
  }
  // tag each row with its index so chart marks can point back into rows[]
  for (const key of Object.keys(DATA.panels)) {
    DATA.panels[key].rows.forEach((r, i) => { r.__idx = i; });
  }
  selectedPanelKey = panelKeys()[0];
  buildHeader();
  buildTabs();
  renderVerdict();
  buildTable();
  drawXY();
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', main);
} else {
  main();
}

// MIT/Deniz vaned-diffuser component scorecard -- view layer.
// Loaded from scorecard-data.json (served) OR from an inlined global (a bundler sets
// window.__SCORECARD_DATA__). Either way this front end only RENDERS the honesty flags the data
// carries -- it never decides them, and it never hard-codes a number: every figure comes from DATA.
let DATA = null;

function fmt(x, d) { if (x === null || x === undefined || Number.isNaN(x)) return '—'; return Number(x).toFixed(d === undefined ? 3 : d); }
function esc(s) {
  if (s === null || s === undefined) return '';
  return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}
function svgEsc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
function cssVar(name) { return getComputedStyle(document.documentElement).getPropertyValue(name).trim() || '#888'; }

// ---- theme toggle: SELECTED, not an automatic flip (dataviz palette.md) ----
(function initTheme() {
  const btn = document.getElementById('themeToggle');
  const root = document.documentElement;
  const saved = localStorage.getItem('mit-scorecard-theme');
  if (saved) root.setAttribute('data-theme', saved);
  btn.addEventListener('click', () => {
    const cur = root.getAttribute('data-theme');
    const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
    const curEffective = cur || (prefersDark ? 'dark' : 'light');
    const next = curEffective === 'dark' ? 'light' : 'dark';
    root.setAttribute('data-theme', next);
    localStorage.setItem('mit-scorecard-theme', next);
    redraw();
  });
})();

// ---------------------------------------------------------------- state
let selectedDiffuserKey = null;   // 'straight_channel' | 'discrete_passage'
let selectedRowIndex = 0;         // index into the selected diffuser's rows[]

function diffuser() { return DATA.diffusers[selectedDiffuserKey]; }

// deterministic tab order: straight_channel first, then discrete_passage, then anything else
function diffuserOrder() {
  const preferred = ['straight_channel', 'discrete_passage'];
  const keys = Object.keys(DATA.diffusers);
  return preferred.filter(k => keys.includes(k)).concat(keys.filter(k => !preferred.includes(k)));
}
function diffuserLabel(key) { return key.replace(/_/g, ' '); }

// ================================================================= header
function buildHeader() {
  document.getElementById('topbarMeta').textContent = 'generated from: ' + (DATA.generated_from || 'n/a');
  const meta = [
    ['machine', DATA.machine],
    ['kind', DATA.kind],
    ['measurand', DATA.measurand],
    ['source', DATA.source],
    ['model', DATA.model],
    ['α convention', DATA.alpha_convention],
  ];
  document.getElementById('headerMeta').innerHTML =
    meta.map(([k, v]) => `<dt>${esc(k)}</dt><dd>${esc(v)}</dd>`).join('');

  const L = DATA.legend || {};
  const items = [
    ['band', L.band],
    ['reference Mach', L.reference_mach],
    ['cannot', L.cannot],
    ['honesty', L.honesty],
  ].filter(([, v]) => v !== undefined && v !== null);
  document.getElementById('legendStrings').innerHTML = items.map(([k, v]) =>
    `<div class="ls-item"><span class="ls-key">${esc(k)}</span><span class="ls-val">${esc(v)}</span></div>`
  ).join('');
}

// ================================================================= tabs + verdict + geometry
function buildTabs() {
  const tabs = document.getElementById('diffuserTabs');
  tabs.innerHTML = diffuserOrder().map(key => {
    const d = DATA.diffusers[key];
    const sel = key === selectedDiffuserKey;
    const sub = `${d.summary.n_scored} rows · ref M ${fmt(d.summary.reference_mach, 2)}`;
    return `<button type="button" class="tab" role="tab" data-key="${esc(key)}" aria-selected="${sel}">
      <span>${esc(diffuserLabel(key))}</span><span class="tab-sub">${esc(sub)}</span></button>`;
  }).join('');
  tabs.querySelectorAll('.tab').forEach(btn => {
    btn.addEventListener('click', () => selectDiffuser(btn.dataset.key));
  });
}

function renderVerdict() {
  const d = diffuser();
  document.getElementById('verdict').innerHTML =
    `<span class="verdict-tag">Verdict</span>${esc(d.verdict)}`;
}

function renderGeom() {
  const g = diffuser().geometry || {};
  const order = ['r3', 'r4', 'b', 'n_vanes', 'n_splitters', 'beta_le_deg', 'beta_te_deg', 'throat_area', 'chord', 'blockage'];
  const keys = order.filter(k => k in g).concat(Object.keys(g).filter(k => !order.includes(k)));
  document.getElementById('geomStrip').innerHTML = 'geometry: ' + keys.map(k => {
    const v = g[k];
    const txt = typeof v === 'number' ? (Number.isInteger(v) ? v : v.toPrecision(4)) : v;
    return `<span><b>${esc(k)}</b> ${esc(txt)}</span>`;
  }).join('');
}

// ================================================================= Cp vs alpha chart
function drawCpAlpha() {
  const d = diffuser();
  const wrap = document.getElementById('cpAlphaWrap');
  const rows = d.rows;
  const ax = d.axis;

  document.getElementById('mainChartNote').innerHTML =
    `Measured curve (blue) is the record: markers with &plusmn;Cp_band error bars and a shaded band ribbon. `
    + `D0 model (red) is scored at reference inlet Mach <b>${fmt(d.summary.reference_mach, 2)}</b> `
    + `(only converged points plotted). ${d.summary.n_within_band}/${d.summary.n_scored} model points fall within the measured band.`;

  const W = 900, H = 340, M = { l: 58, r: 20, t: 18, b: 46 };
  // x from alpha axis; pad. y spans measured band and model together.
  const measLo = Math.min(...rows.map(r => r.cp_meas - (r.cp_band || 0)));
  const measHi = Math.max(...rows.map(r => r.cp_meas + (r.cp_band || 0)));
  const modelVals = rows.filter(r => r.status === 'converged' && r.cp_model !== null && r.cp_model !== undefined).map(r => r.cp_model);
  const yLoData = Math.min(measLo, ax.cp_min, ...(modelVals.length ? modelVals : [measLo]));
  const yHiData = Math.max(measHi, ax.cp_max, ...(modelVals.length ? modelVals : [measHi]));
  const alphaCrit = (d.stall || []).map(s => [s.alpha_crit_meas_deg, s.band_deg || 0]);
  const xLoData = Math.min(ax.alpha_min, ...rows.map(r => r.alpha_deg), ...alphaCrit.map(s => s[0] - s[1]));
  const xHiData = Math.max(ax.alpha_max, ...rows.map(r => r.alpha_deg), ...alphaCrit.map(s => s[0] + s[1]));
  const xPad = (xHiData - xLoData) * 0.06 || 0.5;
  const yPad = (yHiData - yLoData) * 0.10 || 0.05;
  const x0 = xLoData - xPad, x1 = xHiData + xPad, y0 = yLoData - yPad, y1 = yHiData + yPad;
  const sx = v => M.l + (v - x0) / (x1 - x0) * (W - M.l - M.r);
  const sy = v => H - M.b - (v - y0) / (y1 - y0) * (H - M.t - M.b);

  const measColor = cssVar('--series-1');
  const modelColor = cssVar('--series-8');
  const stallColor = cssVar('--text-primary');

  let svg = `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="Cp versus inlet angle for ${esc(selectedDiffuserKey)}">`;
  // gridlines + y axis labels
  const nY = 5;
  for (let i = 0; i <= nY; i++) {
    const yv = y0 + (y1 - y0) * i / nY;
    svg += `<line class="gridline" x1="${M.l}" x2="${W - M.r}" y1="${sy(yv)}" y2="${sy(yv)}" />`;
    svg += `<text class="axis-label" x="${M.l - 6}" y="${sy(yv) + 3}" text-anchor="end">${yv.toFixed(2)}</text>`;
  }
  svg += `<line class="axisline" x1="${M.l}" x2="${W - M.r}" y1="${H - M.b}" y2="${H - M.b}" />`;
  svg += `<line class="axisline" x1="${M.l}" x2="${M.l}" y1="${M.t}" y2="${H - M.b}" />`;
  const nX = 6;
  for (let i = 0; i <= nX; i++) {
    const xv = x0 + (x1 - x0) * i / nX;
    svg += `<text class="axis-label" x="${sx(xv)}" y="${H - M.b + 16}" text-anchor="middle">${xv.toFixed(1)}</text>`;
  }
  svg += `<text class="axis-title" x="${(M.l + W - M.r) / 2}" y="${H - 6}" text-anchor="middle">momentum-averaged inlet angle α, deg (from radial)</text>`;
  svg += `<text class="axis-title" transform="translate(14 ${(M.t + H - M.b) / 2}) rotate(-90)" text-anchor="middle">pressure-recovery Cp</text>`;

  // alpha_crit stall lines (vertical) with +-band shading
  for (const [ac, bw] of alphaCrit) {
    if (bw > 0) {
      svg += `<rect x="${sx(ac - bw)}" y="${M.t}" width="${sx(ac + bw) - sx(ac - bw)}" height="${H - M.b - M.t}" `
        + `fill="${stallColor}" fill-opacity="0.06" />`;
    }
    svg += `<line x1="${sx(ac)}" x2="${sx(ac)}" y1="${M.t}" y2="${H - M.b}" stroke="${stallColor}" stroke-width="1.6" stroke-dasharray="5 4" />`;
    svg += `<text class="axis-label" x="${sx(ac) + 4}" y="${M.t + 11}" text-anchor="start" fill="${stallColor}">`
      + `α_crit ${ac.toFixed(1)}° ±${bw.toFixed(1)}</text>`;
  }

  // measured band ribbon (record) -- polygon through upper then lower edge
  const ordered = rows.slice().sort((a, b) => a.alpha_deg - b.alpha_deg);
  const upper = ordered.map(r => `${sx(r.alpha_deg).toFixed(1)},${sy(r.cp_meas + (r.cp_band || 0)).toFixed(1)}`);
  const lower = ordered.slice().reverse().map(r => `${sx(r.alpha_deg).toFixed(1)},${sy(r.cp_meas - (r.cp_band || 0)).toFixed(1)}`);
  svg += `<polygon points="${upper.concat(lower).join(' ')}" fill="${measColor}" fill-opacity="0.13" stroke="none" />`;
  // measured center line
  svg += `<polyline points="${ordered.map(r => `${sx(r.alpha_deg).toFixed(1)},${sy(r.cp_meas).toFixed(1)}`).join(' ')}" `
    + `fill="none" stroke="${measColor}" stroke-width="2" />`;

  // model connecting line (converged points only, in alpha order)
  const modelOrdered = ordered.filter(r => r.status === 'converged' && r.cp_model !== null && r.cp_model !== undefined);
  if (modelOrdered.length >= 2) {
    svg += `<polyline points="${modelOrdered.map(r => `${sx(r.alpha_deg).toFixed(1)},${sy(r.cp_model).toFixed(1)}`).join(' ')}" `
      + `fill="none" stroke="${modelColor}" stroke-width="2" stroke-dasharray="6 4" />`;
  }

  // measured error bars + markers
  for (const r of ordered) {
    const x = sx(r.alpha_deg), b = r.cp_band || 0;
    const yTop = sy(r.cp_meas + b), yBot = sy(r.cp_meas - b);
    svg += `<line x1="${x}" x2="${x}" y1="${yTop}" y2="${yBot}" stroke="${measColor}" stroke-width="1.4" />`;
    svg += `<line x1="${x - 4}" x2="${x + 4}" y1="${yTop}" y2="${yTop}" stroke="${measColor}" stroke-width="1.4" />`;
    svg += `<line x1="${x - 4}" x2="${x + 4}" y1="${yBot}" y2="${yBot}" stroke="${measColor}" stroke-width="1.4" />`;
    const selRing = r.__idx === selectedRowIndex ? `<circle cx="${x}" cy="${sy(r.cp_meas)}" r="8" fill="none" stroke="${cssVar('--text-primary')}" stroke-width="2" />` : '';
    svg += selRing;
    svg += `<circle class="pt" cx="${x}" cy="${sy(r.cp_meas)}" r="5" fill="${measColor}" stroke="var(--surface-1)" stroke-width="1.5" `
      + `data-idx="${r.__idx}" data-series="meas" />`;
  }
  // model markers (converged only)
  for (const r of ordered) {
    if (r.status !== 'converged' || r.cp_model === null || r.cp_model === undefined) continue;
    const x = sx(r.alpha_deg), y = sy(r.cp_model);
    svg += `<circle class="pt" cx="${x}" cy="${y}" r="5" fill="none" stroke="${modelColor}" stroke-width="2.2" `
      + `data-idx="${r.__idx}" data-series="model" />`;
  }
  svg += `</svg>`;
  wrap.innerHTML = svg;

  // legend
  document.getElementById('cpAlphaLegend').innerHTML =
    `<div class="item"><span class="dot" style="background:${measColor}"></span>measured Cp (record) ± band</div>`
    + `<div class="item"><span class="band" style="background:color-mix(in oklab, ${measColor} 22%, transparent)"></span>digitized band ribbon</div>`
    + `<div class="item"><span class="ring" style="color:${modelColor}"></span>D0 model (converged, ref M ${fmt(d.summary.reference_mach, 2)})</div>`
    + `<div class="item"><span class="vline" style="color:${stallColor}"></span>α_crit rotating-stall onset ±band</div>`;

  wireChartHover(wrap, 'cpAlphaTooltip', (el) => {
    const r = rows[Number(el.dataset.idx)];
    const series = el.dataset.series;
    if (series === 'meas') {
      return `α = ${fmt(r.alpha_deg, 1)}° · ${esc(r.source_fig || '')}<br>`
        + `Cp meas = ${fmt(r.cp_meas)} ± ${fmt(r.cp_band)}`;
    }
    return `α = ${fmt(r.alpha_deg, 1)}°<br>Cp D0 = ${fmt(r.cp_model)} · Δ = ${fmt(r.delta)} · k = ${fmt(r.k, 2)}`
      + `<br>within band: ${r.within_band ? 'yes' : 'no'}`;
  }, (el) => selectRow(Number(el.dataset.idx)));
}

// ================================================================= choke / collapse sweep
function drawSweep() {
  const d = diffuser();
  const row = d.rows[selectedRowIndex];
  const wrap = document.getElementById('sweepWrap');
  const sweep = row.sweep || [];

  document.getElementById('collapseBanner').innerHTML =
    `The direct test of "Cp collapses independent of Mach": MIT is flat (Mach-collapsed), D0 chokes. `
    + `<b>D0 first chokes at inlet Mach ${fmt(d.summary.choke_onset_min_mach, 2)}</b> (min over rows) while `
    + `<b>MIT runs to Mach ${fmt(d.summary.mit_mach_ceiling, 2)}</b>. `
    + `Selected row α = ${fmt(row.alpha_deg, 1)}°`
    + (row.choke_onset_mach !== null && row.choke_onset_mach !== undefined
        ? ` chokes at inlet Mach ${fmt(row.choke_onset_mach, 2)}.`
        : ` does not choke within the swept range.`);

  const conv = sweep.filter(s => s.status === 'converged' && s.cp_model !== null && s.cp_model !== undefined);
  const bad = sweep.filter(s => !(s.status === 'converged' && s.cp_model !== null && s.cp_model !== undefined));
  document.getElementById('sweepNote').innerHTML =
    `${conv.length} converged / ${sweep.length} swept Mach points. Non-converged points are drawn as marked gaps `
    + `(<span class="xmark" style="color:var(--critical)">✕</span> on the baseline, hover for the exception) &mdash; never dropped silently. `
    + `The flat blue line is the measured Cp = ${fmt(row.cp_meas)} ± ${fmt(row.cp_band)} (MIT is Mach-collapsed).`;

  const W = 900, H = 340, M = { l: 58, r: 20, t: 18, b: 46 };
  const maches = sweep.map(s => s.mach);
  const xMin = Math.min(...maches, d.summary.reference_mach, d.summary.mit_mach_ceiling);
  const xMax = Math.max(...maches, d.summary.reference_mach, d.summary.mit_mach_ceiling);
  const cpVals = conv.map(s => s.cp_model);
  const yLo = Math.min(row.cp_meas - (row.cp_band || 0), ...(cpVals.length ? cpVals : [row.cp_meas]));
  const yHi = Math.max(row.cp_meas + (row.cp_band || 0), ...(cpVals.length ? cpVals : [row.cp_meas]));
  const xPad = (xMax - xMin) * 0.05 || 0.1;
  const yPad = (yHi - yLo) * 0.12 || 0.05;
  const x0 = xMin - xPad, x1 = xMax + xPad, y0 = yLo - yPad, y1 = yHi + yPad;
  const sx = v => M.l + (v - x0) / (x1 - x0) * (W - M.l - M.r);
  const sy = v => H - M.b - (v - y0) / (y1 - y0) * (H - M.t - M.b);

  const measColor = cssVar('--series-1');
  const modelColor = cssVar('--series-8');
  const critColor = cssVar('--critical');
  const ceilColor = cssVar('--text-primary');

  let svg = `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="D0 Cp versus inlet Mach for selected row">`;
  const nY = 5;
  for (let i = 0; i <= nY; i++) {
    const yv = y0 + (y1 - y0) * i / nY;
    svg += `<line class="gridline" x1="${M.l}" x2="${W - M.r}" y1="${sy(yv)}" y2="${sy(yv)}" />`;
    svg += `<text class="axis-label" x="${M.l - 6}" y="${sy(yv) + 3}" text-anchor="end">${yv.toFixed(2)}</text>`;
  }
  svg += `<line class="axisline" x1="${M.l}" x2="${W - M.r}" y1="${H - M.b}" y2="${H - M.b}" />`;
  svg += `<line class="axisline" x1="${M.l}" x2="${M.l}" y1="${M.t}" y2="${H - M.b}" />`;
  const nX = 6;
  for (let i = 0; i <= nX; i++) {
    const xv = x0 + (x1 - x0) * i / nX;
    svg += `<text class="axis-label" x="${sx(xv)}" y="${H - M.b + 16}" text-anchor="middle">${xv.toFixed(2)}</text>`;
  }
  svg += `<text class="axis-title" x="${(M.l + W - M.r) / 2}" y="${H - 6}" text-anchor="middle">inlet Mach</text>`;
  svg += `<text class="axis-title" transform="translate(14 ${(M.t + H - M.b) / 2}) rotate(-90)" text-anchor="middle">D0 pressure-recovery Cp</text>`;

  // measured flat band + line (MIT is Mach-collapsed => horizontal)
  const bTop = sy(row.cp_meas + (row.cp_band || 0)), bBot = sy(row.cp_meas - (row.cp_band || 0));
  svg += `<rect x="${M.l}" y="${bTop}" width="${W - M.r - M.l}" height="${bBot - bTop}" fill="${measColor}" fill-opacity="0.13" />`;
  svg += `<line x1="${M.l}" x2="${W - M.r}" y1="${sy(row.cp_meas)}" y2="${sy(row.cp_meas)}" stroke="${measColor}" stroke-width="2" />`;

  // reference-Mach marker (where the scalar residual is scored)
  const refM = d.summary.reference_mach;
  svg += `<line x1="${sx(refM)}" x2="${sx(refM)}" y1="${M.t}" y2="${H - M.b}" stroke="${cssVar('--text-muted')}" stroke-width="1.2" stroke-dasharray="2 3" />`;
  svg += `<text class="axis-label" x="${sx(refM) + 3}" y="${M.t + 10}" text-anchor="start">ref M ${refM.toFixed(2)}</text>`;
  // MIT ceiling marker
  const ceil = d.summary.mit_mach_ceiling;
  svg += `<line x1="${sx(ceil)}" x2="${sx(ceil)}" y1="${M.t}" y2="${H - M.b}" stroke="${ceilColor}" stroke-width="1.4" stroke-dasharray="5 4" />`;
  svg += `<text class="axis-label" x="${sx(ceil) - 3}" y="${M.t + 10}" text-anchor="end" fill="${ceilColor}">MIT ceiling ${ceil.toFixed(2)}</text>`;

  // model connecting line across converged points (in Mach order)
  const convOrdered = conv.slice().sort((a, b) => a.mach - b.mach);
  if (convOrdered.length >= 2) {
    svg += `<polyline points="${convOrdered.map(s => `${sx(s.mach).toFixed(1)},${sy(s.cp_model).toFixed(1)}`).join(' ')}" `
      + `fill="none" stroke="${modelColor}" stroke-width="2" />`;
  }
  // converged model points
  for (const s of conv) {
    svg += `<circle class="pt" cx="${sx(s.mach)}" cy="${sy(s.cp_model)}" r="5" fill="${modelColor}" stroke="var(--surface-1)" stroke-width="1.4" `
      + `data-mach="${s.mach}" data-kind="conv" />`;
  }
  // non-converged points: marked gap on the baseline (X), tooltip carries the exception
  const baseY = H - M.b;
  for (const s of bad) {
    const x = sx(s.mach);
    svg += `<line x1="${x}" x2="${x}" y1="${M.t}" y2="${baseY}" stroke="${critColor}" stroke-width="1" stroke-dasharray="2 4" opacity="0.5" />`;
    svg += `<text class="pt" x="${x}" y="${baseY - 4}" text-anchor="middle" fill="${critColor}" font-size="14" font-weight="800" `
      + `data-mach="${s.mach}" data-kind="bad" style="cursor:help">✕</text>`;
  }
  svg += `</svg>`;
  wrap.innerHTML = svg;

  document.getElementById('sweepLegend').innerHTML =
    `<div class="item"><span class="line" style="color:${measColor}"></span>MIT measured Cp (flat, Mach-collapsed) ± band</div>`
    + `<div class="item"><span class="dot" style="background:${modelColor}"></span>D0 Cp (converged)</div>`
    + `<div class="item"><span class="xmark">✕</span>D0 non-converged (choked/error) &mdash; marked gap</div>`
    + `<div class="item"><span class="vline" style="color:${ceilColor}"></span>MIT Mach ceiling</div>`;

  wireChartHover(wrap, 'sweepTooltip', (el) => {
    const mach = Number(el.dataset.mach);
    const s = sweep.find(z => z.mach === mach);
    if (el.dataset.kind === 'conv') {
      return `inlet Mach ${mach.toFixed(2)}<br>D0 Cp = ${fmt(s.cp_model)} · status ${esc(s.status)}`;
    }
    return `inlet Mach ${mach.toFixed(2)} · status <b>${esc(s.status)}</b><br>`
      + `<span style="color:var(--critical)">${esc(s.error || 'no model')}</span>`;
  });
}

// ================================================================= row table
function buildTable() {
  const d = diffuser();
  const tbody = document.getElementById('rowTbody');
  tbody.innerHTML = d.rows.map((r, i) => {
    const statusBadge = r.status === 'converged'
      ? `<span class="badge badge-converged">converged</span>`
      : `<span class="badge badge-${r.status === 'choked' ? 'choked' : 'error'}">${esc(r.status)}</span>`;
    const within = r.within_band === null || r.within_band === undefined
      ? `<span class="muted">—</span>`
      : (r.within_band ? `<span class="within-yes">yes</span>` : `<span class="within-no">no</span>`);
    // "why / error": show the row's why; if the row itself failed, surface its error string instead of a blank.
    let why = esc(r.why || '');
    if (r.status !== 'converged' && r.error) why = `<span class="err">${esc(r.error)}</span>`;
    else if (r.error) why += ` <span class="err">${esc(r.error)}</span>`;
    const cpModel = (r.cp_model === null || r.cp_model === undefined)
      ? `<span class="muted">—</span>` : fmt(r.cp_model);
    const chokeOnset = (r.choke_onset_mach === null || r.choke_onset_mach === undefined)
      ? `<span class="muted">none</span>` : fmt(r.choke_onset_mach, 2);
    const sel = i === selectedRowIndex ? ' row-selected' : '';
    return `<tr class="${sel}" data-idx="${i}">`
      + `<td class="num">${fmt(r.alpha_deg, 1)}</td>`
      + `<td class="num">${fmt(r.cp_meas)} ± ${fmt(r.cp_band)}</td>`
      + `<td class="num">${cpModel}</td>`
      + `<td class="num">${fmt(r.delta)}</td>`
      + `<td class="num">${fmt(r.k, 2)}</td>`
      + `<td>${statusBadge}</td>`
      + `<td>${within}</td>`
      + `<td class="num">${chokeOnset}</td>`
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
      if (left > rect.width - 200) left = e.clientX - rect.left - 200;
      tip.style.left = Math.max(0, left) + 'px';
      tip.style.top = (e.clientY - rect.top + 12) + 'px';
    });
    el.addEventListener('mouseleave', () => { tip.style.display = 'none'; });
    if (clickFn) el.addEventListener('click', () => clickFn(el));
  });
}

// ================================================================= selection + redraw
function selectDiffuser(key) {
  if (!DATA.diffusers[key]) return;
  selectedDiffuserKey = key;
  selectedRowIndex = 0;
  document.querySelectorAll('#diffuserTabs .tab').forEach(btn => {
    btn.setAttribute('aria-selected', String(btn.dataset.key === key));
  });
  renderVerdict();
  renderGeom();
  buildTable();
  redraw();
}

function selectRow(i) {
  selectedRowIndex = i;
  highlightTableRow();
  drawCpAlpha();  // redraw so the selected measured point gets its ring
  drawSweep();
}

function redraw() {
  drawCpAlpha();
  drawSweep();
}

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
  for (const key of Object.keys(DATA.diffusers)) {
    DATA.diffusers[key].rows.forEach((r, i) => { r.__idx = i; });
  }
  selectedDiffuserKey = diffuserOrder()[0];
  buildHeader();
  buildTabs();
  renderVerdict();
  renderGeom();
  buildTable();
  redraw();
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', main);
} else {
  main();
}

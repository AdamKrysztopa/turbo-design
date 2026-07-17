// The whole view-model. Loaded from scorecard-data.json (dev, served) OR from an inlined global
// (the self-contained bundle sets window.__SCORECARD_DATA__). Either way, this front end only
// RENDERS the honesty flags the data carries -- it never decides them. See scorecard_data.py.
let DATA = null;

async function loadData() {
  if (window.__SCORECARD_DATA__) return window.__SCORECARD_DATA__;
  const resp = await fetch('scorecard-data.json');
  if (!resp.ok) throw new Error(`could not load scorecard-data.json: ${resp.status}`);
  return resp.json();
}

function fmt(x, d) { if (x === null || x === undefined) return '-'; return Number(x).toFixed(d === undefined ? 3 : d); }
function fpct(x, d) { if (x === null || x === undefined) return '-'; return (x >= 0 ? '+' : '') + Number(x).toFixed(d===undefined?2:d) + '%'; }

// ---- theme toggle: SELECTED, not an automatic flip (dataviz palette.md) ----
(function initTheme() {
  const btn = document.getElementById('themeToggle');
  const root = document.documentElement;
  const saved = localStorage.getItem('scorecard-theme');
  if (saved) root.setAttribute('data-theme', saved);
  btn.addEventListener('click', () => {
    const cur = root.getAttribute('data-theme');
    const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
    const curEffective = cur || (prefersDark ? 'dark' : 'light');
    const next = curEffective === 'dark' ? 'light' : 'dark';
    root.setAttribute('data-theme', next);
    localStorage.setItem('scorecard-theme', next);
  });
})();

function cssVar(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim() || '#888';
}
function hwColor(key) {
  const idx = DATA.hardware_order.indexOf(key);
  return idx >= 0 ? cssVar(`--series-${(idx % 8) + 1}`) : cssVar('--text-muted');
}
function speedColor(speed) {
  const idx = DATA.speed_buckets.indexOf(speed);
  return idx >= 0 ? cssVar(`--series-${(idx % 8) + 1}`) : cssVar('--text-muted');
}
const MEASURED_HULL_COLOR = () => cssVar('--text-secondary');
const MODEL_HULL_COLOR = () => cssVar('--series-8');

// ---------------------------------------------------------------- state
let selectedHardware = null;
let selectedCaseId = null;
let filterState = { archs: new Set(), speeds: new Set(), clearances: new Set() };

function initFilterDefaults() {
  document.querySelectorAll('.f-arch').forEach(cb => filterState.archs.add(cb.value));
  document.querySelectorAll('.f-speed').forEach(cb => filterState.speeds.add(Number(cb.value)));
  document.querySelectorAll('.f-clr').forEach(cb => filterState.clearances.add(Number(cb.value)));
}

// ---------------------------------------------------------------- convex hull
// Monotone-chain convex hull -- the "envelope" IS the outline of the extreme points, computed,
// never eyeballed or smoothed toward completeness.
function convexHull(points) {
  const pts = points.slice().sort((a, b) => a.x - b.x || a.y - b.y);
  if (pts.length < 3) return pts;
  const cross = (o, a, b) => (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x);
  const lower = [];
  for (const p of pts) {
    while (lower.length >= 2 && cross(lower[lower.length - 2], lower[lower.length - 1], p) <= 0) lower.pop();
    lower.push(p);
  }
  const upper = [];
  for (let i = pts.length - 1; i >= 0; i--) {
    const p = pts[i];
    while (upper.length >= 2 && cross(upper[upper.length - 2], upper[upper.length - 1], p) <= 0) upper.pop();
    upper.push(p);
  }
  upper.pop();
  lower.pop();
  return lower.concat(upper);
}

// ---------------------------------------------------------------- filters (table + maps)
function rowPasses(el) {
  const cfg = el.dataset.config;
  const spd = el.dataset.speed === '' ? null : Number(el.dataset.speed);
  const clr = el.dataset.clearance === '' ? null : Number(el.dataset.clearance);
  if (filterState.archs.size && cfg && !filterState.archs.has(cfg)) return false;
  if (filterState.speeds.size && spd !== null && !filterState.speeds.has(spd)) return false;
  if (filterState.clearances.size && clr !== null && !filterState.clearances.has(clr)) return false;
  return true;
}
function pointPasses(p) {
  if (filterState.archs.size && p.config_key && !filterState.archs.has(p.config_key)) return false;
  if (filterState.speeds.size && p.speed_bucket !== null && p.speed_bucket !== undefined &&
      !filterState.speeds.has(p.speed_bucket)) return false;
  if (filterState.clearances.size && p.clearance_bucket_mil !== null && p.clearance_bucket_mil !== undefined &&
      !filterState.clearances.has(p.clearance_bucket_mil)) return false;
  return true;
}

function applyTableFilter() {
  const rows = document.querySelectorAll('#caseTable tbody tr');
  let visible = 0;
  rows.forEach(tr => {
    const ok = rowPasses(tr);
    tr.classList.toggle('js-hidden', !ok);
    if (ok) visible++;
  });
  document.getElementById('filterCount').textContent = `${visible} of ${rows.length} rows`;
  document.getElementById('tableEmptyState').style.display = visible === 0 ? 'block' : 'none';
}

function onFilterChange() {
  filterState.archs = new Set(Array.from(document.querySelectorAll('.f-arch:checked')).map(cb => cb.value));
  filterState.speeds = new Set(Array.from(document.querySelectorAll('.f-speed:checked')).map(cb => Number(cb.value)));
  filterState.clearances = new Set(Array.from(document.querySelectorAll('.f-clr:checked')).map(cb => Number(cb.value)));
  applyTableFilter();
  drawMaps(selectedHardware, selectedCaseId);
}

// ---------------------------------------------------------------- hardware filter (Sec 1)
function onHardwareCardClick(key) {
  setHardware(key);
  const group = DATA.map_points.filter(p => p.hardware_key === key);
  const dp = group.find(p => p.is_design_point) || group[0];
  if (dp) selectCase(dp.case_id);
}

function setHardware(key) {
  selectedHardware = key;
  document.querySelectorAll('.hw-card').forEach(el => {
    el.classList.toggle('active', el.dataset.hwKey === key);
  });
  drawMaps(key, selectedCaseId);
}

// Wiring, run AFTER the dynamic panels (hardware cards, filter checkboxes, case-table rows) have
// been built from DATA -- those elements do not exist in the static index.html.
function wireInteractions() {
  initFilterDefaults();
  document.querySelectorAll('.hw-card').forEach(el => {
    el.addEventListener('click', () => onHardwareCardClick(el.dataset.hwKey));
  });
  document.querySelectorAll('.f-arch, .f-speed, .f-clr').forEach(cb => {
    cb.addEventListener('change', onFilterChange);
  });
  const stationSel = document.getElementById('stationSelect');
  if (stationSel) stationSel.addEventListener('change', () => {
    stationChannel = stationSel.value;
    drawStationChart(selectedHardware, selectedCaseId);
  });
  applyTableFilter();

  document.querySelectorAll('#caseTable tbody tr').forEach(tr => {
    tr.addEventListener('click', () => {
      const id = tr.getAttribute('data-case-id');
      setHardware(tr.dataset.hwKey);
      selectCase(id);
    });
  });

  const firstHw = (DATA.hardware_builds[0] || {}).key;
  if (firstHw) onHardwareCardClick(firstHw);
}

function highlightTableRow(caseId) {
  document.querySelectorAll('#caseTable tr.row-selected').forEach(tr => tr.classList.remove('row-selected'));
  const tr = document.querySelector(`#caseTable tr[data-case-id="${CSS.escape(caseId)}"]`);
  if (tr) { tr.classList.add('row-selected'); tr.scrollIntoView({block: 'center', behavior: 'smooth'}); }
}

function selectCase(caseId) {
  selectedCaseId = caseId;
  const c = DATA.cases[caseId];
  if (!c) return;
  renderRunDetails(c);
  renderRawData(c);
  highlightTableRow(caseId);
  buildXSection(c);
  drawMaps(selectedHardware, caseId);
}

// ---------------------------------------------------------------- the two maps (Sec 2)
function drawOneMap(channelKey, ids, hardwareKey, selectedId) {
  const wrap = document.getElementById(ids.wrap);
  const trueKey = channelKey + '_true', modelKey = channelKey + '_model';
  const pts = DATA.map_points.filter(p => p.hardware_key === hardwareKey && pointPasses(p));
  const measured = pts.filter(p => p[trueKey] !== null && p[trueKey] !== undefined && p.MDOTC !== null && p.MDOTC !== undefined);
  const modelPts = pts.filter(p => p[modelKey] !== null && p[modelKey] !== undefined && p.MDOTC !== null && p.MDOTC !== undefined);

  if (!measured.length && !modelPts.length) {
    wrap.innerHTML = '<p style="color:var(--text-muted);font-size:12.5px;padding:24px 0;text-align:center;">No rows for this combination.</p>';
    document.getElementById(ids.legend).innerHTML = '';
    document.getElementById(ids.sparsity).textContent = '';
    return;
  }

  const W = 520, H = 300, M = { l: 54, r: 16, t: 14, b: 34 };
  const xsAll = pts.map(p => p.MDOTC).filter(v => v !== null && v !== undefined);
  const ysAll = measured.map(p => p[trueKey]).concat(modelPts.map(p => p[modelKey]));
  const xMin = Math.min(...xsAll), xMax = Math.max(...xsAll);
  const yMin = Math.min(...ysAll), yMax = Math.max(...ysAll);
  const xPad = (xMax - xMin) * 0.06 || 1, yPad = (yMax - yMin) * 0.10 || 0.1;
  const x0 = xMin - xPad, x1 = xMax + xPad, y0 = yMin - yPad, y1 = yMax + yPad;
  const sx = v => M.l + (v - x0) / (x1 - x0) * (W - M.l - M.r);
  const sy = v => H - M.b - (v - y0) / (y1 - y0) * (H - M.t - M.b);

  let svg = `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="${channelKey} map, ${hardwareKey}">`;
  const nY = 5;
  for (let i = 0; i <= nY; i++) {
    const yv = y0 + (y1 - y0) * i / nY;
    svg += `<line class="gridline" x1="${M.l}" x2="${W - M.r}" y1="${sy(yv)}" y2="${sy(yv)}" />`;
    svg += `<text class="axis-label" x="${M.l - 6}" y="${sy(yv) + 3}" text-anchor="end">${yv.toFixed(2)}</text>`;
  }
  svg += `<line class="axisline" x1="${M.l}" x2="${W - M.r}" y1="${H - M.b}" y2="${H - M.b}" />`;
  svg += `<line class="axisline" x1="${M.l}" x2="${M.l}" y1="${M.t}" y2="${H - M.b}" />`;
  const nX = 4;
  for (let i = 0; i <= nX; i++) {
    const xv = x0 + (x1 - x0) * i / nX;
    svg += `<text class="axis-label" x="${sx(xv)}" y="${H - M.b + 16}" text-anchor="middle">${xv.toFixed(1)}</text>`;
  }
  svg += `<text class="axis-label" x="${(M.l + W - M.r) / 2}" y="${H - 4}" text-anchor="middle">corrected mass flow, lbm/s</text>`;
  svg += `<text class="axis-label" transform="translate(12 ${(M.t + H - M.b) / 2}) rotate(-90)" text-anchor="middle">${channelKey.toUpperCase()}</text>`;

  // envelopes: convex hull of the EXTREME points actually reached, never smoothed toward
  // completeness. Fixed roles regardless of speed: measured = neutral solid, model = red dashed.
  const measuredHullPts = measured.map(p => ({ x: p.MDOTC, y: p[trueKey], case_id: p.case_id }));
  const modelHullPts = modelPts.filter(p => p.status === 'converged').map(p => ({ x: p.MDOTC, y: p[modelKey], case_id: p.case_id }));
  function hullShape(hullPts, cls) {
    const hull = convexHull(hullPts);
    if (hull.length >= 3) {
      return `<polygon class="${cls}" points="${hull.map(p => sx(p.x) + ',' + sy(p.y)).join(' ')}" />`;
    }
    if (hull.length === 2) {
      return `<line class="${cls}" x1="${sx(hull[0].x)}" y1="${sy(hull[0].y)}" x2="${sx(hull[1].x)}" y2="${sy(hull[1].y)}" />`;
    }
    return '';
  }
  svg += hullShape(measuredHullPts, 'hull-measured');
  svg += hullShape(modelHullPts, 'hull-model');

  for (const p of measured) {
    const color = speedColor(p.speed_bucket);
    const sel = p.case_id === selectedId ? ' mark-selected' : '';
    svg += `<circle class="mark-measured${sel}" cx="${sx(p.MDOTC)}" cy="${sy(p[trueKey])}" r="4" fill="${color}" data-case="${p.case_id}" data-kind="measured" data-y="${trueKey}" />`;
  }
  for (const p of modelPts) {
    const color = speedColor(p.speed_bucket);
    const sel = p.case_id === selectedId ? ' mark-selected' : '';
    svg += `<circle class="mark-model${sel}" cx="${sx(p.MDOTC)}" cy="${sy(p[modelKey])}" r="4" stroke="${color}" data-case="${p.case_id}" data-kind="model" data-y="${modelKey}" />`;
  }
  svg += `</svg>`;
  wrap.innerHTML = svg;

  document.getElementById(ids.sparsity).textContent =
    `${modelPts.length} model points shown of ${measured.length} measured (rig) points -- the gap is the finding, not smoothed over.`;

  const speedsPresent = Array.from(new Set(pts.map(p => p.speed_bucket).filter(v => v !== null && v !== undefined))).sort((a, b) => a - b);
  document.getElementById(ids.legend).innerHTML = speedsPresent.map(s =>
    `<div class="item"><span class="dot" style="background:${speedColor(s)}"></span>${s}% Nc</div>`
  ).join('') + `
    <div class="item"><span class="line" style="color:${MEASURED_HULL_COLOR()}"></span>measured envelope</div>
    <div class="item"><span class="dashed-line" style="color:${MODEL_HULL_COLOR()}"></span>model envelope</div>
    <div class="item"><span class="dot" style="background:${cssVar('--text-muted')}"></span>filled = measured</div>
    <div class="item"><span class="ring" style="color:${cssVar('--text-muted')}"></span>ring = model</div>`;

  const tip = document.getElementById(ids.tooltip);
  wrap.querySelectorAll('circle').forEach(el => {
    el.addEventListener('mouseenter', () => {
      const p = DATA.map_points.find(m => m.case_id === el.getAttribute('data-case'));
      const yk = el.getAttribute('data-y');
      tip.style.display = 'block';
      tip.innerHTML = `RDG ${p.RDG} &middot; ${fmt(p.NC, 1)}% Nc &middot; ${fmt(p.MDOTC, 2)} lbm/s<br>` +
        `${yk} = ${fmt(p[yk], 3)} &middot; ${p.status}`;
    });
    el.addEventListener('mousemove', (e) => {
      const rect = wrap.getBoundingClientRect();
      tip.style.left = (e.clientX - rect.left + 14) + 'px';
      tip.style.top = (e.clientY - rect.top + 10) + 'px';
    });
    el.addEventListener('mouseleave', () => { tip.style.display = 'none'; });
    el.addEventListener('click', () => {
      const caseId = el.getAttribute('data-case');
      selectCase(caseId);
    });
  });
}

function drawMaps(hardwareKey, selectedId) {
  if (!hardwareKey) return;
  drawOneMap('tpr30', { wrap: 'map30Wrap', legend: 'map30Legend', sparsity: 'map30Sparsity', tooltip: 'map30Tooltip' }, hardwareKey, selectedId);
  const hw = DATA.hardware_builds.find(h => h.key === hardwareKey);
  const naEl = document.getElementById('map70NotApplicable');
  const chartEl = document.getElementById('map70Chart');
  if (hw && hw.has_tpr70) {
    naEl.style.display = 'none';
    chartEl.style.display = '';
    drawOneMap('tpr70', { wrap: 'map70Wrap', legend: 'map70Legend', sparsity: 'map70Sparsity', tooltip: 'map70Tooltip' }, hardwareKey, selectedId);
  } else {
    naEl.style.display = '';
    chartEl.style.display = 'none';
  }
  drawStationSection(hardwareKey, selectedId);
}

// ---------------------------------------------------------------- 2b. per-station validation
// Every entry is one measured-vs-model channel that already lives in each case's `channels`
// dict (scorecard_data.py). "station" is the spatial plane; see docs/new-nasa-data/12-station-map.md.
// RATIOS ONLY -- under the corrected-flow convention the model runs at standard-day inlet while
// the rig runs at its own reduced plenum pressure, so absolute psia are NOT comparable (the delta
// would be inlet scale, not physics). P/P00 and T-rise ratios are inlet-invariant.
const STATION_CHANNELS = [
  { key: 'TPR30', label: 'Station 3 -- impeller+vaneless PR (P03/P00)', dec: 3 },
  { key: 'TPR60', label: 'Station 6 -- EGV LE PR (P06/P00) -- splits diffuser vs EGV', dec: 3 },
  { key: 'TPR70', label: 'Station 7 -- stage PR (P07/P00)', dec: 3 },
];
let stationChannel = null;

function casesForHardware(hardwareKey) {
  return Object.values(DATA.cases).filter(c => c.hardware_key === hardwareKey && pointPasses(c));
}

function availableStationChannels(hardwareKey) {
  const cs = casesForHardware(hardwareKey);
  return STATION_CHANNELS.filter(sc =>
    cs.some(c => {
      const ch = c.channels && c.channels[sc.key];
      return ch && (ch.x_true !== null && ch.x_true !== undefined);
    })
  );
}

function drawStationSection(hardwareKey, selectedId) {
  const avail = availableStationChannels(hardwareKey);
  const sel = document.getElementById('stationSelect');
  if (!sel) return;
  if (!avail.some(sc => sc.key === stationChannel)) stationChannel = avail.length ? avail[0].key : null;
  sel.innerHTML = avail.map(sc => `<option value="${sc.key}"${sc.key === stationChannel ? ' selected' : ''}>${svgEsc(sc.label)}</option>`).join('');
  drawStationChart(hardwareKey, selectedId);
}

function drawStationChart(hardwareKey, selectedId) {
  const wrap = document.getElementById('stationChartWrap');
  const legend = document.getElementById('stationChartLegend');
  const note = document.getElementById('stationScoreNote');
  if (!wrap) return;
  const meta = STATION_CHANNELS.find(s => s.key === stationChannel);
  if (!meta) { wrap.innerHTML = ''; if (legend) legend.innerHTML = ''; return; }

  const rows = casesForHardware(hardwareKey).map(c => {
    const ch = c.channels[meta.key] || {};
    return { c, mdot: c.MDOTC, speed: c.speed_bucket, meas: ch.x_true, model: ch.x_model, diff: ch.delta, scoreable: ch.scoreable };
  }).filter(r => r.mdot !== null && r.mdot !== undefined && (r.meas !== null && r.meas !== undefined));

  if (!rows.length) {
    wrap.innerHTML = '<p style="color:var(--text-muted);font-size:12.5px;padding:24px 0;text-align:center;">No measured data for this station on this build.</p>';
    if (legend) legend.innerHTML = ''; if (note) note.textContent = '';
    return;
  }

  const W = 1040, H = 380, M = { l: 66, r: 74, t: 16, b: 42 };
  const xs = rows.map(r => r.mdot);
  const lys = rows.flatMap(r => [r.meas, r.model].filter(v => v !== null && v !== undefined));
  const diffs = rows.map(r => r.diff).filter(v => v !== null && v !== undefined);
  const xMin = Math.min(...xs), xMax = Math.max(...xs);
  const lMin = Math.min(...lys), lMax = Math.max(...lys);
  const dAbs = Math.max(0.0001, ...diffs.map(Math.abs));
  const xPad = (xMax - xMin) * 0.06 || 1, lPad = (lMax - lMin) * 0.10 || 0.1;
  const x0 = xMin - xPad, x1 = xMax + xPad, l0 = lMin - lPad, l1 = lMax + lPad;
  const d0 = -dAbs * 1.15, d1 = dAbs * 1.15;
  const sx = v => M.l + (v - x0) / (x1 - x0) * (W - M.l - M.r);
  const syL = v => H - M.b - (v - l0) / (l1 - l0) * (H - M.t - M.b);
  const syR = v => H - M.b - (v - d0) / (d1 - d0) * (H - M.t - M.b);

  let svg = `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="per-station validation ${meta.key}">`;
  const nY = 5;
  for (let i = 0; i <= nY; i++) {
    const lv = l0 + (l1 - l0) * i / nY;
    svg += `<line class="gridline" x1="${M.l}" x2="${W - M.r}" y1="${syL(lv)}" y2="${syL(lv)}" />`;
    svg += `<text class="axis-label" x="${M.l - 6}" y="${syL(lv) + 3}" text-anchor="end">${lv.toFixed(meta.dec >= 2 ? 2 : 1)}</text>`;
    const dv = d0 + (d1 - d0) * i / nY;
    svg += `<text class="axis-label" x="${W - M.r + 6}" y="${syR(dv) + 3}" text-anchor="start">${dv >= 0 ? '+' : ''}${dv.toFixed(2)}</text>`;
  }
  // zero line for the diff (right) axis
  svg += `<line class="axisline" style="opacity:0.5;stroke-dasharray:3 3;" x1="${M.l}" x2="${W - M.r}" y1="${syR(0)}" y2="${syR(0)}" />`;
  svg += `<line class="axisline" x1="${M.l}" x2="${W - M.r}" y1="${H - M.b}" y2="${H - M.b}" />`;
  svg += `<line class="axisline" x1="${M.l}" x2="${M.l}" y1="${M.t}" y2="${H - M.b}" />`;
  svg += `<line class="axisline" x1="${W - M.r}" x2="${W - M.r}" y1="${M.t}" y2="${H - M.b}" />`;
  const nX = 6;
  for (let i = 0; i <= nX; i++) {
    const xv = x0 + (x1 - x0) * i / nX;
    svg += `<text class="axis-label" x="${sx(xv)}" y="${H - M.b + 16}" text-anchor="middle">${xv.toFixed(1)}</text>`;
  }
  svg += `<text class="axis-label" x="${(M.l + W - M.r) / 2}" y="${H - 4}" text-anchor="middle">corrected mass flow, lbm/s</text>`;
  svg += `<text class="axis-label" transform="translate(14 ${(M.t + H - M.b) / 2}) rotate(-90)" text-anchor="middle">${meta.key} -- measured &amp; model</text>`;
  svg += `<text class="axis-label" transform="translate(${W - 12} ${(M.t + H - M.b) / 2}) rotate(-90)" text-anchor="middle">&#916; = measured &minus; model</text>`;

  for (const r of rows) {
    const color = speedColor(r.speed);
    const selCls = r.c.case_id === selectedId ? ' mark-selected' : '';
    if (r.meas !== null && r.meas !== undefined)
      svg += `<circle class="mark-measured${selCls}" cx="${sx(r.mdot)}" cy="${syL(r.meas)}" r="4" fill="${color}" data-case="${r.c.case_id}" data-kind="measured" />`;
    if (r.model !== null && r.model !== undefined)
      svg += `<circle class="mark-model${selCls}" cx="${sx(r.mdot)}" cy="${syL(r.model)}" r="4" stroke="${color}" data-case="${r.c.case_id}" data-kind="model" />`;
    if (r.diff !== null && r.diff !== undefined) {
      const y = syR(r.diff), x = sx(r.mdot);
      svg += `<path class="mark-diff" d="M ${x} ${y - 4} L ${x + 4} ${y} L ${x} ${y + 4} L ${x - 4} ${y} Z" fill="${color}" opacity="0.85" data-case="${r.c.case_id}" data-kind="diff" />`;
    }
  }
  svg += `</svg>`;
  wrap.innerHTML = svg;

  if (note) {
    const anyModel = rows.some(r => r.model !== null && r.model !== undefined);
    note.textContent = anyModel
      ? `${rows.filter(r => r.model != null).length} model / ${rows.length} measured points -- diamonds (right axis) are the residual, zero line dashed.`
      : `measured only on this build -- no model at this plane (${meta.key}).`;
  }

  const speedsPresent = Array.from(new Set(rows.map(r => r.speed).filter(v => v !== null && v !== undefined))).sort((a, b) => a - b);
  if (legend) legend.innerHTML = speedsPresent.map(s =>
    `<div class="item"><span class="dot" style="background:${speedColor(s)}"></span>${s}% Nc</div>`
  ).join('') + `
    <div class="item"><span class="dot" style="background:${cssVar('--text-muted')}"></span>filled = measured (left)</div>
    <div class="item"><span class="ring" style="color:${cssVar('--text-muted')}"></span>ring = model (left)</div>
    <div class="item">&#9670; = &Delta; measured&minus;model (right)</div>`;

  const tip = document.getElementById('stationChartTooltip');
  wrap.querySelectorAll('[data-case]').forEach(el => {
    el.addEventListener('mouseenter', () => {
      const c = DATA.cases[el.getAttribute('data-case')];
      const ch = c.channels[meta.key] || {};
      tip.style.display = 'block';
      tip.innerHTML = `RDG ${c.RDG} &middot; ${fmt(c.NC, 1)}% Nc &middot; ${fmt(c.MDOTC, 2)} lbm/s<br>` +
        `${meta.key}: meas ${fmt(ch.x_true, meta.dec)} &middot; model ${fmt(ch.x_model, meta.dec)} &middot; &Delta; ${fmt(ch.delta, meta.dec)}`;
    });
    el.addEventListener('mousemove', (e) => {
      const rect = wrap.getBoundingClientRect();
      tip.style.left = (e.clientX - rect.left + 14) + 'px';
      tip.style.top = (e.clientY - rect.top + 10) + 'px';
    });
    el.addEventListener('mouseleave', () => { tip.style.display = 'none'; });
    el.addEventListener('click', () => selectCase(el.getAttribute('data-case')));
  });
}

// ---------------------------------------------------------------- x-section (Sec 4)
function svgEsc(s) {
  return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

// Every measured station: what was measured AND can be validated by model -- P, T, AND flow,
// never only P. Honesty discipline carries into these callouts exactly as in the 574-row table:
// a Delta is never printed for a channel that is derived, imposed, or unmeasured -- it gets a
// badge instead (CLAUDE.md "honesty about what is validatable is the whole point").

function metricRow(label, ch, unit, decimals, isConverged) {
  const trueTxt = (ch.x_true === null || ch.x_true === undefined) ? 'n/a' : Number(ch.x_true).toFixed(decimals);
  if (!isConverged) {
    // The box TITLE already carries a single [NOT CONVERGED] badge (with the hover tooltip) --
    // repeating it on every row would be the same clutter the v2 exception-dump was, just
    // smaller. Measured values still print; there is simply no model/Delta to show.
    return { text: `${label}  true=${trueTxt} ${unit} (model: see title badge)` };
  }
  if (ch.x_model === null || ch.x_model === undefined) {
    return { text: `${label}  true=${trueTxt} ${unit}`, badgeText: 'no model', badgeCls: 'xs-badge-muted' };
  }
  const modelTxt = Number(ch.x_model).toFixed(decimals);
  const deltaTxt = (ch.delta >= 0 ? '+' : '') + Number(ch.delta).toFixed(decimals);
  let note = '';
  if (ch.scoreable === 'yes') note = ' [scoreable, stated band]';
  else if (ch.scoreable === 'no_band') note = ' [no band]';
  return { text: `${label}  true=${trueTxt} model=${modelTxt} Delta=${deltaTxt} ${unit}${note}` };
}

function imposedRow(label, value, unit, decimals) {
  const txt = (value === null || value === undefined) ? 'n/a' : Number(value).toFixed(decimals);
  return { text: `${label} = ${txt} ${unit}`, badgeText: 'IMPOSED - conserved', badgeCls: 'xs-badge-imposed' };
}

function derivedRow(label, value, decimals, note) {
  const txt = (value === null || value === undefined) ? 'n/a' : Number(value).toFixed(decimals);
  return { text: `${label} = ${txt}`, badgeText: note, badgeCls: 'xs-badge-derived' };
}

function buildXSection(c) {
  const wrap = document.getElementById('xsectionWrap');
  const hub = DATA.flowpath.hub, shroud = DATA.flowpath.shroud;
  const xs = hub.concat(shroud).map(p => p[0]);
  const rs = hub.concat(shroud).map(p => p[1]);
  const xMin = Math.min(...xs), xMax = Math.max(...xs);
  const rMax = Math.max(...rs);

  const W = 1040, H = 600;
  const PX = { x0: 70, x1: 560, yBase: 540, yTop: 40 };
  const sx = x => PX.x0 + (x - xMin) / (xMax - xMin) * (PX.x1 - PX.x0);
  const sr = r => PX.yBase - (r / (rMax * 1.05)) * (PX.yBase - PX.yTop);

  // NOTE: <polygon>/<polyline> `points` is a plain "x,y x,y ..." list -- NOT path (`d`)
  // syntax. No "M"/"L" tokens here (an earlier draft had them and silently rendered nothing).
  const hubPts = hub.map(p => `${sx(p[0]).toFixed(1)},${sr(p[1]).toFixed(1)}`);
  const shroudPts = shroud.map(p => `${sx(p[0]).toFixed(1)},${sr(p[1]).toFixed(1)}`);
  const silhouettePts = hubPts.concat(shroudPts.slice().reverse()).join(' ');

  let svg = `<svg class="xsection" viewBox="0 0 ${W} ${H}" role="img" aria-label="Impeller meridional x-section">`;
  svg += `<line class="xs-centerline" x1="${PX.x0 - 20}" y1="${PX.yBase}" x2="${PX.x1 + 10}" y2="${PX.yBase}" />`;
  svg += `<polygon class="xs-hub-shroud" points="${silhouettePts}" />`;
  svg += `<polyline class="xs-hub-line" points="${hubPts.join(' ')}" />`;
  svg += `<polyline class="xs-shroud-line" points="${shroudPts.join(' ')}" />`;

  // station pins
  const pins = DATA.station_pins;
  function pin(p) { return { x: sx(p.x), y: sr(p.r) }; }
  const s0P = pin(pins.le), s3P = pin(pins.s3), s7P = pin(pins.s7);

  // inline geometry label (top-left, over the flowpath -- ASCII-safe throughout, no exotic
  // glyphs, bulletproof regardless of how the page is served)
  const b2mm = c.b2_in !== null && c.b2_in !== undefined ? (c.b2_in * 25.4).toFixed(2) : 'n/a';
  const b3mm = (c.b3_in * 25.4).toFixed(2);
  const clrTxt = c.clearance_mean_mil !== null ? c.clearance_mean_mil.toFixed(3) + ' mil' : 'n/a';
  svg += `<text class="xs-inline-label" x="16" y="20">${svgEsc(c.hardware_label)} | ${svgEsc(c.config_key)}</text>`;
  svg += `<text class="xs-inline-label" x="16" y="36">clearance mean ${clrTxt} (${svgEsc(c.clearance_convention)}) | b2=${b2mm} mm (${fmt(c.b2_in,3)} in) | b3=${b3mm} mm (${fmt(c.b3_in,3)} in)</text>`;

  const isConverged = c.status === 'converged';

  // ---- assemble the three callout boxes, stacked in the RIGHT-hand rail in the same
  // top-to-bottom order as their pins actually land on the flowpath (station 7 highest r,
  // station 0 lowest) -- this is what makes every leader a short non-crossing elbow, by
  // construction, rather than by luck.
  const BOX_X = 610, BOX_W = 410;

  // Station 7 -- stage exit, r=12.06in. Vaned only; NOT A STAGE MEASURAND elsewhere.
  let box7Rows;
  const box7Title = 'Station 7 -- stage exit (r=12.06 in)';
  if (c.config_key !== 'vaned') {
    box7Rows = [{ text: '', badgeText: 'NOT A STAGE MEASURAND -- no vaned diffuser/EGV', badgeCls: 'xs-badge-nsm' }];
  } else {
    box7Rows = [
      metricRow('P07', c.channels.P07, 'psia', 3, isConverged),
      metricRow('T07', c.channels.T07, 'R', 2, isConverged),
      metricRow('TPR70', c.channels.TPR70, '', 4, isConverged),
      metricRow('TTR70', c.channels.TTR70, '', 4, isConverged),
      { text: `ETA70  true=${fmt(c.channels.ETA70.x_true, 4)}`, badgeText: 'measured only -- model reports polytropic', badgeCls: 'xs-badge-muted' },
    ];
  }
  const box7TitleBadge = (c.config_key === 'vaned' && !isConverged) ? { text: 'NOT CONVERGED', cls: 'xs-badge-notconverged', title: c.error } : null;

  // Station 3 -- diffuser LE, r=9.108in. Present for every build. This is the ONE measured
  // per-station comparison on the flowpath -- keep it to the two channels that carry a
  // measured-vs-model Delta (P03, TPR30); T03 is derived and the flow lives in the BC box.
  const box3Rows = [
    metricRow('P03', c.channels.P03, 'psia', 3, isConverged),
    metricRow('TPR30', c.channels.TPR30, '', 4, isConverged),
    derivedRow('T03 (TTR30)', c.channels.TTR30.x_true, 4, 'DERIVED -- no station-3 tap'),
  ];
  const box3TitleBadge = !isConverged ? { text: 'NOT CONVERGED', cls: 'xs-badge-notconverged', title: c.error } : null;

  // Station 0 -- inlet BC (imposed on the MODEL). Under the corrected-flow convention
  // (hecc_campaign.DEFAULT_CONVENTION) the solve runs at STANDARD-DAY inlet with the
  // corrected flow/speed -- NOT the rig plenum P00/T00. Showing P00/T00 here as "imposed"
  // would misstate what the model saw. The rig's measured P00/T00 are context, not a BC.
  const box0Rows = [
    { text: `P0 = 14.696 psia`, badgeText: 'IMPOSED - standard day', badgeCls: 'xs-badge-imposed' },
    { text: `T0 = 518.67 R`, badgeText: 'IMPOSED - standard day', badgeCls: 'xs-badge-imposed' },
    { text: `mdot_c = ${fmt(c.MDOTC, 2)} lbm/s  (corrected)` },
    { text: `N = ${fmt(c.NC, 2)} % Nc  (corrected)` },
    { text: `rig measured: P00=${fmt(c.P00_psia, 2)} psia, T00=${fmt(c.T00_degR, 1)} R`, badgeText: 'context, not imposed', badgeCls: 'xs-badge-muted' },
  ];

  // Lay the three boxes out top-to-bottom in pin-height order (7, 3, 0) so every leader is a
  // short elbow that never has to cross another one.
  let cursorY = 16;
  const laidOut = [];
  for (const [title, kind, rows, titleBadge, pinPt] of [
    [box7Title, 'cmp', box7Rows, box7TitleBadge, s7P],
    ['Station 3 -- diffuser LE (r=9.108 in)', 'cmp', box3Rows, box3TitleBadge, s3P],
    ['Station 0 -- plenum inlet (BC, imposed)', 'bc', box0Rows, null, s0P],
  ]) {
    const h = 34 + rows.length * 16 + 10;
    const box = { x: BOX_X, y: cursorY, w: BOX_W, h };
    laidOut.push({ box, title, kind, rows, titleBadge, pinPt });
    cursorY += h + 18;
  }

  for (let i = 0; i < laidOut.length; i++) {
    const { box, title, kind, rows, titleBadge, pinPt } = laidOut[i];
    svg += calloutBox(box, title, kind, rows, titleBadge);
    const turnX = box.x - 24 - i * 10;
    svg += leaderElbow(pinPt, { x: box.x, y: box.y + Math.min(24, box.h / 2) }, turnX);
    svg += `<circle class="xs-pin" cx="${pinPt.x}" cy="${pinPt.y}" r="4" />`;
  }

  svg += `</svg>`;
  wrap.innerHTML = svg;
}

function calloutBox(box, title, kind, rows, titleBadge) {
  let out = `<rect class="xs-box xs-box-${kind}" x="${box.x}" y="${box.y}" width="${box.w}" height="${box.h}" rx="6" />`;
  out += `<text class="xs-box-title xs-box-title-${kind}" x="${box.x + 8}" y="${box.y + 16}">${svgEsc(title)}`;
  if (titleBadge) {
    out += `<tspan class="xs-badge ${titleBadge.cls}" dx="6">[${svgEsc(titleBadge.text)}]`;
    if (titleBadge.title) out += `<title>${svgEsc(titleBadge.title)}</title>`;
    out += `</tspan>`;
  }
  out += `</text>`;
  let ty = box.y + 32;
  for (const row of rows) {
    out += `<text class="xs-box-row" x="${box.x + 8}" y="${ty}">${svgEsc(row.text)}`;
    if (row.badgeText) {
      out += `<tspan class="xs-badge ${row.badgeCls || 'xs-badge-muted'}" dx="6">[${svgEsc(row.badgeText)}]`;
      if (row.badgeTitle && row.badgeCls === 'xs-badge-notconverged') {
        // full exception text lives in the native SVG <title> tooltip AND in the Cycle Point
        // panel below -- NEVER dumped inline in the callout itself (that was the v2 bug).
      }
      out += `</tspan>`;
    }
    out += `</text>`;
    ty += 16;
  }
  return out;
}

function leaderElbow(pin, boxAnchor, turnX) {
  return `<path class="xs-leader" d="M ${pin.x.toFixed(1)} ${pin.y.toFixed(1)} `
    + `L ${turnX.toFixed(1)} ${pin.y.toFixed(1)} `
    + `L ${turnX.toFixed(1)} ${boxAnchor.y.toFixed(1)} `
    + `L ${boxAnchor.x.toFixed(1)} ${boxAnchor.y.toFixed(1)}" />`;
}

// ---------------------------------------------------------------- cycle point panel (Sec 5)
function renderRunDetails(c) {
  const el = document.getElementById('runDetails');
  const stdDayFlag = (c.P00_psia !== null && Math.abs(c.P00_psia - 14.696) < 0.05)
    ? '<span class="flag">&#9888; looks like standard-day P00 -- verify</span>' : 'measured per-reading (not standard-day)';
  const clearOffset = (c.TCEXSET_mil !== null && c.TCEX1_mil !== null) ? (c.TCEXSET_mil - c.TCEX1_mil).toFixed(3) : '-';
  el.innerHTML = `
    <dl class="details-grid">
      <dt>Hardware</dt><dd>${svgEsc(c.hardware_label)} &middot; ${c.diffuser} / ${c.inlet}</dd>
      <dt>Sweep</dt><dd>${c.config_key} &middot; source ${c.source_file} row ${c.row_index}</dd>
      <dt>Measured BCs</dt><dd>P00=${fmt(c.P00_psia,2)} psia (${stdDayFlag}) &middot; NC=${fmt(c.NC,2)}%</dd>
      <dt>Clearance</dt><dd>TCEX1=${fmt(c.TCEX1_mil,3)} mil, TCEXSET=${fmt(c.TCEXSET_mil,3)} mil, offset=${clearOffset} mil
        (<span class="flag">gate G3</span>) &middot; mean=${fmt(c.clearance_mean_mil,3)} mil &middot; convention: ${c.clearance_convention}</dd>
      <dt>Seal</dt><dd>CLSDP=${fmt(c.CLSDP_psid,3)} psid</dd>
      <dt>Run</dt><dd>RDG ${c.RDG} &middot; ${c.source_file} &middot; row ${c.row_index}${c.is_design_point ? ' &middot; <b>DESIGN POINT</b>' : ''}</dd>
      <dt>Model</dt><dd>ledger ${(c.coeff_ledger_hash||'').slice(0,12)} &middot; b2=${fmt(c.b2_in,3)} in &middot; b3=${c.b3_in} in &middot;
        <span class="badge badge-${c.status}">${c.status}</span>${c.error ? ' &mdash; ' + c.error : ''}</dd>
    </dl>`;
}

function lossTable(losses) {
  if (!losses) return '<p>no model state (non-converged case)</p>';
  const row = (k, v) => `<tr><td>${k}</td><td class="num">${Number(v).toFixed(1)} J/kg</td></tr>`;
  const intRows = Object.entries(losses.internal || {}).map(([k,v]) => row(k,v)).join('');
  const parRows = Object.entries(losses.parasitic || {}).map(([k,v]) => row(k,v)).join('');
  return `<div class="loss-cols">
    <div><h3>Internal (destroy P0, no work)</h3><table>${intRows}</table></div>
    <div><h3>Parasitic (add work, no &Delta;P)</h3><table>${parRows}</table></div>
  </div>`;
}

function stationTable(stations) {
  if (!stations) return '';
  const keys = ['P0','T0','P','T','P0R','P0R_is','T0R','rothalpy','U','Vm','Vt','W','s'];
  const cols = Object.keys(stations);
  let html = '<table><thead><tr><th>field</th>' + cols.map(c => `<th class="num">${c}</th>`).join('') + '</tr></thead><tbody>';
  for (const k of keys) {
    html += `<tr><td>${k}</td>` + cols.map(c => `<td class="num">${fmt(stations[c][k], 2)}</td>`).join('') + '</tr>';
  }
  html += '</tbody></table>';
  return html;
}

function renderRawData(c) {
  const el = document.getElementById('rawData');
  const m = c.model;
  let modelHtml = '<p>Case did not converge -- no model state. Actual exception:</p>' +
    `<p class="mono" style="color:var(--critical);">${svgEsc(c.error || 'unknown')}</p>`;
  if (m) {
    modelHtml = `
      <h3>Station-by-station state (impeller LE / TE)</h3>
      <div class="table-scroll">${stationTable(m.stations)}</div>
      <h3 style="margin-top:12px;">Slip factor &amp; residual</h3>
      <p class="mono">sigma = ${fmt(m.slip_factor,4)} &middot; TE mass-flux residual = ${Number(m.te_residual).toExponential(2)}</p>
      <h3 style="margin-top:12px;">Per-model losses, split internal/parasitic (CLAUDE.md rule 6, NEVER summed)</h3>
      ${lossTable(m.losses)}`;
  }
  const measuredRows = Object.entries(c.raw_measured).map(([k,v]) =>
    `<tr><td>${k}</td><td class="num">${v}</td></tr>`).join('');
  el.innerHTML = `
    <details open><summary>Measured side &mdash; raw archive channels, RDG ${c.RDG}, ${c.source_file} row ${c.row_index}</summary>
      <div class="table-scroll"><table><thead><tr><th>channel</th><th class="num">raw value</th></tr></thead>
      <tbody>${measuredRows}</tbody></table></div>
    </details>
    <details style="margin-top:8px;"><summary>Model side &mdash; full solved state</summary>${modelHtml}</details>
  `;
}

// ================================================================= dynamic panels
// These build, from DATA, the panels the old generator string-built in Python (topbar, KPIs,
// hardware cards, filter checkboxes, the 574-row case table, the slope + CFD tables). The static
// index.html holds only their headers and empty containers -- every VALUE and every honesty flag
// here is read from DATA, never decided in the UI. Ported verbatim from scorecard.py's render_*.

function escHtml(s) {
  if (s === null || s === undefined) return '';
  return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}
const EMDASH = '&mdash;';
function dnum(x, d) { if (x === null || x === undefined) return EMDASH; return Number(x).toFixed(d === undefined ? 3 : d); }
function dpct(x, d) { if (x === null || x === undefined) return EMDASH; return (x >= 0 ? '+' : '') + Number(x).toFixed(d === undefined ? 2 : d) + '%'; }

const SERIES_VARS = Array.from({ length: 8 }, (_, i) => `var(--series-${i + 1})`);
const STATUS_LABEL = { converged: 'converged', choked: 'choked', not_converged: 'not-conv', error: 'error' };

// ---- topbar + ledger banner (render_topbar) ----
function buildTopbar() {
  const ctx = DATA;
  const base = ctx.baseline_from ? ' &middot; baseline: ' + escHtml(ctx.baseline_from) : '';
  const ledger = escHtml(ctx.ledger_hash || 'n/a').slice(0, 12);
  document.getElementById('topbarMeta').innerHTML =
    `source: ${escHtml(ctx.generated_from)}${base} &middot; ledger ${ledger}`;

  let banner = '';
  if (ctx.baseline_from && ctx.ledger_mismatch) {
    banner = '<div class="banner">&#9888; COEFFICIENT LEDGER MISMATCH: '
      + `<code>${escHtml(ctx.generated_from)}</code> and <code>${escHtml(ctx.baseline_from)}</code> `
      + 'were solved under DIFFERENT frozen coefficient sets. A comparison across two coefficient '
      + 'sets is a DIFFERENT claim from a comparison across two geometries -- every &Delta;-of-&Delta; '
      + 'below reflects BOTH a possible model change AND a possible input change. (Sec 3.6)</div>';
  } else if (ctx.baseline_from) {
    banner = '<div class="banner" style="background: color-mix(in oklab, var(--good) 14%, var(--surface-1)); '
      + 'border-color: var(--good);">Ledger check: baseline and candidate share the same frozen '
      + 'coefficient set. &Delta;-of-&Delta; reflects a pure model/input change. (Sec 3.6)</div>';
  }
  document.getElementById('banner').innerHTML = banner;
}

// ---- KPIs (render_kpis) ----
function buildKpis() {
  const kpis = DATA.kpis;
  function tile(label, b) {
    const nTot = b.n_total, nConv = b.n_converged;
    const frac = nTot ? (nConv / nTot * 100) : 0.0;
    return `
      <div class="kpi-tile">
        <div class="kpi-label">${escHtml(label)}</div>
        <div class="kpi-value">${nConv}/${nTot} <span style="font-size:12px;color:var(--text-muted);">(${frac.toFixed(0)}%)</span></div>
        <div class="kpi-frac">choked ${b.n_choked} &middot; not-conv ${b.n_not_converged} &middot; error ${b.n_error}</div>
        <div class="kpi-bar"><span style="width:${frac.toFixed(1)}%"></span></div>
      </div>`;
  }
  const tiles = [tile('Overall (574 manifest rows)', kpis.overall)];
  for (const key of DATA.config_order) {
    const b = kpis.by_config[key];
    if (!b) continue;
    tiles.push(tile(b.label, b));
  }
  document.getElementById('kpiRow').innerHTML = tiles.join('');
}

// ---- hardware cards (render_hardware_filter) ----
function buildHardwareCards() {
  const cards = DATA.hardware_builds.map((hw, i) => {
    const color = SERIES_VARS[i % 8];
    const clrTxt = hw.mean_clearance_mil !== null && hw.mean_clearance_mil !== undefined
      ? `mean ${hw.mean_clearance_mil.toFixed(3)} mil (${escHtml(hw.clearance_convention)})`
      : 'clearance unknown';
    const tpr70Txt = hw.has_tpr70 ? 'TPR30 + TPR70 maps' : 'TPR30 map only (no vaned diffuser/EGV)';
    return `<button type="button" class="hw-card" data-hw-key="${escHtml(hw.key)}">
        <span class="hw-label"><span class="hw-swatch" style="background:${color}"></span>${escHtml(hw.label)}</span>
        <span class="hw-detail">${clrTxt}</span>
        <span class="hw-detail">${escHtml(tpr70Txt)} &middot; b3=${hw.b3_in.toFixed(3)} in</span>
        <span class="hw-conv">${hw.n_converged}/${hw.n_total} converged</span>
      </button>`;
  });
  document.getElementById('hwRow').innerHTML = cards.join('');
}

// ---- filter checkboxes + steady flag (render_filter_panel, opts + steady) ----
function buildFilterOptions() {
  const arch = DATA.config_order.map((k, i) =>
    `<label class="filter-opt"><input type="checkbox" class="f-arch" value="${escHtml(k)}" checked>
      <span class="fo-swatch" style="background:${SERIES_VARS[i % 8]}"></span>${escHtml(k)}</label>`
  ).join('');
  const speed = DATA.speed_buckets.map(s =>
    `<label class="filter-opt"><input type="checkbox" class="f-speed" value="${s.toFixed(0)}" checked>
      ${s.toFixed(0)}% Nc</label>`
  ).join('');
  const clr = DATA.clearance_buckets.map(c =>
    `<label class="filter-opt"><input type="checkbox" class="f-clr" value="${c.toFixed(0)}" checked>
      ${c.toFixed(0)} mil</label>`
  ).join('');
  document.getElementById('archOpts').innerHTML = arch;
  document.getElementById('speedOpts').innerHTML = speed;
  document.getElementById('clrOpts').innerHTML = clr;

  // Steady-state flag: rendered from DATA.steady, never decided here (all 574 rows are DFLAG=1).
  const st = DATA.steady;
  const flagEl = document.getElementById('steadyFlag');
  if (flagEl) flagEl.textContent = `${st.flag}, all ${st.n_total} rows`;
  const toggle = document.getElementById('steadyToggle');
  if (toggle) toggle.checked = st.all;
}

// ---- 574-row case table (render_case_table). Ordered by map_points (a list) so the original
// case order survives regardless of how a JSON object reorders integer-like keys. ----
function buildCaseTable() {
  const rows = DATA.map_points.map(p => {
    const c = DATA.cases[p.case_id];
    const tpr30 = c.channels.TPR30, tpr70 = c.channels.TPR70;
    const grey = c.status !== 'converged' ? 'row-grey' : '';
    const dpFlag = c.is_design_point
      ? ' <span class="flag" title="design-point band applies here">&#9733;</span>' : '';
    const speedAttr = c.speed_bucket !== null && c.speed_bucket !== undefined ? c.speed_bucket.toFixed(0) : '';
    const clrAttr = c.clearance_bucket_mil !== null && c.clearance_bucket_mil !== undefined ? c.clearance_bucket_mil.toFixed(0) : '';
    return `<tr class='${grey}' data-case-id='${escHtml(c.case_id)}' `
      + `data-hw-key='${escHtml(c.hardware_key)}' data-config='${escHtml(c.config_key)}' `
      + `data-speed='${speedAttr}' data-clearance='${clrAttr}'>`
      + `<td>${escHtml(c.hardware_label)}</td>`
      + `<td>${escHtml(c.config_key)}</td>`
      + `<td class='num'>${escHtml(c.RDG)}${dpFlag}</td>`
      + `<td class='num'>${dnum(c.NC, 1)}</td>`
      + `<td class='num'>${dnum(c.MDOTC, 2)}</td>`
      + `<td><span class='badge badge-${c.status}'>${STATUS_LABEL[c.status]}</span></td>`
      + `<td class='num'>${dnum(tpr30.x_true)}</td>`
      + `<td class='num'>${dnum(tpr30.x_model)}</td>`
      + `<td class='num'>${dnum(tpr30.delta)}</td>`
      + `<td class='score-${tpr30.scoreable}'>${tpr30.scoreable}</td>`
      + `<td class='num'>${dnum(tpr70.x_true)}</td>`
      + `<td class='num'>${dnum(tpr70.x_model)}</td>`
      + `<td class='num'>${dnum(tpr70.delta)}</td>`
      + `<td class='score-${tpr70.scoreable}'>${tpr70.scoreable}</td>`
      + '</tr>';
  });
  document.getElementById('caseTbody').innerHTML = rows.join('');
}

// ---- clearance-sensitivity slope panel (render_slope_panel) ----
function buildSlope() {
  const slope = DATA.slope;
  function fitRow(label, fit) {
    if (!fit) return `<tr><td>${escHtml(label)}</td><td colspan='4' class='score-refused'>REFUSED &mdash; see note</td></tr>`;
    return `<tr><td>${escHtml(label)}</td><td class='num'>${dpct(fit.pct_per_mil)}</td>`
      + `<td class='num'>${dnum(fit.r2, 3)}</td><td class='num'>${fit.n}</td></tr>`;
  }
  let refusalNote = '';
  if (slope.refused) {
    refusalNote = `<p class="flag" style="font-size:12.5px;">REFUSED: only ${slope.n_used}/${slope.n_total} `
      + `(${(slope.convergence_fraction * 100).toFixed(0)}%) of this band's rows converged &mdash; below the stated `
      + `${(slope.refusal_threshold * 100).toFixed(0)}% threshold. A slope through the survivors of this failure rate `
      + 'is a survivorship artefact, not a measurement. The model is at its WORST exactly at the speed line '
      + 'this slope needs.</p>';
  }
  document.getElementById('slopePanel').innerHTML = `
    <div class="panel">
      <h2>Clearance sensitivity slope &mdash; ${escHtml(slope.config_key)} (Sec 3.1/2a)</h2>
      <p style="font-size:12.5px;color:var(--text-secondary);margin-top:0;">${escHtml(slope.method)}, band ${escHtml(slope.band)}.
      Quote the slope, never its third digit &mdash; R&sup2; and n travel with it so a reader can judge that.
      n_used/n_total is printed beside every slope (Sec 2a item 3); a slope fit below
      ${(slope.refusal_threshold * 100).toFixed(0)}% convergence is REFUSED outright (Sec 2a item 4), never shown with an asterisk.</p>
      <div class="table-scroll"><table>
        <thead><tr><th></th><th class="num">slope (%/mil)</th><th class="num">R&sup2;</th><th class="num">n</th></tr></thead>
        <tbody>
          ${fitRow('measured', slope.measured)}
          ${fitRow(`model (used ${slope.n_used}/${slope.n_total})`, slope.model)}
        </tbody>
      </table></div>
      ${refusalNote}
    </div>`;
}

// ---- CFD / meanline reference table (render_cfd_table) ----
function buildCfd() {
  const rowsHtml = DATA.cfd_rows.map(r => {
    if (r.unavailable_reason) {
      return `<tr class='row-grey'><td>${escHtml(r.reference)}</td><td colspan='4'>`
        + `UNAVAILABLE &mdash; ${escHtml(r.unavailable_reason)}</td></tr>`;
    }
    return `<tr><td>${escHtml(r.reference)}</td><td>${escHtml(r.geometry)}</td>`
      + `<td>${escHtml(r.thermal_state)}</td><td>${escHtml(r.config)}</td>`
      + `<td class='num'>${dpct(r.error_pct)}</td></tr>`;
  }).join('');
  document.getElementById('cfdPanel').innerHTML = `
    <div class="panel">
      <h2>CFD / meanline reference rows (Sec 3.2)</h2>
      <p style="font-size:12.5px;color:var(--text-secondary);margin-top:0;">A CFD error quoted without its
      geometry and thermal state is not a number. NASA's 1.90% (Part 1 Table 3) is the AS-MANUFACTURED,
      COLD case; on the DESIGN-INTENT, HOT geometry we actually model, NASA's own CFD misses by &approx;4.9%.</p>
      <div class="table-scroll"><table>
        <thead><tr><th>reference</th><th>geometry</th><th>thermal state</th><th>config</th><th class="num">error on stage PR</th></tr></thead>
        <tbody>${rowsHtml}</tbody>
      </table></div>
    </div>`;
}

// ================================================================= bootstrap
async function main() {
  try {
    DATA = await loadData();
  } catch (e) {
    document.body.innerHTML = `<div class="page"><div class="panel">
      <h2>Could not load the scorecard data</h2>
      <p class="mono" style="color:var(--critical);">${escHtml(e.message)}</p>
      <p>Serve this directory (e.g. <code>python3 -m http.server</code>) so app.js can fetch
      <code>scorecard-data.json</code>, or open the self-contained <code>scorecard.html</code> bundle.</p>
    </div></div>`;
    return;
  }
  buildTopbar();
  buildKpis();
  buildHardwareCards();
  buildFilterOptions();
  buildCaseTable();
  buildSlope();
  buildCfd();
  wireInteractions();
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', main);
} else {
  main();
}

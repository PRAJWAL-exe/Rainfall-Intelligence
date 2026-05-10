import re

with open('smart_tourism_rainfall_mvp.html', 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Add Leaflet to head
head_add = """
<!-- Leaflet CSS & JS -->
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<style>
.custom-tooltip {
  background: var(--card);
  color: var(--text);
  border: 1px solid rgba(255,255,255,0.2);
  border-radius: 8px;
  padding: 8px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.5);
}
.leaflet-container { font-family: 'DM Sans', sans-serif; background: #0d1117; }
/* Override leaflet tooltip defaults */
.leaflet-tooltip.custom-tooltip {
  background-color: var(--card);
  border-color: var(--border);
  color: var(--text);
}
.leaflet-tooltip-top.custom-tooltip::before {
  border-top-color: var(--card);
}
</style>
"""
if '<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />' not in html:
    html = html.replace('</head>', head_add + '\n</head>')

# 2. Replace #landing HTML
landing_html = """
<!-- ── LANDING / EXPLORER ── -->
<div id="landing" style="display:flex; padding:0; height:100vh;">
  <!-- Filter Sidebar -->
  <div class="sidebar" style="width: 380px; background: var(--card); border-right: 1px solid var(--border); padding: 2rem; display:flex; flex-direction:column; gap:1.5rem; overflow-y:auto; z-index:10; box-shadow: 4px 0 20px rgba(0,0,0,0.5);">
    <div>
      <div class="landing-badge" style="margin-bottom:1rem;"><i class="ti ti-cloud-rain"></i> RainSmart India</div>
      <h2 style="font-family:'Syne'; font-size:2.2rem; margin-bottom:0.5rem; background: linear-gradient(135deg, #42a5f5, #10b981); -webkit-background-clip: text; -webkit-text-fill-color: transparent; line-height:1.1;">Heatmap Explorer</h2>
      <p style="font-size:0.9rem; color:var(--muted); line-height:1.5;">Filter and explore climate data interactively across thousands of stations.</p>
    </div>

    <div class="filter-group">
      <label style="font-size:0.85rem; color:var(--muted); text-transform:uppercase; letter-spacing:0.05em; font-weight:600; margin-bottom:0.5rem; display:block;">Search City / District</label>
      <div class="search-box" style="max-width:none;">
        <input class="search-input" id="city-input" type="text" placeholder="e.g. Mumbai, Srinagar" style="padding:12px 40px 12px 16px; font-size:0.9rem;" />
        <button class="search-btn" onclick="startSearch()" style="width:34px; height:34px; right:4px;">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><circle cx="11" cy="11" r="8"/><path d="M21 21l-4.35-4.35"/></svg>
        </button>
      </div>
    </div>

    <div class="filter-group">
      <label style="font-size:0.85rem; color:var(--muted); text-transform:uppercase; letter-spacing:0.05em; font-weight:600; margin-bottom:0.5rem; display:block;">Time / Month</label>
      <select id="filter-month" onchange="updateExplorerMap()" style="width:100%; background:var(--card2); border:1px solid var(--border); color:var(--text); padding:10px; border-radius:8px; font-family:'DM Sans'; outline:none; cursor:pointer;">
        <option value="0">January</option><option value="1">February</option><option value="2">March</option>
        <option value="3">April</option><option value="4">May</option><option value="5">June</option>
        <option value="6">July</option><option value="7">August</option><option value="8">September</option>
        <option value="9">October</option><option value="10">November</option><option value="11">December</option>
      </select>
    </div>

    <div class="filter-group">
      <label style="font-size:0.85rem; color:var(--muted); text-transform:uppercase; letter-spacing:0.05em; font-weight:600; margin-bottom:0.5rem; display:block;">Climate Metric</label>
      <select id="filter-metric" onchange="updateExplorerMap()" style="width:100%; background:var(--card2); border:1px solid var(--border); color:var(--text); padding:10px; border-radius:8px; font-family:'DM Sans'; outline:none; cursor:pointer;">
        <option value="rainfall">Rainfall Volume (mm)</option>
        <option value="temp">Average Temperature (°C)</option>
        <option value="humidity">Wind Speed (km/h)</option>
        <option value="rainyDays">Rainy Days</option>
      </select>
    </div>

    <div class="filter-group">
      <label style="font-size:0.85rem; color:var(--muted); text-transform:uppercase; letter-spacing:0.05em; font-weight:600; margin-bottom:0.5rem; display:block;">Max Intensity Filter</label>
      <div style="display:flex; justify-content:space-between; font-size:12px; color:var(--muted); margin-bottom:5px;">
        <span id="range-val-min">0</span>
        <span id="range-val-max" style="color:var(--accent); font-weight:600;">Max</span>
      </div>
      <input type="range" id="filter-range" min="1" max="100" value="100" style="width:100%; cursor:pointer;" oninput="updateExplorerMap()">
    </div>

    <div style="margin-top:auto;">
      <div class="legend" style="background:var(--card2); padding:15px; border-radius:10px; border:1px solid var(--border);">
        <div style="font-size:12px; color:var(--muted); margin-bottom:10px; font-weight:600;">INTENSITY SCALE</div>
        <div style="display:flex; height:8px; border-radius:4px; background:linear-gradient(to right, #bbdefb, #42a5f5, #1565c0, #0a3d6b, #ef4444); margin-bottom:5px;"></div>
        <div style="display:flex; justify-content:space-between; font-size:10px; color:var(--muted);">
          <span>Low</span><span>Moderate</span><span>Extreme</span>
        </div>
      </div>
    </div>
  </div>

  <!-- Map Area -->
  <div id="explorer-map" style="flex:1; height:100vh; position:relative; z-index:1;"></div>
</div>
"""
# Replace the content of #landing completely.
landing_start = html.find('<!-- ── LANDING ── -->')
dash_start = html.find('<!-- ── DASHBOARD ── -->')
if landing_start != -1 and dash_start != -1:
    html = html[:landing_start] + landing_html + '\n' + html[dash_start:]

# 3. Add leaflet map logic
js_add = """
let explorerMap = null;
let explorerMarkers = [];

function initExplorerMap() {
  explorerMap = L.map('explorer-map', {zoomControl: false}).setView([22.0, 79.0], 5);
  L.control.zoom({ position: 'topright' }).addTo(explorerMap);
  L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
    attribution: '&copy; CARTO',
    subdomains: 'abcd',
    maxZoom: 10
  }).addTo(explorerMap);

  document.getElementById('filter-month').value = currentMonth;
  updateExplorerMap();
}

function updateExplorerMap() {
  if (!explorerMap) return;

  const m = parseInt(document.getElementById('filter-month').value);
  currentMonth = m;
  const metric = document.getElementById('filter-metric').value;
  const rangePct = document.getElementById('filter-range').value / 100;
  
  let maxVal = 0;
  Object.values(cityData).forEach(d => {
    if (d[metric] && d[metric][m] > maxVal) maxVal = d[metric][m];
  });
  
  const unit = metric==='temp'?'°C':metric==='rainfall'?'mm':metric==='humidity'?'km/h':' days';
  document.getElementById('range-val-max').textContent = Math.round(maxVal * rangePct) + unit;
  const threshold = maxVal * rangePct;

  explorerMarkers.forEach(mk => explorerMap.removeLayer(mk));
  explorerMarkers = [];

  Object.entries(cityData).forEach(([name, d]) => {
    if (!d.lat || !d.lng) return;
    const val = d[metric][m];
    
    if (val > threshold) return; 

    let color = '#bbdefb';
    let radius = 6;
    const intensity = maxVal > 0 ? val / maxVal : 0;
    
    if (metric === 'rainfall') {
      if (val < 20) { color = '#bbdefb'; radius=5; }
      else if (val < 100) { color = '#42a5f5'; radius=6; }
      else if (val < 300) { color = '#1565c0'; radius=8; }
      else if (val < 600) { color = '#0a3d6b'; radius=10; }
      else { color = '#ef4444'; radius=12; }
      if (val === 0) { color = 'rgba(255,255,255,0.1)'; radius=3; }
    } else if (metric === 'temp') {
      if (val < 10) { color = '#42a5f5'; radius=6; }
      else if (val < 25) { color = '#10b981'; radius=7; }
      else if (val < 35) { color = '#f59e0b'; radius=8; }
      else { color = '#ef4444'; radius=10; }
    } else {
      if (intensity < 0.2) color = '#bbdefb';
      else if (intensity < 0.5) color = '#42a5f5';
      else if (intensity < 0.8) color = '#f59e0b';
      else color = '#ef4444';
      radius = 7;
    }

    const mk = L.circleMarker([d.lat, d.lng], {
      radius: radius,
      fillColor: color,
      color: color,
      weight: 1,
      opacity: 0.8,
      fillOpacity: 0.7
    }).addTo(explorerMap);

    mk.bindTooltip(`
      <div style="font-family:'DM Sans'; font-size:13px; text-align:left; min-width:140px;">
        <strong style="display:block; margin-bottom:6px; font-size:14px; border-bottom:1px solid rgba(255,255,255,0.1); padding-bottom:6px; color:#58a6ff;">${name}</strong>
        <div style="display:flex; justify-content:space-between; margin-bottom:4px;"><span>Rainfall:</span> <strong>${d.rainfall[m]}mm</strong></div>
        <div style="display:flex; justify-content:space-between; margin-bottom:4px;"><span>Temp:</span> <strong>${d.temp[m]}°C</strong></div>
        <div style="display:flex; justify-content:space-between; margin-bottom:4px;"><span>Wind:</span> <strong>${d.humidity[m]}km/h</strong></div>
        <div style="display:flex; justify-content:space-between;"><span>Rainy Days:</span> <strong>${d.rainyDays[m]}</strong></div>
        <div style="margin-top:8px; font-size:11px; color:#10b981; text-align:center;">Click for full dashboard</div>
      </div>
    `, { direction: 'top', className: 'custom-tooltip' });

    mk.on('click', () => {
      switchCity(name);
    });

    explorerMarkers.push(mk);
  });
}
"""

if 'initExplorerMap()' not in html:
    html = html.replace('initApp();', js_add + '\ninitApp();')
    html = html.replace("overlay.querySelector('.loader-text').textContent = \"Fetching rainfall analytics...\";", 
                        "overlay.querySelector('.loader-text').textContent = \"Fetching rainfall analytics...\";\n  initExplorerMap();")

html = html.replace('setupMonthChips();', '// setupMonthChips();')
html = html.replace("document.getElementById('landing').style.display = 'flex';", 
                    "document.getElementById('landing').style.display = 'flex'; if(explorerMap) setTimeout(()=>explorerMap.invalidateSize(), 100);")


with open('smart_tourism_rainfall_mvp.html', 'w', encoding='utf-8') as f:
    f.write(html)

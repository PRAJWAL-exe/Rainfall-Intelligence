import re

with open('smart_tourism_rainfall_mvp.html', 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Add Leaflet CSS/JS to <head>
leaflet_head = """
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
    html = html.replace('</head>', leaflet_head + '</head>')

# 2. Replace the old SVG map card with the new Leaflet map card
old_card = """    <!-- India Heatmap -->
    <div class="card">
      <div class="card-title"><i class="ti ti-map"></i> India Rainfall Heatmap</div>
      <div id="map-container">
        <svg id="india-map" viewBox="0 0 400 460" width="100%" style="display:block">
          <!-- Simplified India state shapes as circles/ellipses with labels -->
        </svg>
        <div class="map-legend">
          <span>Low</span>
          <div class="legend-bar"></div>
          <span>High</span>
        </div>
      </div>
    </div>"""

new_card = """    <!-- India Heatmap -->
    <div class="card">
      <div class="card-title" style="display:flex; justify-content:space-between; align-items:center;">
        <span><i class="ti ti-map"></i> Interactive India Heatmap</span>
        <select id="map-metric-select" onchange="updateDashboardMap()" style="background:var(--card2); border:1px solid var(--border); color:var(--text); padding:4px 8px; border-radius:6px; font-size:11px; outline:none; cursor:pointer;">
          <option value="rainfall">Rainfall (mm)</option>
          <option value="temp">Temperature (°C)</option>
          <option value="humidity">Wind Speed (km/h)</option>
          <option value="rainyDays">Rainy Days</option>
        </select>
      </div>
      <div id="dashboard-map" style="height: 350px; width: 100%; border-radius: 8px; margin-bottom: 10px; z-index: 1;"></div>
      <div class="map-legend">
        <span>Low</span>
        <div class="legend-bar" id="heatmap-legend-bar" style="background:linear-gradient(to right, #bbdefb, #42a5f5, #1565c0, #0a3d6b, #ef4444);"></div>
        <span>Extreme</span>
      </div>
    </div>"""

html = html.replace(old_card, new_card)

# 3. Replace renderMap(d) call in renderDashboard()
html = html.replace('renderMap(d);', 'updateDashboardMap();')

# 4. Remove old map rendering functions and replace with Leaflet logic
# The old functions are: renderMap, getRainfallColor, renderStateBlobs, renderCityDots
# We will use regex to remove them, from 'function renderMap(activeCity) {' to the end of 'renderCityDots' block

start_idx = html.find('function renderMap(activeCity) {')
end_idx = html.find('function switchCity(name) {')

if start_idx != -1 and end_idx != -1:
    leaflet_js = """let dashboardMap = null;
let dashboardMarkers = [];

function updateDashboardMap() {
  if (!dashboardMap) {
    dashboardMap = L.map('dashboard-map', {zoomControl: false}).setView([22.0, 79.0], 4);
    L.control.zoom({ position: 'topright' }).addTo(dashboardMap);
    L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
      attribution: '&copy; CARTO',
      subdomains: 'abcd',
      maxZoom: 10
    }).addTo(dashboardMap);
    
    // Fix for Leaflet map not sizing properly in a hidden div
    setTimeout(() => dashboardMap.invalidateSize(), 300);
  }

  const m = currentMonth;
  const metric = document.getElementById('map-metric-select').value;
  
  let maxVal = 0;
  Object.values(cityData).forEach(d => {
    if (d[metric] && d[metric][m] > maxVal) maxVal = d[metric][m];
  });

  dashboardMarkers.forEach(mk => dashboardMap.removeLayer(mk));
  dashboardMarkers = [];

  Object.entries(cityData).forEach(([name, d]) => {
    if (!d.lat || !d.lng) return;
    const val = d[metric][m];
    
    let color = '#bbdefb';
    let radius = name === currentCity ? 10 : 5; // Highlight active city
    let zIndexOffset = name === currentCity ? 1000 : 0;
    
    const intensity = maxVal > 0 ? val / maxVal : 0;
    
    if (metric === 'rainfall') {
      if (val < 20) { color = '#bbdefb'; if(radius===5) radius=4; }
      else if (val < 100) { color = '#42a5f5'; if(radius===5) radius=5; }
      else if (val < 300) { color = '#1565c0'; if(radius===5) radius=6; }
      else if (val < 600) { color = '#0a3d6b'; if(radius===5) radius=8; }
      else { color = '#ef4444'; if(radius===5) radius=10; }
      if (val === 0) { color = 'rgba(255,255,255,0.1)'; if(radius===5) radius=2; }
    } else if (metric === 'temp') {
      if (val < 10) { color = '#42a5f5'; }
      else if (val < 25) { color = '#10b981'; }
      else if (val < 35) { color = '#f59e0b'; }
      else { color = '#ef4444'; }
    } else {
      if (intensity < 0.2) color = '#bbdefb';
      else if (intensity < 0.5) color = '#42a5f5';
      else if (intensity < 0.8) color = '#f59e0b';
      else color = '#ef4444';
    }

    const mk = L.circleMarker([d.lat, d.lng], {
      radius: radius,
      fillColor: color,
      color: name === currentCity ? '#fff' : color, // White border for active city
      weight: name === currentCity ? 2 : 1,
      opacity: name === currentCity ? 1 : 0.8,
      fillOpacity: name === currentCity ? 1 : 0.7
    }).addTo(dashboardMap);
    
    if (name === currentCity) mk.bringToFront();

    mk.bindTooltip(`
      <div style="font-family:'DM Sans'; font-size:13px; text-align:left; min-width:120px;">
        <strong style="display:block; margin-bottom:4px; font-size:14px; border-bottom:1px solid rgba(255,255,255,0.1); padding-bottom:4px; color:#58a6ff;">${name}</strong>
        ${metric === 'rainfall' ? `Rainfall: <strong>${d.rainfall[m]}mm</strong>` : 
          metric === 'temp' ? `Temp: <strong>${d.temp[m]}°C</strong>` : 
          metric === 'humidity' ? `Wind Speed: <strong>${d.humidity[m]}km/h</strong>` :
          `Rainy Days: <strong>${d.rainyDays[m]}</strong>`}
      </div>
    `, { direction: 'top', className: 'custom-tooltip' });

    mk.on('click', () => {
      switchCity(name);
    });

    dashboardMarkers.push(mk);
  });
}

"""
    html = html[:start_idx] + leaflet_js + html[end_idx:]

with open('smart_tourism_rainfall_mvp.html', 'w', encoding='utf-8') as f:
    f.write(html)

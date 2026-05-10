import re

# We will read the current file
with open('smart_tourism_rainfall_mvp.html', 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Remove Leaflet CSS & JS from head
leaflet_head = """<!-- Leaflet CSS & JS -->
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
</style>"""
html = html.replace(leaflet_head, '')

# 2. Revert #landing
original_landing = """<!-- ── LANDING ── -->
<div id="landing">
  <div class="landing-badge">
    <i class="ti ti-cloud-rain"></i>
    Smart Tourism Analytics · India
  </div>

  <h1 class="landing-title">
    Explore India Through<br><span>Rainfall Intelligence</span>
  </h1>

  <p class="landing-sub">
    Statistical analysis of rainfall, temperature & humidity data to help you plan the perfect trip anywhere in India.
  </p>

  <div class="search-box">
    <input class="search-input" id="city-input" type="text" placeholder="Enter a city — Mumbai, Goa, Shimla…" />
    <button class="search-btn" onclick="startSearch()">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round">
        <circle cx="11" cy="11" r="8"/><path d="M21 21l-4.35-4.35"/>
      </svg>
    </button>
  </div>

  <div class="month-row" id="month-row">
  </div>

  <div style="margin-top: 1rem; font-size: 12px; color: var(--muted);">or explore a popular city</div>
  <div class="quick-cities">
    <div class="city-pill" onclick="quickCity('Mumbai')">🌊 Mumbai</div>
    <div class="city-pill" onclick="quickCity('Goa')">🏖️ Goa</div>
    <div class="city-pill" onclick="quickCity('Shimla')">⛰️ Shimla</div>
    <div class="city-pill" onclick="quickCity('Jaipur')">🏯 Jaipur</div>
    <div class="city-pill" onclick="quickCity('Chennai')">🌴 Chennai</div>
    <div class="city-pill" onclick="quickCity('Darjeeling')">☕ Darjeeling</div>
    <div class="city-pill" onclick="quickCity('Udaipur')">🦚 Udaipur</div>
    <div class="city-pill" onclick="quickCity('Leh')">🏔️ Leh</div>
  </div>
</div>"""

explorer_start = html.find('<!-- ── LANDING / EXPLORER ── -->')
dash_start = html.find('<!-- ── DASHBOARD ── -->')
if explorer_start != -1 and dash_start != -1:
    html = html[:explorer_start] + original_landing + '\n\n' + html[dash_start:]

# 3. Restore JS
html = html.replace('// setupMonthChips();', 'setupMonthChips();')
html = html.replace('initExplorerMap();', '')
html = html.replace("document.getElementById('landing').style.display = 'flex'; if(explorerMap) setTimeout(()=>explorerMap.invalidateSize(), 100);", "document.getElementById('landing').style.display = 'flex';")

# 4. Remove leaflet init functions from the end
leaflet_js_start = html.find('let explorerMap = null;')
if leaflet_js_start != -1:
    # find where initApp() is called at the end
    init_call = html.find('initApp();', leaflet_js_start)
    if init_call != -1:
        html = html[:leaflet_js_start] + html[init_call:]

with open('smart_tourism_rainfall_mvp.html', 'w', encoding='utf-8') as f:
    f.write(html)

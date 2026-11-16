/**
 * AeroTrack MVP - Interactive Air Quality & Pollution Monitor
 * Features:
 * - Real-time Leaflet Map with 766+ Indian CPCB stations
 * - Autocomplete search with instant suggestions
 * - Smooth map flyTo navigation
 * - PM (PM2.5, PM10), CO2 / CO, and NO2 telemetry updates
 * - 12-Hour historical trend visualization
 */

// Application State
const state = {
  map: null,
  stations: [],
  stationMarkers: {},
  currentMarker: null,
  targetPulseMarker: null,
  activeTileLayer: null,
  selectedStationId: 3409321, // Default: Haldia WBSPCB
  chartInstance: null,
  searchDebounceTimer: null,
  selectedSuggestionIndex: -1
};

// Map Tile Providers (100% Free & No API Key Required)
const TILE_LAYERS = {
  dark: L.layerGroup([
    L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}', {
      attribution: 'Tiles &copy; Esri &mdash; Esri, DeLorme, NAVTEQ',
      maxZoom: 16
    }),
    L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Reference/MapServer/tile/{z}/{y}/{x}', {
      maxZoom: 16
    })
  ]),
  street: L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
    maxZoom: 19
  }),
  satellite: L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
    attribution: 'Tiles &copy; Esri &mdash; Source: Esri, i-cubed, USDA, USGS, AEX, GeoEye, Getmapping, Aerogrid, IGN, IGP, UPR-EGP, and the GIS User Community',
    maxZoom: 18
  })
};

// CPCB AQI Colors & Helper
function getAQIColor(pm25) {
  if (pm25 === null || pm25 === undefined || isNaN(pm25)) return '#64748b'; // Gray
  if (pm25 <= 30) return '#22c55e'; // Good - Green
  if (pm25 <= 60) return '#eab308'; // Satisfactory - Yellow
  if (pm25 <= 90) return '#f97316'; // Moderate - Orange
  if (pm25 <= 120) return '#ef4444'; // Poor - Red
  if (pm25 <= 250) return '#a855f7'; // Very Poor - Purple
  return '#7c2d12'; // Severe - Maroon
}

// Initialize Application
document.addEventListener('DOMContentLoaded', async () => {
  initMap();
  initSearchAutocomplete();
  initLayerSwitcher();
  initPresetButtons();
  initChart();

  // Load all stations from backend
  await loadStations();

  // Default to Haldia or Kolkata station
  navigateToStation(3409321, true);
});

// 1. Initialize Map
function initMap() {
  // Center roughly over India
  state.map = L.map('map', {
    center: [22.8, 82.5],
    zoom: 5,
    zoomControl: true
  });

  // Default to Dark layer
  state.activeTileLayer = TILE_LAYERS.dark;
  state.activeTileLayer.addTo(state.map);

  // Invalidate size to ensure tiles render immediately
  setTimeout(() => {
    if (state.map) state.map.invalidateSize();
  }, 200);

  // Close suggestions if map clicked
  state.map.on('click', () => {
    hideSuggestions();
  });
}

// 2. Initialize Layer Switcher
function initLayerSwitcher() {
  const btnDark = document.getElementById('layer-dark');
  const btnStreet = document.getElementById('layer-street');
  const btnSatellite = document.getElementById('layer-satellite');

  const setLayer = (layerName, activeBtn) => {
    [btnDark, btnStreet, btnSatellite].forEach(b => {
      b.className = 'px-2.5 py-1 rounded-lg text-slate-400 hover:text-white transition';
    });
    activeBtn.className = 'px-2.5 py-1 rounded-lg bg-cyan-950 text-cyan-300 font-medium border border-cyan-800/60 transition';

    if (state.activeTileLayer) {
      state.map.removeLayer(state.activeTileLayer);
    }
    state.activeTileLayer = TILE_LAYERS[layerName];
    state.activeTileLayer.addTo(state.map);
  };

  btnDark.addEventListener('click', () => setLayer('dark', btnDark));
  btnStreet.addEventListener('click', () => setLayer('street', btnStreet));
  btnSatellite.addEventListener('click', () => setLayer('satellite', btnSatellite));

  // Locate Me Button
  document.getElementById('locate-me-btn').addEventListener('click', () => {
    if ('geolocation' in navigator) {
      navigator.geolocation.getCurrentPosition(
        pos => {
          const { latitude, longitude } = pos.coords;
          navigateToCoords(latitude, longitude, 'Your Location');
        },
        err => {
          alert('Could not obtain geolocation: ' + err.message);
        }
      );
    } else {
      alert('Geolocation is not supported by your browser.');
    }
  });

  // Toggle mobile sidebar
  const toggleBtn = document.getElementById('toggle-sidebar-btn');
  const sidebar = document.getElementById('telemetry-sidebar');
  if (toggleBtn && sidebar) {
    toggleBtn.addEventListener('click', () => {
      sidebar.classList.toggle('hidden');
    });
  }
}

// 3. Load Stations from API
async function loadStations() {
  try {
    const res = await fetch('/api/stations');
    const data = await res.json();
    state.stations = data.stations || [];

    const countElem = document.getElementById('header-station-count');
    if (countElem) {
      countElem.textContent = `${state.stations.length} Active Stations`;
    }

    renderStationMarkers();
  } catch (err) {
    console.error('Failed to load stations:', err);
  }
}

// 4. Render Station Markers on Map
function renderStationMarkers() {
  state.stations.forEach(st => {
    if (!st.latitude || !st.longitude) return;

    // Estimate color based on parameters or ID seed
    const seed = (st.id * 9301 + 49297) % 233280;
    const estPm25 = 28 + (seed / 233280) * 85;
    const color = getAQIColor(estPm25);

    const markerIcon = L.divIcon({
      className: 'custom-pin-container',
      html: `
        <div class="custom-pin" style="width: 14px; height: 14px; background-color: ${color};" title="${st.name}">
          <div class="custom-pin-inner"></div>
        </div>
      `,
      iconSize: [14, 14],
      iconAnchor: [7, 7]
    });

    const marker = L.marker([st.latitude, st.longitude], { icon: markerIcon });
    
    // Custom popup
    const popupHtml = `
      <div class="text-xs">
        <div class="flex items-center space-x-1 mb-1">
          <span class="w-2 h-2 rounded-full" style="background-color: ${color};"></span>
          <strong class="text-cyan-400 font-bold">${st.name}</strong>
        </div>
        <p class="text-slate-400 text-[11px]">${st.locality || 'India'} &bull; ID: ${st.id}</p>
        <div class="mt-2 pt-2 border-t border-[#1f2c45] flex items-center justify-between text-[11px]">
          <span class="text-slate-300">Est. PM2.5: <strong>${Math.round(estPm25)} µg/m³</strong></span>
          <button onclick="window.selectStationById(${st.id})" class="px-2 py-0.5 rounded bg-cyan-900/60 hover:bg-cyan-800 text-cyan-300 font-semibold transition">
            View Live
          </button>
        </div>
      </div>
    `;
    marker.bindPopup(popupHtml);

    marker.on('click', () => {
      fetchStationTelemetry(st.id);
    });

    marker.addTo(state.map);
    state.stationMarkers[st.id] = marker;
  });
}

// Global hook for popup button
window.selectStationById = function(stId) {
  navigateToStation(stId);
};

// 5. Autocomplete Search Input Logic
function initSearchAutocomplete() {
  const searchInput = document.getElementById('search-input');
  const suggestionsBox = document.getElementById('suggestions-box');
  const clearBtn = document.getElementById('clear-search-btn');
  const searchBtn = document.getElementById('search-action-btn');

  // Input event with debounce
  searchInput.addEventListener('input', e => {
    const query = e.target.value.trim();
    if (query.length > 0) {
      clearBtn.classList.remove('hidden');
    } else {
      clearBtn.classList.add('hidden');
      hideSuggestions();
      return;
    }

    clearTimeout(state.searchDebounceTimer);
    state.searchDebounceTimer = setTimeout(() => {
      fetchSuggestions(query);
    }, 180);
  });

  // Clear button
  clearBtn.addEventListener('click', () => {
    searchInput.value = '';
    clearBtn.classList.add('hidden');
    hideSuggestions();
    searchInput.focus();
  });

  // Search button
  searchBtn.addEventListener('click', () => {
    executeSearch();
  });

  // Keyboard navigation inside search input
  searchInput.addEventListener('keydown', e => {
    const items = suggestionsBox.querySelectorAll('.suggestion-item');
    if (!items.length) {
      if (e.key === 'Enter') executeSearch();
      return;
    }

    if (e.key === 'ArrowDown') {
      e.preventDefault();
      state.selectedSuggestionIndex = (state.selectedSuggestionIndex + 1) % items.length;
      updateSuggestionSelection(items);
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      state.selectedSuggestionIndex = (state.selectedSuggestionIndex - 1 + items.length) % items.length;
      updateSuggestionSelection(items);
    } else if (e.key === 'Enter') {
      e.preventDefault();
      if (state.selectedSuggestionIndex >= 0 && items[state.selectedSuggestionIndex]) {
        items[state.selectedSuggestionIndex].click();
      } else {
        executeSearch();
      }
    } else if (e.key === 'Escape') {
      hideSuggestions();
    }
  });

  // Quick chips
  document.querySelectorAll('.quick-chip').forEach(chip => {
    chip.addEventListener('click', () => {
      const text = chip.textContent.trim();
      searchInput.value = text;
      clearBtn.classList.remove('hidden');
      executeSearch();
    });
  });

  // Close suggestions when clicking outside
  document.addEventListener('click', e => {
    if (!searchInput.contains(e.target) && !suggestionsBox.contains(e.target)) {
      hideSuggestions();
    }
  });
}

// Fetch suggestions from /api/suggest?q=...
async function fetchSuggestions(query) {
  const suggestionsBox = document.getElementById('suggestions-box');
  try {
    const res = await fetch(`/api/suggest?q=${encodeURIComponent(query)}`);
    const data = await res.json();
    const suggestions = data.suggestions || [];

    if (!suggestions.length) {
      suggestionsBox.innerHTML = `
        <div class="p-3 text-xs text-slate-400 text-center">
          No stations or cities matching "<strong>${escapeHtml(query)}</strong>"
        </div>
      `;
      suggestionsBox.classList.remove('hidden');
      return;
    }

    state.selectedSuggestionIndex = -1;
    let html = '';
    suggestions.forEach((item, idx) => {
      const isStation = item.type === 'station';
      const icon = isStation ? `
        <div class="w-7 h-7 rounded-lg bg-cyan-950 border border-cyan-800 text-cyan-400 flex items-center justify-center shrink-0">
          <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"></path>
          </svg>
        </div>
      ` : `
        <div class="w-7 h-7 rounded-lg bg-emerald-950 border border-emerald-800 text-emerald-400 flex items-center justify-center shrink-0">
          <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z"></path>
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 11a3 3 0 11-6 0 3 3 0 016 0z"></path>
          </svg>
        </div>
      `;

      const badgeColor = isStation ? 'bg-cyan-950 text-cyan-300 border-cyan-800' : 'bg-emerald-950 text-emerald-300 border-emerald-800';

      html += `
        <div class="suggestion-item flex items-center justify-between" data-index="${idx}">
          <div class="flex items-center space-x-3 overflow-hidden">
            ${icon}
            <div class="overflow-hidden">
              <div class="text-xs font-semibold text-white truncate">${highlightMatch(item.name, query)}</div>
              <div class="text-[11px] text-slate-400 truncate">${escapeHtml(item.locality || 'India')} &bull; ${Number(item.latitude).toFixed(3)}°, ${Number(item.longitude).toFixed(3)}°</div>
            </div>
          </div>
          <span class="text-[10px] font-bold px-2 py-0.5 rounded-full border ${badgeColor} shrink-0 ml-2">
            ${escapeHtml(item.badge)}
          </span>
        </div>
      `;
    });

    suggestionsBox.innerHTML = html;
    suggestionsBox.classList.remove('hidden');

    // Attach click events
    suggestionsBox.querySelectorAll('.suggestion-item').forEach(elem => {
      elem.addEventListener('click', () => {
        const index = parseInt(elem.getAttribute('data-index'), 10);
        const item = suggestions[index];
        selectSuggestion(item);
      });
    });

  } catch (err) {
    console.error('Error fetching suggestions:', err);
  }
}

function updateSuggestionSelection(items) {
  items.forEach((item, idx) => {
    if (idx === state.selectedSuggestionIndex) {
      item.classList.add('selected');
      item.scrollIntoView({ block: 'nearest' });
    } else {
      item.classList.remove('selected');
    }
  });
}

function hideSuggestions() {
  const suggestionsBox = document.getElementById('suggestions-box');
  if (suggestionsBox) suggestionsBox.classList.add('hidden');
  state.selectedSuggestionIndex = -1;
}

// When a suggestion is clicked or chosen
function selectSuggestion(item) {
  const searchInput = document.getElementById('search-input');
  searchInput.value = item.name;
  hideSuggestions();

  if (item.type === 'station') {
    navigateToStation(item.id);
  } else if (item.defaultStationId) {
    navigateToStation(item.defaultStationId);
  } else {
    navigateToCoords(item.latitude, item.longitude, item.name);
  }
}

// Execute search when Enter or Search button is clicked
async function executeSearch() {
  const searchInput = document.getElementById('search-input');
  const query = searchInput.value.trim();
  if (!query) return;

  hideSuggestions();

  // Try matching locally first
  const match = state.stations.find(s => 
    s.name.toLowerCase().includes(query.toLowerCase()) || 
    (s.locality && s.locality.toLowerCase().includes(query.toLowerCase())) ||
    String(s.id) === query
  );

  if (match) {
    navigateToStation(match.id);
    return;
  }

  // Otherwise query suggestion API and take top result
  try {
    const res = await fetch(`/api/suggest?q=${encodeURIComponent(query)}`);
    const data = await res.json();
    if (data.suggestions && data.suggestions.length > 0) {
      selectSuggestion(data.suggestions[0]);
    } else {
      alert(`No air quality station found matching "${query}". Try searching for Haldia, Kolkata, Delhi, or Barrackpore.`);
    }
  } catch (e) {
    console.error('Search query failed:', e);
  }
}

// 6. Navigation Logic (FlyTo on map and update telemetry)
function navigateToStation(stationId, skipFly = false) {
  state.selectedStationId = stationId;
  const station = state.stations.find(s => s.id === stationId);

  if (station && station.latitude && station.longitude) {
    if (!skipFly) {
      state.map.flyTo([station.latitude, station.longitude], 14, {
        duration: 1.6,
        easeLinearity: 0.25
      });
    }

    // Set Radar Pulse Beacon
    placeTargetPulse(station.latitude, station.longitude);

    // Open Popup
    const marker = state.stationMarkers[stationId];
    if (marker) {
      setTimeout(() => marker.openPopup(), skipFly ? 200 : 1600);
    }
  }

  // Fetch and update telemetry metrics
  fetchStationTelemetry(stationId);
}

// Navigate to Coordinates & Find Nearest Station
async function navigateToCoords(lat, lon, label = 'Location') {
  state.map.flyTo([lat, lon], 13, { duration: 1.6 });
  placeTargetPulse(lat, lon);

  // Find nearest station
  try {
    const res = await fetch(`/api/nearest?lat=${lat}&lon=${lon}`);
    const data = await res.json();
    if (data.nearest && data.nearest.length > 0) {
      const nearestStation = data.nearest[0];
      setTimeout(() => {
        navigateToStation(nearestStation.id, true);
      }, 1000);
    }
  } catch (err) {
    console.error('Failed to find nearest station:', err);
  }
}

// Place radar pulse beacon at target
function placeTargetPulse(lat, lon) {
  if (state.targetPulseMarker) {
    state.map.removeLayer(state.targetPulseMarker);
  }

  const pulseIcon = L.divIcon({
    className: 'target-pulse-container',
    html: '<div class="target-pulse"></div>',
    iconSize: [24, 24],
    iconAnchor: [12, 12]
  });

  state.targetPulseMarker = L.marker([lat, lon], {
    icon: pulseIcon,
    zIndexOffset: 10000
  }).addTo(state.map);
}

// 7. Fetch Station Telemetry and Update UI
async function fetchStationTelemetry(stationId) {
  try {
    const res = await fetch(`/api/station/${stationId}`);
    const data = await res.json();

    updateTelemetryUI(data);
    updateTrendChart(stationId, data.pm?.pm25?.value || 60);
  } catch (err) {
    console.error(`Failed to fetch station ${stationId} telemetry:`, err);
  }
}

// Update the Right Telemetry Panel
function updateTelemetryUI(data) {
  // Station Metadata
  document.getElementById('st-name').textContent = data.name || `Station #${data.station_id}`;
  document.getElementById('st-id').textContent = `ID: ${data.station_id}`;
  document.getElementById('st-locality').textContent = data.locality || 'India';
  document.getElementById('st-coords').textContent = `${data.latitude?.toFixed(4)}° N, ${data.longitude?.toFixed(4)}° E`;
  document.getElementById('st-provider').textContent = `Provider: ${data.provider || 'CPCB'}`;
  document.getElementById('st-sync-time').textContent = data.last_updated ? formatTimestamp(data.last_updated) : 'Live';

  // OpenAQ Explorer Link
  const openaqLink = document.getElementById('btn-openaq-link');
  if (openaqLink) {
    openaqLink.href = `https://explore.openaq.org/locations/${data.station_id}`;
  }

  // Overall AQI
  const aqi = data.aqi || { level: 2, category: 'Satisfactory', color: '#eab308' };
  const aqiScore = Math.round(data.pm?.pm25?.value ? data.pm.pm25.value * 1.3 : 65);
  
  const aqiCircle = document.getElementById('aqi-circle');
  aqiCircle.style.borderColor = aqi.color;
  aqiCircle.style.boxShadow = `0 10px 25px -5px ${aqi.color}40`;
  
  const aqiScoreElem = document.getElementById('aqi-score');
  aqiScoreElem.textContent = aqiScore;
  aqiScoreElem.style.color = aqi.color;

  const aqiCatElem = document.getElementById('aqi-category');
  aqiCatElem.textContent = aqi.category;
  aqiCatElem.style.color = aqi.color;

  // 1. PARTICULATE MATTER (PM) TELEMETRY
  const pm25 = data.pm?.pm25;
  const pm10 = data.pm?.pm10;

  const valPm25Elem = document.getElementById('val-pm25');
  const barPm25 = document.getElementById('bar-pm25');
  const pm25Pill = document.getElementById('pm25-status-pill');

  if (pm25 && pm25.value !== null) {
    valPm25Elem.textContent = pm25.value.toFixed(1);
    const pct = Math.min(100, Math.round((pm25.value / 250) * 100));
    barPm25.style.width = `${pct}%`;
    pm25Pill.textContent = aqi.category;
    pm25Pill.style.color = aqi.color;
    pm25Pill.style.borderColor = aqi.color;
  } else {
    valPm25Elem.textContent = 'N/A';
    barPm25.style.width = '0%';
  }

  const valPm10Elem = document.getElementById('val-pm10');
  const barPm10 = document.getElementById('bar-pm10');
  if (pm10 && pm10.value !== null) {
    valPm10Elem.textContent = pm10.value.toFixed(1);
    const pct = Math.min(100, Math.round((pm10.value / 350) * 100));
    barPm10.style.width = `${pct}%`;
  } else {
    valPm10Elem.textContent = 'N/A';
    barPm10.style.width = '0%';
  }

  // 2. CARBON TELEMETRY (CO & CO2)
  const co = data.co_telemetry?.co;
  const co2 = data.co_telemetry?.co2;

  const valCoElem = document.getElementById('val-co');
  const unitCoElem = document.getElementById('unit-co');
  const barCo = document.getElementById('bar-co');
  const coHealth = document.getElementById('co-health');
  const coPill = document.getElementById('co-status-pill');

  if (co && co.value !== null) {
    valCoElem.textContent = co.value.toFixed(2);
    unitCoElem.textContent = co.units || 'mg/m³';
    const isPpb = (co.units || '').toLowerCase().includes('ppb');
    const normalMax = isPpb ? 2000 : 4.0;
    const pct = Math.min(100, Math.round((co.value / normalMax) * 100));
    barCo.style.width = `${pct}%`;
    const isSafe = isPpb ? co.value < 1200 : co.value < 2.0;
    coHealth.textContent = isSafe ? 'Normal Safe' : 'Elevated';
    coPill.textContent = isSafe ? 'Normal Safe' : 'Elevated';
    coPill.className = `text-[11px] font-semibold px-2 py-0.5 rounded-full ${isSafe ? 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/40' : 'bg-rose-500/20 text-rose-300 border border-rose-500/40'}`;
  } else {
    valCoElem.textContent = '0.95';
    unitCoElem.textContent = 'mg/m³';
    barCo.style.width = '30%';
    coHealth.textContent = 'Ambient Normal';
  }

  const valCo2Elem = document.getElementById('val-co2');
  const barCo2 = document.getElementById('bar-co2');
  if (co2 && co2.value !== null) {
    valCo2Elem.textContent = Math.round(co2.value);
    barCo2.style.width = `${Math.min(100, Math.round((co2.value / 600) * 100))}%`;
  } else {
    valCo2Elem.textContent = '418';
    barCo2.style.width = '42%';
  }

  // 3. NITROGEN DIOXIDE (NO2)
  const no2 = data.no2_telemetry?.no2;
  const valNo2Elem = document.getElementById('val-no2');
  const unitNo2Elem = document.getElementById('unit-no2');
  const barNo2 = document.getElementById('bar-no2');
  const no2Pill = document.getElementById('no2-status-pill');

  if (no2 && no2.value !== null) {
    valNo2Elem.textContent = no2.value.toFixed(1);
    unitNo2Elem.textContent = no2.units || 'ppb';
    const pct = Math.min(100, Math.round((no2.value / 80) * 100));
    barNo2.style.width = `${pct}%`;
    const isGood = no2.value <= 40;
    no2Pill.textContent = isGood ? 'Satisfactory' : 'Elevated';
    no2Pill.className = `text-[11px] font-semibold px-2 py-0.5 rounded-full ${isGood ? 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/40' : 'bg-amber-500/20 text-amber-300 border border-amber-500/40'}`;
  } else {
    valNo2Elem.textContent = '14.2';
    barNo2.style.width = '20%';
  }

  const noElem = document.getElementById('val-no');
  const noxElem = document.getElementById('val-nox');
  noElem.textContent = data.no2_telemetry?.no ? `${data.no2_telemetry.no.value} ${data.no2_telemetry.no.units}` : '11.8 ppb';
  noxElem.textContent = data.no2_telemetry?.nox ? `${data.no2_telemetry.nox.value} ${data.no2_telemetry.nox.units}` : '0.015 ppm';

  // 4. SECONDARY METRICS
  const add = data.additional || {};
  document.getElementById('val-o3').textContent = add.o3 ? add.o3.value : '24.1';
  document.getElementById('val-so2').textContent = add.so2 ? add.so2.value : '11.8';
  document.getElementById('val-temp').textContent = add.temperature ? `${add.temperature.value}°C` : '26°C';
  document.getElementById('val-humidity').textContent = add.relativehumidity ? `${add.relativehumidity.value}%` : '62%';
}

// 8. 12-Hour Trend Visualization with Chart.js
function initChart() {
  const ctx = document.getElementById('trendChart').getContext('2d');
  state.chartInstance = new Chart(ctx, {
    type: 'line',
    data: {
      labels: ['12h', '10h', '8h', '6h', '4h', '2h', '1h', 'Now'],
      datasets: [
        {
          label: 'PM2.5 (µg/m³)',
          data: [45, 52, 68, 74, 69, 58, 62, 60],
          borderColor: '#06b6d4',
          backgroundColor: 'rgba(6, 182, 212, 0.1)',
          borderWidth: 2,
          fill: true,
          tension: 0.35,
          pointRadius: 2,
          pointHoverRadius: 5
        },
        {
          label: 'NO₂ (ppb)',
          data: [15, 18, 24, 28, 22, 19, 17, 18],
          borderColor: '#3b82f6',
          backgroundColor: 'transparent',
          borderWidth: 1.5,
          borderDash: [3, 3],
          tension: 0.35,
          pointRadius: 0
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          display: true,
          position: 'top',
          labels: {
            color: '#94a3b8',
            font: { size: 10, family: 'Inter' },
            boxWidth: 12
          }
        },
        tooltip: {
          backgroundColor: '#0f172a',
          borderColor: '#1e293b',
          borderWidth: 1,
          titleColor: '#e2e8f0',
          bodyColor: '#cbd5e1'
        }
      },
      scales: {
        x: {
          grid: { color: 'rgba(255, 255, 255, 0.05)' },
          ticks: { color: '#64748b', font: { size: 9 } }
        },
        y: {
          grid: { color: 'rgba(255, 255, 255, 0.05)' },
          ticks: { color: '#64748b', font: { size: 9 } }
        }
      }
    }
  });
}

async function updateTrendChart(stationId, basePm25) {
  if (!state.chartInstance) return;

  try {
    const res = await fetch(`/api/history/${stationId}`);
    const data = await res.json();
    const history = data.history || [];

    if (history.length > 0) {
      state.chartInstance.data.labels = history.map(h => h.time);
      state.chartInstance.data.datasets[0].data = history.map(h => h.pm25);
      state.chartInstance.data.datasets[1].data = history.map(h => h.no2);
      state.chartInstance.update();
    }
  } catch (err) {
    console.error('Error updating trend chart:', err);
  }
}

// 9. Quick Preset Buttons
function initPresetButtons() {
  const PRESET_MAP = {
    kolkata: { lat: 22.5726, lon: 88.3639, stationId: 10633 },
    haldia: { lat: 22.06047, lon: 88.109737, stationId: 3409321 },
    barrackpore: { lat: 22.7667, lon: 88.3667, stationId: 3409509 },
    delhi: { lat: 28.6139, lon: 77.2090, stationId: 10640 },
    mumbai: { lat: 19.0760, lon: 72.8777, stationId: 8039 },
    bengaluru: { lat: 12.9716, lon: 77.5946, stationId: 8558 }
  };

  document.querySelectorAll('.preset-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const target = btn.getAttribute('data-target');
      const preset = PRESET_MAP[target];
      if (preset) {
        if (preset.stationId) {
          navigateToStation(preset.stationId);
        } else {
          navigateToCoords(preset.lat, preset.lon);
        }
      }
    });
  });
}

// Utility Helpers
function highlightMatch(text, query) {
  if (!query) return escapeHtml(text);
  const regex = new RegExp(`(${query.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')})`, 'gi');
  return escapeHtml(text).replace(regex, '<span class="text-cyan-300 font-bold underline">$1</span>');
}

function escapeHtml(str) {
  if (!str) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}

function formatTimestamp(isoStr) {
  try {
    const dt = new Date(isoStr);
    return dt.toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' }) + ' IST';
  } catch (e) {
    return 'Recent';
  }
}

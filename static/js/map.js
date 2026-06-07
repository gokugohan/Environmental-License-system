/* Environmental License System (ELS) – GIS Map (Leaflet.js + "Free" Google Tiles) */

(function () {
  'use strict';

  // ── Tile Layers Configuration ─────────────────────────────────────────────
  // OpenStreetMap is the reliable default. Google tiles are unofficial and may
  // be rate-limited/blocked, so they are offered only as optional layers.
  var osm = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19,
    attribution: '© OpenStreetMap contributors'
  });

  var googleStreets = L.tileLayer('https://{s}.google.com/vt/lyrs=m&x={x}&y={y}&z={z}', {
    maxZoom: 20,
    subdomains: ['mt0', 'mt1', 'mt2', 'mt3'],
    attribution: '© Google'
  });

  var googleHybrid = L.tileLayer('https://{s}.google.com/vt/lyrs=s,h&x={x}&y={y}&z={z}', {
    maxZoom: 20,
    subdomains: ['mt0', 'mt1', 'mt2', 'mt3'],
    attribution: '© Google'
  });

  var googleSat = L.tileLayer('https://{s}.google.com/vt/lyrs=s&x={x}&y={y}&z={z}', {
    maxZoom: 20,
    subdomains: ['mt0', 'mt1', 'mt2', 'mt3'],
    attribution: '© Google'
  });

  // ── Dashboard Map (requires #map AND NOT #id_latitude) ────────────────────
  if (document.getElementById('map') && !document.getElementById('id_latitude')) {
    initDashboardMap();
  }

  // ── Map Picker (requires #map AND #id_latitude) ───────────────────────────
  if (document.getElementById('map') && document.getElementById('id_latitude')) {
    initMapPicker();
  }

  function initDashboardMap() {
    var center = window.MAP_CENTER || [-8.874217, 125.727539];
    var zoom = window.MAP_ZOOM || 9;
    var appData = window.APP_DATA || [];

    var map = L.map('map', {
      center: center,
      zoom: zoom,
      layers: [osm] // Default layer (reliable)
    });

    var baseMaps = {
      "OpenStreetMap": osm,
      "Google Hybrid": googleHybrid,
      "Google Satellite": googleSat,
      "Google Streets": googleStreets
    };

    L.control.layers(baseMaps).addTo(map);

    var markerLayer = L.layerGroup().addTo(map);
    var markers = [];

    function makeIcon(color) {
      return L.divIcon({
        className: '',
        html: '<div style="'
          + 'width:22px;height:22px;border-radius:50% 50% 50% 0;'
          + 'background:' + color + ';'
          + 'border:2px solid rgba(255,255,255,.9);'
          + 'transform:rotate(-45deg);'
          + 'box-shadow:0 2px 6px rgba(0,0,0,.35);'
          + '"></div>',
        iconSize: [22, 22],
        iconAnchor: [11, 22],
        popupAnchor: [0, -24],
      });
    }

    function renderMarkers(data) {
      markerLayer.clearLayers();
      markers = [];

      var appList = document.getElementById('app-list');
      if (appList) appList.innerHTML = '';

      // Count by status
      var counts = {};
      data.forEach(function (app) {
        counts[app.status] = (counts[app.status] || 0) + 1;
      });
      document.querySelectorAll('[id^="count-"]').forEach(function (el) {
        var status = el.id.replace('count-', '');
        el.textContent = counts[status] || 0;
        el.className = 'badge ms-auto ' + (counts[status] ? 'bg-success' : 'bg-secondary');
      });

      // Update legend dot colors
      data.forEach(function (app) {
        var dot = document.getElementById('legend-dot-' + app.status);
        if (dot) dot.style.background = app.status_color || app.color || '#6c757d';
      });

      var bounds = L.latLngBounds();

      // Render markers & sidebar list
      data.forEach(function (app, idx) {
        var color = app.status_color || app.color || '#6c757d';
        var marker = L.marker([app.lat, app.lng], { icon: makeIcon(color) });

        var popupHtml = '<div style="min-width:200px;">'
          + '<div style="font-weight:700;margin-bottom:4px; font-size: 1.1rem;">' + app.number + '</div>'
          + '<div style="margin-bottom:6px;">' + app.name + '</div>'
          + '<span style="display:inline-block;padding:3px 12px;border-radius:20px;font-size:.75rem;font-weight:700;background:' + color + ';color:#fff;margin-bottom:8px;">'
          + app.status_label + '</span>'
          + '<div style="margin-top:2px;font-size:.85rem;color:#555;">'
          + '📌 ' + (app.municipality_name || '') + '</div>'
          + '<div style="font-size:.85rem;color:#555;">📋 ' + app.type + '</div>'
          + '<a href="' + app.url + '" class="btn btn-success btn-sm w-100 mt-2 text-white" style="font-weight:600;">'
          + 'View Application →</a>'
          + '</div>';

        marker.bindPopup(popupHtml);
        markerLayer.addLayer(marker);
        markers.push({ marker: marker, app: app });
        bounds.extend([app.lat, app.lng]);

        // Sidebar list item
        if (appList) {
          var item = document.createElement('div');
          item.className = 'app-list-item p-2 rounded mb-1';
          item.innerHTML = '<div class="d-flex align-items-start gap-2">'
            + '<span class="map-legend-dot mt-1" style="background:' + color + ';min-width:12px;height:12px;border-radius:50%;display:inline-block;"></span>'
            + '<div style="overflow:hidden;">'
            + '<div class="fw-semibold small text-truncate">' + app.name + '</div>'
            + '<div class="text-muted" style="font-size:.75rem;">' + app.number + '</div>'
            + '</div></div>';

          item.addEventListener('click', function () {
            map.setView([app.lat, app.lng], 15);
            marker.openPopup();
          });
          appList.appendChild(item);
        }
      });

      if (data.length > 0) {
        map.fitBounds(bounds, { padding: [30, 30] });
      }

      // Update visible count
      var visibleCount = document.getElementById('visible-count');
      if (visibleCount) visibleCount.textContent = data.length;
    }

    renderMarkers(appData);

    // ── Status filter ───────────────────────────────────────────────────────
    var filterSelect = document.getElementById('status-filter');
    if (filterSelect) {
      filterSelect.addEventListener('change', function () {
        var val = this.value;
        var filtered = val ? appData.filter(function (a) { return a.status === val; }) : appData;
        renderMarkers(filtered);
      });
    }
  }

  function initMapPicker() {
    var pickerDiv = document.getElementById('map');
    var latInput = document.getElementById('id_latitude');
    var lngInput = document.getElementById('id_longitude');
    var infoDiv = document.getElementById('map-info');

    var initLat = parseFloat(latInput.value) || (window.MAP_CENTER ? window.MAP_CENTER[0] : -8.874217);
    var initLng = parseFloat(lngInput.value) || (window.MAP_CENTER ? window.MAP_CENTER[1] : 125.727539);
    var initZoom = latInput.value ? 16 : (window.MAP_ZOOM || 9);

    var pickerMap = L.map('map', {
      center: [initLat, initLng],
      zoom: initZoom,
      layers: [osm] // Default layer (reliable)
    });

    var baseMaps = {
      "OpenStreetMap": osm,
      "Google Hybrid": googleHybrid,
      "Google Satellite": googleSat,
      "Google Streets": googleStreets
    };
    L.control.layers(baseMaps).addTo(pickerMap);

    var pickerMarker = null;

    if (latInput.value && lngInput.value) {
      pickerMarker = L.marker([initLat, initLng], { draggable: true }).addTo(pickerMap);
      pickerMarker.on('dragend', updateCoords);
    }

    pickerMap.on('click', function (e) {
      var lat = e.latlng.lat.toFixed(6);
      var lng = e.latlng.lng.toFixed(6);

      if (pickerMarker) {
        pickerMarker.setLatLng([lat, lng]);
      } else {
        pickerMarker = L.marker([lat, lng], { draggable: true }).addTo(pickerMap);
        pickerMarker.on('dragend', updateCoords);
      }
      setCoords(lat, lng);
    });

    function updateCoords(e) {
      var pos = e.target.getLatLng();
      setCoords(pos.lat.toFixed(6), pos.lng.toFixed(6));
    }

    function setCoords(lat, lng) {
      latInput.value = lat;
      lngInput.value = lng;
      if (infoDiv) {
        infoDiv.innerHTML = '<i class="bi bi-geo-alt-fill me-1"></i> ' + lat + ', ' + lng;
        infoDiv.style.display = 'block';
      }
    }
  }

})();

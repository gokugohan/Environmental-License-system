/* ANLA – GIS Map (Leaflet.js + OpenStreetMap) */

(function () {
  'use strict';

  // ── Map initialization ────────────────────────────────────────────────────
  var center = window.MAP_CENTER || [-8.874217, 125.727539];
  var zoom   = window.MAP_ZOOM   || 9;
  var appData = window.APP_DATA  || [];

  var map = L.map('map').setView(center, zoom);

  // OpenStreetMap tile layer – no API key required
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
    maxZoom: 19,
  }).addTo(map);

  // ── Custom marker icon ────────────────────────────────────────────────────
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
      iconSize:   [22, 22],
      iconAnchor: [11, 22],
      popupAnchor:[0, -24],
    });
  }

  // ── Markers ───────────────────────────────────────────────────────────────
  var markers = [];
  var markerLayer = L.layerGroup().addTo(map);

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

    // Render markers & sidebar list
    data.forEach(function (app, idx) {
      var color = app.status_color || app.color || '#6c757d';
      var marker = L.marker([app.lat, app.lng], { icon: makeIcon(color) });

      var popupHtml = '<div style="min-width:200px;">'
        + '<div style="font-weight:700;margin-bottom:4px;">' + app.number + '</div>'
        + '<div style="margin-bottom:6px;">' + app.name + '</div>'
        + '<span style="display:inline-block;padding:2px 10px;border-radius:20px;font-size:.75rem;font-weight:700;background:' + color + ';color:#fff;">'
        + app.status_label + '</span>'
        + '<div style="margin-top:6px;font-size:.82rem;color:#666;">'
        + '📌 ' + (app.district || '') + '</div>'
        + '<div style="font-size:.82rem;color:#666;">📋 ' + app.type + '</div>'
        + '<a href="' + app.url + '" style="display:block;margin-top:10px;padding:6px 12px;background:#1b5e20;color:#fff;text-decoration:none;border-radius:5px;text-align:center;font-size:.82rem;font-weight:600;">'
        + 'View Application →</a>'
        + '</div>';

      marker.bindPopup(popupHtml);
      markerLayer.addLayer(marker);
      markers.push({ marker: marker, app: app });

      // Sidebar list item
      if (appList) {
        var item = document.createElement('div');
        item.className = 'app-list-item p-2 rounded mb-1';
        item.dataset.idx = idx;
        item.innerHTML = '<div class="d-flex align-items-start gap-2">'
          + '<span class="map-legend-dot mt-1" style="background:' + color + ';min-width:12px;height:12px;border-radius:50%;display:inline-block;"></span>'
          + '<div style="overflow:hidden;">'
          + '<div class="fw-semibold small text-truncate">' + app.name + '</div>'
          + '<div class="text-muted" style="font-size:.75rem;">' + app.number + '</div>'
          + '</div></div>';

        item.addEventListener('click', function () {
          var idx = parseInt(this.dataset.idx);
          var m = markers[idx];
          if (m) {
            map.setView([m.app.lat, m.app.lng], 14);
            m.marker.openPopup();
          }
        });
        appList.appendChild(item);
      }
    });

    // Update visible count
    var visibleCount = document.getElementById('visible-count');
    if (visibleCount) visibleCount.textContent = data.length;
  }

  renderMarkers(appData);

  // ── Status filter ─────────────────────────────────────────────────────────
  var filterSelect = document.getElementById('status-filter');
  if (filterSelect) {
    filterSelect.addEventListener('change', function () {
      var val = this.value;
      var filtered = val ? appData.filter(function (a) { return a.status === val; }) : appData;
      renderMarkers(filtered);
    });
  }

  // ── Fit map to markers ────────────────────────────────────────────────────
  if (appData.length > 0) {
    var bounds = appData.map(function (a) { return [a.lat, a.lng]; });
    if (bounds.length === 1) {
      map.setView(bounds[0], 13);
    } else if (bounds.length > 1) {
      map.fitBounds(bounds, { padding: [30, 30] });
    }
  }

})();


// ── Map Picker (for application form) ────────────────────────────────────────
(function () {
  var pickerDiv = document.getElementById('map-picker');
  if (!pickerDiv) return;

  var latInput = document.getElementById('id_latitude');
  var lngInput = document.getElementById('id_longitude');
  var infoDiv  = document.getElementById('map-picker-info');

  var initLat = parseFloat(latInput.value) || (window.MAP_CENTER ? window.MAP_CENTER[0] : -8.874217);
  var initLng = parseFloat(lngInput.value) || (window.MAP_CENTER ? window.MAP_CENTER[1] : 125.727539);
  var initZoom = window.MAP_ZOOM || 9;

  var pickerMap = L.map('map-picker').setView([initLat, initLng], initZoom);
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; OpenStreetMap contributors',
    maxZoom: 19,
  }).addTo(pickerMap);

  var pickerMarker = null;

  // If existing coords, show marker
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
      infoDiv.textContent = '📍 ' + lat + ', ' + lng;
      infoDiv.style.display = 'block';
    }
  }
})();

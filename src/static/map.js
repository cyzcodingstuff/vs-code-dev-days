// Simple map integration using Leaflet.js
// This script will render a map and plot activities as markers

document.addEventListener("DOMContentLoaded", () => {
  const mapContainer = document.getElementById("map-container");
  if (!mapContainer) return;

  // Initialize map
  const map = L.map("map-container").setView([37.7749, -122.4194], 13); // Default: San Francisco

  L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
    attribution: 'Map data © <a href="https://openstreetmap.org">OpenStreetMap</a> contributors',
    maxZoom: 18,
  }).addTo(map);

  // Fetch activities and plot them
  fetch("/activities")
    .then((response) => response.json())
    .then((activities) => {
      Object.entries(activities).forEach(([name, details]) => {
        // For demo, randomize location near center
        const lat = 37.7749 + (Math.random() - 0.5) * 0.05;
        const lng = -122.4194 + (Math.random() - 0.5) * 0.05;
        let markerColor = "blue";
        if (name.toLowerCase().includes("sport") || name.toLowerCase().includes("soccer") || name.toLowerCase().includes("basketball") || name.toLowerCase().includes("gym")) {
          markerColor = "green";
        } else if (name.toLowerCase().includes("programming") || name.toLowerCase().includes("math") || name.toLowerCase().includes("debate") || name.toLowerCase().includes("chess")) {
          markerColor = "orange";
        } else if (name.toLowerCase().includes("art") || name.toLowerCase().includes("drama")) {
          markerColor = "red";
        }
        const marker = L.circleMarker([lat, lng], {
          color: markerColor,
          radius: 10,
          fillOpacity: 0.7,
        }).addTo(map);
        marker.bindPopup(`<b>${name}</b><br>${details.description}`);
      });
    });
});

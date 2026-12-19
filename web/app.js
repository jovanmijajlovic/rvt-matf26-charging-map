const API_URL = new URLSearchParams(location.search).get("api");
const SERBIA_CENTER = [44.0165, 21.0059];
const NA = "N/A";

const status = document.querySelector("#status");
const found = document.querySelector("#found");

const map = L.map("map").setView(SERBIA_CENTER, 7);
L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
  attribution: "&copy; OpenStreetMap contributors",
}).addTo(map);
const markers = L.layerGroup().addTo(map);

const orNA = (value) => (value === undefined || value === null || value === "" ? NA : String(value));

const popupFor = (charger) => {
  const verified =
    charger.isRecentlyVerified === undefined || charger.isRecentlyVerified === null
      ? NA
      : charger.isRecentlyVerified
        ? "Da"
        : "Ne";
  const cityAndPostcode =
    [charger.townRaw ?? charger.town, charger.postcode].filter(Boolean).join(", ") || NA;

  const rows = [
    ["Naziv", orNA(charger.title)],
    ["Adresa", orNA(charger.addressLine1)],
    ["Grad i poštanski broj", cityAndPostcode],
    ["Broj priključaka", orNA(charger.numberOfPoints)],
    ["Verifikovan", verified],
    ["ID", orNA(charger.chargerId)],
  ];

  const box = document.createElement("div");
  for (const [label, value] of rows) {
    const line = document.createElement("p");
    line.style.margin = "0.2rem 0";
    const name = document.createElement("strong");
    name.textContent = `${label}: `;
    line.append(name, value);
    box.append(line);
  }
  return box;
};

const showChargers = (data, town) => {
  markers.clearLayers();
  const points = [];
  for (const charger of data.chargers) {
    if (charger.latitude == null || charger.longitude == null) continue;
    const point = [charger.latitude, charger.longitude];
    L.marker(point).bindPopup(popupFor(charger)).addTo(markers);
    points.push(point);
  }

  if (points.length === 0) {
    found.className = "not-found";
    found.textContent = town ? `Nema punjača za "${town}"` : "Nema punjača";
    found.hidden = false;
    status.textContent = "";
    return;
  }
  map.fitBounds(points, { padding: [30, 30], maxZoom: 13 });
  status.textContent = "";
  found.className = "";
  found.textContent = `Pronađeno punjača: ${points.length}`;
  found.hidden = false;
};

const loadChargers = async (town) => {
  if (!API_URL) throw new Error("adresa API-ja nije podešena (?api=...)");
  const query = town.trim();

  const url = new URL("chargers", API_URL.endsWith("/") ? API_URL : `${API_URL}/`);
  if (query) url.searchParams.set("town", query);

  status.textContent = "Učitavanje...";
  const response = await fetch(url);
  if (!response.ok) throw new Error(`API je vratio ${response.status}`);
  showChargers(await response.json(), query);
};

const search = () =>
  loadChargers(document.querySelector("#town").value).catch((error) => {
    console.error(error);
    found.hidden = true;
    status.textContent = `Greška: ${error.message}. Detalji su u konzoli browsera.`;
  });

document.querySelector("#search").addEventListener("submit", (event) => {
  event.preventDefault();
  search();
});

if (!API_URL) {
  status.textContent = "Dodaj ?api=<URL iz npm run url> na kraj adrese stranice.";
} else {
  search();
}
# Geolocation, Maps, Imagery & Video Frame OSINT

## Reverse Image & Frame Extraction

```bash
# Download challenge video & extract keyframes for visual matching or OCR
yt-dlp -f best "<public-challenge-url>" -o video.mp4
ffmpeg -i video.mp4 -vf "select='eq(pict_type,I)'" -vsync vfr keyframes/kf_%03d.png
tesseract sign_crop.png stdout
```

- Run reverse image lookups across multiple engines: **Google Lens** (landmarks/products), **Yandex Images** (often strongest for European/Asian architecture & street scenes), and **TinEye** (exact historical matches).

## OpenStreetMap, Overpass Turbo & GIS (`QGIS`, GeoJSON)

- **GeoJSON coordinate order (RFC 7946):** `{"type":"Point","coordinates":[longitude, latitude]}` — **longitude (East/West) comes FIRST**, opposite to Google Maps `(lat, lon)`!
- **Overpass Turbo (`overpass-turbo.eu`):** Query exact spatial combinations (e.g., a pharmacy within 50m of a tram stop and bridge):
  ```overpassql
  [out:json][timeout:25];
  node["amenity"="pharmacy"]({{bbox}})->.a;
  node["railway"="tram_stop"](around.a:50);
  out center;
  ```
- **QGIS:** Load `.gpx`, `.kml`, `.geojson`, and raster layers together; always inspect the layer CRS (`EPSG:4326` WGS84 vs. `EPSG:3857` Web Mercator) before measuring distances.

## Chronolocation & Specialized Trackers

- **SunCalc (`suncalc.org`):** Match shadow direction and object-to-shadow length ratio against a candidate date, UTC time, and latitude/longitude.
- **PeakVisor:** Match mountain horizon silhouettes against 3D elevation profiles.
- **Public transport / radio / maritime registries:** OpenCelliD (cell towers), WiGLE (SSID/BSSID lookups), FlightRadar24/ADS-B Exchange, MarineTraffic (AIS/MMSI).

## Extended Satellite, Street-Level, Audio/Video & Bibliographic OSINT (Atlas)

- **Crowdsourced street & satellite imagery:** **Mapillary**, **KartaView**, **Wikimapia**, **Sentinel Hub**, **EO Browser**, **NASA Worldview**, **Google Earth Engine**, and **What3Words** coordinate conversions.
- **Media verification & audio transcription:** **InVID** / **WeVerify** (keyframe extraction, reverse search, metadata checks), `Whisper` (local speech-to-text transcription of video/audio clues), and **Shazam** / **ACRCloud** / **MusicBrainz** / **Discogs** (music/sample ID).
- **Books, films & bibliographic metadata:** **IMDb** / **TMDB**, **OpenLibrary**, **ISBNdb**, **WorldCat**, **Google Books**, **Internet Archive**, **Crossref** / **arXiv** / **PubMed**, and local check-digit validation via `isbnlib` / `python-stdnum` / `schwifty`.

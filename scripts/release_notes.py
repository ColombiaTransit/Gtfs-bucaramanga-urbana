"""Check the built feed and print the release notes in Markdown."""
import csv
import io
import json
import sys
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main(directory):
    notices = json.loads((directory / "validation/report.json").read_text())["notices"]
    count = lambda level: sum(n.get("totalNotices", 0) for n in notices if n.get("severity") == level)
    if count("ERROR"):
        raise SystemExit("Validator errors; refusing release")
    with zipfile.ZipFile(directory / "gtfs-bucaramanga-urbana.zip") as z:
        rows = lambda name: list(csv.DictReader(io.StringIO(z.read(name + ".txt").decode())))
        routes, stops, info, bands = rows("routes"), rows("stops"), rows("feed_info")[0], rows("frequencies")
        agencies = {a["agency_id"]: a["agency_name"] for a in rows("agency")}
    with (ROOT / "data/stops.csv").open(encoding="utf-8", newline="") as f:
        source = Counter(r["source"] for r in csv.DictReader(f))
    day = lambda d: f"{d[:4]}-{d[4:6]}-{d[6:]}"

    def cell(rid, service):
        b = [f for f in bands if f["trip_id"] == f"{rid}-{service}"]
        every = "/".join(map(str, sorted({int(f["headway_secs"]) // 60 for f in b})))
        return f"{min(f['start_time'] for f in b)[:5]}-{max(f['end_time'] for f in b)[:5]}, {every} min"

    table = "\n".join(f"| {r['route_short_name']} | {r['route_long_name']} | {agencies[r['agency_id']]} | " +
                      " | ".join(cell(r["route_id"], s) for s in ("weekday", "saturday", "sunday")) + " |" for r in routes)
    print(f"""GTFS feed for the city buses (TPC) of Bucaramanga, Floridablanca, Girón and Piedecuesta. Unofficial: made by ColombiaTransit, not by the Área Metropolitana de Bucaramanga (AMB).

**Routes, hours and headways are the official ones. {source['estimated']} of the {len(stops)} stops and all passing times are estimates.**

**Download:** https://github.com/ColombiaTransit/Gtfs-bucaramanga-urbana/releases/latest/download/gtfs-bucaramanga-urbana.zip

The P routes, RD27-15 and AN3 are in the [Metrolínea / SITME feed](https://github.com/ColombiaTransit/Gtfs-Bucaramanga/releases/latest).

Valid from {day(info['feed_start_date'])} to {day(info['feed_end_date'])}. {len(routes)} routes, {len(stops)} stops. MobilityData validator: errors 0, warnings {count('WARNING')}.

## From published sources

- **Lines, hours and headways:** the [route page of the AMB](https://www.amb.gov.co/rutas-publico-colectivo-complementario/) with a map per route, read on 7 November 2026. The page has no date.
- **{source['sitme']} stops** come from the [route data of SITME](https://github.com/ColombiaTransit/Gtfs-Bucaramanga), and {source['osm']} from OpenStreetMap.

## Assumptions

- **Other stops:** placed near street crossings, about every 340 metres. On the main roads outside the city they are further apart. No list of stops was found. In practice a bus may also stop at other places.
- **SITME stops:** used where a bus follows the same street in the same direction. It is not confirmed that every city bus stops there. SITME stations are only used for routes that are integrated with SITME.
- **Peak:** 07:00-09:00 and 17:00-20:00 on weekdays. The AMB does not say which hours are peak.
- **Saturdays:** the hours of a weekday with the off-peak headway.
- **Sundays and public holidays:** the hours and headway that the AMB calls *baja demanda* (low demand).
- **Travel time:** 15 km/h, and 18.5 km/h for routes 49, 50, 51, 52, 53 and 56 to Piedecuesta.
- **Turning point:** every route is one loop. The bus shows another destination from the point that is furthest away.

## Known limits

- **Route 48** is 49 km long on the map of the AMB, but 26 km in its table. **Route 49** is 89 km on the map and 74 km in the table, and **route 54** 26 and 47 km. The feed follows the maps.
- **Route 59** (Piedecuesta - Girón - Colorados) is in a report of Metrolínea, but no line or hours were found. It is not included.
- **RG27** to Girón is not included. Its hours are not published yet.
- **Fares** are not included.

## Routes

Two headways: the short one is for the peak.

| Route | Name | Company | Weekday | Saturday | Sunday, holiday |
|---|---|---|---|---|---|
{table}

Corrections are welcome as an [issue](https://github.com/ColombiaTransit/Gtfs-bucaramanga-urbana/issues), in Spanish or English. [PROVENANCE.md](https://github.com/ColombiaTransit/Gtfs-bucaramanga-urbana/blob/main/data/PROVENANCE.md) describes how the data was made.

Stops and stop names contain data © OpenStreetMap contributors, available under the [ODbL](https://www.openstreetmap.org/copyright).

> **En español:** feed no oficial. Los recorridos, horarios y frecuencias son los publicados por el AMB. La mayoría de los paraderos y todas las horas de paso son aproximados. El horario del sábado y las horas pico son suposiciones.""")


if __name__ == "__main__":
    main(Path(sys.argv[1]))

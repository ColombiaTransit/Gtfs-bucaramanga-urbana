# GTFS Bucaramanga city buses (TPC)

GTFS feed for the 45 city bus routes (*transporte público colectivo*) of Bucaramanga, Floridablanca, Girón and Piedecuesta in Santander, Colombia.

**Download:** https://github.com/ColombiaTransit/Gtfs-bucaramanga-urbana/releases/latest/download/gtfs-bucaramanga-urbana.zip

This feed is unofficial. Routes, hours and headways come from the Área Metropolitana de Bucaramanga (AMB). Most stops and all passing times are estimates. The [release notes](https://github.com/ColombiaTransit/Gtfs-bucaramanga-urbana/releases/latest) list all routes and assumptions.

The P routes, RD27-15 and AN3 of Metrolínea / SITME are in [Gtfs-Bucaramanga](https://github.com/ColombiaTransit/Gtfs-Bucaramanga).

## Building and releasing

```sh
pip install 'holidays>=0.60,<1'
python scripts/build_gtfs.py
```

This writes `build/gtfs-bucaramanga-urbana.zip` from the tables in `data/`. The calendar covers three months from the build date; use `--start` for another date. [PROVENANCE.md](data/PROVENANCE.md) describes every table and how it was made.

*Build and validate GTFS* does the same with tests and the MobilityData validator. *Release GTFS* publishes the feed when the data or scripts change on `main`, and every month to extend the calendar. The download address stays the same.

*Scrape AMB official TPC route catalogue* reads the route page and maps of the AMB again. Start it by hand. It changes the files in `research/`, not the feed.

## Research

- [Route page and maps of the AMB](research/amb_tpc_routes/)
- [Resolutions of the AMB](research/amb_resolutions/) and [differences in headway](research/amb-2026-verified-frequency-differences.md)
- [Search for a list of stops](research/amb-tpc-stop-data-research.md)

The maps of Unitransa, Transcolombia and Transportes Piedecuesta and the first GTFS generator are in the [history](https://github.com/ColombiaTransit/Gtfs-bucaramanga-urbana/tree/0f8207f).

## Next steps

- Find the list of stops of the AMB. A study of 2023 has an Excel file with stops in Floridablanca.
- Find the peak hours and the hours on Saturdays.
- Add route 59.

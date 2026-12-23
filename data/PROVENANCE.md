# Where the data comes from

Made on 23 December 2026 from:

- **Route page of the AMB**, read on 7 November 2026: company, hours, headways, description and a map for each of the 45 routes. The copy is in [research](../research/amb_tpc_routes/). Routes 1 to 17 and 22 were compared with the page on 23 December 2026 and were the same.
- **Route data of SITME of 21 December 2026**, from [Gtfs-Bucaramanga](https://github.com/ColombiaTransit/Gtfs-Bucaramanga): stops with their direction.
- **OpenStreetMap:** street crossings, neighbourhoods and a few bus stops.

| File | Contents |
|---|---|
| `agencies.csv` | Companies |
| `routes.csv` | Routes. The colours show the company and were chosen for this feed |
| `stops.csv` | Stops. `source` is `sitme`, `osm`, `terminal` (first stop of a route) or `estimated` |
| `patterns.csv` | Stop order, with the distance along the line in metres, the run time in seconds and the headsign |
| `shapes.csv` | Route lines |
| `service.csv` | Service hours and headway per day type |

## How it was made

- **Lines:** the maps of the AMB, unchanged. Every map is one loop in the driving direction. They were checked against the streets of OpenStreetMap: at most 2.3 per cent of a route goes against a one-way street.
- **Stops:** first the stops of SITME within 25 metres of the line and in the same direction. Then the bus stops of OpenStreetMap. The remaining gaps got an estimated stop just before a crossing. Routes in the same street share their stops.
- **Stations of SITME:** only for the integrated routes, which the AMB marks with *INTEGRADA*, and for 49, 50, 51 and 53, which a report of Metrolínea names.
- **Names of estimated stops:** the crossing, or the street with a neighbourhood nearby. The names of streets differ between the municipalities, so the same name can exist twice.
- **Headway:** some resolutions of the AMB give other values for routes 43, 45 and 50. The route page is used, following the [rule of November](../research/source-precedence-amb-tpc.md).
- **Travel time:** the AMB gives the number of buses. With the peak headway this points to 10 to 20 km/h for most routes. The feed uses the same speeds as the SITME feed.

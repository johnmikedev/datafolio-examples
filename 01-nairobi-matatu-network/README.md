# Nairobi's matatu network in SQL

![Nairobi's matatu network](charts/network-map.png)

![Busiest stops](charts/busiest-stops.png)

## The question

Nairobi's matatu network has no official map. The Digital Matatus project mapped it by riding every route with a phone, and published the result as open GTFS data. I wanted to know how much the network depends on the CBD, which stops carry the most routes, and how many stops have no backup if their one route stops running.

## The data

- Digital Matatus GTFS feed for Nairobi, 2019 update: 136 routes and 4,284 stops. Public domain (CC0).
- Built by the University of Nairobi, Columbia, MIT and Groupshot. It's the network as mapped in 2019, so some routes will have changed since.

## What I did

I loaded the feed into DuckDB and wrote five queries:

1. Routes with at least one stop within 1 km of Kencom (a haversine macro in SQL).
2. Stops ranked by how many routes call there. The feed gives each side of the road its own stop ID, so I grouped stops by name inside a roughly 1 km grid square.
3. Route length from the GPS shape points, using a window function to sum the distance between consecutive points.
4. Stops served by only one route.
5. A check on the frequency table before using it.

That last check changed the plan. Every route has exactly the same headway: 5 minutes from 06:00 to 09:00, 15 minutes from 09:00 to 15:00 and 5 minutes after that. Those are placeholder values, not observations, so I dropped the frequency analysis I had planned instead of reporting numbers the data can't support.

## What I found

- **92 of 136 routes (68%) stop within 1 km of Kencom.** Most routes run into town rather than between estates.
- **Agip, in the CBD, is the busiest stop**, with 20 routes.
- **Outside the CBD, 4 of the 5 busiest stops are in Eastlands**: City Stadium (18 routes), Church Army (17), Kaloleni (16) and Maziwa (16). Ngara (18) is the other one.
- **57% of the 2,831 stops are served by a single route.** Only 48 stops have 10 or more.
- **The longest route is the 237 from town to Thika, at 44.7 km.** The Limuru routes (114W, 115, 116 and 135) run 37 to 39 km.

## What I'd recommend

If a planner had to choose where cross-town routes or better interchanges would help most, Eastlands is the first place to look: it already has the busiest stops outside town, and routes there funnel into the CBD. The 57% of single-route stops are worth checking against population data, since that's where a single route closing would cut people off.

## Limits

The data is from 2019 and has no real frequencies, fares or passenger counts. Route counts show where the network is dense, not where people actually travel.

## Run it yourself

```bash
pip install duckdb pandas matplotlib
python run.py
```

`run.py` runs every query in `sql/` against the GTFS files in `data/`, saves each result as a CSV in `outputs/` and draws the charts in `charts/`.

## Files

- `sql/00_load.sql`: loads the feed and defines the haversine macro
- `sql/01` to `sql/05`: one question each, results in `outputs/`
- `data/`: the GTFS feed (public domain)

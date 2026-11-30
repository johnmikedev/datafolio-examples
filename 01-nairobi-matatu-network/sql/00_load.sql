-- Load the Digital Matatus GTFS feed (Nairobi, 2019 update) into DuckDB.
-- Every column is read as text first, then cast where it's used, so a stray
-- value never silently changes a column's type.
CREATE OR REPLACE TABLE routes      AS SELECT * FROM read_csv('data/routes.txt',      header = true, all_varchar = true);
CREATE OR REPLACE TABLE stops       AS SELECT * FROM read_csv('data/stops.txt',       header = true, all_varchar = true);
CREATE OR REPLACE TABLE trips       AS SELECT * FROM read_csv('data/trips.txt',       header = true, all_varchar = true);
CREATE OR REPLACE TABLE stop_times  AS SELECT * FROM read_csv('data/stop_times.txt',  header = true, all_varchar = true);
CREATE OR REPLACE TABLE frequencies AS SELECT * FROM read_csv('data/frequencies.txt', header = true, all_varchar = true);
CREATE OR REPLACE TABLE shapes      AS SELECT * FROM read_csv('data/shapes.txt',      header = true, all_varchar = true);

-- Great-circle distance in km between two points.
CREATE OR REPLACE MACRO haversine_km(lat1, lon1, lat2, lon2) AS
  2 * 6371 * asin(sqrt(
      pow(sin(radians(lat2 - lat1) / 2), 2)
    + cos(radians(lat1)) * cos(radians(lat2)) * pow(sin(radians(lon2 - lon1) / 2), 2)
  ));

-- One row per (route, stop) the route actually calls at, either direction.
CREATE OR REPLACE TABLE route_stops AS
SELECT DISTINCT
  t.route_id,
  s.stop_id,
  trim(s.stop_name)       AS stop_name,
  s.stop_lat::DOUBLE      AS lat,
  s.stop_lon::DOUBLE      AS lon
FROM stop_times st
JOIN trips t ON t.trip_id = st.trip_id
JOIN stops s ON s.stop_id = st.stop_id;

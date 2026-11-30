-- Q4. How many stops depend on a single route?
-- Same name-plus-grid-square grouping as Q2. A stop with one route has no
-- fallback if that route is diverted or stops running.
WITH stop_routes AS (
  SELECT stop_name, count(DISTINCT route_id) AS n
  FROM route_stops
  GROUP BY stop_name, round(lat, 2), round(lon, 2)
)
SELECT
  count(*)                                                    AS stops,
  count(*) FILTER (WHERE n = 1)                               AS one_route_only,
  round(100.0 * count(*) FILTER (WHERE n = 1) / count(*), 1)  AS pct_one_route,
  count(*) FILTER (WHERE n >= 10)                             AS ten_plus_routes
FROM stop_routes;

-- Q1. How many matatu routes run through the CBD?
-- CBD = within 1 km of Kencom/Ambassadeur (-1.2860, 36.8260), which covers
-- Railways, Odeon, Koja, Bus Station and Ambassadeur, the main termini,
-- but not Ngara or Upper Hill.
WITH route_cbd AS (
  SELECT
    route_id,
    bool_or(haversine_km(lat, lon, -1.2860, 36.8260) <= 1.0) AS touches_cbd,
    count(*)                                                 AS stops_on_route
  FROM route_stops
  GROUP BY route_id
)
SELECT
  count(*)                                             AS routes,
  count(*) FILTER (WHERE touches_cbd)                  AS routes_through_cbd,
  round(100.0 * count(*) FILTER (WHERE touches_cbd) / count(*), 1) AS pct_through_cbd
FROM route_cbd;

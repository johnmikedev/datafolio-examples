-- Q2. Which stops are served by the most routes?
-- The feed has a separate stop_id per side of the road, so a "stop" here is one
-- name inside one ~1 km grid square (lat/lon rounded to 2 decimals). That merges
-- both sides of the road but keeps two different places with the same name apart.
SELECT
  stop_name,
  count(DISTINCT route_id)  AS routes_serving,
  round(avg(lat), 5)        AS lat,
  round(avg(lon), 5)        AS lon,
  haversine_km(avg(lat), avg(lon), -1.2860, 36.8260) <= 1.0 AS in_cbd
FROM route_stops
GROUP BY stop_name, round(lat, 2), round(lon, 2)
ORDER BY routes_serving DESC, stop_name
LIMIT 15;

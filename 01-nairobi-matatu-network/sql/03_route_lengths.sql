-- Q3. How long are the routes? Length of each shape (one per direction),
-- summing the distance between consecutive GPS points, then the longer
-- direction is kept per route.
WITH pts AS (
  SELECT
    shape_id,
    shape_pt_sequence::INT        AS seq,
    shape_pt_lat::DOUBLE          AS lat,
    shape_pt_lon::DOUBLE          AS lon
  FROM shapes
),
legs AS (
  SELECT
    shape_id,
    haversine_km(lat, lon,
      lead(lat) OVER w, lead(lon) OVER w) AS km
  FROM pts
  WINDOW w AS (PARTITION BY shape_id ORDER BY seq)
),
shape_len AS (
  SELECT shape_id, sum(km) AS km FROM legs WHERE km IS NOT NULL GROUP BY shape_id
),
route_len AS (
  SELECT t.route_id, max(sl.km) AS km
  FROM trips t JOIN shape_len sl ON sl.shape_id = t.shape_id
  GROUP BY t.route_id
)
SELECT
  r.route_short_name AS route,
  r.route_long_name  AS name,
  round(rl.km, 1)    AS km
FROM route_len rl JOIN routes r USING (route_id)
ORDER BY rl.km DESC;

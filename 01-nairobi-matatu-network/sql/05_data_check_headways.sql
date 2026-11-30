-- Data check: are the headways observed, or a default?
-- If every trip has the same headway in each window, the frequencies are a
-- placeholder and can't be used to compare service between routes.
SELECT
  start_time || '-' || end_time        AS time_window,
  count(DISTINCT headway_secs)         AS distinct_headways,
  min(headway_secs::INT) / 60          AS min_minutes,
  max(headway_secs::INT) / 60          AS max_minutes
FROM frequencies
GROUP BY 1
ORDER BY 1;

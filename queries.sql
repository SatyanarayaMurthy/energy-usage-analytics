SELECT building, SUM(kwh) AS kwh, AVG(intensity) AS mean_daily_kwh_per_m2 FROM source_rows GROUP BY building;

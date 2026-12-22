-- 1. Delivered orders over 16 weeks
SELECT count(*) AS delivered FROM delivered;
-- 2. Net GMV in INR
SELECT city,sum(gmv-refund) AS net_gmv FROM post GROUP BY city ORDER BY net_gmv DESC;
-- 3. Night share
SELECT round(100*sum(orders) FILTER(band='Night')/sum(orders),4) AS night_pct FROM post;
-- 4. Gross AOV in INR
SELECT band,round(avg(gmv),2) AS aov FROM post GROUP BY band ORDER BY band DESC;
-- 5. On-time delivery
SELECT band,round(100*avg(timely),4) AS on_time_pct FROM post GROUP BY band ORDER BY band DESC;
-- 6. Contribution per delivery in INR
SELECT band,round(sum(cm)/sum(orders),2) AS cm_per_order FROM post GROUP BY band ORDER BY band DESC;
-- 7. Lowest night contribution per delivery in INR
SELECT city,round(sum(cm)/sum(orders),2) AS cm_per_order FROM post WHERE band='Night' GROUP BY city ORDER BY 2 LIMIT 1;
-- 8. Night repeat
SELECT round(100*countif(freq>=2)/countif(freq>=1),4) AS repeat_pct FROM panel;
-- 9. Refunded share of GMV
SELECT band,round(100*sum(refund)/sum(gmv),4) AS refunded_pct FROM post GROUP BY band ORDER BY band DESC;
-- 10. Duplicate rows removed
SELECT count(*)-count(distinct order_id) AS duplicates FROM raw;
-- 11. Raw UTC records
SELECT count(*) AS utc_rows FROM raw WHERE source_system='legacy_pos';
-- 12. Assigned-user frequency and relative lift
WITH a AS (SELECT avg(freq) FILTER(experiment_group='free_delivery') AS f, avg(freq) FILTER(experiment_group='control') AS c FROM panel)
SELECT round(f,6) AS free_delivery,round(c,6) AS control,round(100*(f/c-1),4) AS lift_pct FROM a;

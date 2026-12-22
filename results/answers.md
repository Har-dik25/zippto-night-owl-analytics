# Answers | Zippto v1.1

Run clean.sql first in DuckDB. Amounts in INR.

|Question|Answer|SQL|
|---|---|---|
|1. Delivered orders over 16 weeks|316981|<code>SELECT count(*) AS delivered FROM delivered</code>|
|2. Net GMV in INR|Bengaluru · 32123771.74<br>Mumbai · 29164027.49<br>Gurugram · 17017372.66<br>Hyderabad · 16815852.52|<code>SELECT city,sum(gmv-refund) AS net_gmv FROM post GROUP BY city ORDER BY net_gmv DESC</code>|
|3. Night share|16.8904|<code>SELECT round(100*sum(orders) FILTER(band='Night')/sum(orders),4) AS night_pct FROM post</code>|
|4. Gross AOV in INR|Night · 475.08<br>Day · 575.3|<code>SELECT band,round(avg(gmv),2) AS aov FROM post GROUP BY band ORDER BY band DESC</code>|
|5. On-time delivery|Night · 80.3122<br>Day · 66.584|<code>SELECT band,round(100*avg(timely),4) AS on_time_pct FROM post GROUP BY band ORDER BY band DESC</code>|
|6. Contribution per delivery in INR|Night · -21.52<br>Day · 97.17|<code>SELECT band,round(sum(cm)/sum(orders),2) AS cm_per_order FROM post GROUP BY band ORDER BY band DESC</code>|
|7. Lowest night contribution per delivery in INR|Hyderabad · -52.14|<code>SELECT city,round(sum(cm)/sum(orders),2) AS cm_per_order FROM post WHERE band='Night' GROUP BY city ORDER BY 2 LIMIT 1</code>|
|8. Night repeat|85.7159|<code>SELECT round(100*countif(freq>=2)/countif(freq>=1),4) AS repeat_pct FROM panel</code>|
|9. Refunded share of GMV|Night · 2.7188<br>Day · 1.8104|<code>SELECT band,round(100*sum(refund)/sum(gmv),4) AS refunded_pct FROM post GROUP BY band ORDER BY band DESC</code>|
|10. Duplicate rows removed|3702|<code>SELECT count(*)-count(distinct order_id) AS duplicates FROM raw</code>|
|11. Raw UTC records|102224|<code>SELECT count(*) AS utc_rows FROM raw WHERE source_system='legacy_pos'</code>|
|12. Assigned-user frequency and relative lift|0.746706 · 0.650129 · 14.855|<code>WITH a AS (SELECT avg(freq) FILTER(experiment_group='free_delivery') AS f, avg(freq) FILTER(experiment_group='control') AS c FROM panel) SELECT round(f,6) AS free_delivery,round(c,6) AS control,round(100*(f/c-1),4) AS lift_pct FROM a</code>|
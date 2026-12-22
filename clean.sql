CREATE TABLE raw AS SELECT *, (created_at::timestamp + 
 IF(source_system='legacy_pos', interval 330 minute, interval 0 minute)) AS ist
 FROM read_csv('data/orders.csv',types={'created_at':'varchar','gmv':'decimal(12,2)','discount':'decimal(12,2)','delivery_fee':'decimal(12,2)'});
CREATE TABLE stores AS FROM 'data/stores.csv';
CREATE TABLE users AS SELECT * FROM 'data/customers.csv' JOIN 'data/experiment_assignment.csv' USING(customer_id);
CREATE TABLE dedup AS FROM raw QUALIFY row_number() OVER (PARTITION BY order_id ORDER BY is_test,source_system,city)=1;
CREATE TABLE valid AS FROM dedup WHERE NOT is_test;
CREATE TABLE refunds AS SELECT replace(order_id,'-R','') order_id,-gmv refund FROM valid WHERE status='REFUNDED';

CREATE TABLE costs AS FROM read_json_auto('data/cost_sheet.json');
CREATE TABLE delivered AS
SELECT v.order_id,v.rider_id,v.customer_id,v.store_id,s.city,u.experiment_group,ist,
 ist::date AS dt,hour(ist) AS hr, IF(hour(ist)<4,'Night','Day') AS band,
 1+((ist::date-date '2026-09-28')//7) AS wk,
 gmv,discount,delivery_fee,coalesce(refund,0) AS refund,
 (delivered_minutes<=promised_minutes)::int AS timely,
 (gmv-discount)*gross_margin_on_goods+delivery_fee AS revenue,
 rider_cost_per_order AS rider,packaging_cost_per_order AS pack
FROM valid v JOIN stores s USING(store_id) JOIN users u USING(customer_id)
LEFT JOIN refunds USING(order_id)
JOIN 'data/cost_rider_by_hour.csv' ON hour(ist)=hour CROSS JOIN costs
WHERE status='DELIVERED';

CREATE TABLE nights AS
SELECT stores.store_id,city,day::date AS dt,night_store_cost_per_store_per_night_inr AS fixed,
 coalesce(n,0) AS n
FROM stores CROSS JOIN generate_series(date '2026-09-28', date '2026-11-22', interval 1 day) t(day)
CROSS JOIN costs LEFT JOIN
 (SELECT store_id,dt AS d,count(*) n FROM delivered WHERE band='Night' GROUP BY ALL) a
ON stores.store_id=a.store_id AND day=d WHERE night_enabled;

-- Retain empty nights as zero-volume accounting rows, split by assignment shares.
CREATE TABLE ledger AS
SELECT d.*,1 AS orders,coalesce(fixed/n,0) AS store_cost
FROM delivered d LEFT JOIN nights b ON d.band='Night' AND d.store_id=b.store_id AND d.dt=b.dt
WHERE d.dt>=date '2026-09-28'
UNION ALL BY NAME
SELECT store_id,city,dt,'Night' AS band,1+((dt-date '2026-09-28')//7) AS wk,
 experiment_group,0 AS orders,0 AS revenue,0 AS rider,0 AS pack,fixed*share AS store_cost
FROM nights CROSS JOIN (SELECT experiment_group,count(*)/(SELECT count(*) FROM users) AS share FROM users GROUP BY ALL)
WHERE n=0;
CREATE VIEW post AS SELECT *, revenue-rider-pack-store_cost AS cm FROM ledger;
CREATE TABLE panel AS
SELECT u.customer_id,u.city,u.experiment_group,
 count(*) FILTER(dt<'2026-09-28') AS pre,coalesce(sum(gmv) FILTER(dt<'2026-09-28'),0) AS pre_gmv,
 count(*) FILTER(dt>='2026-09-28' AND band='Day') AS daytime,
 count(*) FILTER(dt>='2026-09-28' AND band='Night') AS freq,
 coalesce(sum(gmv) FILTER(dt>='2026-09-28' AND band='Night'),0) AS basket,
 coalesce(sum(revenue-rider-pack) FILTER(dt>='2026-09-28' AND band='Night'),0) AS variable,
 coalesce(sum(revenue-rider-pack) FILTER(dt>='2026-09-28'),0) AS total
FROM users u LEFT JOIN delivered USING(customer_id) GROUP BY ALL;




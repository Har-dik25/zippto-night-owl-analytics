# Zippto Night Owl | Five-minute walkthrough

[Live dashboard](https://zippto-night-owl-har-dik25.streamlit.app/) · [README](README.md) · [Report](Zippto-Night-Owl-Report.pdf) · [Answer table](results/answers.md)

## Before the demo

Open the live dashboard above or follow the [local setup instructions](README.md#quick-start). Open the report, answer table and [cleaning SQL](clean.sql) in separate tabs. Set **Band** to **Night**, **City**, **Group** and **Store** to **All**, and **Launch week** to **1–8**. Check that the first card shows **29,343**. If the dashboard is unavailable, use report pages 1–5 in the order below.

## 0:00–0:35 | Give the decision

**Show report page 1.**

> I would restore the ₹25 fee and keep a smaller paid pilot. Night deliveries lost ₹6.32 lakh in eight weeks. Free delivery did increase orders, but each assigned user generated ₹12.48 less night contribution. I’ll show where the loss comes from and what the experiment tells us about repeat demand.

## 0:35–1:20 | Defend one cleaning decision

**Show page 5, then the raw and dedup tables in clean.sql.**

> An order stamped 19:00 UTC on 27 September is actually 00:30 IST on launch day. Reading that timestamp literally puts it on the wrong side of both cutoffs. I converted the 102,224 UTC records before assigning the day and hour. That changes the day or night classification of 17,710 raw rows and launch eligibility for 201.

> I also checked repeated IDs. Exact-row matching catches only 1,133 extra rows. After normalising time and city, the repeated IDs agree on the event details, so I removed 3,702 extra rows by ID. I linked negative refund rows back to their original deliveries. That left 316,981 deliveries across 16 weeks, including 173,726 since launch.

## 1:20–2:10 | Explain one order and one shift

**Show page 2. Point to the ₹48.71 available before store costs.**

> The cost sheet gives us 22% of the discounted basket plus the fee. At night, 22% of ₹475.08 less ₹10.84, plus ₹11.58 in fees, gives ₹113.71 of revenue. Subtract ₹58 for the rider and ₹7 for packaging. That leaves ₹48.71 toward a ₹2,300 shift.

> I charged all 16 enabled stores for 56 nights. That is ₹20,60,800 across 896 shifts. Each shift’s cost is split across its own deliveries. Across the network that averages ₹70.23 per order, leaving a loss of ₹21.52. At this mix we need 48 whole deliveries per shift. We average about 33.

## 2:10–3:00 | Show why the ranking changes

**Open Performance. Set Measure to CM / order and Compare to City. Then switch Measure to Total CM.**

> Hyderabad loses the most on each delivery, ₹52.14. Gurugram loses slightly more money overall, about ₹2.65 lakh, because it processes more orders. These answer different questions. The first tells me which city has the biggest gap per order. The second tells me where the largest total loss sits.

**Select Hyderabad, then Drill down → Store.** Confirm 5,061 orders and four overnight stores. Reset City to All. Switch Band to Day and point out ₹97.17 contribution per order. Reset Band to Night. If time allows, type **margin by store** in **Ask the data**.

## 3:00–4:10 | Separate repeat buying from the fee effect

**Open Experiment. Show the weekly lines and confidence intervals, then the Night orders / user, Any night order and Night CM / user rows.**

> Both groups could order at night. Randomisation changed the fee. I divided 15,754 orders by 21,098 free-delivery assignees and 13,589 by 20,902 control assignees. That gives 0.747 versus 0.650 orders per user. The relative lift was 14.855%, with a 95% interval from 10.09% to 19.83%.

> The share making any night purchase rose by 0.35 percentage points, with an interval that includes zero. The clearest gain was in frequency. Night contribution fell ₹12.48 per assigned user, with a 95% interval from a loss of ₹14.16 to a loss of ₹10.80.

> About 86% of night buyers returned during the offer. The extra weekly orders from the waiver faded from 0.029 per user in week one to essentially zero in week eight. We need follow-up after the offer ends to measure whether a habit lasts.

## 4:10–5:00 | Explain the risk and next test

**Return to page 1.**

> The fee experiment cannot tell me what would happen if we closed a store. Nearby stores might pick up demand, customers might move purchases into daytime, or we might keep paying for staffing. I would retain paid service in Bengaluru and Mumbai and test fewer shifts in matched areas of Gurugram and Hyderabad where costs are avoidable. Over four weeks I would compare total contribution, on-time delivery and refunds. I would restore coverage if lost sales and service damage outweigh the savings.

## Likely follow-up questions

**Could the experiment be wrong?** The 50:50 allocation check gave p=.341, city balance p=.492 and pre-launch order frequency p=.826. Every delivered night order matched its assigned fee. Those checks help detect implementation errors. Shared riders and stores could still cause one group to affect the other. The analysis uses customers as the independent units and treats secondary tests as exploratory. The week-eight interval spans roughly −0.0063 to +0.0063 orders per user, so small effects remain possible.

**Why are the store costs different in the dashboard and the experiment?** Accounting spreads each shift across its deliveries. To compare assignments while holding capacity constant, both groups receive the same ₹49.07 fixed cost per assigned user. The common charge cancels in the difference. Allocating more fixed cost to the arm that ordered more would mix an accounting choice into the treatment effect.

**What about empty nights and refunds?** The calendar includes every enabled store and date. All 896 shifts had orders in this extract. A zero-order shift would still carry ₹2,300. Refunds reduce net GMV against the original order. The cost sheet uses gross basket less discount for revenue. Deducting a further 22% of refunds would move night margin to −₹24.36 per order.

**Did night users buy more in the day?** Night buyers averaged 3.439 daytime orders versus 3.437 for other assignees. Buyers select themselves into that comparison. The randomised fee effect on daytime orders was +0.033 per user, with a 95% interval of −0.026 to +0.091. There is little evidence of a daytime benefit.

**How reliable is the forecast?** Under unchanged fees and coverage the recent four-week average implies 3,570 orders per week, or 14,280 across four weeks. In four rolling tests, using just the previous week gave a smaller mean absolute error, 55 versus 89 orders. The smoother is a staffing scenario. Reforecast if fees or coverage change.

## Reproduce the AI error

**Short answer to give the panel**

> AI helped draft the SQL and dashboard. The first frequency query silently lost 1,666 inactive assignees from the average. I found that by comparing the number of non-null counts to the assignment list. I changed the aggregation so users with no orders contribute zero and verified both means by dividing order totals by the full group sizes.

Run this diagnostic after [clean.sql](clean.sql) in the same DuckDB session. It reproduces the original expression beside a filtered count with the launch date stated explicitly. This dataset has zero pre-launch night deliveries.

```sql
WITH counts AS (
  SELECT u.customer_id, u.experiment_group,
         countif(band = 'Night') AS first_try,
         count(*) FILTER (
           WHERE band = 'Night' AND dt >= DATE '2026-09-28'
         ) AS corrected
  FROM users u LEFT JOIN delivered USING (customer_id)
  GROUP BY u.customer_id, u.experiment_group
)
SELECT experiment_group, count(*) AS assigned,
       count(first_try) AS original_denominator,
       count(*) - count(first_try) AS skipped,
       sum(corrected) AS night_orders,
       round(avg(first_try), 6) AS original_mean,
       round(avg(corrected), 6) AS corrected_mean
FROM counts
GROUP BY experiment_group
ORDER BY experiment_group;
```

| Group | Assigned | Original denominator | Skipped | Night orders | Original mean | Corrected mean |
|---|---:|---:|---:|---:|---:|---:|
| Control | 20,902 | 20,026 | 876 | 13,589 | 0.678568 | 0.650129 |
| Free delivery | 21,098 | 20,308 | 790 | 15,754 | 0.775753 | 0.746706 |

In this DuckDB run, a customer with no matched deliveries had only a null band after the left join. The first expression returned null and AVG skipped that customer. The filtered count returns zero. Check that 790 + 876 = 1,666 and that 15,754 + 13,589 = 29,343.

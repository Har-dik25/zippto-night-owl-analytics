# Zippto Night Owl

**Should Zippto keep delivering groceries after midnight?**

India AI Open · Round 2 · Data Analyst · Four cities · 3 August–22 November 2026

**[Open the live dashboard](https://zippto-night-owl-har-dik25.streamlit.app/)** &nbsp;·&nbsp; **[Read the CFO memo and report](Zippto-Night-Owl-Report.pdf)** &nbsp;·&nbsp; **[View all 12 answers and SQL](results/answers.md)** &nbsp;·&nbsp; [Five-minute walkthrough](WALKTHROUGH.md)

## Executive summary

**Restore the ₹25 delivery fee and narrow the overnight pilot.** Across eight weeks, night deliveries lost ₹6.32 lakh after store costs. Waiving the fee increased order frequency, but the extra orders did not cover the revenue lost on delivery fees.

| Night deliveries | Contribution per order | Order lift per user¹ | Change in night CM per user¹ |
|---:|---:|---:|---:|
| **29,343** | **−₹21.52** | **+14.855%** | **−₹12.48** |

¹ CM means contribution margin. The last two figures compare free delivery with the ₹25 control group across all 42,000 assigned users. The first two describe the entire night operation.

![Extra night orders per 1,000 assigned users fell from 29 in week one to approximately zero in week eight. The final two weekly confidence intervals include zero.](docs/weekly-effect.svg)

[Weekly estimates and confidence intervals](results/experiment.csv) · [How the experiment was analysed](#fee-experiment)

**Next decision.** Keep paid overnight service in Bengaluru and Mumbai for a four-week test. In Gurugram and Hyderabad, compare fewer overnight shifts with unchanged coverage in similar areas where staffing costs can be saved. Track total contribution, on-time delivery and refunds before deciding which shifts to retain.

## Contents

[Dashboard](#dashboard) · [Unit economics](#unit-economics) · [City results](#city-results) · [Fee experiment](#fee-experiment) · [Demand forecast](#demand-forecast) · [Data quality](#data-quality) · [Project files](#project-files) · [Quick start](#quick-start) · [Verification](#verification) · [Credits and reuse](#credits-and-reuse)

## Dashboard

[Launch the public Streamlit app](https://zippto-night-owl-har-dik25.streamlit.app/) without signing in. The opening view covers all four cities and all eight weeks since launch, with **Night** selected.

| Question | How to explore it |
|---|---|
| Where does each order lose the most? | In **Performance**, select **CM / order** and compare by **City**. Switch to **Total CM** to see how volume changes the ranking. |
| Which shifts need attention? | Select a city, narrow the week range, then drill down by **Store** or **Hour**. Use **Export breakdown** to download the table. |
| Why is margin negative? | Open **Costs & hours** for the per-order waterfall and city-by-hour heatmap. Choose Night and both groups for shift break-even. |
| Did the fee waiver keep working? | Open **Experiment**. The weekly charts and confidence intervals use all assigned users, independent of sidebar filters. |
| What happens over the next four weeks? | **Forecast** separates observed weekly orders from the planning scenario for all cities. |
| How did 340,249 records become 316,981 deliveries? | Open **Data quality** to reconcile the full dataset and download the audit. |
| Can I ask a question? | In **Ask the data**, try `margin by store` or `orders by hour`. This keyword tool supports one metric and an optional grouping. Set city, band, group, store and weeks in the sidebar. |

The dashboard recalculates repeat rate within the selected orders. It allocates fixed costs before applying filters, so selecting one group does not charge that group for the entire shift.

## Unit economics

The analysis covers **316,981 delivered orders** over 16 weeks. Night service launched on **28 September 2026 at 00:00 IST**. Of 173,726 deliveries since launch, 16.89% were placed between midnight inclusive and 04:00 exclusive. All other placement times count as day.

| Metric | Night | Day |
|---|---:|---:|
| Delivered orders | 29,343 | 144,383 |
| Average order value (AOV) | ₹475.08 | ₹575.30 |
| Average discount | ₹10.84 | ₹11.73 |
| Average delivery fee collected | ₹11.58 | ₹15.00 |
| **Net revenue per order** | **₹113.71** | **₹138.99** |
| Rider cost | ₹58.00 | ₹34.81 |
| Packaging | ₹7.00 | ₹7.00 |
| Additional overnight store cost | ₹70.23 | ₹0.00 |
| **Contribution margin (CM) per order** | **−₹21.52** | **+₹97.17** |
| Delivered within promised time | 80.31% | 66.58% |
| Refunded share of gross merchandise value (GMV) | 2.72% | 1.81% |

### How one shift breaks even

The [cost sheet](data/cost_sheet.json) and [hourly rider rates](data/cost_rider_by_hour.csv) determine the calculation. Figures below are rounded for display. The analysis uses unrounded values.

```text
Net revenue per order      = 22% × (GMV − discount) + delivery fee
Night revenue              = 22% × (₹475.08 − ₹10.84) + ₹11.58 = ₹113.71
Available for store costs  = ₹113.71 − ₹58.00 − ₹7.00          =  ₹48.71
Night contribution         = ₹48.71 − ₹70.23                   = −₹21.52
```

At the observed mix of fees and baskets, a ₹2,300 shift needs **48 whole orders** to break even. The average shift handled **32.75**. The calculation charges 16 enabled stores for 56 nights, totalling ₹20,60,800 across 896 shifts. Each shift shares its cost across its own deliveries. The calendar retains the full charge even for an empty shift. All 896 shifts had deliveries in this dataset.

**Refund sensitivity.** Refunds reduce net GMV. The supplied revenue formula uses the discounted gross basket. Subtracting a further 22% of refunds would move night CM to −₹24.36 and day CM to +₹94.88 per order.

## City results

| City | Night orders | Orders per shift | Night CM per order | Total night contribution |
|---|---:|---:|---:|---:|
| Bengaluru | 10,070 | 45.0 | −₹1.77 | −₹17,816 |
| Mumbai | 8,973 | 40.1 | −₹9.41 | −₹84,422 |
| Gurugram | 5,239 | 23.4 | −₹50.65 | −₹2,65,380 |
| Hyderabad | 5,061 | 22.6 | −₹52.14 | −₹2,63,896 |

**Hyderabad lost the most per order. Gurugram lost the most in total** because it handled more orders. Together they accounted for approximately 84% of the night loss.

[City economics](results/city.csv) · [Hour by city](results/hr.csv) · [Store breakdown](results/store_id.csv) · [Ranked net GMV in question 2](results/answers.md)

## Fee experiment

Zippto randomly assigned customers to free night delivery or the usual ₹25 fee. Both groups had access to night service. This design estimates the effect of waiving the fee. The impact of closing a store or ending night service remains unknown.

| Eight-week outcome | Free delivery | ₹25 control | Difference | 95% confidence interval for difference |
|---|---:|---:|---:|---:|
| Assigned users | 21,098 | 20,902 | — | — |
| Night orders | 15,754 | 13,589 | — | — |
| Night orders per assigned user | 0.746706 | 0.650129 | +0.09658 | +0.06696 to +0.12619 |
| Made a night purchase | 21.53% | 21.18% | +0.35 pp | −0.43 to +1.14 pp |
| Night AOV | ₹475.54 | ₹474.54 | +₹0.99 | −₹4.21 to +₹6.19 |
| Night CM per assigned user | −₹21.25 | −₹8.77 | −₹12.48 | −₹14.16 to −₹10.80 |
| Day and night CM per assigned user | ₹315.30 | ₹322.77 | −₹7.47 | −₹13.77 to −₹1.16 |

Differences are free delivery minus control, calculated before rounding. **pp** means percentage points. The relative lift in order frequency was **14.855%** with a 95% confidence interval of **10.09% to 19.83%**.

### Did customers build a habit?

- **Repeat buying.** Of 8,968 night buyers, 7,687 ordered at least twice (85.72%). This describes customers who tried night delivery during the offer.
- **Durability.** The weekly gap fell from 29 extra orders per 1,000 assigned users to approximately zero by week eight. There is no follow-up period after the offer ended to establish lasting retention.
- **Daytime demand.** Night buyers averaged 3.439 daytime orders versus 3.437 among other assignees. The randomised fee effect was +0.033 daytime orders per user, with a 95% interval of −0.026 to +0.091. A daytime benefit remains uncertain.

<details>
<summary><strong>Statistical checks, cost allocation and limitations</strong></summary>

- **Assignment checks.** The exact 50:50 allocation test gave p = 0.341. City balance gave p = 0.492 and pre-launch order frequency gave p = 0.826. Every delivered night order matched the assigned fee.
- **Denominator.** All 42,000 assignees enter the comparison, including customers with no orders. The analysis uses customer totals for two-sided tests and user-level delta-method errors for ratios such as AOV.
- **Shared costs.** The experiment holds fixed capacity constant at ₹49.07 per assigned user. This common cost cancels in the comparison. The [accounting breakdown](results/experiment_group.csv) instead allocates each store shift across its deliveries.
- **Uncertainty.** Shared riders or stores could affect both groups. Weekly and secondary comparisons are exploratory and have no multiple-testing adjustment. See [all estimates and p-values](results/experiment.csv).

</details>

## Demand forecast

For the four weeks starting **23 November, 30 November, 7 December and 14 December 2026**, the trailing four-week average projects **3,570 night orders per week**, or **14,280 total**, assuming unchanged fees and coverage.

The recent weekly range of 3,538–3,637 gives planning scenarios. In four rolling one-week tests, using only the previous week produced a lower mean absolute error than the four-week average (55 versus 89 orders). The average smooths staffing plans, but the short history limits confidence. Reforecast after any fee or coverage change.

[Download the four-week forecast](results/forecast.csv) · [Review the assumptions on page 4](Zippto-Night-Owl-Report.pdf)

## Data quality

The [v1.1 source files](data/) span 3 August–22 November 2026. The pipeline uses the original order’s local placement time for launch, week, rider rate and refunds.

| Cleaning step | Rows removed from the order count | Rows remaining |
|---|---:|---:|
| Raw records | — | 340,249 |
| Keep one event per order ID | 3,702 | 336,547 |
| Exclude unique test records | 900 | 335,647 |
| Exclude cancellations | 8,661 | 326,986 |
| Link negative refund records to deliveries | 10,005 | **316,981** |
| Restrict to the eight weeks since launch | 143,255 | **173,726** |

<details>
<summary><strong>Why the cleaning choices matter</strong></summary>

- **Time zones.** Converting 102,224 UTC records to IST changed the hour band for 17,710 raw rows and launch eligibility for 201. App timestamps were already local.
- **Cities.** Store IDs resolve 13 raw labels to four cities, correcting 102,359 raw rows.
- **Duplicates.** Exact-row matching finds only 1,133 extra rows. After normalising city and time, repeated IDs agree on event details. Keeping one record per ID removes 3,702 extras.
- **Refunds.** Removing the `-R` suffix links all 10,005 credits to original deliveries. A refund contributes no additional order, rider cost or packaging.
- **Service quality.** Delivery at exactly the promised number of minutes counts as on time. The refund rate divides refunded GMV by gross GMV.

</details>

[Cleaning SQL](clean.sql) · [Audit counts](results/audit.csv) · [Original business questions](data/questions.md)

## Project files

| Purpose | Files |
|---|---|
| Decision and presentation | [Seven-page report](Zippto-Night-Owl-Report.pdf) · [Walkthrough and reviewer questions](WALKTHROUGH.md) |
| Raw inputs | [Dataset guide](data/README.md) · [Orders](data/orders.csv) · [Customers](data/customers.csv) · [Assignment](data/experiment_assignment.csv) · [Stores](data/stores.csv) · [Riders](data/riders.csv) |
| SQL analysis | [Cleaning and accounting](clean.sql) · [12 queries](answers.sql) · [Answers alongside SQL](results/answers.md) |
| Analysis and reporting | [Python pipeline](build.py) · [PDF generator](report.py) · [Generated tables](results/) |
| Dashboard | [Streamlit app](app.py) · [Theme](.streamlit/config.toml) · [Prepared data](results/dashboard.parquet) · [Windows launcher](dashboard.ps1) |
| Environment and checks | [Pinned dependencies](requirements.txt) · [Dashboard tests](test_app.py) · [Independent data checks](verify_dashboard.py) |

**Tools.** Python 3.11 and DuckDB handle preparation and SQL. The analysis uses pandas, NumPy and SciPy for aggregation and statistical tests. PyArrow reads the Parquet extract. Streamlit and Plotly power the dashboard, and ReportLab produces the PDF.

## Quick start

The [hosted dashboard](https://zippto-night-owl-har-dik25.streamlit.app/) requires no installation. To run your own copy, install Git and Python 3.11, then clone the repository.

```bash
git clone https://github.com/Har-dik25/zippto-night-owl-analytics.git
cd zippto-night-owl-analytics
python -m venv .venv
```

Activate the environment in your shell.

| Shell | Command |
|---|---|
| Windows PowerShell | `.\.venv\Scripts\Activate.ps1` |
| macOS or Linux | `source .venv/bin/activate` |

Install dependencies and start the app from the repository root. The prepared results are included, so the dashboard can run immediately.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8517
```

Open [localhost on port 8517](http://127.0.0.1:8517). Press **Ctrl+C** in the terminal to stop the server.

## Verification

Run these commands from the repository root with the environment active. The first two regenerate the result files and PDF.

```bash
python build.py
python report.py
python verify_dashboard.py
python test_app.py
```

| Check | Expected result |
|---|---|
| Analysis assertions | 316,981 deliveries, 42,000 assignees, 896 shifts and ₹20,60,800 allocated |
| Independent CSV reconciliation | Every dashboard row, buyer grouping, cost component, forecast and 15 displayed experiment comparisons checked against source data |
| Dashboard default | 29,343 night orders, −₹21.52 CM per order and 85.72% repeat |
| Dashboard filters | 5,061 Hyderabad night orders, 144,383 day orders and 2,287 free-delivery night orders in week one |

For a **SQL-only review**, run [clean.sql](clean.sql) followed by [answers.sql](answers.sql) in the same DuckDB session. If a relative path fails, confirm the working directory contains `app.py`, `data/` and `results/`. The assertions, report commentary and weekly chart are specific to v1.1. Review them before using a different extract.

### AI assistance and verification

AI helped draft SQL and dashboard code. An early query returned null counts for 1,666 inactive users, causing the average to skip them. A filtered count retained zeros. Dividing each group’s order total by its assignment count independently confirmed the correction. The [before-and-after SQL check](WALKTHROUGH.md#reproduce-the-ai-error) shows the original error and the corrected results.

## Credits and reuse

**Project author** · [Hardik Choudhary](https://github.com/Har-dik25)

**Dataset** · [Zippto Night Owl v1.1](https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip) from India AI Open, Round 2

The dashboard extract uses surrogate buyer IDs and omits raw order IDs, rider IDs and exact timestamps. Treat the data as pseudonymous. This repository has no separate licence file. Check the competition’s terms before redistributing the source data.

For questions or corrections, [open an issue](https://github.com/Har-dik25/zippto-night-owl-analytics/issues) with the affected metric, filters and steps to reproduce. Avoid posting individual customer records.

[Back to top](#zippto-night-owl)

# Zippto Night Owl | Should midnight delivery continue?

**Restore the ₹25 fee and narrow the pilot.** Over eight weeks, 29,343 night deliveries lost **₹6.32 lakh** after store costs. Free delivery increased night orders per assigned user by **14.855%** but reduced night contribution by **₹12.48 per assigned user**. Both groups could order at night, so the experiment measures the effect of the fee. The effect of closing stores remains uncertain.

**[Open the live dashboard](https://zippto-night-owl-har-dik25.streamlit.app/)** · [Read the CFO memo and report](report.pdf) · [Check all 12 answers and SQL](results/answers.md) · [Rehearse the five-minute walkthrough](WALKTHROUGH.md)

## What drove the loss?

Across four cities from 28 September to 22 November 2026, nights accounted for 16.89% of deliveries. Night covers 00:00 inclusive to 04:00 exclusive IST.

| Metric | Night | Day |
|---|---:|---:|
| Delivered orders | 29,343 | 144,383 |
| Average basket | ₹475.08 | ₹575.30 |
| Revenue per order after discounts and fees | ₹113.71 | ₹138.99 |
| Rider and packaging per order | ₹65.00 | ₹41.81 |
| Additional store cost per order | ₹70.23 | ₹0.00 |
| **Contribution per order** | **−₹21.52** | **+₹97.17** |
| On time | 80.31% | 66.58% |
| Refunded share of GMV | 2.72% | 1.81% |

The average night order left ₹48.71 to cover staffing. A ₹2,300 shift needed **48 whole orders** at that mix and averaged **32.75**. Bengaluru came closest to break-even at −₹1.77 per order. Hyderabad lost the most per order at −₹52.14. Gurugram lost the most in total at ₹2.65 lakh.

Keep a paid pilot in Bengaluru and Mumbai. Test fewer overnight shifts in Gurugram and Hyderabad where staffing costs can be saved. Track total contribution, delivery times and refunds for four weeks before expanding.

## Did free delivery build a habit?

The comparison includes all 42,000 assigned users, including users with zero orders. Differences are free delivery minus control over eight weeks.

| Outcome | Effect | 95% confidence interval |
|---|---:|---:|
| Night orders per assigned user, relative lift | +14.855% | +10.09% to +19.83% |
| Any night purchase | +0.35 percentage points | −0.43 to +1.14 points |
| Night basket value | +₹0.99 | −₹4.21 to +₹6.19 |
| Night contribution per assigned user | −₹12.48 | −₹14.16 to −₹10.80 |
| Day and night contribution per assigned user | −₹7.47 | −₹13.77 to −₹1.16 |

Of 8,968 night buyers, 7,687 ordered again. That 85.72% repeat rate describes buyers during the offer. The weekly difference between groups fell from 0.029 extra orders per assigned user to approximately zero in week eight. There is no post-offer observation period to establish lasting retention.

## Explore the dashboard

The [public Streamlit dashboard](https://zippto-night-owl-har-dik25.streamlit.app/) opens without signing in. It runs [app.py](app.py) from the `main` branch using the prepared data in this repository.

**Run locally.** On the original Windows workspace, run `./dashboard.ps1` in PowerShell. In a fresh checkout with Python 3.11, run these commands from the project root in an activated environment.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8517
```

Open [the local dashboard](http://127.0.0.1:8517) while the server is running. The default view covers all eight night weeks. Select **CM / order** and compare **City**, then switch to **Total CM**. Filter by city, band, group, store or week and export the breakdown. Repeat is recalculated within the selection.

**Ask the data** accepts keyword questions such as “margin by store”. Use the sidebar to specify locations and dates. **Experiment · full cohort** always uses the complete assignment population. The [dashboard extract](results/dashboard.parquet) uses surrogate buyer IDs and omits raw order IDs, rider IDs and exact timestamps. Treat it as pseudonymous data.

## Reproduce and verify

The dashboard runs from the included results. The [data folder](data/) contains the nine files from the [official v1.1 dataset](https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip). To rebuild the analysis, run these commands from the project root.

```sh
python build.py
python report.py
python test_app.py
```

On the original Windows machine, set `$env:PYTHONPATH="$PWD\.packages"` and use `python3.11` for these commands. [build.py](build.py) checks counts, refund links, assignments, fee compliance and shift costs. [report.py](report.py) combines generated results with reviewed v1.1 commentary. [test_app.py](test_app.py) checks dashboard filters and chat. For SQL alone, run [clean.sql](clean.sql) and then [answers.sql](answers.sql) in one DuckDB session from the project root.

| Evidence | Where to look |
|---|---|
| Decision and cost calculation | [Report](report.pdf), pages 1–2 · [City](results/city.csv) · [Hour by city](results/hr.csv) · [Store](results/store_id.csv) |
| Randomisation, weekly effects and daytime spillover | Report, pages 3–4 · [User-level comparisons](results/experiment.csv) · [Per-order accounting](results/experiment_group.csv) |
| Four-week planning estimate under unchanged fees and coverage | Report, page 4 · [Forecast](results/forecast.csv) |
| Cleaning and AI error verification | Report, page 5 · [Audit](results/audit.csv) · [Reproducible denominator check](WALKTHROUGH.md#reproduce-the-ai-error) |
| All 12 questions | Report, pages 6–7 · [Answer table](results/answers.md) |

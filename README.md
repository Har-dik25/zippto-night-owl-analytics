# Zippto Night Owl

**End the blanket fee waiver and narrow the pilot.** Night deliveries lost INR 631,513 over eight weeks. The fee waiver increased orders per assigned user by 14.855% and reduced night contribution by INR 12.48 per user. The experiment isolates the effect of pricing. Both groups had night access.

- [CFO memo and full report](report.pdf) covers the decision, unit economics, randomized test, forecast, audit and answer table.
- [12 answers with executable queries](results/answers.md) use [clean.sql](clean.sql) followed by [answers.sql](answers.sql) in the same DuckDB session.
- [City economics](results/city.csv), [hour by city](results/hr.csv), [store economics](results/store_id.csv), [arm accounting](results/experiment_group.csv), [experiment intervals](results/experiment.csv), [quality checks](results/audit.csv) and [forecast](results/forecast.csv) are machine-readable.

## Dashboard

Run `./dashboard.ps1` in PowerShell on this machine and visit [localhost](http://127.0.0.1:8517). If already running, use the link directly. The server listens only on loopback. No public deployment has been made.

The default view shows all eight launch weeks and the night band. Filter by city, band, assignment, store and week. Pick a KPI for trends, compare groups, drill down by store or hour, and export a CSV. Ask the data is a local keyword interface for one KPI and optional grouping. The experiment tab always uses the full assigned cohort. The included extract replaces customer IDs with surrogate integers to count repeat buyers and omits timestamps, rider and order IDs. Treat this as pseudonymous order data.

## Reproduce with Python 3.11

Install dependencies in a clean Python environment. The app can run from the included results alone.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8517
```

To rebuild, unpack [v1.1](https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip) directly into `data/` and run from this directory.

```sh
python build.py
python report.py
python test_app.py
```

This workspace uses a project-local package target because Windows blocked the virtual environment launcher. For rebuilding here, set `$env:PYTHONPATH="$PWD\.packages"` and use `python3.11` for the commands above. The report combines reviewed v1.1 narrative with generated tables. Recheck the text and audit assertions for any new dataset.

## Interpretation

- Midnight through 03:59:59 IST is night. Launch was 28 September 2026. Refunds reduce net GMV. The cost sheet computes revenue from discounted gross baskets plus fees. The report includes a refund sensitivity.
- City, store and hour files show per-delivery amounts, except n and total_cm. The calendar charges every enabled store every night before dashboard filters. Store costs on empty nights would be retained at the store/date level without an order hour.
- Free minus control effects use all 42,000 assignments. Shared store costs are held constant per assignee for inference. Accounting margins allocate costs per delivery inside each store-night.
- Weekly comparisons are exploratory. The forecast uses a trailing four-week mean for unchanged coverage and fees. The report evaluates an alternative using the latest week and explains the limits.

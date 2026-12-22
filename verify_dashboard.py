"""Independent raw CSV reconciliation of the v1.1 dashboard, without DuckDB."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

data = Path("data")
results = Path("results")
cost = json.loads((data / "cost_sheet.json").read_text())
stores = pd.read_csv(data / "stores.csv").set_index("store_id")
rates = pd.read_csv(data / "cost_rider_by_hour.csv").set_index("hour")
users = pd.read_csv(data / "experiment_assignment.csv").set_index("customer_id")
raw = pd.read_csv(data / "orders.csv")
audit = pd.read_csv(results / "audit.csv").set_index("check").rows_or_inr
assert users.index.is_unique and len(users) == 42000
utc = raw.created_at.str.endswith("Z")
wall = pd.to_datetime(raw.created_at.str.rstrip("Z"), format="mixed")
local = wall.copy()
local.loc[utc] = pd.to_datetime(raw.loc[utc, "created_at"], utc=True).dt.tz_convert("Asia/Kolkata").dt.tz_localize(None)
launch = pd.Timestamp("2026-09-28")
assert (len(raw), utc.sum(), raw.order_id.nunique()) == (audit.raw, audit["raw UTC"], audit["unique IDs"])
assert ((local.dt.hour < 4) != (wall.dt.hour < 4)).sum() == audit["raw band changes"]
assert ((local >= launch) != (wall >= launch)).sum() == audit["launch changes"]
assert (raw.city != raw.store_id.map(stores.city)).sum() == audit["raw city repairs"]
raw["placed"] = local
# Keep the last occurrence to check that duplicate selection has no impact.
x = raw.drop_duplicates("order_id", keep="last")
x = x[~x.is_test]
assert len(x) == audit.valid and (x.status == "CANCELLED").sum() == audit.cancelled
refund = x[x.status == "REFUNDED"].copy()
refund.index = refund.order_id.str.removesuffix("-R")
x = x[x.status == "DELIVERED"].copy()
assert len(x) == audit.delivered and len(refund) == audit.refunds == audit.linked
assert refund.index.is_unique and refund.index.isin(x.order_id).all()
x["refund"] = -x.order_id.map(refund.gmv).fillna(0)
x = x[x.placed >= launch].copy()
x["hr"] = x.placed.dt.hour
x["wk"] = (x.placed - launch).dt.days // 7 + 1
x["city"] = x.store_id.map(stores.city)
x["experiment_group"] = x.customer_id.map(users.experiment_group)
x["band"] = np.where(x.hr < 4, "Night", "Day")
x["timely"] = (x.delivered_minutes <= x.promised_minutes).astype(int)
x["orders"] = 1
x["fee"] = x.delivery_fee
x["revenue"] = cost["gross_margin_on_goods"] * (x.gmv - x.discount) + x.fee
x["pack"] = cost["packaging_cost_per_order"]
x["rider"] = x.hr.map(rates.rider_cost_per_order)
night = x.hr < 4
shift_counts = x[night].groupby(["store_id", x.placed.dt.date]).gmv.transform("size")
shift_cost = cost["night_store_cost_per_store_per_night_inr"]
fixed = shift_cost * stores.night_enabled.sum() * 56
x["store_cost"] = (shift_cost / shift_counts).reindex(x.index, fill_value=0)
x["cm"] = x.revenue - x.pack - x.rider - x.store_cost
assert x[night].store_id.map(stores.night_enabled).all()
assert len(x[night].groupby(["store_id", x.placed.dt.date])) == audit.nights == 896
np.testing.assert_allclose(x.store_cost.sum(), fixed)

# Match each order on its dimensional and monetary attributes. A bijective
# customer mapping ensures repeat counts also agree for arbitrary filters.
app = pd.read_parquet(results / "dashboard.parquet")
keys = ["city", "store_id", "experiment_group", "wk", "hr", "band", "orders",
        "gmv", "discount", "fee", "timely", "refund", "store_cost"]
for frame in (app, x):
    frame["store_cost"] = frame.store_cost.round(9)
cols = ["revenue", "pack", "rider", "cm"]
assert len(app) == len(x) == 173726
for frame in (app, x):
    frame["tie"] = frame.groupby(keys).cumcount()
check = app.merge(x[keys+cols+["tie","customer_id"]], on=keys+["tie"], validate="1:1")
assert len(check) == len(x)
for field in cols:
    np.testing.assert_allclose(check[field+"_x"], check[field+"_y"], rtol=0, atol=1e-8)
unique = check[~check.duplicated(keys, keep=False)]
mapping = unique[["customer_id","buyer"]].drop_duplicates()
assert mapping.customer_id.is_unique and mapping.buyer.is_unique
x["buyer"] = x.customer_id.map(mapping.set_index("customer_id").buyer)
assert x.buyer.notna().all()
assert x.groupby(keys+["buyer"]).size().equals(app.groupby(keys+["buyer"]).size())
print("Matched every delivery, buyer, filter field and cost component.")

e = pd.read_csv(results / "experiment.csv").set_index("metric")
n = x[night]
assert (n.fee == np.where(n.experiment_group == "control", 25, 0)).all()
groups = users.experiment_group
assert (groups == "free_delivery").sum() == 21098
def compare(label, series, denominator=None):
    y = series.reindex(users.index, fill_value=0)
    z = denominator.reindex(users.index, fill_value=0) if denominator is not None else pd.Series(1, index=users.index)
    means, variances = [], []
    for name in ["free_delivery", "control"]:
        arm = groups == name
        v, w = y[arm], z[arm]
        ratio = v.sum() / w.sum()
        means.append(ratio)
        variances.append((v - ratio*w).var() * len(v) / w.sum()**2)
    delta = means[0]-means[1]
    se = np.sqrt(sum(variances))
    expected = [*means,delta,delta-1.96*se,delta+1.96*se,2*norm.sf(abs(delta/se))]
    np.testing.assert_allclose(e.loc[label], expected, rtol=1e-7, atol=1e-10)

freq = n.groupby("customer_id").size()
compare("Frequency", freq)
compare("Conversion pp", (freq>0)*100)
compare("Repeat pp", (freq>=2)*100)
compare("AOV", n.groupby("customer_id").gmv.sum(), freq)
compare("Day orders", x[~night].groupby("customer_id").size())
for frame, label in [(n,"Night CM per user"),(x,"All CM per user")]:
    var = frame.revenue-frame.rider-frame.pack
    compare(label, var.groupby(frame.customer_id).sum().reindex(users.index,fill_value=0)-fixed/len(users))
counts = n.groupby("wk").size()
for week in counts.index:
    compare(f"Week {week}",n[n.wk==week].groupby("customer_id").size())
f = pd.read_csv(results / "forecast.csv")
assert len(f)==4 and (f.current_mix==counts.tail(4).mean()).all()
assert f.week_start.tolist()==pd.date_range("2026-11-23",periods=4,freq="7D").strftime("%Y-%m-%d").tolist()
for k in [1,4]:
    errors = (counts-counts.shift().rolling(k).mean()).tail(4).abs()
    assert round(errors.mean()) == {1:55,4:89}[k]
print("Audit counts, forecast and 15 displayed experiment comparisons with 95% intervals passed.")

"""Zippto post-launch operating dashboard. Run with streamlit run app.py."""
from datetime import date, timedelta
from html import escape
from pathlib import Path
import json
import re

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Zippto | Night Owl", page_icon="🌙", layout="wide")
st.html(Path("dashboard.css").read_text(encoding="utf8"))
TEAL, RED, INK, BLUE = "#007c70", "#cb543a", "#17394f", "#4566c4"
START = date(2026, 9, 28)
COST = json.loads(Path("data/cost_sheet.json").read_text())
SHIFT = COST["night_store_cost_per_store_per_night_inr"]
DIMENSIONS = ["City", "Store", "Week", "Hour", "Group", "Band"]


@st.cache_data
def load_data():
    frame = pd.read_parquet("results/dashboard.parquet")
    frame["Group"] = frame.experiment_group.map({"free_delivery": "Free", "control": "Control"})
    return frame.rename(columns={"city": "City", "store_id": "Store", "wk": "Week",
                                 "band": "Band", "hr": "Hour"})


def metrics(frame):
    buyers = frame.loc[frame.orders > 0, "buyer"].value_counts()
    n = int(frame.orders.sum())
    gross, refunds = frame.gmv.sum(), frame.refund.sum()
    return {"Orders": n, "GMV": gross, "AOV": gross / n,
            "CM / order": frame.cm.sum() / n, "Repeat %": 100 * (buyers >= 2).mean(),
            "On time %": 100 * frame.timely.mean(), "Total CM": frame.cm.sum(),
            "Net GMV": gross - refunds, "Refund %": 100 * refunds / gross,
            "Buyers": len(buyers)}


def split(frame, key):
    return pd.DataFrame([{key: value, **metrics(g)} for value, g in frame.groupby(key, observed=True)
                         if g.orders.sum()])


def cash(v, digits=2):
    return ("−" if v < 0 else "") + f"₹{abs(v):,.{digits}f}"


def display(k, v, compact=False):
    if k in ("Orders", "Buyers"):
        return f"{v:,.0f}"
    if "%" in k:
        return f"{v:.2f}%"
    if compact and abs(v) >= 100000:
        return cash(v / 100000) + "L"
    return cash(v)


def tone(v):
    return "neg" if v < 0 else "pos" if v > 0 else ""


def hero(scope, title, detail, label, value, loss=False):
    st.html(f"""<div class="hero"><div><div class="eyebrow">{escape(scope)}</div>
    <strong>{escape(title)}</strong><div class="sub">{escape(detail)}</div></div>
    <div class="result {'loss' if loss else ''}"><div class="eyebrow">{escape(label)}</div>
    <strong>{escape(value)}</strong></div></div>""")


def cards(items):
    body = "".join(f'<div class="kpi"><span>{escape(k)}</span><b class="{style}">{escape(v)}</b>'
                   f'<small>{escape(note)}</small></div>' for k, v, note, style in items)
    st.html(f'<div class="cards {"six" if len(items)==6 else ""}">{body}</div>')


def note(message):
    st.html(f'<div class="brief">{escape(message)}</div>')


def plot(fig, name, height=229, bottom=30):
    fig.update_layout(template="plotly_white", height=height, margin=dict(l=8, r=12, t=12, b=bottom),
                      font=dict(family="Arial, sans-serif", size=12, color=INK),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      hoverlabel=dict(bgcolor=INK, font_color="white"), dragmode=False,
                      showlegend=False)
    fig.update_xaxes(automargin=True, showgrid=False, fixedrange=True)
    fig.update_yaxes(automargin=True, gridcolor="#e6edf2", zerolinecolor="#8aa0af", fixedrange=True)
    st.plotly_chart(fig, key=name, theme=None, width="stretch",
                    config={"displayModeBar": False, "scrollZoom": False})


def axis_units(k):
    if "%" in k:
        return dict(ticksuffix="%")
    return {} if k in ["Orders", "Buyers"] else dict(tickprefix="₹")


def weekly(t, metric):
    x, y = t.Week, t[metric]
    color = RED if y.max() < 0 else TEAL
    fig = go.Figure(go.Scatter(x=x, y=y, mode="lines+markers",
        line=dict(color=color, width=3), marker=dict(size=9, line=dict(color="white", width=1.5)),
        customdata=[display(metric, v) for v in y],
        hovertemplate="Week %{x} · %{customdata}<extra></extra>"))
    for i in sorted({0, len(t)-1}):
        fig.add_annotation(x=x.iloc[i], y=y.iloc[i], text=display(metric, y.iloc[i], True),
                           showarrow=False, yshift=17, font_color=color,
                           xanchor="center" if len(t)==1 else "left" if i==0 else "right")
    pad = max((y.max()-y.min())*.32, abs(y.mean())*.025, .01)
    fig.update_yaxes(range=[y.min()-pad, y.max()+1.4*pad], **axis_units(metric))
    fig.update_xaxes(tickmode="array", tickvals=x, ticktext=[f"W{i}" for i in x],
                     range=[x.min()-.3, x.max()+.3])
    plot(fig, "weekly")


def bars(t, key, metric):
    if key == "Hour":
        fig = go.Figure(go.Bar(x=t[key], y=t[metric], marker_color=[RED if v<0 else TEAL for v in t[metric]],
            customdata=[display(metric, v) for v in t[metric]],
            hovertemplate="%{x}:00 IST · %{customdata}<extra></extra>"))
        fig.update_xaxes(dtick=1 if len(t)<10 else 3, type="category")
        fig.update_yaxes(**axis_units(metric))
    else:
        t = t.sort_values(metric)
        v = t[metric]
        extent = max(abs(v).max(), .01)
        fig = go.Figure(go.Bar(y=t[key], x=v, orientation="h", width=.53,
            marker_color=[RED if n<0 else TEAL for n in v],
            text=[display(metric, n, True) for n in v], textposition="outside",
            textfont=dict(size=12, color=INK), cliponaxis=False,
            customdata=[display(metric, n) for n in v],
            hovertemplate="%{y} · %{customdata}<extra></extra>"))
        fig.update_xaxes(range=[min(0,v.min())-.42*extent, max(0,v.max())+.42*extent],
                         showticklabels=False, zeroline=True, zerolinecolor="#90a4b0")
        fig.update_yaxes(showgrid=False)
    plot(fig, "compare")


def table(t):
    st.dataframe(t, hide_index=True, width="stretch", column_config={
        k: st.column_config.NumberColumn(k, format="%.2f") for k in list(t)[1:]
        if k not in ["Orders","Buyers"]})


def reset_filters():
    for key in ["City", "Band", "Group", "Store", "weeks"]:
        st.session_state.pop(key, None)


full = load_data()
d = full
with st.sidebar:
    st.html('<div class="brand"><div class="moon"></div><div><strong>Zippto</strong>'
            '<small>Night Owl Analytics</small></div></div>')
    st.caption("FILTERS  /  PERFORMANCE · COSTS · CHAT")
    for k in ["City", "Band", "Group", "Store"]:
        options = ["All", *sorted(d[k].unique())]
        if st.session_state.get(k, "All") not in options:
            st.session_state.pop(k, None)
        val = st.selectbox(k, options, index=options.index("Night") if k=="Band" else 0, key=k)
        if val != "All":
            d = d[d[k] == val]
    a,b = st.slider("Launch week", 1, 8, (1,8), key="weeks")
    d = d[d.Week.between(a,b)]
    dates = f"{START+timedelta(weeks=a-1):%d %b} – {START+timedelta(weeks=b,days=-1):%d %b %Y}"
    st.caption(dates + " · IST")
    st.button("Reset filters", on_click=reset_filters, width="stretch")
    st.divider()
    st.download_button("Download CFO report", Path("Zippto-Night-Owl-Report.pdf").read_bytes(),
                       "Zippto-Night-Owl-Report.pdf", "application/pdf", width="stretch")
    st.caption("Night covers 00:00–03:59 IST. All amounts are in INR. ₹1L = ₹100,000.")
    st.link_button("View SQL and answers ↗",
        "https://github.com/Har-dik25/zippto-night-owl-analytics/blob/main/results/answers.md",
        width="stretch")

if not d.orders.sum():
    st.info("No deliveries match these filters. Try another store or week.")
    st.stop()

m = metrics(d)
band = "Day + night" if d.Band.nunique()>1 else d.Band.iloc[0]
scope = " · ".join([d.City.iloc[0] if d.City.nunique()==1 else f"{d.City.nunique()} cities",
    d.Store.iloc[0] if d.Store.nunique()==1 else f"{d.Store.nunique()} stores",
    d.Group.iloc[0] if d.Group.nunique()==1 else "Both groups"])
overview, costs, experiment, forecast, audit, ask = st.tabs([
    "Performance", "Costs & hours", "Experiment", "Forecast", "Data quality", "Ask the data"])

with overview:
    hero(f"Zippto   /   {band} deliveries", "Delivery performance", dates+" · "+scope,
         "Total contribution", cash(m["Total CM"]), m["Total CM"]<0)
    cards([
        ("Orders", display("Orders",m["Orders"]), f'{m["Buyers"]:,} unique buyers', ""),
        ("Gross GMV", display("GMV",m["GMV"], True), "Net " + display("Net GMV",m["Net GMV"],True), ""),
        ("Avg. order value", cash(m["AOV"]), f'{m["Refund %"]:.2f}% refunded', ""),
        ("CM / order", cash(m["CM / order"]), "After costs", tone(m["CM / order"])),
        ("Repeat buyers", display("Repeat %",m["Repeat %"]), "2+ deliveries", ""),
        ("On time", display("On time %",m["On time %"]), "Within promise", "")])
    left,right = st.columns([1,1])
    with left:
        metric = st.selectbox("Measure", list(m), index=3)
    with right:
        key = st.radio("Compare", ["City","Hour","Group","Band"], horizontal=True)
    left,right = st.columns(2)
    with left, st.container(border=True, key="trend_panel"):
        st.markdown("### Weekly trend")
        st.caption(metric + " · Weeks " + str(a) + "–" + str(b))
        weekly(split(d, "Week"), metric)
    with right, st.container(border=True, key="rank_panel"):
        st.markdown("### " + metric + " by " + key.lower())
        st.caption("Red indicates a loss" if metric in ["CM / order","Total CM"] else "Selected deliveries")
        bars(split(d,key), key, metric)
    if band == "Night" and len(d) == (full.Band == "Night").sum():
        note("The ₹25 fee waiver increased orders by 14.855% but reduced night contribution by ₹12.48 per assigned user. "
             "Open Experiment for the weekly trend and uncertainty.")
    with st.container(border=True, key="detail_panel0"):
        st.markdown("### Explore the breakdown")
        drill = st.radio("Drill down", ["Store","City","Week","Hour","Group","Band"], horizontal=True)
        t = split(d,drill).sort_values(metric, ascending=False)
        table(t)
        st.download_button("Export breakdown", t.to_csv(index=False), "breakdown.csv", "text/csv")


    with st.expander("Exact totals and metric definitions"):
        st.write(f'Gross GMV {cash(m["GMV"])} · Refunds {cash(d.refund.sum())} · Net GMV {cash(m["Net GMV"])}')
        st.write("GMV is the gross basket value before discounts. CM is contribution margin. "
                 "Repeat counts each buyer once, and resets inside each chart group. "
                 "On-time deliveries include ties with the promised minutes.")

with costs:
    n = m["Orders"]
    components = d[["revenue","rider","pack","store_cost","discount","fee"]].sum()/n
    available = components.revenue-components.rider-components.pack
    hero(f"{band} · {scope}", "Unit economics", dates+" · per delivered order",
         "Contribution per order", cash(m["CM / order"]), m["CM / order"]<0)
    cards([("Average basket", cash(m["AOV"]), f"Less {cash(components.discount)} discount", ""),
           ("Net revenue", cash(components.revenue), f"Includes {cash(components.fee)} delivery fee", ""),
           ("Before store cost", cash(available), f"Store cost {cash(components.store_cost)} per order", tone(available))])
    with st.container(border=True, key="detail_panel1"):
        st.markdown("### Where each rupee goes")
        st.caption("Revenue = 22% × (basket − discount) + delivery fee. Costs are deducted per delivery.")
        amounts = [components.revenue, -components.rider, -components.pack, -components.store_cost]
        fig = go.Figure(go.Waterfall(x=["Revenue","Rider","Packaging","Store","Margin"],
            y=amounts+[0], measure=["absolute","relative","relative","relative","total"],
            text=[cash(v) for v in amounts+[m["CM / order"]]], textposition="outside",
            connector={"line":{"color":"#8294a3","dash":"dot"}},
            totals={"marker":{"color":INK}}, increasing={"marker":{"color":TEAL}},
            decreasing={"marker":{"color":RED}}, hovertemplate="%{x} · %{text}<extra></extra>"))
        fig.update_yaxes(tickprefix="₹", range=[min(0,m["CM / order"])-23,components.revenue+28])
        plot(fig,"bridge",293)
        st.caption("Each ₹2,300 shift is allocated across that store-night’s deliveries before filters. "
                   "Refunds reduce net GMV. The supplied revenue formula uses the gross basket less discounts.")
    if band=="Night" and d.Group.nunique()==2:
        shifts = d.Store.nunique() * (b-a+1)*7
        actual = n/shifts
        target = int(np.ceil(SHIFT/available)) if available>0 else None
        if target:
            note(f"Break-even at this basket and fee mix requires {target} whole orders per shift. "
                 f"Actual volume averaged {actual:.2f} across {shifts:,} shifts.")
        else:
            note("At this mix, each order loses money before store costs. More volume alone cannot cover a shift.")
    else:
        st.caption("For shift break-even, select Night and both experiment groups.")
    with st.container(border=True, key="detail_panel2"):
        st.markdown("### Hourly margin by city")
        st.caption("INR per delivery · local placement hour · red indicates a loss. Only hours with deliveries are shown.")
        cells=d.groupby(["City","Hour"],observed=True)[["cm","orders"]].sum()
        matrix=(cells.cm/cells.orders).unstack()
        horizontal = len(matrix.columns)<=6
        if not horizontal:
            matrix=matrix.T
        hours = [f"{int(i):02d}:00" for i in (matrix.columns if horizontal else matrix.index)]
        cities = list(matrix.index if horizontal else matrix.columns)
        limit=max(abs(matrix.min().min()),abs(matrix.max().max()),1)
        fig = go.Figure(go.Heatmap(x=hours if horizontal else cities, y=cities if horizontal else hours,
            z=matrix.values, zmin=-limit, zmax=limit, colorscale=[[0,"#f3a58c"],[.5,"#f3f6f8"],[1,"#6ad1bb"]],
            texttemplate="%{z:.2f}", textfont=dict(size=12,color=INK), xgap=3, ygap=3,
            showscale=False, hoverongaps=False, hovertemplate="%{y} · %{x}<br>₹%{z:.2f} / order<extra></extra>"))
        fig.update_yaxes(autorange="reversed",type="category",showgrid=False)
        fig.update_xaxes(side="top",type="category")
        plot(fig, "heat", max(175, 80+len(matrix)*37), 8)

with experiment:
    e = pd.read_csv("results/experiment.csv").set_index("metric")
    freq = e.loc["Frequency"]
    lift = (freq.free/freq.control-1)*100
    night = e.loc["Night CM per user"]
    hero("Randomised test · All 42,000 assignments", "Free delivery vs ₹25 fee",
         "All cities · 28 Sep – 22 Nov 2026 · Sidebar filters do not apply", "Night CM impact / user",
         cash(night.difference), night.difference<0)
    cards([("Night order lift", f"{lift:+.3f}%", "Relative to control", "pos"),
           ("Conversion difference", f"{e.loc['Conversion pp','difference']:+.2f} pp", "Any night purchase", ""),
           ("Total CM impact / user", cash(e.loc["All CM per user","difference"]), "Day and night combined", tone(e.loc["All CM per user","difference"]))])
    note("Recommendation: restore the ₹25 night fee. Orders increased, but contribution fell. "
         "Both groups had night access, so the experiment cannot tell us what closing a shift would do.")
    with st.container(border=True, key="detail_panel3"):
        st.markdown("### The weekly advantage faded")
        st.caption("Night orders per 1,000 assigned users · Free delivery in teal, ₹25 control in blue")
        w = e[e.index.str.startswith("Week ")]
        fig = go.Figure()
        for arm, label, color in [("free","Free",TEAL),("control","₹25 control",BLUE)]:
            fig.add_scatter(x=w.index,y=1000*w[arm],mode="lines+markers",name=label,
                            line=dict(color=color,width=3,dash="solid" if arm=="free" else "dash"),
                            marker=dict(size=8),hovertemplate=label+" · %{y:.2f}<extra></extra>")
        fig.update_layout(hovermode="x unified")
        plot(fig,"arms")
        st.caption("Free minus control · Extra night orders per 1,000 assigned users with 95% confidence intervals")
        fig=go.Figure(go.Scatter(x=w.index,y=w.difference*1000,mode="markers",marker=dict(color=TEAL,size=10),
            error_y=dict(type="data",array=1000*(w.high-w.difference),width=7,color=INK),
            customdata=1000*w[["low","high"]].to_numpy(),
            hovertemplate="%{x} · %{y:.2f}<br>95% CI [%{customdata[0]:.2f}, %{customdata[1]:.2f}]<extra></extra>"))
        fig.add_hline(y=0,line_color=RED,line_dash="dot")
        plot(fig,"interval",220)
        st.caption("The last two intervals include zero. There is no post-offer period to establish lasting retention.")
    with st.container(border=True, key="detail_panel4"):
        st.markdown("### Eight-week outcomes")
        st.caption("21,098 free · 20,902 control · Differences are free minus control. pp = percentage points.")
        st.caption("Relative order lift 95% interval: +10.09% to +19.83%. The table shows absolute differences.")
        names={"Frequency":"Night orders / user","Conversion pp":"Any night order (%)",
               "Repeat pp":"2+ night orders (%)","AOV":"Night basket (₹)",
               "Night CM per user":"Night CM / user (₹)","All CM per user":"Total CM / user (₹)",
               "Day orders":"Day orders / user"}
        summary=[]
        for k,label in names.items():
            row=e.loc[k]
            digits=4 if k in ["Frequency","Day orders"] else 2
            suffix=" pp" if k.endswith(" pp") else ""
            summary.append([label, f"{row.free:.{digits}f}", f"{row.control:.{digits}f}",
                            f"{row.difference:+.{digits}f}"+suffix,
                            f"{row.low:.{digits}f} to {row.high:.{digits}f}"+suffix,
                            "<0.001" if row.p<.001 else f"{row.p:.3f}"])
        st.dataframe(pd.DataFrame(summary,columns=["Outcome","Free","Control","Effect","95% interval","p-value"]),
                     hide_index=True,width="stretch")
        st.caption("The test includes non-buyers. Repeat here uses all assignees. Performance uses buyers only. "
                   "Fixed costs are equal per assignee for inference. Secondary tests are exploratory.")
        st.download_button("Download all test results",Path("results/experiment.csv").read_bytes(),
                           "experiment.csv","text/csv")

with forecast:
    f = pd.read_csv("results/forecast.csv",parse_dates=["week_start"])
    history = full[full.Band=="Night"].groupby("Week").orders.sum()
    hero("Planning scenario · All cities", "Night demand forecast",
         "23 Nov – 20 Dec 2026 · Unchanged fees and coverage · All groups",
         "Four-week orders",f"{f.current_mix.sum():,.0f}")
    with st.container(border=True, key="detail_panel5"):
        st.markdown("### Weekly night orders")
        st.caption("Teal shows actual deliveries. The dashed line shows the four-week average extended forward.")
        dates_x=pd.date_range(START,periods=8,freq="7D")
        fig=go.Figure()
        fig.add_scatter(x=dates_x,y=history.values,mode="lines+markers",line=dict(color=TEAL,width=3),
                        hovertemplate="Week of %{x|%d %b} · %{y:,} delivered<extra></extra>")
        fig.add_scatter(x=[dates_x[-1],*f.week_start],y=[history.iloc[-1],*f.current_mix],
                        mode="lines+markers",line=dict(color=BLUE,width=3,dash="dash"),
                        marker=dict(symbol="diamond"),hoverinfo="skip")
        fig.add_scatter(x=f.week_start,y=f.current_mix,mode="markers",marker=dict(color=BLUE,symbol="diamond"),
                        hovertemplate="Week of %{x|%d %b} · %{y:,} forecast<extra></extra>")
        fig.add_vrect(x0=f.week_start.iloc[0]-timedelta(days=3),x1=f.week_start.iloc[-1]+timedelta(days=2),
                      fillcolor=BLUE,opacity=.08,line_width=0,layer="below")
        # Plotly defaults to Sunday ticks. The experiment weeks start on Mondays.
        fig.update_xaxes(tickformat="%d %b", tick0=START.isoformat(), dtick=604800000)
        plot(fig, "demand", 300)
        note(f"Plan for {f.current_mix.iloc[0]:,.0f} deliveries per week. The last four weeks ranged from "
             f"{history.tail(4).min():,} to {history.tail(4).max():,}. This range describes observations, not a prediction interval.")
        st.caption("Four rolling tests gave 89 orders of mean absolute error for the moving average versus 55 "
                   "for the previous week alone. Reforecast after a pricing or staffing change. Sidebar filters do not apply.")
        st.download_button("Download forecast",Path("results/forecast.csv").read_bytes(),"forecast.csv","text/csv")

with audit:
    checks=pd.read_csv("results/audit.csv").set_index("check").rows_or_inr.astype(int)
    hero("Full dataset · Sidebar filters do not apply","Data quality","3 Aug – 22 Nov 2026 · 16 weeks",
         "Clean deliveries",f"{checks.delivered:,}")
    cards([("Raw rows",f"{checks.raw:,}","All statuses",""),
           ("Refunds linked",f"{checks.linked:,}",f"Of {checks.refunds:,} refund rows",""),
           ("Since launch",f"{int(full.orders.sum()):,}","Delivered orders","")])
    with st.container(border=True, key="detail_panel6"):
        st.markdown("### From source rows to deliveries")
        audit_rows = [("Duplicate IDs",checks.raw-checks["unique IDs"]),("Test records",checks["unique IDs"]-checks.valid),
                      ("Cancellations",checks.cancelled),("Separate refund rows",checks.refunds)]
        audit_frame=pd.DataFrame(audit_rows,columns=["Step","Removed"])
        audit_frame["Remaining"]=checks.raw-audit_frame.Removed.cumsum()
        st.dataframe(audit_frame,hide_index=True,width="stretch")
        st.write(f"Converted {checks['raw UTC']:,} UTC timestamps to IST. This corrected {checks['raw band changes']:,} "
                 f"hour-band classifications and {checks['launch changes']:,} launch classifications. "
                 f"Store records resolved {checks['raw city repairs']:,} city labels.")
        st.caption("Time and city corrections overlap. Each refund reduces net GMV against the original delivery. "
                   "None of the 896 scheduled store-nights was empty. The accounting calendar includes every shift.")
        st.download_button("Download audit",Path("results/audit.csv").read_bytes(),"audit.csv","text/csv")

with ask:
    hero("Ask the data · Current filters", "Explore a metric", dates+" · "+scope,
         band+" orders",display("Orders",m["Orders"]))
    st.caption("Try “margin by store”, “repeat by week” or “on time by city”. Use the sidebar for filters. "
               "This keyword tool recalculates recent questions for the current selection.")
    if "history" not in st.session_state:
        st.session_state.history=[]
    prompt=st.chat_input("Ask for one KPI, optionally by a dimension")
    if prompt:
        st.session_state.history=(st.session_state.history+[prompt])[-4:]
    for prompt in st.session_state.history:
        st.chat_message("user").text(prompt)
        with st.chat_message("assistant"):
            q=prompt.lower().replace("-"," ").strip(" ?.")
            terms={"net gmv":"Net GMV","total margin":"Total CM","total cm":"Total CM","margin":"CM / order",
                   "cm":"CM / order","repeat":"Repeat %","on time":"On time %","aov":"AOV","gmv":"GMV",
                   "orders":"Orders","refund rate":"Refund %","buyers":"Buyers","average order value":"AOV"}
            q=re.sub(r"^(show me |show |what is |how many |give me )?(the )?","",q)
            phrase,sep,group=q.partition(" by ")
            k=terms.get(phrase)
            key=group.title()
            if not k or (sep and key not in DIMENSIONS):
                st.write("Choose one metric and an optional grouping. Use the sidebar for dates and locations.")
                st.caption("Metrics · "+" · ".join(terms)+"  /  Group by "+", ".join(DIMENSIONS))
            elif key:
                table(split(d,key)[[key,k]].sort_values(k,ascending=False))
            else:
                st.write(k+"  ·  "+display(k,m[k]))

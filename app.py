from datetime import date, timedelta
from pathlib import Path
import re
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Zippto | Night Owl", layout="wide")
@st.cache_data
def data():
    return pd.read_parquet("results/dashboard.parquet")

def metrics(d):
    buyers=d.loc[d.orders>0,"buyer"].value_counts()
    return {"Orders":int(d.orders.sum()),"GMV":d.gmv.sum(),"AOV":d.gmv.mean(),
            "CM / order":d.cm.sum()/d.orders.sum(),"Repeat %":100*(buyers>=2).mean(),
            "On time %":100*d.timely.mean(),"Total CM":d.cm.sum(),"Net GMV":(d.gmv-d.refund).sum()}

def split(d,key):
    return pd.DataFrame([{key:k,**metrics(g)} for k,g in d.groupby(key,observed=True)])

def display(k,v):
    if k=="Orders": return f"{v:,}"
    if "%" in k: return f"{v:.2f}%"
    return f"₹{v:,.2f}"

def table(t):
    st.dataframe(t,hide_index=True,width="stretch",column_config={
        k:st.column_config.NumberColumn(k,format="%.2f") for k in list(t)[1:] if k!="Orders"})

d=data()
d["Group"]=d.experiment_group.map({"free_delivery":"Free","control":"Control"})
d=d.rename(columns={"city":"City","store_id":"Store","wk":"Week","band":"Band","hr":"Hour"})
with st.sidebar:
    st.title("Zippto")
    st.caption("NIGHT OWL   /   OPERATIONS")
    for k in ["City","Band","Group","Store"]:
        val=st.selectbox(k,["All",*sorted(d[k].unique())],index=2 if k=="Band" else 0)
        if val!="All": d=d[d[k]==val]
    a,b=st.slider("Launch week",1,8,(1,8))
    start=date(2026,9,28)
    st.caption(f"{start+timedelta(weeks=a-1):%d %b} – {start+timedelta(weeks=b,days=-1):%d %b %Y}  ·  IST")
    d=d[d.Week.between(a,b)]
    st.divider()
    st.caption("Night covers 00:00 to 03:59 IST. Repeat counts buyers with two or more deliveries inside the selection. Fixed cost is allocated before filtering.")
    if Path("report.pdf").exists():
        st.download_button("CFO report",Path("report.pdf").read_bytes(),"report.pdf")

st.title("Night delivery economics")
if not d.orders.sum():
    st.info("No deliveries in this selection. Choose another store or band.")
    st.stop()
m=metrics(d)
st.caption(f"{d.City.nunique()} cities  /  {d.Store.nunique()} stores  /  {', '.join(sorted(d.Band.unique()))}  /  Weeks {a}–{b}")
for col,(k,v) in zip(st.columns(3),list(m.items())[:3]):
    col.metric(k,display(k,v),border=True)
for col,(k,v) in zip(st.columns(3),list(m.items())[3:6]):
    col.metric(k,display(k,v),border=True)
st.caption(f"Total contribution   {display('CM',m['Total CM'])}     •     Net GMV   {display('GMV',m['Net GMV'])}     •     Gross AOV and GMV in INR")
overview,ask,experiment=st.tabs(["Performance","Ask the data","Experiment  ·  full cohort"])
with overview:
    metric=st.selectbox("Measure",list(m),index=3)
    l,r=st.columns(2)
    with l:
        t=split(d,"Week")
        fig=px.line(t,x="Week",y=metric,markers=True,title="Weekly trend",color_discrete_sequence=["#00786c"])
        fig.update_xaxes(dtick=1)
        fig.update_layout(height=300,margin=dict(t=48,b=12,l=12,r=12))
        st.plotly_chart(fig,width="stretch")
    with r:
        key=st.radio("Compare",["City","Hour","Group","Band"],horizontal=True)
        t=split(d,key)
        fig=px.bar(t,x=key,y=metric)
        fig.update_traces(marker_color=["#c65239" if x<0 else "#008578" for x in t[metric]])
        fig.update_layout(height=246,margin=dict(t=4,b=12,l=12,r=12))
        st.plotly_chart(fig,width="stretch")
    key=st.radio("Drill down",["Store","City","Week","Hour","Group","Band"],horizontal=True)
    t=split(d,key).sort_values(metric,ascending=False)
    table(t)
    st.download_button("Export breakdown",t.to_csv(index=False),"breakdown.csv")
with ask:
    st.caption("Local keyword chat • Uses the sidebar filters. Try “margin by store”, “repeat by week” or “on time by city”. Change filters for specific cities or groups.")
    if "history" not in st.session_state: st.session_state.history=[]
    prompt=st.chat_input("Ask for one KPI, optionally by a dimension")
    if prompt: st.session_state.history.append(prompt)
    for prompt in st.session_state.history[-4:]:
        st.chat_message("user").write(prompt)
        with st.chat_message("assistant"):
            q=prompt.lower().replace("-"," ")
            key=next((k for k in ["City","Store","Week","Band","Hour","Group"] if "by "+k.lower() in q),None)
            choices={"net gmv":"Net GMV","total margin":"Total CM","margin":"CM / order","cm":"CM / order",
                     "repeat":"Repeat %","on time":"On time %","aov":"AOV","gmv":"GMV","orders":"Orders"}
            k=next((v for phrase,v in choices.items() if phrase in q),None)
            if not k or re.search(r'\d|mumbai|gurugram|hyderabad|bengaluru|night|day|free|control|why|forecast|refund',q):
                st.write("Use the sidebar to narrow the data, then ask for a KPI such as 'orders by hour'.")
            elif key:
                table(split(d,key)[[key,k]].sort_values(k,ascending=False))
            else: st.write(k+"  ·  "+display(k,m[k]))
with experiment:
    st.subheader("Free delivery vs ₹25 fee")
    st.caption("All 42,000 assignments including non-buyers. Sidebar filters apply only to performance and chat. Differences are free minus control with 95% intervals.")
    e=pd.read_csv("results/experiment.csv")
    w=e[e.metric.str.startswith("Week")].copy()
    fig=px.line(w,x="metric",y=["free","control"],markers=True,labels={"metric":"","value":"Night orders per assignee","variable":"Arm"})
    st.plotly_chart(fig,width="stretch")
    st.dataframe(e.style.format({c:"{:.4f}" for c in list(e)[1:-1]}|{"p":"{:.3g}"}),hide_index=True,width="stretch")
    st.caption("pp = percentage points. CM per user uses equal fixed cost per assignment. Performance uses store-night allocations.")

import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Zippto Night Owl", layout="wide")
st.title("Zippto Night Owl — Midnight Delivery Analytics")
st.caption("Cleaned, delivered, non-test orders. Launch period begins 28 Sep 2026 (IST).")

@st.cache_data
def load_data():
    d = pd.read_csv("data/cleaned_delivered_orders.csv", parse_dates=["order_ts_ist"])
    r = pd.read_csv("data/cleaned_refunds.csv", parse_dates=["order_ts_ist"])
    return d, r

df, refunds = load_data()
launch = pd.Timestamp("2026-09-28")
df = df[df["order_ts_ist"] >= launch].copy()
refunds = refunds[refunds["order_ts_ist"] >= launch].copy()

st.sidebar.header("Filters")
cities = sorted(df.city.unique())
selected_cities = st.sidebar.multiselect("City", cities, default=cities)
periods = st.sidebar.multiselect("Period", ["night", "day"], default=["night", "day"])
df = df[df.city.isin(selected_cities) & df.period.isin(periods)]

n_orders = len(df)
night_share = (df.period.eq("night").mean()*100) if n_orders else 0
aov = df.gmv.mean() if n_orders else 0
on_time = (df.delivered_minutes.le(df.promised_minutes).mean()*100) if n_orders else 0
c1,c2,c3,c4 = st.columns(4)
c1.metric("Delivered orders", f"{n_orders:,}")
c2.metric("Night order share", f"{night_share:.2f}%")
c3.metric("Average GMV / order", f"₹{aov:,.2f}")
c4.metric("On-time delivery", f"{on_time:.2f}%")

st.subheader("Night vs day performance")
if not df.empty:
    p = df.groupby("period").agg(orders=("order_id","count"), avg_gmv=("gmv","mean"),
        on_time_pct=("delivered_minutes", lambda s: 100*(s <= df.loc[s.index,"promised_minutes"]).mean()),
        contribution=("variable_contribution","sum")).reset_index()
    st.dataframe(p, use_container_width=True)

left,right = st.columns(2)
with left:
    st.subheader("Orders by city and period")
    city_period = df.groupby(["city","period"]).size().reset_index(name="orders")
    st.plotly_chart(px.bar(city_period, x="city", y="orders", color="period", barmode="group"), use_container_width=True)
with right:
    st.subheader("Average order value by period")
    a = df.groupby("period", as_index=False).gmv.mean()
    st.plotly_chart(px.bar(a, x="period", y="gmv", labels={"gmv":"Average GMV (₹)"}), use_container_width=True)

st.subheader("Daily order trend")
daily = df.groupby(["order_date","period"]).size().reset_index(name="orders")
st.plotly_chart(px.line(daily, x="order_date", y="orders", color="period"), use_container_width=True)

st.subheader("Refund rate by period")
if not refunds.empty:
    rr = refunds.groupby("period").refund_amt.sum().rename("refunded_gmv").reset_index()
    gg = df.groupby("period").gmv.sum().rename("gmv").reset_index()
    rr = rr.merge(gg, on="period", how="left")
    rr["refund_rate_pct"] = 100*rr.refunded_gmv/rr.gmv
    st.dataframe(rr, use_container_width=True)
else:
    st.info("No refunds in the selected filter.")

st.caption("Contribution margin is calculated in the accompanying report and SQL. Fixed night-store costs are allocated across all enabled store-nights, including zero-order nights.")

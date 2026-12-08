from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).parent
DATA = ROOT / "data"

st.set_page_config(page_title="Cityfurnish | Business Intelligence", page_icon="📊", layout="wide", initial_sidebar_state="expanded")

# ---------- Theme ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
.stApp {background:#f5f7fb;}
.block-container {padding-top:1.35rem;padding-bottom:2.5rem;max-width:1500px;}
[data-testid="stSidebar"] {background:#101a2d;border-right:1px solid #24334d;}
[data-testid="stSidebar"] * {color:#e8eef8 !important;}

/* Keep input surfaces light with dark, readable values in the dark sidebar. */
/* Force the selected selectbox value and its input text to stay dark.
   Streamlit/BaseWeb renders these as nested generated classes, so target
   the stable data-baseweb wrapper and all text-bearing descendants. */
[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"],
[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] div,
[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] span,
[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] input {
  color: #111827 !important;
  -webkit-text-fill-color: #111827 !important;
  opacity: 1 !important;
}
[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] input {
  caret-color: #111827 !important;
}
[data-baseweb="popover"] [role="listbox"],
[data-baseweb="popover"] [role="option"],
[data-baseweb="popover"] [role="option"] * {
  color: #111827 !important;
  -webkit-text-fill-color: #111827 !important;
}

[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="select"] > div,
[data-testid="stSidebar"] [data-testid="stDateInput"] input {
  background:#ffffff !important;
  border:1px solid #cbd5e1 !important;
}
[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] *,
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="select"] *,
[data-testid="stSidebar"] [data-testid="stDateInput"] input {
  color:#172033 !important;
  -webkit-text-fill-color:#172033 !important;
}
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="tag"] {
  background:#e5e7eb !important;
}
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="tag"] * {
  color:#172033 !important;
  -webkit-text-fill-color:#172033 !important;
}
[data-testid="stSidebar"] .stButton > button {
  background:#ffffff !important;
  color:#172033 !important;
  border:1px solid #cbd5e1 !important;
  min-height:46px;
  font-weight:700 !important;
}
[data-testid="stSidebar"] .stButton > button * {
  color:#172033 !important;
}
[data-testid="stSidebar"] .stButton > button:hover {
  background:#eaf0f8 !important;
  border-color:#94a3b8 !important;
}
[data-testid="stMetric"] {background:#fff;border:1px solid #e5eaf2;border-radius:15px;padding:17px 18px;box-shadow:0 4px 14px rgba(22,34,54,.045);}
[data-testid="stMetricLabel"] {color:#667085;font-weight:600;}
[data-testid="stMetricValue"] {color:#101828;font-weight:800;}
[data-testid="stMetricDelta"] {font-size:.78rem;}
div[data-testid="stTabs"] button {font-weight:650;}
section[data-testid="stMain"] h1 {letter-spacing:-.04em;color:#101828;font-weight:800;}
section[data-testid="stMain"] h2, section[data-testid="stMain"] h3 {color:#17243a;letter-spacing:-.02em;}
div[data-testid="stVerticalBlockBorderWrapper"] {border-radius:15px;border-color:#e5eaf2;background:#fff;}
.stButton>button, .stDownloadButton>button {border-radius:9px;font-weight:650;}
.small-muted {color:#667085;font-size:.85rem;}
.kicker {color:#667085;text-transform:uppercase;letter-spacing:.12em;font-size:.72rem;font-weight:800;}
.hero {background:linear-gradient(115deg,#14243e,#1d3659);padding:24px 28px;border-radius:18px;color:white;margin-bottom:20px;}
.hero h1 {color:white !important;margin:4px 0 3px 0;font-size:2rem;}
.hero p {color:#c6d4e7;margin:0;}
.pill {display:inline-block;background:#eaf2ff;color:#28558d;padding:5px 10px;border-radius:99px;font-size:.75rem;font-weight:700;}
</style>
""", unsafe_allow_html=True)

@st.cache_data(show_spinner=False)
def load_data():
    customers = pd.read_csv(DATA / "customers.txt", parse_dates=["signup_date"])
    rentals = pd.read_csv(DATA / "rentals.txt", parse_dates=["start_date", "end_date"])
    payments = pd.read_csv(DATA / "payments.txt", parse_dates=["payment_date"])
    cohorts = pd.read_csv(DATA / "cohort_analysis.csv")
    return customers, rentals, payments, cohorts

customers, rentals, payments, cohorts = load_data()

# ---------- Sidebar filters ----------
def reset_filters():
    for key in ("filter_channels", "filter_cities", "filter_categories", "date_preset", "custom_date_range"):
        st.session_state.pop(key, None)

with st.sidebar:
    st.markdown("<div style='font-size:1.35rem;font-weight:800;letter-spacing:-.04em'>CITYFURNISH</div><div style='font-size:.72rem;color:#9fb1cc !important;letter-spacing:.16em;font-weight:700'>ANALYTICS STUDIO</div>", unsafe_allow_html=True)
    st.divider()
    st.markdown("### Explore the data")
    all_channels = sorted(customers.channel.dropna().unique().tolist())
    all_cities = sorted(customers.city.dropna().unique().tolist())
    all_categories = sorted(rentals.product_category.dropna().unique().tolist())
    selected_channels = st.multiselect("Acquisition channel", all_channels, default=all_channels, key="filter_channels")
    selected_cities = st.multiselect("Customer city", all_cities, default=all_cities, key="filter_cities")
    selected_categories = st.multiselect("Product category", all_categories, default=all_categories, key="filter_categories")
    min_date = rentals.start_date.min().date()
    max_date = rentals.start_date.max().date()
    preset = st.selectbox("Date range", ["All time", "Last 30 days", "Last 90 days", "Custom"], index=0, key="date_preset")
    if preset == "Custom":
        chosen_dates = st.date_input("Rental start dates", value=(min_date, max_date), min_value=min_date, max_value=max_date, key="custom_date_range")
        if isinstance(chosen_dates, tuple) and len(chosen_dates) == 2:
            date_start, date_end = pd.Timestamp(chosen_dates[0]), pd.Timestamp(chosen_dates[1])
        else:
            date_start, date_end = pd.Timestamp(min_date), pd.Timestamp(max_date)
    elif preset == "Last 30 days":
        date_end = pd.Timestamp(max_date); date_start = max(pd.Timestamp(min_date), date_end - pd.Timedelta(days=30))
    elif preset == "Last 90 days":
        date_end = pd.Timestamp(max_date); date_start = max(pd.Timestamp(min_date), date_end - pd.Timedelta(days=90))
    else:
        date_start, date_end = pd.Timestamp(min_date), pd.Timestamp(max_date)
    st.divider()
    st.button("↺ Reset all filters", use_container_width=True, on_click=reset_filters)
    st.caption("Filters apply to rental, payment and customer views. Cohort analysis is retained at its verified full-dataset level.")

# ---------- Filtered data model ----------
customer_scope = customers[customers.channel.isin(selected_channels) & customers.city.isin(selected_cities)].copy()
rental_scope = rentals.merge(customers[["customer_id", "city", "channel"]], on="customer_id", how="left")
rental_scope = rental_scope[
    rental_scope.channel.isin(selected_channels)
    & rental_scope.city.isin(selected_cities)
    & rental_scope.product_category.isin(selected_categories)
    & rental_scope.start_date.between(date_start, date_end)
].copy()
filtered_ids = set(rental_scope.rental_id)
payment_scope = payments[payments.rental_id.isin(filtered_ids)].merge(
    rental_scope[["rental_id", "customer_id", "start_date", "end_date"]], on="rental_id", how="left"
).merge(customers[["customer_id", "city", "channel"]], on="customer_id", how="left")
successful = payment_scope[payment_scope.status.eq("success")].copy()
closed = rental_scope[rental_scope.status.eq("closed") & rental_scope.end_date.notna()].copy()
closed["duration_days"] = (closed.end_date - closed.start_date).dt.days
revenue = successful.amount.sum()
success_rate = (len(successful) / len(payment_scope) * 100) if len(payment_scope) else 0

# ---------- Header ----------
st.markdown("""
<div class="hero">
  <div class="kicker" style="color:#a9bfdc">SYNTHETIC DATASET · UPDATED THROUGH 15 NOV 2026</div>
  <h1>Business performance overview</h1>
  <p>Explore rentals, collections, acquisition channels and operational data quality.</p>
</div>
""", unsafe_allow_html=True)

# ---------- KPIs ----------
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Customers", f"{customer_scope.customer_id.nunique():,}", help="Distinct customers in the selected acquisition channels and cities.")
k2.metric("Rentals", f"{len(rental_scope):,}", help="Rental records matching all active filters.")
k3.metric("Successful collections", f"₹{revenue:,.0f}", help="Sum of successful payment attempts by payment date for filtered rentals.")
k4.metric("Payment success rate", f"{success_rate:.2f}%", help="Successful payment attempts divided by all payment attempts for filtered rentals.")
k5.metric("Closed rentals", f"{len(closed):,}", help="Filtered rentals marked closed with a recorded end date.")

if rental_scope.empty:
    st.warning("No rentals match the selected filters. Change or reset the filters to see dashboard results.")

# ---------- Insight strip ----------
with st.container(border=True):
    st.markdown("<div class='kicker'>Quick read</div>", unsafe_allow_html=True)
    if not rental_scope.empty:
        top_category = rental_scope.product_category.value_counts().index[0]
        top_city = rental_scope.city.value_counts().index[0]
        avg_duration = closed.duration_days.mean() if not closed.empty else float("nan")
        best_channel = payment_scope.groupby("channel").status.apply(lambda s: (s.eq("success").mean() * 100)).sort_values(ascending=False) if not payment_scope.empty else pd.Series(dtype=float)
        best_text = f"{best_channel.index[0]} has the highest observed payment success rate ({best_channel.iloc[0]:.1f}%)." if not best_channel.empty else "There are no payment attempts in this filter selection."
        st.write(f"**{top_category}** is the most common rental category in this selection, and **{top_city}** contributes the most rentals. " + (f"Average closed-rental duration is **{avg_duration:.1f} days**. " if pd.notna(avg_duration) else "No closed rentals are available to calculate duration. ") + best_text)
    else:
        st.write("Select at least one matching rental to generate insights.")

# ---------- Tabs ----------
overview_tab, rentals_tab, customers_tab, payments_tab, quality_tab = st.tabs(["Overview", "Rentals", "Customers & cohorts", "Payments", "Data quality"])

with overview_tab:
    left, right = st.columns(2)
    monthly_rentals = rental_scope.assign(month=rental_scope.start_date.dt.to_period("M").astype(str)).groupby("month").rental_id.nunique().rename("New rentals")
    monthly_collections = successful.assign(month=successful.payment_date.dt.to_period("M").astype(str)).groupby("month").amount.sum().rename("Successful collections")
    monthly = pd.concat([monthly_rentals, monthly_collections], axis=1).fillna(0).reset_index().rename(columns={"index": "Month"})
    with left:
        st.subheader("New rentals by month")
        fig = px.bar(monthly, x="month", y="New rentals", text_auto=True, color_discrete_sequence=["#f59e0b"])
        fig.update_layout(margin=dict(l=5,r=5,t=15,b=5),plot_bgcolor="white",paper_bgcolor="white",xaxis_title=None,yaxis_title="Rentals")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        st.subheader("Successful collections by payment month")
        fig = px.area(monthly, x="month", y="Successful collections", markers=True, color_discrete_sequence=["#2563eb"])
        fig.update_traces(line=dict(width=3),fillcolor="rgba(37,99,235,.12)")
        fig.update_layout(margin=dict(l=5,r=5,t=15,b=5),plot_bgcolor="white",paper_bgcolor="white",xaxis_title=None,yaxis_title="Amount (₹)")
        st.plotly_chart(fig, use_container_width=True)
    st.caption("Collections are grouped by payment date and include successful payments only. They are not rental billing-month revenue.")
    st.download_button("Download monthly summary CSV", monthly.to_csv(index=False).encode("utf-8"), "cityfurnish_monthly_summary.csv", "text/csv")

with rentals_tab:
    a, b = st.columns(2)
    with a:
        st.subheader("Rentals by product category")
        cat = rental_scope.groupby("product_category").size().reset_index(name="Rentals").sort_values("Rentals", ascending=False)
        fig = px.bar(cat, x="product_category", y="Rentals", color="product_category", text_auto=True)
        fig.update_layout(showlegend=False,margin=dict(l=5,r=5,t=15,b=5),plot_bgcolor="white",paper_bgcolor="white",xaxis_title=None)
        st.plotly_chart(fig,use_container_width=True)
    with b:
        st.subheader("Rental status mix")
        if not rental_scope.empty:
            fig = px.pie(rental_scope, names="status", hole=.62, color_discrete_sequence=["#2563eb","#f59e0b","#94a3b8"])
            fig.update_layout(margin=dict(l=5,r=5,t=15,b=5),paper_bgcolor="white",legend_title=None)
            st.plotly_chart(fig,use_container_width=True)
        else: st.info("No rental status data for these filters.")
    avg = closed.duration_days.mean() if not closed.empty else None
    st.metric("Average closed-rental duration", f"{avg:.1f} days" if avg is not None else "—", help="End date minus start date for closed rentals only.")
    st.subheader("Rental records")
    search = st.text_input("Search rental ID, city, channel or category", key="rental_search")
    view = rental_scope[["rental_id","customer_id","city","channel","product_category","start_date","end_date","monthly_rent","status"]].copy()
    if search:
        mask = view.astype(str).apply(lambda col: col.str.contains(search, case=False, na=False)).any(axis=1)
        view = view[mask]
    st.dataframe(view, use_container_width=True, hide_index=True)
    st.download_button("Export filtered rentals", view.to_csv(index=False).encode("utf-8"), "cityfurnish_filtered_rentals.csv", "text/csv")

with customers_tab:
    st.subheader("Customer acquisition by channel")
    channel_counts = customer_scope.groupby("channel").customer_id.nunique().reset_index(name="Customers").sort_values("Customers",ascending=False)
    fig = px.bar(channel_counts,x="channel",y="Customers",color="channel",text_auto=True)
    fig.update_layout(showlegend=False,margin=dict(l=5,r=5,t=15,b=5),plot_bgcolor="white",paper_bgcolor="white",xaxis_title=None)
    st.plotly_chart(fig,use_container_width=True)
    st.subheader("Signup cohorts — all rentals closed within 3 months")
    fig = px.bar(cohorts,x="cohort_month",y="percentage_closed_all_rentals",text="percentage_closed_all_rentals",labels={"cohort_month":"Signup month","percentage_closed_all_rentals":"Customers (%)"},color_discrete_sequence=["#0f766e"])
    fig.update_traces(texttemplate="%{text:.1f}%",textposition="outside")
    fig.update_layout(margin=dict(l=5,r=5,t=15,b=5),plot_bgcolor="white",paper_bgcolor="white",yaxis_title="Customers (%)",xaxis_title=None)
    st.plotly_chart(fig,use_container_width=True)
    st.caption("Cohort results are the verified full-dataset assignment analysis and do not change with sidebar filters. August–September cohorts need caution because the dataset ends on 15 Nov 2026.")
    st.dataframe(cohorts,use_container_width=True,hide_index=True)
    st.download_button("Download cohort analysis CSV",cohorts.to_csv(index=False).encode("utf-8"),"cityfurnish_cohort_analysis.csv","text/csv")

with payments_tab:
    a,b=st.columns(2)
    with a:
        st.subheader("Payment attempt outcomes")
        if not payment_scope.empty:
            fig=px.pie(payment_scope,names="status",hole=.62,color_discrete_sequence=["#16a34a","#ef4444","#f59e0b"])
            fig.update_layout(margin=dict(l=5,r=5,t=15,b=5),paper_bgcolor="white",legend_title=None)
            st.plotly_chart(fig,use_container_width=True)
        else: st.info("No payment attempts for these filters.")
    with b:
        st.subheader("Payment success rate by channel")
        by_channel=payment_scope.groupby("channel").agg(Attempts=("payment_id","count"),Successful=("status",lambda s:s.eq("success").sum())).reset_index()
        if not by_channel.empty:
            by_channel["Success rate %"]=(100*by_channel.Successful/by_channel.Attempts).round(2)
            fig=px.bar(by_channel,x="channel",y="Success rate %",color="channel",text_auto=".1f")
            fig.update_layout(showlegend=False,margin=dict(l=5,r=5,t=15,b=5),plot_bgcolor="white",paper_bgcolor="white",xaxis_title=None)
            st.plotly_chart(fig,use_container_width=True)
        else: st.info("No payment attempts for these filters.")
    st.subheader("Payment records")
    payment_view=payment_scope[["payment_id","rental_id","payment_date","amount","status","channel","city"]].copy()
    pay_search=st.text_input("Search payment ID, rental ID, status or channel",key="payment_search")
    if pay_search:
        mask=payment_view.astype(str).apply(lambda col:col.str.contains(pay_search,case=False,na=False)).any(axis=1)
        payment_view=payment_view[mask]
    st.dataframe(payment_view,use_container_width=True,hide_index=True)
    st.download_button("Export filtered payments",payment_view.to_csv(index=False).encode("utf-8"),"cityfurnish_filtered_payments.csv","text/csv")

with quality_tab:
    # Quality checks intentionally run on the complete source data, not on the filtered subset.
    pay_full=payments.merge(rentals[["rental_id","end_date"]],on="rental_id",how="left")
    late=pay_full[pay_full.end_date.notna() & (pay_full.payment_date > pay_full.end_date)].copy()
    late_success=late[late.status.eq("success")]
    q1,q2,q3=st.columns(3)
    q1.metric("Payments after rental end",f"{len(late):,}")
    q2.metric("Rentals affected",f"{late.rental_id.nunique():,}")
    q3.metric("Successful late collections",f"₹{late_success.amount.sum():,.0f}")
    st.warning("Payments dated after a rental end date are investigation flags. They may reflect billing timing, extensions or data issues; the dataset alone does not establish the cause.")
    checks=pd.DataFrame({"Check":["Duplicate customer IDs","Duplicate rental IDs","Duplicate payment IDs","Rentals with unknown customer","Payments with unknown rental","Payments after rental end","Null customer IDs","Null rental IDs","Null payment IDs","Negative payment amounts"],"Rows":[customers.customer_id.duplicated().sum(),rentals.rental_id.duplicated().sum(),payments.payment_id.duplicated().sum(),(~rentals.customer_id.isin(customers.customer_id)).sum(),(~payments.rental_id.isin(rentals.rental_id)).sum(),len(late),customers.customer_id.isna().sum(),rentals.rental_id.isna().sum(),payments.payment_id.isna().sum(),(payments.amount<0).sum()]})
    st.dataframe(checks,use_container_width=True,hide_index=True)
    st.subheader("Late payment records")
    st.dataframe(late[["payment_id","rental_id","payment_date","end_date","amount","status"]],use_container_width=True,hide_index=True)
    st.caption("Data-quality checks above always cover the full source dataset, independent of sidebar filters.")

st.divider()
st.markdown("<div class='small-muted'>Built from the supplied synthetic customers, rentals and payments records. All values describe this assignment dataset, not actual Cityfurnish operations.</div>",unsafe_allow_html=True)
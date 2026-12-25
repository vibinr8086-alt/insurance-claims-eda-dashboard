from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


PROJECT = Path(__file__).resolve().parents[1]
DATA = PROJECT / "data" / "processed" / "insurance_cleaned.csv"

st.set_page_config(page_title="Insurance Claims Overview", page_icon="📊", layout="wide")
st.title("Insurance Claims Overview")
st.caption("Focused EDA of recorded claim status, dates, and amounts")

@st.cache_data
def load_data(uploaded_bytes=None):
    if uploaded_bytes is not None:
        from io import BytesIO
        data = pd.read_csv(BytesIO(uploaded_bytes), parse_dates=["PolicyStartDate", "PolicyEndDate", "ClaimDate"])
    else:
        data = pd.read_csv(DATA, parse_dates=["PolicyStartDate", "PolicyEndDate", "ClaimDate"])
    return data

if DATA.exists():
    df = load_data()
else:
    st.info("The source dataset is not included in this public portfolio repository. Upload the cleaned CSV to explore the dashboard.")
    uploaded = st.file_uploader("Upload insurance_cleaned.csv", type=["csv"])
    if uploaded is None:
        st.stop()
    df = load_data(uploaded.getvalue())

st.sidebar.header("Filters")
policy_types = st.sidebar.multiselect("Policy type", sorted(df["PolicyType"].dropna().unique()), default=sorted(df["PolicyType"].dropna().unique()))
genders = st.sidebar.multiselect("Gender", sorted(df["Gender"].dropna().unique()), default=sorted(df["Gender"].dropna().unique()))
statuses = st.sidebar.multiselect("Recorded status", sorted(df["ClaimStatus"].dropna().unique()), default=sorted(df["ClaimStatus"].dropna().unique()))
age_min, age_max = int(df["Age"].min()), int(df["Age"].max())
age_range = st.sidebar.slider("Customer age", age_min, age_max, (age_min, age_max))

view = df[
    df["PolicyType"].isin(policy_types)
    & df["Gender"].isin(genders)
    & df["ClaimStatus"].isin(statuses)
    & df["Age"].between(age_range[0], age_range[1])
].copy()

if view.empty:
    st.warning("No rows match these filters. Widen the filters to see results.")
    st.stop()

positive = view.loc[view["ClaimAmount"] > 0]
rejected_share = view["ClaimStatus"].eq("Rejected").mean() * 100
missing_date_share = view["ClaimDate"].isna().mean() * 100
median_positive = positive["ClaimAmount"].median() if not positive.empty else 0

k1, k2, k3, k4 = st.columns(4)
k1.metric("Filtered records", f"{len(view):,}")
k2.metric("Rows marked Rejected", f"{rejected_share:.1f}%", help="Share of filtered rows with the recorded status Rejected; not a validated claim denial rate.")
k3.metric("Missing claim date", f"{missing_date_share:.1f}%")
k4.metric("Median positive amount", f"{median_positive:,.2f}", help="Median among filtered rows with ClaimAmount greater than zero. Currency/unit was not supplied.")

st.warning(
    "**Interpretation note:** In the full file, every Rejected row has a missing claim date and a zero claim amount. "
    "Confirm what Rejected and ClaimNumber mean before reading this as a claim denial rate."
)

left, right = st.columns(2)
with left:
    status_order = [s for s in ["Rejected", "Pending", "Settled"] if s in view["ClaimStatus"].unique()]
    status_counts = view["ClaimStatus"].value_counts().reindex(status_order, fill_value=0).rename_axis("ClaimStatus").reset_index(name="Records")
    fig = px.bar(status_counts, x="ClaimStatus", y="Records", color="ClaimStatus", text="Records",
                 category_orders={"ClaimStatus": status_order}, title="Recorded claim status mix",
                 color_discrete_map={"Rejected":"#466A8A", "Pending":"#E9A23B", "Settled":"#2C9A83"})
    fig.update_layout(showlegend=False, margin=dict(t=55,b=10,l=10,r=10), height=340)
    st.plotly_chart(fig, width="stretch")

with right:
    date_view = view.assign(ClaimDateAvailability=view["ClaimDate"].isna().map({True:"Missing date", False:"Date recorded"}))
    date_counts = date_view.groupby(["ClaimStatus", "ClaimDateAvailability"]).size().reset_index(name="Records")
    fig = px.bar(date_counts, x="ClaimStatus", y="Records", color="ClaimDateAvailability", barmode="stack",
                 category_orders={"ClaimStatus":status_order}, title="Claim date availability by status",
                 color_discrete_map={"Missing date":"#8D99AE", "Date recorded":"#2C9A83"})
    fig.update_layout(margin=dict(t=55,b=10,l=10,r=10), height=340, legend_title_text="Claim date")
    st.plotly_chart(fig, width="stretch")

left, right = st.columns(2)
with left:
    amount_view = view.loc[view["ClaimAmount"] > 0].copy()
    if amount_view.empty:
        st.info("No positive claim amounts match the current filters.")
    else:
        fig = px.box(amount_view, x="ClaimStatus", y="ClaimAmount", points="outliers",
                     category_orders={"ClaimStatus":status_order}, title="Positive claim amount by status",
                     labels={"ClaimAmount":"Amount (unit not supplied)", "ClaimStatus":"Recorded status"},
                     color="ClaimStatus", color_discrete_map={"Pending":"#E9A23B", "Settled":"#2C9A83", "Rejected":"#466A8A"})
        fig.update_layout(showlegend=False, margin=dict(t=55,b=10,l=10,r=10), height=340)
        st.plotly_chart(fig, width="stretch")
with right:
    if positive.empty:
        st.info("No positive claim amounts match the current filters.")
    else:
        fig = px.histogram(positive, x="ClaimAmount", nbins=30, color="ClaimStatus", marginal="box",
                           title="Distribution of positive claim amounts",
                           labels={"ClaimAmount":"Amount (unit not supplied)", "count":"Records"},
                           color_discrete_map={"Pending":"#E9A23B", "Settled":"#2C9A83", "Rejected":"#466A8A"})
        fig.update_layout(barmode="overlay", margin=dict(t=55,b=10,l=10,r=10), height=340)
        fig.update_traces(opacity=0.72)
        st.plotly_chart(fig, width="stretch")

st.subheader("Status summary for current filters")
summary = view.groupby("ClaimStatus").agg(
    Records=("PolicyNumber", "size"),
    Share_percent=("PolicyNumber", lambda s: len(s) / len(view) * 100),
    Missing_claim_dates=("ClaimDate", lambda s: int(s.isna().sum())),
    Zero_amount_rows=("ClaimAmount", lambda s: int(s.eq(0).sum())),
    Median_amount_all=("ClaimAmount", "median"),
).reindex(status_order).reset_index()
st.dataframe(summary, hide_index=True, width="stretch", column_config={
    "Share_percent": st.column_config.NumberColumn("Share of filtered rows (%)", format="%.1f"),
    "Median_amount_all": st.column_config.NumberColumn("Median amount (all rows)", format="%.2f"),
})

with st.expander("Metric definitions and limitations"):
    st.markdown("""
    - **Filtered records:** rows remaining after policy type, gender, status, and age filters.
    - **Rows marked Rejected:** rejected rows divided by filtered rows. This is a dataset status share, not a verified operational rejection rate.
    - **Missing claim date:** filtered rows with no recorded ClaimDate divided by filtered rows.
    - **Median positive amount:** median ClaimAmount among filtered rows with amount above zero; unit/currency is unknown.
    - The current source does not confirm the business grain, claim status definitions, ClaimNumber semantics, amount basis, or provenance.
    """)

st.caption("Source: InsuranceData.txt | 10,000 deduplicated rows | Descriptive analysis only")

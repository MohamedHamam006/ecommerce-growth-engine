import numpy as np  # Numerical operations
import pandas as pd  # CSV table management
import plotly.express as px  # Interactive charts
import streamlit as st  # Web app framework
from scipy.stats import chi2_contingency  # Chi-Square test
from statsmodels.stats.proportion import confint_proportions_2indep, proportions_ztest  # Z-test and 95% CI

# Configure web page layout
st.set_page_config(page_title="E-Commerce Growth Engine", layout="wide")  # Tab title and full width

st.title("E-Commerce Product Growth, A/B Testing & Retention Engine")  # Main header
st.caption("End-to-end portfolio: Statistical Inference, Cohort Retention & RFM Segmentation")  # Subtitle


@st.cache_data  # Cache CSVs to avoid reloading on every click
def load_data():  # Load the 3 cleaned datasets from the data/processed folder
    ab = pd.read_csv("data/processed/ab_data_clean.csv")  # A/B test data
    retail = pd.read_csv("data/processed/retail_clean.csv")  # Cleaned transactions
    rfm = pd.read_csv("data/processed/rfm_segments.csv")  # RFM segments
    retail["InvoiceDate"] = pd.to_datetime(retail["InvoiceDate"])  # Convert transaction dates
    return ab, retail, rfm  # Return the three tables


ab_df, retail_df, rfm_df = load_data()  # Execute loading

# Create the 3 main navigation tabs
tab1, tab2, tab3 = st.tabs(["1. A/B Testing", "2. Cohort Retention", "3. RFM Segmentation"])  # Three modules

with tab1:  # Tab Module 1: A/B Test
    st.subheader("A/B Test Analysis (Control vs Treatment)")  # Section title
    summary = ab_df.groupby("group")["converted"].agg(["count", "sum", "mean"])  # Aggregate by group
    n_ctrl, c_ctrl = int(summary.loc["control", "count"]), int(summary.loc["control", "sum"])  # Control data
    n_treat, c_treat = int(summary.loc["treatment", "count"]), int(summary.loc["treatment", "sum"])  # Treatment data

    z_stat, p_val_z = proportions_ztest([c_treat, c_ctrl], [n_treat, n_ctrl])  # Two-proportion Z-test
    ct = pd.crosstab(ab_df["group"], ab_df["converted"])  # Contingency table
    chi2_stat, p_val_chi2, _, _ = chi2_contingency(ct)  # Chi-Square test
    diff = (c_treat / n_treat) - (c_ctrl / n_ctrl)  # Conversion rate difference
    ci_low, ci_high = confint_proportions_2indep(c_treat, n_treat, c_ctrl, n_ctrl, compare="diff")  # 95% CI

    col1, col2, col3, col4 = st.columns(4)  # 4 KPIs side by side
    col1.metric("CR Control", f"{c_ctrl / n_ctrl:.2%}")  # Control conversion rate
    col2.metric("CR Treatment", f"{c_treat / n_treat:.2%}", f"{diff:+.2%}")  # Treatment conversion rate + delta
    col3.metric("Z-test p-value", f"{p_val_z:.4f}")  # Z-test p-value
    col4.metric("Chi-Square p-value", f"{p_val_chi2:.4f}")  # Chi-Square p-value

    st.info(f"95% CI Difference (Treatment - Control): [{ci_low:+.2%}, {ci_high:+.2%}]")  # Show 95% CI
    decision = "NO-GO for roll-out" if p_val_z >= 0.05 else "GO for roll-out"  # Decision rule alpha=0.05
    st.warning(f"Recommended decision: **{decision}** (threshold α = 0.05).")  # Decision box

with tab2:  # Tab Module 2: Cohort Retention
    st.subheader("Cohort Retention Heatmap")  # Section title
    retail_df["OrderMonth"] = retail_df["InvoiceDate"].dt.to_period("M").dt.to_timestamp()  # Order month
    retail_df["CohortMonth"] = retail_df.groupby("Customer ID")["OrderMonth"].transform("min")  # Customer cohort
    retail_df["CohortIndex"] = (  # Months elapsed since first order
        (retail_df["OrderMonth"].dt.year - retail_df["CohortMonth"].dt.year) * 12
        + (retail_df["OrderMonth"].dt.month - retail_df["CohortMonth"].dt.month)
    )
    max_idx = st.slider("Months to display", min_value=3, max_value=18, value=12)  # Month filter
    cohort_counts = (  # Unique customers matrix
        retail_df[retail_df["CohortIndex"] <= max_idx]
        .groupby(["CohortMonth", "CohortIndex"])["Customer ID"]
        .nunique()
        .unstack()
    )
    retention = cohort_counts.divide(cohort_counts.iloc[:, 0], axis=0) * 100  # Retention percentage
    retention.index = retention.index.strftime("%Y-%m")  # Format cohort labels
    fig_ret = px.imshow(retention, text_auto=".1f", aspect="auto", color_continuous_scale="Blues")  # Heatmap
    st.plotly_chart(fig_ret, use_container_width=True)  # Render in Streamlit

with tab3:  # Tab Module 3: RFM Segmentation
    st.subheader("RFM Segmentation & CRM Actions")  # Section title
    segments = sorted(rfm_df["Segment"].unique())  # List of available segments
    selected = st.multiselect("Filter segments", options=segments, default=segments)  # Multi-select filter
    filtered = rfm_df[rfm_df["Segment"].isin(selected)]  # Apply filter

    actions = {  # Suggested actions per segment
        "Champions": "VIP early access, referral program, no unnecessary discounts.",
        "Loyal Customers": "Upsell/cross-sell and loyalty points program.",
        "At Risk": "Time-limited win-back campaign.",
        "Promising / New": "Post-purchase onboarding and 2nd-order incentive.",
        "Hibernating / Lost": "Low-cost outreach or pause frequent CRM emails.",
    }
    summary_rfm = (  # Summary by segment
        filtered.groupby("Segment")
        .agg(Customers=("Customer ID", "count"), Avg_Recency=("Recency", "mean"), Avg_Monetary=("Monetary", "mean"))
        .round(2)
        .reset_index()
    )
    summary_rfm["Marketing_Action"] = summary_rfm["Segment"].map(actions)  # Map CRM action
    st.dataframe(summary_rfm, use_container_width=True)  # Interactive table

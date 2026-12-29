from pathlib import Path

import pandas as pd
import streamlit as st
import altair as alt

# ============================================================
# Telecom Financial Health & Risk Scorecard
# ============================================================

st.set_page_config(
    page_title="Telecom Financial Risk Scorecard",
    page_icon="📊",
    layout="wide",
)


# ------------------------------------------------------------
# 1. Title
# ------------------------------------------------------------

st.title("Telecom Financial Health & Risk Scorecard")

st.markdown(
    """
    **South African Telecom Financial Risk Analysis**

    A financial-health scorecard assessing revenue, profitability,
    EBITDA margin and subscriber-value risk.
    """
)

# ------------------------------------------------------------
# 3. Load Financial + Risk Data (built by python/scoring.py)
# ------------------------------------------------------------

DATA = Path(__file__).resolve().parents[1] / "data"
df = pd.read_csv(DATA / "telecom_analytical.csv")


# ------------------------------------------------------------
# 4. Sidebar Controls
# ------------------------------------------------------------

st.sidebar.header("Dashboard Controls")

companies = sorted(df["company"].unique())

selected_company = st.sidebar.selectbox("Company", companies)

company_df = df[df["company"] == selected_company].copy()

min_year = int(company_df["fiscal_year"].min())
max_year = int(company_df["fiscal_year"].max())

selected_years = st.sidebar.slider(
    "Year range",
    min_value=min_year,
    max_value=max_year,
    value=(min_year, max_year),
)

filtered_df = company_df[
    (company_df["fiscal_year"] >= selected_years[0])
    & (company_df["fiscal_year"] <= selected_years[1])
].copy()


# ------------------------------------------------------------
# 5. Current Risk Assessment
# ------------------------------------------------------------

latest = filtered_df.iloc[-1]

current_score = int(latest["total_risk_score"])
current_category = latest["risk_category"]
current_year = int(latest["fiscal_year"])


# ------------------------------------------------------------
# 6. Trend Arrow
# ------------------------------------------------------------

if len(filtered_df) >= 2 and (filtered_df.tail(2)["signals_tested"] == 4).all():

    previous_score = int(filtered_df.iloc[-2]["total_risk_score"])

    score_change = current_score - previous_score

    if score_change > 0:
        trend_arrow = "↑"
        trend_text = "Risk increasing"

    elif score_change < 0:
        trend_arrow = "↓"
        trend_text = "Risk decreasing"

    else:
        trend_arrow = "→"
        trend_text = "Risk unchanged"

else:

    trend_arrow = "→"
    trend_text = "Insufficient history"


# ------------------------------------------------------------
# 7. Company Header
# ------------------------------------------------------------

st.header(f"{selected_company} Risk Assessment")

st.caption(f"Latest assessment year: {current_year}")


# ------------------------------------------------------------
# 8. Main KPI Cards
# ------------------------------------------------------------

col1, col2, col3 = st.columns(3)

with col1:

    shown = str(current_score)
    if latest["max_possible_score"] > current_score:
        shown = f"at least {current_score}"
    st.metric("Current Risk Score", shown)

with col2:

    st.metric("Risk Category", current_category)

with col3:

    st.metric("Risk Trend", f"{trend_arrow} {trend_text}")


# ------------------------------------------------------------
# 9. Risk Score Trend
# ------------------------------------------------------------

st.subheader("Risk Score Trend")

trend_data = filtered_df[["fiscal_year", "total_risk_score"]].copy()
# Years with untested signals are left as gaps rather than plotted as low scores.
trend_data["total_risk_score"] = trend_data["total_risk_score"].where(
    filtered_df["signals_tested"] == 4
)
trend_data["fiscal_year"] = trend_data["fiscal_year"].astype(int).astype(str)

# Create an Altair line chart with forced horizontal labels (labelAngle=0)
chart = (
    alt.Chart(trend_data)
    .mark_line(point=True, color="#FF4B4B")
    .encode(
        x=alt.X(
            "fiscal_year:O",
            title="Fiscal Year",
            axis=alt.Axis(labelAngle=0),  # Forces labels to remain horizontal
        ),
        y=alt.Y(
            "total_risk_score:Q",
            title="Total Risk Score",
            scale=alt.Scale(zero=True),
        ),
        tooltip=["fiscal_year", "total_risk_score"],
    )
    .properties(height=350)
)

st.altair_chart(chart, width="stretch")
st.caption("Years with missing data are not plotted.")


# ------------------------------------------------------------
# 10. Top 3 Contributing Factors
# ------------------------------------------------------------

st.subheader("Top Contributing Risk Factors")

risk_factors = {
    "Revenue decline": latest["revenue_risk"],
    "Negative net profit": latest["profit_risk"],
    "EBITDA margin decline": latest["margin_risk"],
    "Subscriber value decline": latest["subscriber_value_risk"],
}

active = {name: int(p) for name, p in risk_factors.items() if pd.notna(p) and p > 0}
untested = [name for name, p in risk_factors.items() if pd.isna(p)]

for name, points in sorted(active.items(), key=lambda x: x[1], reverse=True):
    st.write(f"**{name}**: {points} risk point" + ("s" if points != 1 else ""))

if untested:
    st.warning("Not testable (data missing): " + ", ".join(untested))
elif not active:
    st.success("No risk factors are currently contributing to the score.")


# ------------------------------------------------------------
# 11. Analyst Note (built from the computed values)
# ------------------------------------------------------------

complete = company_df[company_df["signals_tested"] == 4]
high_years = company_df.loc[company_df["risk_category"] == "High Risk", "fiscal_year"]

note = f"{selected_company}: all four signals can be tested in {len(complete)} of {len(company_df)} years."
if len(complete) >= 5:
    note += f" Average score in those years: {complete['total_risk_score'].mean():.2f} out of 5."
else:
    note += " This is too little to rank against the other companies."
if len(high_years):
    note += " High Risk years: " + ", ".join(str(int(y)) for y in high_years) + "."
note += (
    " The subscriber signal uses total revenue divided by subscribers, which is not true ARPU "
    "and may not be comparable between companies. Debt and liquidity are not measured."
)

st.subheader("Analyst Note")
st.info(note)


# ------------------------------------------------------------
# 12. Financial Metrics
# ------------------------------------------------------------

st.subheader("Financial Performance")

metrics = filtered_df[
    [
        "fiscal_year",
        "revenue_zar_m",
        "ebitda_zar_m",
        "net_profit_loss_zar_m",
    ]
].copy()

metrics["ebitda_margin_pct"] = (
    metrics["ebitda_zar_m"] / metrics["revenue_zar_m"]
) * 100

metrics["ebitda_margin_pct"] = metrics["ebitda_margin_pct"].round(2)

metrics.columns = [
    "Year",
    "Revenue (ZAR m)",
    "EBITDA (ZAR m)",
    "Net Profit/Loss (ZAR m)",
    "EBITDA Margin (%)",
]

metrics["Year"] = metrics["Year"].astype(int).astype(str)

st.dataframe(metrics, width="stretch", hide_index=True)


# ------------------------------------------------------------
# 13. Methodology
# ------------------------------------------------------------

with st.expander("Risk Score Methodology"):

    st.write(
        """
        The composite risk score combines four financial warning signals:

        • Revenue decline = 1 point

        • Negative net profit = 2 points

        • EBITDA margin decline = 1 point

        • Subscriber-value decline = 1 point

        Score classification:

        0-1 = Low Risk

        2-3 = Medium Risk

        4+ = High Risk

        A signal with missing data is not tested. If the missing points
        could change the category, the year shows Insufficient data.
        """
    )


# ------------------------------------------------------------
# 14. Footer
# ------------------------------------------------------------

st.caption(
    "Telecom Financial Health & Risk Scorecard"
)
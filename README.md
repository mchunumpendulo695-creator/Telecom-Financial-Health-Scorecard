# 📊 Telecom Financial Health & Risk Scorecard

An analytical financial risk framework built to evaluate, score, and visualize the financial health and operational risk of major telecom operators in South Africa using **SQL**, **Python**, **Matplotlib**, and **Streamlit**.

---

## 📌 Executive Summary & Core Objective

Telecom companies often maintain stable headline revenue while underlying profitability, operational efficiency, and unit economics deteriorate. Relying on single metrics can mask fundamental financial distress. 

This project addresses a practical business question:
> **"Which telecom company is financially at risk, and what specific factors are driving that risk?"**

By combining rule-based scoring in Python, backtested financial indicators in Python, clear visual analytics, and an interactive Streamlit application, this project models risk across four major South African telecommunications providers.

---

## 🏢 Companies Analysed

| Company | Analysis Period | Scope / Key Focus |
| :--- | :---: | :--- |
| **MTN Group** | 2015–2025 | Large scale, FX exposure (e.g., Naira devaluation), operational shocks. |
| **Vodacom Group** | 2015–2025 | Consistent market leader, margin stability, strategic expansion. |
| **Telkom SA** | 2015–2025 | Legacy transition pressure, recurring high-risk operational periods. |
| **Cell C Holdings**| 2015–2025 | Capital restructuring, operating performance vs. balance sheet debt. |

---

## 📐 Risk Methodology

The core risk engine evaluates financial warning flags on a year-over-year ($YoY$) basis. A composite financial risk score is calculated using four specific warning signals:

### 1. Risk Signal Criteria
1. **Revenue Risk ($+1\text{ pt}$):** Assigned when $YoY$ revenue growth is negative ($Revenue_t < Revenue_{t-1}$).
2. **Profit Risk ($+2\text{ pts}$):** Assigned when net profit/loss is negative ($\text{Net Profit}_t < 0$). *Weighted higher due to financial severity.*
3. **EBITDA Margin Risk ($+1\text{ pt}$):** Assigned when EBITDA margin declines $YoY$ ($Margin_t < Margin_{t-1}$).
   $$\text{EBITDA Margin} = \left( \frac{\text{EBITDA}}{\text{Revenue}} \right) \times 100$$
4. **Subscriber Value Risk ($+1\text{ pt}$):** Assigned when total revenue divided by subscribers declines $YoY$. This is a proxy, not true ARPU.

**Missing data:** a signal that cannot be tested earns no points and is marked missing. If the missing points could change the category, the year is **Insufficient data**. The rules live in `python/scoring.py`.

### 2. Risk Score Categorisation
$$\text{Total Risk Score} = \text{Revenue Risk} + \text{Profit Risk} + \text{EBITDA Margin Risk} + \text{Subscriber Value Risk}$$

| Score Range | Risk Category | Operational Interpretation |
| :---: | :---: | :--- |
| **0 – 1** | 🟢 **Low Risk** | Strong operational health; minimal negative signals. |
| **2 – 3** | 🟡 **Medium Risk** | Moderate pressure; performance flags require monitoring. |
| **4+** | 🔴 **High Risk** | Severe operational friction across multiple metrics. |

---

## 🔄 Python Backtest & Results

To test whether a high risk score in Year $T$ correlates with deteriorated financial outcomes in Year $T+1$, the model was backtested using Pandas.

### Historical Performance Overview

| Risk Category (year T) | Observations | Avg. Next-Year Rev Growth | Avg. Next-Year Profit Change (ZAR m) | Next-Year Losses |
| :--- | :---: | :---: | :---: | :---: |
| 🔴 **High Risk** | 3 | +4.21% | +16,171 | 0 of 3 |
| 🟡 **Medium Risk** | 8 | +5.73% | -1,101 | 1 of 8 |
| 🟢 **Low Risk** | 17 | +4.86% | -788 | 1 of 16 |
| ⚪ **Insufficient data** | 12 | +4.71% (6 obs.) | -4,827 (5 obs.) | 2 of 7 |

**Interpretation:** this backtest does not show that a high score predicts a worse following year. There are only 3 High Risk cases, and none was followed by a loss.

---

## 💡 Key Analytical Findings

Averages use only years where all four signals can be tested.

| Company | Years tested | Average score | High Risk years |
| :--- | :---: | :---: | :---: |
| Telkom | 10 | 1.8 | 1 |
| MTN | 10 | 1.5 | 2 |
| Vodacom | 10 | 1.3 | 0 |
| Cell C | 1 | not ranked | 0 |

* **The ranking is not robust.** Without the subscriber signal, MTN ranks riskiest (1.2), ahead of Telkom (0.8) and Vodacom (0.6). Subscriber and revenue scopes may differ between companies.
* **Cell C cannot be assessed** from this data: too many figures are missing.

---

## 🖥️ Streamlit Dashboard Features

The application layer (`app.py`) provides an interactive interface for financial analysts:

* **Company & Year Selectors:** Dynamic filtering for deep-dive analysis.
* **KPI Scorecards:** Real-time risk categorization and year-over-year delta tracking.
* **Trend Visualizations:** Multi-year risk trajectories and small-multiple financial trend charts.
* **Analyst Note:** Short summary generated from the computed scores.

---

## 📁 Directory Structure

```text
data/     Excel source workbooks and generated CSVs
python/   scoring.py (rules), app.py (dashboard), backtest.py
tests/    test_scoring.py
sql/      SQL practice version (not used by the dashboard)
```

---

## 🛠️ Technology Stack

* **SQL practice:** MySQL (`LAG()` window functions); it does not handle missing data the way `scoring.py` does
* **Data Processing:** Python, Pandas, NumPy
* **Visualization:** Altair
* **Dashboard / UX:** Streamlit
* **Version Control:** Git

---

## ⚠️ Model Limitations

1. **Missing Balance-Sheet Metrics:** The scorecard evaluates operating metrics (Revenue, EBITDA, Profit, ARPU) but does not include balance-sheet indicators like total debt, debt-to-equity, current ratio, or interest coverage ratio.
2. **Sample Size:** The dataset spans four major operators over eleven years ($N = 44$). While useful for directional insight, it is not a statistical sample for machine-learning credit modeling.
3. **Equal/Heuristic Weighting:** Weights ($+2$ for profit loss, $+1$ for operational declines) are analytical heuristics rather than statistically calibrated weights from a logistic regression or Altman Z-score approach.

### Future Scope

While the current telecom risk engine and interactive dashboard successfully analyze revenue, EBITDA, and subscriber metrics, the following areas highlight current limitations and immediate opportunities for future iteration:

* **Balance-Sheet & Liquidity Risk Integration**: The scoring model primarily relies on income statement trendlines and subscriber dynamics. To improve financial risk detection, future versions will incorporate balance-sheet metrics—specifically total debt, leverage ratios (Net Debt/EBITDA), and liquidity indicators—to flag non-operating solvent risks.
* **Backtesting Sample Size**: The historical validation evaluated 3 High-Risk events across 4 telecommunications providers. Expanding the evaluation to include international market peers and additional historical years will increase statistical power and validate long-term predictive accuracy.
* **Threshold Calibration**: Weightings assigned to risk factors (e.g., negative net profit vs. revenue decline) will be refined using feature-importance models from expanding historical datasets to minimize false positives.
---

## 🚀 Quickstart

```bash
git clone https://github.com/mchunumpendulo695-creator/Telecom-Financial-Health-Scorecard.git
cd Telecom-Financial-Health-Scorecard
python -m venv venv
venv\Scripts\activate   # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
python python/scoring.py
python -m streamlit run python/app.py
```

To run the checks: `pip install pytest` then `python -m pytest`.

## Live Dashboard

Access the live Streamlit dashboard here:


[View the live dashboard](https://telecom-financial-health-scorecard-abmfjz8qpqzu8re7suspam.streamlit.app/)

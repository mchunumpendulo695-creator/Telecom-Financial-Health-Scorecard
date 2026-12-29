"""Single source of the risk rules. Excel workbooks in, analytical CSVs out.

Run from the project root:  python python/scoring.py
"""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"

SOURCES = {
    "MTN": ("MTN financial summary.xlsx", "Group Summary"),
    "Vodacom": ("Vodacom financial summary.xlsx", "Group Summary"),
    "Telkom": ("Telkom financial summary.xlsx", "Group & Segment Summary"),
    "Cell C": ("CellC financial summary.xlsx", "Group Summary"),
}

COLUMNS = {
    "Fiscal Year": "fiscal_year",
    "Revenue (ZAR m)": "revenue_zar_m",
    "EBITDA (ZAR m)": "ebitda_zar_m",
    "Net Profit / (Loss) (ZAR m)": "net_profit_loss_zar_m",
    "Subscribers (m)": "subscribers_m",
}

WEIGHTS = {
    "revenue_risk": 1,
    "profit_risk": 2,
    "margin_risk": 1,
    "subscriber_value_risk": 1,
}

# These workbook figures are profit BEFORE tax, which the method does not allow.
PBT_ONLY = [("Cell C", 2024), ("Cell C", 2025)]


def to_number(value):
    """'(829)' -> -829; blanks and 'N/A' -> missing."""
    if isinstance(value, str):
        text = value.strip().replace(",", "")
        if text.startswith("(") and text.endswith(")"):
            text = "-" + text[1:-1]
        value = text
    return pd.to_numeric(value, errors="coerce")


def load_financials():
    frames = []
    for company, (file, sheet) in SOURCES.items():
        raw = pd.read_excel(DATA / file, sheet_name=sheet, header=3)
        missing = set(COLUMNS) - set(raw.columns)
        if missing:
            raise ValueError(f"{file}: missing columns {missing}")
        df = raw[list(COLUMNS)].rename(columns=COLUMNS)
        for col in df.columns:
            df[col] = df[col].map(to_number).astype(float)
        df = df[df["fiscal_year"].between(2015, 2025)].copy()
        df.insert(0, "company", company)
        frames.append(df)
    df = pd.concat(frames, ignore_index=True)
    df["fiscal_year"] = df["fiscal_year"].astype(int)
    for company, year in PBT_ONLY:
        row = (df["company"] == company) & (df["fiscal_year"] == year)
        df.loc[row, "net_profit_loss_zar_m"] = float("nan")
    return df.sort_values(["company", "fiscal_year"]).reset_index(drop=True)


def category(score):
    if score >= 4:
        return "High Risk"
    if score >= 2:
        return "Medium Risk"
    return "Low Risk"


def flag(condition, known, weight):
    """Points if the condition holds, 0 if not, missing if it cannot be tested."""
    return (condition.astype(int) * weight).astype("Int64").where(known)


def score(financials):
    df = financials.sort_values(["company", "fiscal_year"]).reset_index(drop=True)
    df["ebitda_margin_pct"] = df["ebitda_zar_m"] / df["revenue_zar_m"].where(df["revenue_zar_m"] != 0) * 100
    df["revenue_per_subscriber"] = df["revenue_zar_m"] / df["subscribers_m"].where(df["subscribers_m"] > 0)
    previous = df.groupby("company")[["revenue_zar_m", "ebitda_margin_pct", "revenue_per_subscriber"]].shift(1)

    def declined(col):
        return flag(df[col] < previous[col], df[col].notna() & previous[col].notna(),
                    WEIGHTS[{"revenue_zar_m": "revenue_risk",
                             "ebitda_margin_pct": "margin_risk",
                             "revenue_per_subscriber": "subscriber_value_risk"}[col]])

    df["revenue_risk"] = declined("revenue_zar_m")
    df["profit_risk"] = flag(df["net_profit_loss_zar_m"] < 0,
                             df["net_profit_loss_zar_m"].notna(), WEIGHTS["profit_risk"])
    df["margin_risk"] = declined("ebitda_margin_pct")
    df["subscriber_value_risk"] = declined("revenue_per_subscriber")

    signals = df[list(WEIGHTS)]
    # total_risk_score = points we can prove; max_possible adds every untestable signal.
    df["total_risk_score"] = signals.sum(axis=1).astype(int)
    untested = sum(signals[name].isna().astype(int) * w for name, w in WEIGHTS.items())
    df["max_possible_score"] = df["total_risk_score"] + untested
    df["signals_tested"] = signals.notna().sum(axis=1)
    df["risk_category"] = [
        category(low) if category(low) == category(high) else "Insufficient data"
        for low, high in zip(df["total_risk_score"], df["max_possible_score"])
    ]
    return df


def overall_ranking(df):
    """Average score over fully tested years only, so gaps cannot look safe."""
    complete = df[df["signals_tested"] == len(WEIGHTS)]
    out = pd.DataFrame(index=pd.Index(sorted(df["company"].unique()), name="company"))
    out["complete_years"] = complete.groupby("company").size()
    out["average_risk_score"] = complete.groupby("company")["total_risk_score"].mean()
    out["high_risk_years"] = df[df["risk_category"] == "High Risk"].groupby("company").size()
    out["complete_years"] = out["complete_years"].fillna(0).astype(int)
    out["high_risk_years"] = out["high_risk_years"].fillna(0).astype(int)
    return out.sort_values("average_risk_score", ascending=False).reset_index()


if __name__ == "__main__":
    result = score(load_financials())
    result.to_csv(DATA / "telecom_analytical.csv", index=False)
    overall_ranking(result).to_csv(DATA / "telecom_overall_ranking.csv", index=False)
    print(overall_ranking(result).to_string(index=False))
    print(result["risk_category"].value_counts().to_string())

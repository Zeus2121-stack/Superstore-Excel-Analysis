"""Reproduce the key numbers and charts from the Superstore Excel workbook.

Reads data/superstore_orders.csv (a CSV copy of the workbook's data tab) and:
  1. prints the profitability tables behind the workbook's Insights tab,
  2. sizes the 20% discount-cap opportunity,
  3. refits the seasonal sales regression and backtests it on 2017,
  4. writes the charts used in the README to images/.

Usage (from the repository root):
    pip install -r requirements.txt
    python scripts/analysis.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "superstore_orders.csv"
IMAGES = ROOT / "images"

DISCOUNT_CAP = 0.20  # same input as the workbook's Profit Analysis tab
SHARE_KEPT = 0.50  # conservative case: share of over-cap orders kept at the higher price

# Chart styling
BLUE, ORANGE, RED = "#257de0", "#f47230", "#ec4647"
TEXT, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "text.color": TEXT,
    "axes.labelcolor": MUTED,
    "axes.edgecolor": GRID,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "figure.dpi": 100,
    "savefig.dpi": 200,
    "savefig.bbox": "tight",
})


def money(x):
    sign = "-" if x < 0 else ""
    return f"{sign}${abs(x):,.0f}"


def profit_table(df, by):
    t = df.groupby(by)[["Sales", "Profit"]].sum()
    t["Margin %"] = t["Profit"] / t["Sales"]
    t["% of Profit"] = t["Profit"] / t["Profit"].sum()
    return t


def discount_band(d):
    if d == 0:
        return "No discount"
    if d <= 0.20:
        return "1–20%"
    if d <= 0.40:
        return "21–40%"
    return "Over 40%"


def discount_cap(df, cap=DISCOUNT_CAP, share_kept=SHARE_KEPT):
    """List price = Sales / (1 - discount); capping recovers list x (discount - cap)."""
    over = df[df["Discount"] > cap]
    list_sales = over["Sales"] / (1 - over["Discount"])
    extra_revenue = (list_sales * (over["Discount"] - cap)).sum()
    current = df["Profit"].sum()
    over_profit = over["Profit"].sum()
    after_cap = over_profit + extra_revenue
    full = current - over_profit + after_cap  # every over-cap order still happens
    conservative = current - over_profit + share_kept * after_cap  # only some do
    return {
        "line items above cap": len(over),
        "current profit on those items": over_profit,
        "total profit now": current,
        "total profit with cap (full)": full,
        "total profit with cap (conservative)": conservative,
        "uplift range": (conservative - current, full - current),
    }


def monthly_sales(df):
    m = df.groupby(df["Order Date"].dt.to_period("M"))["Sales"].sum()
    return m


def design(periods):
    """Trend + month-of-year dummies (January is the baseline), as in the workbook's LINEST."""
    t = np.arange(1, len(periods) + 1)
    month = np.array([p.month for p in periods])
    return np.column_stack([np.ones(len(t)), t] + [(month == k).astype(float) for k in range(2, 13)])


def fit(X, y):
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    fitted = X @ beta
    r2 = 1 - ((y - fitted) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    return beta, r2


def forecast(df):
    m = monthly_sales(df)
    y = m.values
    X = design(m.index)

    # In-sample fit on all 48 months (what the workbook reports)
    beta, r2 = fit(X, y)
    future = pd.period_range(m.index[-1] + 1, periods=12, freq="M")
    X_next = design(m.index.append(future))[-12:]
    next_year = (X_next @ beta).sum()

    # Holdout backtest: fit 2014-2016, predict 2017 without seeing it
    train = m.index.year <= 2016
    beta_bt, _ = fit(X[train], y[train])
    pred_2017 = X[~train] @ beta_bt
    actual_2017 = y[~train]

    return {
        "monthly": m,
        "r2_in_sample": r2,
        "sales_2017": actual_2017.sum(),
        "forecast_2018": next_year,
        "backtest_pred_2017": pred_2017,
        "backtest_error": pred_2017.sum() / actual_2017.sum() - 1,
        "backtest_mape": np.mean(np.abs(pred_2017 - actual_2017) / actual_2017),
    }


# ---------- charts ----------

def chart_discount(bands):
    order = ["No discount", "1–20%", "21–40%", "Over 40%"]
    profit = bands.loc[order, "Profit"]
    margin = bands.loc[order, "Margin %"]
    fig, ax = plt.subplots(figsize=(7.5, 4))
    colors = [BLUE if v >= 0 else RED for v in profit]
    bars = ax.bar(order, profit, width=0.55, color=colors)
    ax.axhline(0, color=MUTED, linewidth=0.8)
    for bar, p, mg in zip(bars, profit, margin):
        y = bar.get_height()
        va, off = ("bottom", 6000) if y >= 0 else ("top", -6000)
        ax.text(bar.get_x() + bar.get_width() / 2, y + off, f"{money(p)}\n{mg:.0%} margin",
                ha="center", va=va, fontsize=9, color=TEXT)
    ax.set_ylim(-160000, 400000)
    ax.yaxis.set_major_formatter(lambda v, _: money(v))
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.set_xlabel("Discount on the line item")
    ax.set_title("Orders discounted over 20% lost $135K of profit (2014–2017)",
                 loc="left", fontsize=12, fontweight="bold")
    fig.savefig(IMAGES / "profit_by_discount.png")
    plt.close(fig)


def chart_subcategory(sub):
    s = sub.sort_values("Profit")
    fig, ax = plt.subplots(figsize=(7.5, 5.2))
    colors = [BLUE if v >= 0 else RED for v in s["Profit"]]
    ax.barh(s.index, s["Profit"], height=0.6, color=colors)
    ax.axvline(0, color=MUTED, linewidth=0.8)
    for name, row in s.iterrows():
        x = row["Profit"]
        label = f"{money(x)}  ·  {row['Avg Discount']:.0%} avg discount"
        # Losses are labelled to the right of zero so they never collide with the axis labels
        ax.text(max(x, 0) + 1200, name, label, va="center", ha="left", fontsize=8, color=MUTED)
    ax.set_xlim(-25000, 85000)
    ax.xaxis.set_major_formatter(lambda v, _: money(v))
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    ax.set_title("Tables, Bookcases and Supplies lose money; Machines barely break even",
                 loc="left", fontsize=12, fontweight="bold")
    fig.savefig(IMAGES / "profit_by_subcategory.png")
    plt.close(fig)


def chart_forecast(fc):
    m = fc["monthly"]
    x = m.index.to_timestamp()
    x17 = x[-12:]
    fig, ax = plt.subplots(figsize=(7.5, 4))
    ax.plot(x, m.values, color=BLUE, linewidth=2, label="Actual monthly sales")
    ax.plot(x17, fc["backtest_pred_2017"], color=ORANGE, linewidth=2, linestyle="--",
            label="Model trained on 2014–2016, predicting 2017")
    ax.axvspan(x17[0] - pd.Timedelta(days=15), x17[-1] + pd.Timedelta(days=15),
               color="#f4f4f4", zorder=0)
    ax.text(x17[0], ax.get_ylim()[1] * 0.97, "  Holdout year", va="top", fontsize=9, color=MUTED)
    ax.yaxis.set_major_formatter(lambda v, _: money(v))
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="upper left", fontsize=9)
    ax.set_title(f"Seasonal regression backtest: 2017 under-forecast by {abs(fc['backtest_error']):.0%}",
                 loc="left", fontsize=12, fontweight="bold")
    fig.savefig(IMAGES / "forecast_backtest.png")
    plt.close(fig)


def main():
    df = pd.read_csv(DATA, parse_dates=["Order Date", "Ship Date"])
    IMAGES.mkdir(exist_ok=True)
    pd.set_option("display.float_format", lambda v: f"{v:,.3f}")
    pd.set_option("display.width", 120)

    print(f"Rows: {len(df):,}  |  Orders: {df['Order ID'].nunique():,}  |  "
          f"{df['Order Date'].min():%Y-%m-%d} to {df['Order Date'].max():%Y-%m-%d}")
    print(f"Total sales {money(df['Sales'].sum())}, profit {money(df['Profit'].sum())}, "
          f"margin {df['Profit'].sum() / df['Sales'].sum():.1%}\n")

    for by in ["Category", "Region", "Segment"]:
        print(profit_table(df, by), "\n")

    df["Discount Band"] = df["Discount"].apply(discount_band)
    bands = profit_table(df, "Discount Band").reindex(["No discount", "1–20%", "21–40%", "Over 40%"])
    print(bands, "\n")

    sub = profit_table(df, "Sub-Category")
    sub["Avg Discount"] = df.groupby("Sub-Category")["Discount"].mean()
    print(sub.sort_values("Profit", ascending=False), "\n")

    cap = discount_cap(df)
    lo, hi = cap["uplift range"]
    print(f"Discount cap at {DISCOUNT_CAP:.0%}: {cap['line items above cap']:,} line items, "
          f"currently {money(cap['current profit on those items'])} profit")
    print(f"  Estimated profit uplift {money(lo)} (keep {SHARE_KEPT:.0%} of those orders) "
          f"to {money(hi)} (keep all) = +{lo / cap['total profit now']:.0%} to "
          f"+{hi / cap['total profit now']:.0%}\n")

    fc = forecast(df)
    print(f"Seasonal regression (trend + month dummies, 48 months): in-sample R² {fc['r2_in_sample']:.3f}")
    print(f"  2017 actual {money(fc['sales_2017'])} -> 2018 forecast {money(fc['forecast_2018'])} "
          f"({fc['forecast_2018'] / fc['sales_2017'] - 1:+.1%})")
    print(f"  Holdout backtest (train 2014-2016, predict 2017): annual error "
          f"{fc['backtest_error']:+.1%}, monthly MAPE {fc['backtest_mape']:.1%}")

    chart_discount(bands)
    chart_subcategory(sub)
    chart_forecast(fc)
    print(f"\nCharts written to {IMAGES.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()

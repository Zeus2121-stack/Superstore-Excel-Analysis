# Superstore Profitability & Sales Forecast (Excel)

**Deep discounts are the main reason this retailer loses money.** Orders discounted over 20% lost **$135K** over 2014–2017. Capping discounts at 20% could add an estimated **$177K–$219K** of profit (**+62% to +77%**). This interactive Excel workbook answers a VP's question: which products, regions, categories and customer segments should the business target or avoid, and what will sales look like next year?

> **Quick look:** [PDF preview of the workbook](workbook/superstore_analysis.pdf) · [Download the Excel file](workbook/superstore_analysis.xlsx)
>
> **Context:** This is a portfolio project built on the public [Superstore dataset](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final) (9,994 order lines from a fictional US office-supplies retailer, 2014–2017). The VP request is the project brief, not a real client.

![Profit by discount level](images/profit_by_discount.png)

## Key insights

1. **Discounting is the biggest profit lever.** Orders with no discount earn a 30% margin. At 21–40% off the margin is −15%, and over 40% off it is −77%. A 20% cap with manager approval above it is the single largest fix.
2. **Furniture sells but barely profits.** It brings in $742K of sales at a 2.5% margin, compared with about 17% for Technology and Office Supplies. Tables (−$17.7K), Bookcases (−$3.5K) and Supplies (−$1.2K) lose money outright.
3. **The losses come from discount policy more than from the products themselves.** The loss-making lines carry heavy discounts (Tables 26%, Machines 31%), while high-margin Paper averages 7%. Fix the discount rules before dropping product lines.
4. **Target Copiers, Paper and Labels in the West and East.** Copiers alone earn 19% of all profit at a 37% margin. West (14.9% margin) and East (13.5%) are the strongest regions, and Central (7.9%) is the weakest.
5. **Plan for a Q4 peak.** Sales peak September to December. The seasonal regression forecasts about $796K of sales next year (+8.5%). A holdout test suggests treating that figure as a range of roughly ±12–17% rather than a point (see Limitations).

![Profit by sub-category](images/profit_by_subcategory.png)

## What's in the workbook

**📄 [Preview the workbook as a PDF](workbook/superstore_analysis.pdf)** (4 pages: Insights, Dashboard, Profit Analysis, Regression) · **⬇️ [Download the Excel file](workbook/superstore_analysis.xlsx)** to use the interactive filters (Excel 365; it uses XLOOKUP, MAXIFS and slicers).

The PDF shows the dashboard with all filters set to "All" and doesn't show the slicers, which only work in Excel.

| Tab | What it does |
|---|---|
| **VP Request** | The business question |
| **Superstore Data** | 9,994 order lines plus 10 helper columns (margin, year/quarter/month, days to ship, discount band, list price) |
| **Dashboard** | Interactive KPIs and charts: region, product, category and segment dropdowns plus city and product slicers. Shows current month vs previous month and previous year |
| **Data Prep / Dashboard Calc / Data Analysis** | Filter logic (named ranges such as `RegionCrit`), ranked category and top-50 product tables that feed the dashboard |
| **Profit Analysis** | Profit and margin by category, region, segment, discount band and sub-category; top and bottom 10 products; discount-cap opportunity sizing with adjustable inputs |
| **Sales-Profit Regression** | `LINEST` model of monthly sales (trend + month-of-year effects) and of profit from sales, with a 12-month forecast that follows the dashboard filters |
| **Insights** | 13 findings written as live formulas, so the text updates when the inputs change |

## Method

1. **Prepared the data.** Added derived columns (profit margin, date parts, discount band, implied list price = sales ÷ (1 − discount)).
2. **Built the dashboard.** Used `SUMIFS` driven by named-range criteria so every dropdown and slicer filters every KPI, with month-over-month and year-over-year comparisons.
3. **Ran the profitability analysis.** Cut profit and margin by category, region, segment, sub-category and discount band to find where profit is created and where it is lost.
4. **Sized the opportunity.** For each line item above the cap, recovered revenue = list price × (discount − cap). Two cases: every order still happens (upper bound), or only 50% of them do (conservative).
5. **Forecast sales.** Fit `Sales = a + b × month# + month effect` on 48 months with `LINEST`, then `Profit = c + d × Sales`. In-sample R² is 0.89 for sales and 0.51 for profit.
6. **Validated in Python.** [`scripts/analysis.py`](scripts/analysis.py) re-derives every headline number from [`data/superstore_orders.csv`](data/superstore_orders.csv), backtests the forecast and draws the charts on this page.

```bash
pip install -r requirements.txt
python scripts/analysis.py
```

![Forecast backtest](images/forecast_backtest.png)

## Limitations

- **The forecast is less accurate than the in-sample R² suggests.** Refit on 2014–2016 and asked to predict 2017, the model came in **11.9% low** for the year, with a **17% average monthly error**. 2017 grew faster than the earlier trend. Use the forecast for stock and staffing ranges, not as a target.
- **The discount-cap estimate assumes customers still buy at the higher price.** The conservative case assumes half of those orders are lost. The real effect of a price change on demand isn't in this data and would need a pilot or an A/B test.
- **There is no cost detail.** Profit is given per line item, so shipping, returns and fixed costs can't be separated out.
- **The data is fictional and ends in 2017.** The findings show the method, not current market conditions.

## Skills demonstrated

- **Excel:** `SUMIFS`, `XLOOKUP`, `MAXIFS`, `RANK.AVG`, array formulas, named ranges, data validation dropdowns, slicers, PivotTables, dashboard design
- **Statistics:** linear regression with seasonal dummies (`LINEST`), R² and standard error, holdout backtesting, scenario sizing
- **Python:** pandas, NumPy, matplotlib for a reproducible check of the Excel results
- **Business communication:** turning a VP question into ranked, quantified recommendations with stated limitations

## Repository structure

```
├── workbook/superstore_analysis.xlsx   # the interactive Excel workbook
├── workbook/superstore_analysis.pdf    # PDF preview of the key tabs
├── data/superstore_orders.csv          # raw order lines (CSV copy so GitHub can preview it)
├── scripts/analysis.py                 # reproduces the key numbers and charts
├── images/                             # charts used in this README
└── requirements.txt
```

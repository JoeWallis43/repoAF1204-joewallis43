# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "marimo>=0.19.0",
#     "pandas>=2.3.3",
#     "plotly>=6.5.1",
# ]
# ///

import marimo

__generated_with = "0.19.4"
app = marimo.App()


@app.cell
def _():
    import marimo as mo
    import pandas as pd
    import plotly.express as px
    return mo, pd, px


@app.cell
def _(mo):
    mo.md(
        """
---
# Joe Wallis - AF1204 Coursework Portfolio
**S&P 500 Z-Score Analysis and Financial Metrics**

### Quick Links
- [Open CV (PDF)](./public/CV_FEB.pdf)
- [LinkedIn Profile](https://www.linkedin.com/in/joe-wallis-b4326b250)

## Personal Details
- **Name:** Joe Wallis
- **Age:** 20
- **Course:** First Year Accounting and Finance Student at Bayes Business School (City St Georges University of London)
- **Location:** London, England
- **Student ID:** 250013263
- **Email:** Joe.wallis@bayes.city.ac.uk

Interactive analysis of S&P 500 companies using Altman Z-Score and cost of debt metrics.
"""
    )
    return


@app.cell
def _(mo):
    cv_tab = mo.md(
        """
## Joseph Wallis

**Email:** twickenhamwallis@live.co.uk  
**Mobile:** 07955048840  
**LinkedIn:** [www.linkedin.com/in/joe-wallis-b4326b250](https://www.linkedin.com/in/joe-wallis-b4326b250)

### About Me
Aspiring finance professional and first-year Accounting and Finance student at Bayes Business School, with three years of work experience demonstrating reliability, adaptability, and strong interpersonal skills.

Currently seeking insight days or weeks and summer internships to further develop commercial awareness and progress toward a finance career, including a placement year.

### Education
**City St Georges University of London (Bayes Business School)**  
*BSc Accounting and Finance (with year in industry)*  
Sept 2025 - June 2029

**Modules:** Intro to finance, Intro to financial accounting, Financial Institutions, Research methods for accounting and finance.

**Waldegrave School, Twickenham**  
Sept 2022 - June 2024

**A-levels:** Mathematics (A), Economics (A), Physical Education (A)  
**GCSEs:** Grades 9-5, including Mathematics (9) and English Language (5)

### Experience
**Supervisor / Bar Staff / Bar Back, Hap. Solutions**  
June 2024 - Present

- Supervisor role managing 20+ staff: sign-in and sign-out, break management, and handling customer complaints and queries.
- Customer-facing bartender role serving drinks and taking payments.
- Bar back responsibilities managing and replenishing stock and kegs to ensure uninterrupted service.

**Casual Sales Assistant, Fanatics Inc.**  
March 2022 - Present

- Sold merchandise in major venues including Twickenham, Wembley, and Tottenham Hotspur at sports events and concerts.
- Handled payments, worked in small teams, and managed stock, store display, and maintenance.

**Other Experience**
To fit around studies, I hold other casual posts, including:

- **Football Coach, We Make Footballers** - delivered structured coaching sessions to young players.
- **Exam Invigilator, Orleans Park School** - ensured compliance with exam regulations and procedures.

I am interested in how all types of organisations operate and find all of this experience rewarding.

### Professional Skills
Excel, EViews, Python, PowerPoint, Word

### Extracurricular Activities
**Forage (Goldman Sachs virtual work experience) - Internal Audit, Risk Job Simulation and Controllers**  
September 2025

- Conducted audit and risk assessment simulations within the Global Banking and Markets division.
- Identified control improvements and compliance strategies, demonstrating practical application of auditing principles.
- Conducted individual credit risk analysis using quantified financial data.
- Developed and recommended risk mitigation strategies, showing practical application of financial principles and market understanding.
- Developed analytical skills through calculating Net Asset Valuation (NAV) and unitising financial data.
- Utilised Excel for financial analysis, data validation, and trend analysis, supporting accurate financial reporting.

**Other**
- Studying Arabic through university.
- Played football and basketball for competitive teams.
- Member of PE and M&A Society and Finance and Banking Society.
- Attended insight, networking, and interview preparation events (for example, Rothschild and Co networking event).
- Completed AmplifyME for Mergers and Acquisitions, including Excel-based numerical work.
"""
    )

    analysis_tab = mo.md(
        """
## Portfolio Analysis
Use this tab to switch to your CV quickly, then scroll down for the full S&P 500 analysis charts and tables.
"""
    )

    mo.ui.tabs({
        "CV": cv_tab,
        "Portfolio Analysis": analysis_tab,
    })
    return


@app.cell
def _(pd):
    csv_url = "https://gist.githubusercontent.com/DrAYim/80393243abdbb4bfe3b45fef58e8d3c8/raw/ed5cfd9f210bf80cb59a5f420bf8f2b88a9c2dcd/sp500_ZScore_AvgCostofDebt.csv"
    df_final = pd.read_csv(csv_url)

    df_final = df_final.dropna(subset=["AvgCost_of_Debt", "Z_Score_lag", "Sector_Key"])
    df_final = df_final[df_final["AvgCost_of_Debt"] < 5]
    df_final["Debt_Cost_Percent"] = df_final["AvgCost_of_Debt"] * 100
    df_final["Market_Cap_B"] = df_final["Market_Cap"] / 1e9
    return df_final


@app.cell
def _(df_final, mo):
    all_sectors = sorted(df_final["Sector_Key"].unique().tolist())

    sector_dropdown = mo.ui.multiselect(
        options=all_sectors,
        value=all_sectors[:3],
        label="Filter by Sector",
    )

    cap_slider = mo.ui.slider(
        start=0,
        stop=200,
        step=10,
        value=0,
        label="Min Market Cap ($ Billions)",
    )

    mo.hstack([sector_dropdown, cap_slider])
    return cap_slider, sector_dropdown


@app.cell
def _(cap_slider, df_final, sector_dropdown):
    filtered_portfolio = df_final[
        (df_final["Sector_Key"].isin(sector_dropdown.value))
        & (df_final["Market_Cap_B"] >= cap_slider.value)
    ]

    count = len(filtered_portfolio)
    avg_zscore = filtered_portfolio["Z_Score_lag"].mean() if count > 0 else 0
    avg_debt_cost = filtered_portfolio["Debt_Cost_Percent"].mean() if count > 0 else 0
    return avg_debt_cost, avg_zscore, count, filtered_portfolio


@app.cell
def _(avg_debt_cost, avg_zscore, count, mo):
    mo.md(
        f"""
### Analysis Summary
- **Companies:** {count} observations
- **Avg Z-Score:** {avg_zscore:.2f}
- **Avg Debt Cost:** {avg_debt_cost:.2f}%
"""
    )
    return


@app.cell
def _(filtered_portfolio, px):
    if len(filtered_portfolio) == 0:
        return None

    fig = px.scatter(
        filtered_portfolio,
        x="Z_Score_lag",
        y="Debt_Cost_Percent",
        size="Market_Cap_B",
        color="Sector_Key",
        hover_name="Company_Name",
        title="Cost of Debt vs Altman Z-Score by Sector",
        labels={
            "Z_Score_lag": "Altman Z-Score (lag)",
            "Debt_Cost_Percent": "Avg Cost of Debt (%)",
            "Market_Cap_B": "Market Cap ($B)",
            "Sector_Key": "Sector",
        },
    )

    fig.update_layout(legend_title="Sector")
    return fig


@app.cell
def _(filtered_portfolio, mo):
    if len(filtered_portfolio) == 0:
        mo.md("No rows match current filters.")
        return

    mo.ui.dataframe(
        filtered_portfolio[
            [
                "Company_Name",
                "Sector_Key",
                "Z_Score_lag",
                "Debt_Cost_Percent",
                "Market_Cap_B",
            ]
        ].sort_values(by="Debt_Cost_Percent", ascending=False)
    )
    return


if __name__ == "__main__":
    app.run()

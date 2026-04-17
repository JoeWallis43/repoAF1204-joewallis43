# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "marimo>=0.22.4",
#     "pandas>=2.3.3",
#     "plotly>=6.5.1",
#     "pyarrow>=22.0.0",
#     "pyzmq>=27.1.0",
# ]
# ///

import marimo

__generated_with = "0.23.1"
app = marimo.App()


@app.cell
def _(mo):
    mo.md(r"""
    ---
    # 📊 Joe Wallis - AF1204 Coursework Portfolio
    **S&P 500 Z-Score Analysis & Financial Metrics**

    ## Personal Details
    - **Name:** Joe Wallis
    - **Age:** 20
    - **Course:** First Year Accounting and Finance Student at Bayes Business School (City St Georges university of London)
    - **Location:** London, England
    - **Student ID:** 250013263
    - **Email:** Joe.wallis@bayes.city.ac.uk

    Interactive analysis of S&P 500 companies using Altman Z-Score and cost of debt metrics
    """)
    return


@app.cell
def _(mo):
    cv_tab = mo.md("""
    ## Joseph Wallis

    **Email:** twickenhamwallis@live.co.uk  
    **Mobile:** 07955048840  
    **LinkedIn:** [www.linkedin.com/in/joe-wallis-b4326b250](https://www.linkedin.com/in/joe-wallis-b4326b250)

    ### About Me
    Aspiring finance professional and first-year Accounting and Finance student at Bayes Business School, with three years of work experience demonstrating reliability, adaptability, and strong interpersonal skills.

    Currently seeking insight days/weeks and summer internships to further develop commercial awareness and progress toward a finance career, with a placement year.

    ### Education
    **City St Georges University of London (Bayes Business School)**  
    *BSc Accounting & Finance (With year in industry)*  
    Sept 2025 - June 2029

    **Modules:** Intro to finance, Intro to financial accounting, Financial Institutions, Research methods for accounting and finance.

    **Waldegrave School, Twickenham**  
    Sept 2022 - June 2024

    **A-levels:** Mathematics (A), Economics (A), Physical Education (A)  
    **GCSEs:** Grades 9-5, including Mathematics (9) and English Language (5)

    ### Experience
    **Supervisor / Bar Staff / Bar Back, Hap. Solutions**  
    June 2024 - Present

    - Supervisor role managing 20+ staff: sign-in/out, break management, and handling customer complaints and queries.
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
    **Forage (Goldman Sachs virtual work experience) - Internal Audit, Risk Job Simulation & Controllers**  
    September 2025

    - Conducted audit and risk assessment simulations within the Global Banking and Markets division.
    - Identified control improvements and compliance strategies, demonstrating practical application of auditing principles.
    - Conducted individual credit risk analysis using quantified financial data.
    - Developed and recommended risk mitigation strategies, showing practical application of financial principles and market understanding.
    - Developed analytical skills through calculating Net Asset Valuation (NAV) and unitizing financial data.
    - Utilised Excel for financial analysis, data validation, and trend analysis, supporting accurate financial reporting.

    **Other**
    - Studying Arabic through university.
    - Played football and basketball for competitive teams.
    - Member of PE/M&A Society and Finance & Banking Society.
    - Attended insight, networking, and interview preparation events (e.g., Rothschild & Co networking event).
    - Completed AmplifyME for Mergers & Acquisitions, including Excel-based numerical work.
    """)

    analysis_tab = mo.md("""
    ## Portfolio Analysis
    Use this tab to switch to your CV quickly, then scroll down this notebook for the full S&P 500 analysis charts and tables.
    """)

    mo.ui.tabs({
        "📄 CV": cv_tab,
        "📊 Portfolio Analysis": analysis_tab,
    })
    return


@app.cell
def _():
    import marimo as mo
    import pandas as pd
    import numpy as np

    # Require micropip to install packages in the WASM environment
    import micropip

    return micropip, mo, pd


@app.cell
def _(pd):
    # Load data from gist (remotely hosted)
    csv_url = "https://gist.githubusercontent.com/DrAYim/80393243abdbb4bfe3b45fef58e8d3c8/raw/ed5cfd9f210bf80cb59a5f420bf8f2b88a9c2dcd/sp500_ZScore_AvgCostofDebt.csv"

    df_final = pd.read_csv(csv_url)

    # Data cleaning
    df_final = df_final.dropna(subset=['AvgCost_of_Debt', 'Z_Score_lag', 'Sector_Key'])
    df_final = df_final[(df_final['AvgCost_of_Debt'] < 5)]   # Filter extreme outliers
    df_final['Debt_Cost_Percent'] = df_final['AvgCost_of_Debt'] * 100
    df_final['Market_Cap_B'] = df_final['Market_Cap'] / 1e9
    return (df_final,)


@app.cell
def _(df_final, mo):
    # Create interactive filters

    all_sectors = sorted(df_final['Sector_Key'].unique().tolist())
    sector_dropdown = mo.ui.multiselect(
        options=all_sectors,
        value=all_sectors[:3],
        label="📂 Filter by Sector",
    )

    cap_slider = mo.ui.slider(
        start=0, 
        stop=200,
        step=10, 
        value=0,
        label="💰 Min Market Cap ($ Billions)"
    )
    return cap_slider, sector_dropdown


@app.cell
def _(cap_slider, df_final, sector_dropdown):
    # Apply filters
    filtered_portfolio = df_final[
        (df_final['Sector_Key'].isin(sector_dropdown.value)) &
        (df_final['Market_Cap_B'] >= cap_slider.value)
    ]

    count = len(filtered_portfolio)
    avg_zscore = filtered_portfolio['Z_Score_lag'].mean() if count > 0 else 0
    avg_debt_cost = filtered_portfolio['Debt_Cost_Percent'].mean() if count > 0 else 0
    return count, filtered_portfolio


@app.cell
async def _(micropip):
    await micropip.install('plotly')
    import plotly.express as px

    return (px,)


@app.cell
def _(count, filtered_portfolio, mo):
    # Summary metrics
    mo.md(f"""
    ### 📈 Analysis Summary
    - **Companies**: {count} observations
    - **Avg Z-Score**: {filtered_portfolio['Z_Score_lag'].mean():.2f}
    - **Avg Debt Cost**: {filtered_portfolio['Debt_Cost_Percent'].mean():.2f}%
    """)
    return


@app.cell
def _(count, filtered_portfolio, px):
    # Scatter plot: Z-Score vs Debt Cost
    fig_scatter = px.scatter(
        filtered_portfolio,
        x='Z_Score_lag',
        y='Debt_Cost_Percent',
        color='Sector_Key',
        size='Market_Cap_B',
        hover_name='Name',
        title=f"Cost of Debt vs. Z-Score ({count} companies)",
        labels={
            'Z_Score_lag': 'Altman Z-Score (lagged)',
            'Debt_Cost_Percent': 'Avg. Cost of Debt (%)',
            'Market_Cap_B': 'Market Cap ($B)'
        },
        template='plotly_white',
        width=1000,
        height=600
    )

    # Add distress threshold line
    fig_scatter.add_vline(
        x=1.81, 
        line_dash="dash", 
        line_color="red",
        annotation_text="Distress Zone (Z < 1.81)",
        annotation_position="bottom right"
    )

    # Add safe threshold line
    fig_scatter.add_vline(
        x=2.99,
        line_dash="dash",
        line_color="green",
        annotation_text="Safe Zone (Z > 2.99)",
        annotation_position="top right"
    )
    fig_scatter
    return


@app.cell
def _(count, filtered_portfolio, px):
    # Bar chart: Top 10 companies by market cap
    top_companies = filtered_portfolio.nlargest(10, 'Market_Cap_B')

    fig_bar = px.bar(
        top_companies,
        x='Market_Cap_B',
        y='Name',
        color='Sector_Key',
        title=f"Top 10 Companies by Market Cap ({count} in selection)",
        labels={'Market_Cap_B': 'Market Cap ($B)', 'Name': 'Company'},
        template='plotly_white',
        height=500,
        width=1000
    )
    fig_bar.update_layout(yaxis={'categoryorder': 'total ascending'})
    fig_bar
    return


@app.cell
def _(filtered_portfolio, px):
    # Distribution: Sector comparison
    sector_stats = filtered_portfolio.groupby('Sector_Key').agg({
        'Z_Score_lag': 'mean',
        'Debt_Cost_Percent': 'mean',
        'Name': 'count'
    }).reset_index()
    sector_stats.columns = ['Sector', 'Avg Z-Score', 'Avg Debt Cost %', 'Company Count']

    fig_sector = px.bar(
        sector_stats,
        x='Sector',
        y=['Avg Z-Score', 'Avg Debt Cost %'],
        barmode='group',
        title="Sector Comparison: Z-Score & Debt Cost",
        template='plotly_white',
        height=500,
        width=1000
    )
    fig_sector
    return


@app.cell
def _(mo):
    mo.md(r"""
    ---
    ### 📋 Data Table
    View filtered data in table format below.
    Use the drill-down controls to focus on specific sectors.
    """)
    return


@app.cell
def _(filtered_portfolio, mo):
    # Drill-down controls for the data table
    table_sectors = sorted(filtered_portfolio['Sector_Key'].unique().tolist())
    table_sector_filter = mo.ui.multiselect(
        options=table_sectors,
        value=table_sectors,
        label="🔎 Table sector drill-down",
    )
    table_rows = mo.ui.slider(
        start=10,
        stop=100,
        step=10,
        value=30,
        label="📄 Rows to show",
    )

    mo.vstack([table_sector_filter, table_rows])
    return table_rows, table_sector_filter


@app.cell
def _(filtered_portfolio, mo, table_rows, table_sector_filter):
    # Display drill-down data table
    if len(filtered_portfolio) == 0:
        table_output = mo.md("No data matches the selected filters")
    else:
        drilled_df = filtered_portfolio[
            filtered_portfolio['Sector_Key'].isin(table_sector_filter.value)
        ]

        if len(drilled_df) == 0:
            table_output = mo.md("No companies match the selected table sectors")
        else:
            display_df = (
                drilled_df[
                    ['Name', 'Sector_Key', 'Z_Score_lag', 'Debt_Cost_Percent', 'Market_Cap_B']
                ]
                .round(2)
                .sort_values(['Sector_Key', 'Market_Cap_B'], ascending=[True, False])
                .head(table_rows.value)
            )
            table_output = mo.ui.table(display_df)

    table_output
    return


@app.cell
def _(mo):
    mo.md(r"""
    ---
    ### 📊 Additional Visualizations
    """)
    return


@app.cell
def _(filtered_portfolio, mo, px):
    # Pie chart: Market Cap by Sector
    if filtered_portfolio.empty:
        pie_output = mo.md("No data available for the pie chart. Adjust the filters above.")
    else:
        sector_market_cap = filtered_portfolio.groupby('Sector_Key')['Market_Cap_B'].sum().reset_index()
        fig_pie = px.pie(
            sector_market_cap,
            values='Market_Cap_B',
            names='Sector_Key',
            title="Market Cap Distribution by Sector",
            template='plotly_white',
            height=520,
            width=900,
            hole=0.3
        )
        pie_output = fig_pie

    pie_output
    return


@app.cell
def _(filtered_portfolio, px):
    # Histogram: Z-Score Distribution
    fig_zscore_hist = px.histogram(
        filtered_portfolio,
        x='Z_Score_lag',
        nbins=30,
        title="Distribution of Altman Z-Scores",
        labels={'Z_Score_lag': 'Z-Score', 'count': 'Frequency'},
        template='plotly_white',
        height=500,
        width=900
    )

    # Add distress zone annotations
    fig_zscore_hist.add_vline(x=1.81, line_dash="dash", line_color="red", annotation_text="Distress Zone")
    fig_zscore_hist.add_vline(x=2.99, line_dash="dash", line_color="green", annotation_text="Safe Zone")
    fig_zscore_hist
    return


@app.cell
def _(filtered_portfolio, px):
    # Box plot: Z-Score by Sector
    fig_box = px.box(
        filtered_portfolio,
        x='Sector_Key',
        y='Z_Score_lag',
        title="Z-Score Distribution by Sector (Box Plot)",
        labels={'Sector_Key': 'Sector', 'Z_Score_lag': 'Z-Score'},
        template='plotly_white',
        height=500,
        width=1000,
        color='Sector_Key'
    )
    fig_box
    return


@app.cell
def _(filtered_portfolio, px):
    # Histogram: Debt Cost Distribution
    fig_debt_hist = px.histogram(
        filtered_portfolio,
        x='Debt_Cost_Percent',
        nbins=25,
        title="Distribution of Average Cost of Debt",
        labels={'Debt_Cost_Percent': 'Avg Cost of Debt (%)', 'count': 'Frequency'},
        template='plotly_white',
        height=500,
        width=900
    )
    fig_debt_hist
    return


@app.cell
def _(filtered_portfolio, px):
    # Scatter: Market Cap vs Z-Score (colored by debt cost)
    fig_market_zscore = px.scatter(
        filtered_portfolio,
        x='Market_Cap_B',
        y='Z_Score_lag',
        color='Debt_Cost_Percent',
        size='Debt_Cost_Percent',
        hover_name='Name',
        title="Market Cap vs. Z-Score (colored by Debt Cost)",
        labels={
            'Market_Cap_B': 'Market Cap ($B)',
            'Z_Score_lag': 'Z-Score',
            'Debt_Cost_Percent': 'Debt Cost (%)'
        },
        template='plotly_white',
        height=600,
        width=1000,
        color_continuous_scale='RdYlGn_r'
    )
    fig_market_zscore
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 🔗 Correlation Analysis
    """)
    return


@app.cell
def _(filtered_portfolio, mo, px):
    # Correlation heatmap for key financial metrics
    corr_columns = ['Z_Score_lag', 'Debt_Cost_Percent', 'Market_Cap_B']
    corr_df = filtered_portfolio[corr_columns].dropna()

    if len(corr_df) < 2:
        corr_output = mo.md("Not enough data points for a correlation matrix after filtering.")
    else:
        corr_matrix = corr_df.corr()
        fig_corr = px.imshow(
            corr_matrix,
            text_auto='.2f',
            color_continuous_scale='RdBu',
            zmin=-1,
            zmax=1,
            title='Correlation Matrix: Z-Score, Debt Cost, and Market Cap',
            aspect='auto'
        )
        fig_corr.update_layout(width=900, height=500)
        corr_output = fig_corr

    corr_output
    return


if __name__ == "__main__":
    app.run()

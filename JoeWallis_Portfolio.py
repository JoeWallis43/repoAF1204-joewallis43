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
def _(filtered_portfolio, px):
    # Pie chart: Market Cap by Sector
    sector_market_cap = filtered_portfolio.groupby('Sector_Key')['Market_Cap_B'].sum().reset_index()

    fig_pie = px.pie(
        sector_market_cap,
        values='Market_Cap_B',
        names='Sector_Key',
        title="Market Cap Distribution by Sector",
        template='plotly_white',
        height=500,
        width=800
    )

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

    return


@app.cell
def _(mo):
    mo.md(r"""
    ### 📊 Sector Statistics
    """)
    return


@app.cell
def _(filtered_portfolio, mo):
    # Sector statistics table
    if filtered_portfolio.empty:
        sector_table_output = mo.md("No sector statistics to display. Adjust the filters to include at least one company.")
    else:
        sector_analysis = (
            filtered_portfolio.groupby('Sector_Key').agg(
                Companies=('Name', 'count'),
                Avg_Z_Score=('Z_Score_lag', 'mean'),
                Median_Z_Score=('Z_Score_lag', 'median'),
                Avg_Debt_Cost_Pct=('Debt_Cost_Percent', 'mean'),
                Distress_Share_Pct=('Z_Score_lag', lambda s: (s < 1.81).mean() * 100),
                Total_Market_Cap_B=('Market_Cap_B', 'sum'),
            )
            .round(2)
            .sort_values(by=['Companies', 'Avg_Z_Score'], ascending=[False, False])
            .reset_index()
            .rename(
                columns={
                    'Sector_Key': 'Sector',
                    'Avg_Z_Score': 'Avg Z-Score',
                    'Median_Z_Score': 'Median Z-Score',
                    'Avg_Debt_Cost_Pct': 'Avg Debt Cost %',
                    'Distress_Share_Pct': 'Distress Share % (Z < 1.81)',
                    'Total_Market_Cap_B': 'Total Market Cap ($B)',
                }
            )
        )
        sector_table_output = mo.ui.table(sector_analysis)

    sector_table_output
    return


if __name__ == "__main__":
    app.run()

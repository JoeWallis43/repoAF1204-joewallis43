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
    
    Student ID: 250013263
    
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

    return micropip, mo, pd, np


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
    
    return df_final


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
    
    return sector_dropdown, cap_slider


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
    
    return filtered_portfolio, count, avg_zscore, avg_debt_cost


@app.cell
async def _(micropip):
    await micropip.install('plotly')
    import plotly.express as px
    return px


@app.cell
def _(count, filtered_portfolio, mo, px):
    # Summary metrics
    mo.md(f"""
    ### 📈 Analysis Summary
    - **Companies**: {count} observations
    - **Avg Z-Score**: {filtered_portfolio['Z_Score_lag'].mean():.2f}
    - **Avg Debt Cost**: {filtered_portfolio['Debt_Cost_Percent'].mean():.2f}%
    """)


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
    
    return fig_scatter


@app.cell
def _(filtered_portfolio, px, count):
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
    
    return fig_bar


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
    
    return fig_sector


@app.cell
def _(mo):
    mo.md(r"""
    ---
    ### 📋 Data Table
    View filtered data in table format below:
    """)


@app.cell
def _(filtered_portfolio, mo):
    # Display data table
    if len(filtered_portfolio) > 0:
        display_df = filtered_portfolio[
            ['Name', 'Sector_Key', 'Z_Score_lag', 'Debt_Cost_Percent', 'Market_Cap_B']
        ].round(2).sort_values('Market_Cap_B', ascending=False)
        
        mo.ui.table(display_df)
    else:
        mo.md("No data matches the selected filters")

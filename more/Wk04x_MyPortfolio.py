# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "marimo>=0.19.0",
#     "pandas>=2.3.3",
#     "plotly>=6.5.1",
#     "pyarrow>=22.0.0",
#     "pyzmq>=27.1.0",
# ]
# ///

import marimo

__generated_with = "0.19.2"
app = marimo.App()


@app.cell
def _(mo):
    mo.md(r"""
    ---
    ## 🎓 Personal Portfolio Webpage
    Combine everything we've learned so far (e.g., data loading, analysis, and visualization) into a multi-tabbed webpage featuring interactive chart and dashboard
    """)
    return


@app.cell
def _():

    import marimo as mo
    import pandas as pd

    import micropip

    #await micropip.install('pyarrow')
    return micropip, mo, pd


@app.cell
def _(pd):
    # 1: Setup & Data Prep

    # Get data ready for the dashboard

    # Note: This approach does not work due to GitHub Pages compression issue
    #filename = mo.notebook_location() / "public" / 'sp500_ZScore_avgCoDebt.csv'
    #df_final = pd.read_csv(str(filename))
    # Must place data file in subfolder 'public' of the folder where the marimo notebook is 
    # This is required to include and locate the data when exporting as html-wasm

    # Use the raw gist URL
    csv_url = "https://gist.githubusercontent.com/DrAYim/80393243abdbb4bfe3b45fef58e8d3c8/raw/acd66213efc7ae2c353ab913e58c694534ae90f7/sp500_ZScore_avgCoDebt.csv"

    df_final = pd.read_csv(csv_url)

    df_final = df_final.dropna(subset=['AvgCost_of_Debt', 'Z_Score_lag', 'Sector_Key'])
    df_final = df_final[df_final['Z_Score_lag'] < 50] # Filter extreme outliers
    df_final['Debt_Cost_Percent'] = df_final['AvgCost_of_Debt'] * 100
    return (df_final,)


@app.cell
def _(df_final, mo):
    # 2: Define the UI Controls (The "Inputs")

    # create the widgets here. In marimo, assigning them to a variable makes them available globally.


    # 1. A Dropdown to select Sectors
    all_sectors = sorted(df_final['Sector_Key'].unique().tolist())
    sector_dropdown = mo.ui.multiselect(
        options=all_sectors,
        value=all_sectors[:3], # Default to first 3
        label="Filter by Sector",
    )

    # 2. A Slider for Market Cap (Size of company)
    # Convert Market Cap to Billions for easier reading
    df_final['Market_Cap_B'] = df_final['Market_Cap'] / 1e9
    max_cap = int(df_final['Market_Cap_B'].max())

    cap_slider = mo.ui.slider(
        start=0, 
        stop=200,   # int(0.05*max_cap), 
        step=10, 
        value=0, # initial value
        label="Min Market Cap ($ Billions)"
    )
    return cap_slider, sector_dropdown


@app.cell
def _(cap_slider, df_final, sector_dropdown):
    # 3: The Filter Logic (Reactive Data)

    # This cell re-runs automatically when the user changes the slider or dropdown

    # Filter the dataframe based on the UI inputs
    filtered_portfolio = df_final[
        (df_final['Sector_Key'].isin(sector_dropdown.value)) &
        (df_final['Market_Cap_B'] >= cap_slider.value)
    ]

    # Calculate a quick summary metric
    count = len(filtered_portfolio)
    return count, filtered_portfolio


@app.cell
async def _(micropip):
    #import micropip
    await micropip.install('plotly');

    import plotly.express as px
    return (px,)


@app.cell
def _(count, filtered_portfolio, mo, pd, px):
    # 4: The Visualizations

    # Create the plots based on the filtered data.


    #=========================================
    # Plot 1: The Financial Analysis (Scatter)
    fig_portfolio = px.scatter(
        filtered_portfolio,
        x='Z_Score_lag', 
        y='Debt_Cost_Percent',
        color='Sector_Key',
        size='Market_Cap_B',
        hover_name='Name',
        title=f"Cost of Debt vs. Z-Score ({count} observations)",
        labels={'Z_Score_lag': 'Altman Z-Score (lagged)', 'Debt_Cost_Percent': 'Avg. Cost of Debt (%)'},
        template='plotly_white',
        height=500
    )

    # Add a vertical line for the "Distress" threshold (1.81)
    fig_portfolio.add_vline(x=1.81, line_dash="dash", line_color="red", 
        annotation=dict(
            text="Distress Threshold (Z-Score = 1.81)",
            font=dict(color="red"),
            x=1.5, xref="x",
            # x is interpreted in the x-axis data coordinates (or category label)
            y=0.98, yref="paper",
            # y is interpreted as a fraction of the plotting area (0 = bottom, 1 = top).
            showarrow=False,
            yanchor="bottom"
            ) 
        )

    # Add a vertical line for the "Safe" threshold (2.99)
    fig_portfolio.add_vline(x=2.99, line_dash="dash", line_color="green", 
        annotation=dict(
            text="Safe Threshold (Z-Score = 2.99)",
            font=dict(color="green"),
            x=3.10, xref="x",
            y=0.99, yref="paper",
            showarrow=False,
            yanchor="top"
            ) 
        )


    # #==============================================
    # # Calculate regression line points
    # import numpy as np
    # # use the same dataframe used for the scatter (df_clean) and plotted y (Debt_Cost_Percent)
    # #   after filtering out extreme outliers (with Debt_Cost_Percent >= 5, i.e., 500%)
    # df_regline = filtered_portfolio[
    #    (filtered_portfolio['Debt_Cost_Percent'] < 5) # Assuming decimal format (0.15 = 15%)
    #    ]
    # x = df_regline['Z_Score_lag'].astype(float)
    # y = df_regline['Debt_Cost_Percent'].astype(float)

    # # get slope & intercept
    # slope, intercept = np.polyfit(x, y, 1)

    # # create x-range for a smooth line
    # x_line = np.linspace(x.min(), x.max(), 100)
    # y_line = intercept + slope * x_line

    # # add regression line to existing fig
    # line_trace = px.line(x=x_line, y=y_line#, labels={'x':'Z_Score_lag','y':'Debt_Cost_Percent'}
    # ).data[0]
    # line_trace.update(line=dict(width=0.5, color='black'))

    # fig_portfolio.add_trace(line_trace)
    # #==============================================

    # Wrap the plot in a marimo UI element
    chart_element = mo.ui.plotly(fig_portfolio)


    #=========================================
    # Plot 2: Personal Travel Map (Hardcoded demo data for the 'Hobbies' tab)
    # Teachers note: Explain that this simulates data representing their travel history
    travel_data = pd.DataFrame({
        'City': ['London', 'New York', 'Tokyo', 'Sydney', 'Paris'],
        'Lat': [51.5, 40.7, 35.6, -33.8, 48.8],
        'Lon': [-0.1, -74.0, 139.6, 151.2, 2.3],
        'Visit_Year_str': ['2022', '2023', '2024', '2021', '2023']
    })

    years = sorted(travel_data['Visit_Year_str'].unique(), key=int)  # -> ['2021','2022','2023','2024']

    fig_travel = px.scatter_geo(
        travel_data,
        lat='Lat', lon='Lon',
        hover_name='City',
        color='Visit_Year_str',
        category_orders={'Visit_Year_str': years},
        color_discrete_sequence=px.colors.qualitative.Plotly,
        projection="natural earth",
        title="My Travel Footprint",
        #template='plotly_white',
        labels={'Visit_Year_str': 'Visit Year'}
    )

    fig_travel.update_traces(marker=dict(size=12)); # use trailing semicolon to suppress output
    return chart_element, fig_travel


@app.cell
def _(cap_slider, chart_element, fig_travel, mo, sector_dropdown):
    # 5: The "Portfolio" Layout (The Multi-Tab Web App)

    # Combine everything into a polished, tabbed interface using Markdown and mo.ui.tabs.

    # Define the content for each tab

    # --- Tab 1: CV / Profile ---
    # Using standard Markdown for formatting
    tab_cv = mo.md(
        """
        # 🎓 Jane Doe
        ### Aspiring Financial Analyst | Data Science Enthusiast

        **Summary:**
        - Passionate about uncovering market insights using modern data tools like Python, Marimo, and Plotly. 
        - Eager to apply analytical skills to real-world financial challenges.

        **Education:**
        *   **BSc Accounting & Finance**, Bayes Business School (2025 - Present)
        *   *Relevant Modules:* Introduction to Data Science and AI Tools, Financial Accounting.

        **Skills:**
        *   🐍 Python Programming
        *   📊 Data Visualization
        *   📉 Financial Modeling
        """
    )


    # --- Tab 2: The Interactive Analysis (Inputs + Plot) ---
    # Vertically stack the inputs and the chart
    tab_data_content = mo.vstack([
        mo.md("## 📊 Interactive Credit Risk Analyzer"),
        mo.callout(mo.md("Use the filters below to explore the relationship between Borrowing Costs and Credit Risk."), kind="info"),
        mo.hstack([sector_dropdown, cap_slider], justify="center", gap=2),
        chart_element
    ])


    # --- Tab 3: Hobbies & Interests ---
    # Combining text and the travel map
    tab_personal = mo.vstack([
        mo.md("## 🌍 My Hobbies: Travel & Photography"),
        mo.md("When I'm not analyzing company financials, I love exploring the world."),
        mo.ui.plotly(fig_travel)
    ])


    # --- STEP 6: ASSEMBLE THE DASHBOARD ---
    # This creates the actual clickable menu
    app_tabs = mo.ui.tabs({
        "📄 About Me": tab_cv,
        "📊 Passion Projects": tab_data_content, 
        "✈️ Personal Interests": tab_personal
    })

    # Display the final app
    mo.md(f"""
    # **Jane Doe** 
    ---
    {app_tabs}
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ---
    ### 🏆 **How to publish this multi-tabbed webpage to the world (Free):**

    Since we are using GitHub Codespaces, you can turn this notebook into a real website in 3 steps:

    1.  **Export:** Open the **Terminal** (`Ctrl+`) and type the command below to export this notebook to the subfolder `docs` (with an `index.html` file created there):
        ```bash
        marimo export html-wasm Wk04x_MyPortfolio.py -o docs --sandbox
        ```
        - _Note_: data files must be placed in the subfolder `public` of the folder where the marimo notebook is located

    2.  **Push to GitHub:**
        *   Click the **Source Control** icon (on the left sidebar).
        *   Type a message (e.g., "My first website") and click **Commit**.
        *   Click **Sync Changes** (or Push).

    3.  **Activate Website:**
        *   Go to your repository page on **GitHub.com**.
        *   Click **Settings** (top bar) -> **Pages** (left sidebar).
        *   Under "Branch", select `docs` and click **Save**.
        *   Wait several minutes, refresh the page, and GitHub will give you a link (e.g., `https://bayesug-ai.github.io/repoAF1204-yourUsername/`).

    **You can now send that link to anyone, and your interactive dashboard will work on their phone or laptop!**
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ---

    _**Home Exercise**_

    - Read the following pages to learn more about
        - _Creating a GitHub Pages site_
            - https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site
        - How to include data when _exporting marimo notebook as html-wasm file_
            - https://docs.marimo.io/guides/exporting/#export-to-wasm-powered-html
    """)
    return


@app.cell
def _(pd):
    import os 
    from pathlib import Path

    # Extract repo name and construct path
    repo_name = os.getenv('GITHUB_REPOSITORY', '').split('/')[-1]  # "StudentVersion"
    workspace_root = Path('/workspaces') / repo_name

    data_file = workspace_root / "public" / "sp500_ZScore_avgCoDebt.csv"
    df_my = pd.read_csv(data_file)

    df_my
    return (os,)


@app.cell
def _(os):
    # Check all environment variables available
    #import os
    env_vars = {k: v for k, v in os.environ.items() if 'CODESPACE' in k or 'GITHUB' in k or 'WORKSPACE' in k}
    env_vars
    return


if __name__ == "__main__":
    app.run()

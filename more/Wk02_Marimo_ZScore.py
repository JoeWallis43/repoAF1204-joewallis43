# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "altair>=6.0.0",
#     "ipython>=9.8.0",
#     "marimo>=0.19.0",
#     "pyzmq>=27.1.0",
#     "yfinance>=0.2.66",
# ]
# ///

import marimo

__generated_with = "0.19.2"
app = marimo.App(
    width="medium",
    css_file="/usr/local/_marimo/custom.css",
    auto_download=["html"],
)


@app.cell
def _(mo):
    mo.md(r"""
    **Note:**

    - To create a new marimo notebook in VS Code, use the command palette (Ctrl+Shift+P or Cmd+Shift+P) and select `Create: New marimo notebook`".
        - This will open a new marimo notebook where you can start writing and executing your code.
    - To execute a code chunk in a marimo notebook, a kernel must have been selected first.
        - Select a kernel by clicking on the `Select Kernel` button in the top right corner of the marimo notebook and choose `marimo sandbox` from the dropdown list.

    ---
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## Compute and Visualize Altman Z-Score using Marimo
    *Focus: Computation, Data fetching, Interpretation, and Visualization*

    - **Overview:** Components of Z-score and required financial data

    - **Hands-on walk-through**
    """)
    return


@app.cell
def _():
    import marimo as mo
    return (mo,)


@app.cell
def _(mo):
    mo.md(r"""
    ---
    ### The Primitive Form (Compute Z-Score with Hardcoded Data)

    *Goal: Understand the Math before the Code.*

    **Task:**

    - Define function to compute Altman Z-Score
    - Compute Z-score with Hardcoded Data
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    #### Define function to calculate Altman Z-Score from input data
    """)
    return


@app.function
def Zscore(
    total_assets: float,
    current_assets: float,
    current_liab: float,
    retained_earnings: float,
    ebit: float,
    total_liab: float,
    sales: float,
    market_cap: float,
    ) -> float:  

    # Altman Z-Score Components
    WkCap2TA = (current_assets - current_liab) / total_assets
    RE2TA = retained_earnings / total_assets
    EBIT2TA = ebit / total_assets
    preferred_market_cap = 0  # assuming no preferred stock for simplification
    # Essentially, use only market capitalization (i.e., MV of Common Stock) for MVofStock below:
    MVofStock2BVofTL = (market_cap + preferred_market_cap) / total_liab 
    Sales2TA = sales / total_assets

    # Formula
    zscore = 1.2*WkCap2TA + 1.4*RE2TA + 3.3*EBIT2TA + 0.6*MVofStock2BVofTL + 1.0*Sales2TA

    return zscore


@app.cell
def _(mo):
    mo.md(r"""
    **Note:**

    In practice, the computation of Altman's Z-Score uses only the market value of common shares, instead of both preferred and common shares, because

    - Preferred stock is rare among public companies;
    - When issued, preferred shares are often not publicly traded (or have negligible liquidity), making a reliable market price unavailable.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    #### Compute Z-score with Hypothetical Company Data (Hardcoded)
    """)
    return


@app.cell
def _():

    zscore_0 = Zscore(
        total_assets=100000,
        current_assets=40000,
        current_liab=20000,
        retained_earnings=30000,
        ebit=15000,
        total_liab=50000,
        sales=120000,
        market_cap=80000,
        )

    print(f"The Z-Score is: {zscore_0:.2f}")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ---
    ### Iteration 1: Fetching Real Data
    *Goal: Replace hardcoded numbers with live data from Yahoo Finance.*

    **Task:**

    - Replace the hardcoded financial variables in this code. Use the `yfinance` library to fetch the Balance Sheet and Income Statement for 'AAPL' (Apple).
    - Extract the specific values needed for Total Assets, EBIT, Retained Earnings, etc., to calculate the Z-score dynamically.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    **Resulting Code:**
    """)
    return


@app.cell
def _():
    import yfinance as yf
    return (yf,)


@app.cell
def _(yf):
    # AAPL is the ticker of Apple Inc.'s stock
    stock_AAPL = yf.Ticker("AAPL")   

    # Define objects to fetch balance-sheet and income-statement financials from last available year (i.e., from the most recent column)
    bs_AAPL = stock_AAPL.balance_sheet.iloc[:, 0] # 0 means Most recent column
    is_AAPL = stock_AAPL.income_stmt.iloc[:, 0]
    return bs_AAPL, is_AAPL, stock_AAPL


@app.cell
def _(mo):
    mo.md(r"""
    #### The revised code below fetches Apple Inc.'s financials using yfinance and calculate its Z-score dynamically
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    _**Previous code copied here for contrast:**_

    ```python

    zscore_0 = Zscore(
        total_assets=100000,
        current_assets=40000,
        current_liab=20000,
        retained_earnings=30000,
        ebit=15000,
        market_cap=80000,
        total_liab=50000,
        sales=120000
        )

    print(f"The Z-Score is: {zscore_0:.2f}")

    ````
    """)
    return


@app.cell
def _(bs_AAPL, is_AAPL, mo, stock_AAPL):
    zscore_AAPL = Zscore(  
        # Fetch financials with the balance-sheet and income-statement objects
        total_assets = bs_AAPL.get('Total Assets'),
        current_assets = bs_AAPL.get('Current Assets'),
        current_liab = bs_AAPL.get('Current Liabilities'),
        retained_earnings = bs_AAPL.get('Retained Earnings'),
        total_liab = bs_AAPL.get('Total Liabilities Net Minority Interest'),
        ebit = is_AAPL.get('EBIT'), # Or Operating Income
        sales = is_AAPL.get('Total Revenue'),
        # Get live Market Cap data from stock.info dictionary
        market_cap = stock_AAPL.info.get('marketCap'),
        )  

    # Use marimo's .md() to display the Z-Score in a markdown format, instead of using Python's print statement
    mo.md(f"## Ticker: AAPL\n### Z-Score: **{zscore_AAPL:.2f}**")
    #print(f"The Z-Score is: {zscore_AAPL:.2f}") 
    return


@app.cell
def _(mo):
    mo.md(r"""
    _**Home exercise:**_

    - Read the articles below and give two examples of using the markdown syntax to format text.
        - https://commonmark.org/help
        - https://github.com/adam-p/markdown-here/wiki/Markdown-Cheatsheet    -
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    _**Class exercise:**_

    - Revise the code below and run it to see Nvidia's Z-Score.

    ```python

    # Replace ? and AAPL below by the ticker of Nvidia's stock
    stock_AAPL = yf.Ticker("?")

    # Define objects to fetch balance-sheet and income-statement financials from last available year (i.e., from the most recent column, indicated by 0)
    bs_AAPL = stock_AAPL.balance_sheet.iloc[:, 0]
    is_AAPL = stock_AAPL.income_stmt.iloc[:, 0]

    zscore_AAPL = Zscore(
        # Fetch financials with the balance-sheet and income-statement objects
        total_assets = bs_AAPL.get('Total Assets'),
        current_assets = bs_AAPL.get('Current Assets'),
        current_liab = bs_AAPL.get('Current Liabilities'),
        retained_earnings = bs_AAPL.get('Retained Earnings'),
        total_liab = bs_AAPL.get('Total Liabilities Net Minority Interest'),
        ebit = is_AAPL.get('EBIT'), # Or Operating Income
        sales = is_AAPL.get('Total Revenue'),
        # Get live Market Cap data from stock.info dictionary
        market_cap = stock_AAPL.info.get('marketCap'),
        )

    # Use marimo's .md() to display the Z-Score in a markdown format, instead of using Python's print statement
    mo.md(f"## Ticker: AAPL\n### Z-Score: **{zscore_AAPL:.2f}**")

    ```

    ---

    - To do so,
        - **Prompt to AI:** Give me the ticker of Nvidia's stock.
        - click the '+ Code' button below to create a new code chunk
        - double-click the current markdown chunk to copy-paste the code inside the opening and closing triple backticks (i.e., ```) into the newly created code chunk
        - revise the code there and click the play button of the code chunk to run the code.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ---
    ### Iteration 2: Scaling & User Input

    *Goal: Move from "One Script for Apple" to "A Tool for Any Company".*

    **Task:**

    - Create a text input box where the user can type any ticker.
    - Also, add logic to interpret the Z-Score by classifying it into 'Safe' (>2.99), 'Grey' (1.81-2.99), or 'Distress' (<1.81) and display the status in colors.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    #### Text Input Box for Ticker Symbol
    """)
    return


@app.cell
def _(mo):
    ticker_input = mo.ui.text(value="MSFT", label="Enter US Ticker:")
    mo.md(f"{ticker_input}") # Display the input box
    return (ticker_input,)


@app.cell
def _(mo):
    mo.md(r"""
    #### Display the value of ticker input
    """)
    return


@app.cell
def _(ticker_input):
    print(f"{ticker_input.value}")
    return


@app.cell
def _(ticker_input, yf):
    # This cell automatically re-runs when ticker_input changes!
    ticker = ticker_input.value
    stock = yf.Ticker(ticker)

    # Define objects to fetch balance-sheet and income-statement financials from last available year (i.e., from the most recent column)
    balance_sheet = stock.balance_sheet.iloc[:, 0] # 0 means Most recent column
    income_stmt = stock.income_stmt.iloc[:, 0]

    zscore = Zscore(  
        # Fetch financials with the balance-sheet and income-statement objects
        total_assets = balance_sheet.get('Total Assets'),
        current_assets = balance_sheet.get('Current Assets'),
        current_liab = balance_sheet.get('Current Liabilities'),
        retained_earnings = balance_sheet.get('Retained Earnings'),
        total_liab = balance_sheet.get('Total Liabilities Net Minority Interest'),
        ebit = income_stmt.get('EBIT'), # Or Operating Income
        sales = income_stmt.get('Total Revenue'),
        # Get live Market Cap data from stock.info dictionary
        market_cap = stock.info.get('marketCap'),
        )  
    return ticker, zscore


@app.cell
def _(mo):
    mo.md(r"""
    ### Display the ticker and Z-Score dynamically and indicate the financial health status in colors
    """)
    return


@app.cell
def _(mo, ticker, zscore):
    status = ""
    color = ""
    if zscore > 2.99:
        status = "SAFE ZONE"
        color = "green"
    elif zscore > 1.81:
        status = "GREY ZONE (Caution)"
        color = "orange"
    else:
        status = "DISTRESS ZONE"
        color = "red"

    # Display using Markdown/HTML
    mo.md(f"""
    ## Ticker: {ticker}
    ### Z-Score: {zscore:.2f}
    ### Status: <span style='color:{color}'>{status}</span>
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ---
    ### Iteration 3: Visual Gauge
    *Goal: Visualizing the score relative to the thresholds.*

    **Task:**
    - Create a visual gauge or bar chart showing the Z-Score relative to the zones.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    **Code (The Final Polish):**
    """)
    return


@app.cell
def _():
    import altair as alt
    import pandas as pd
    from IPython.display import display
    return alt, display, pd


@app.cell
def _(pd, ticker, zscore):
    # Create a DataFrame for the plot
    df = pd.DataFrame({'Score': [zscore], 'Label': [ticker]})
    return (df,)


@app.cell
def _(alt, df, display, pd, ticker):

    # Compute explicit color per row (robust; avoids nested alt.condition issues)
    df['Color'] = df['Score'].apply(lambda s: 'red' if s < 1.81 else ('orange' if s < 2.99 else 'green'))

    # The Base Bar (use the precomputed Color column)
    bar = alt.Chart(df).mark_bar(size=30).encode(
        x=alt.X('Score:Q', scale=alt.Scale(domain=[0, 12], clamp=True), title='Altman Z-Score',
        axis=alt.Axis(grid=False, domain=False)
        ),
        y=alt.Y('Label:N', title='Ticker'),
        color=alt.Color('Color:N', scale=None, legend=None)
    ).properties(width=500, height=80)

    # Zone boundary rules
    rule1 = alt.Chart(pd.DataFrame({'x': [1.81]})).mark_rule(color='red', strokeDash=[5,5]).encode(x='x:Q')
    rule2 = alt.Chart(pd.DataFrame({'x': [2.99]})).mark_rule(color='green', strokeDash=[5,5]).encode(x='x:Q')
    # Combine into layered chart
    chart = (bar + rule1 + rule2).properties(title=f"Altman Z-Score Analysis for {ticker}")

    # Display the chart in the notebook
    display(chart)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ### The /fix command

    - Use `/fix` to request the paired AI to correct any errors in the code
    """)
    return


if __name__ == "__main__":
    app.run()

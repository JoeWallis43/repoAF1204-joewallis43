# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "marimo>=0.19.0",
#     "pyzmq>=27.1.0",
# ]
# ///

import marimo

__generated_with = "0.19.2"
app = marimo.App()


@app.cell
def _():
    import marimo as mo
    return (mo,)


@app.cell
def _(mo):
    location = mo.ui.text(value="Planet 🌍", debounce=False)
    location
    return (location,)


@app.cell
def _(location, mo):
    mo.md(f"""
    Hello from {location.value}!
    """)
    return


if __name__ == "__main__":
    app.run()

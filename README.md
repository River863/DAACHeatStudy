# Surface Temperature Analytics Dashboard

A Python and Streamlit application for exploratory analysis of field measurements of surface temperature, developed in the context of community-based environmental research.

## Live dashboard
[Launch the interactive Streamlit dashboard](https://river863-daacheatstudy-app-ls6oge.streamlit.app/)

Select the fictional demonstration data option to explore the application without uploading research data.

## What the application does
- Imports CSV and Excel measurements using pandas.
- Normalizes column names, parses dates and numeric temperatures, and reshapes wide measurements into tidy long-form data.
- Compares asphalt, light gray aggregate, cooling sealant treatments, dirt and vegetation.
- Calculates mean temperatures, time-of-day summaries and observed temperature ranges.
- Produces interactive Plotly bar charts and box plots, descriptive summaries and downloadable JPEG figures.

## Run locally
```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

Upload `examples/synthetic_surface_temperatures.csv` to explore the workflow without using confidential field observations. The example values are fictional and must not be interpreted as research findings. Input temperatures are assumed to be Fahrenheit unless a unit column specifies F or C; Celsius values are converted to Fahrenheit.

## Research context and limitations
The dashboard supports descriptive surface-temperature analysis, not causal inference, spatial prediction or machine learning. Differences may reflect weather, sampling times and site conditions. This application is distinct from the graduate HOBO air-temperature study. Original community data and precise monitoring locations are not included.

## Tools
Python, pandas, Streamlit, Plotly.

## Research portfolio
https://shukerrah-research-portfolio.vercel.app/

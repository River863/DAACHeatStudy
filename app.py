from io import BytesIO

import pandas as pd
import plotly.express as px
import streamlit as st


st.set_page_config(page_title="DAAC Heat Study", layout="wide")

st.title("DAAC Heat Study Dashboard")
st.write("Upload your CSV or Excel file to view surface temperature figures.")

uploaded_file = st.file_uploader("Upload CSV or Excel file", type=["csv", "xlsx", "xls"])

use_demo = st.checkbox("Use fictional demonstration data", value=uploaded_file is None)
if uploaded_file is None and not use_demo:
    st.info("Upload your data file to begin.")
    st.stop()


try:
    if use_demo:
        from pathlib import Path
        df = pd.read_csv(Path(__file__).parent / "examples" / "synthetic_surface_temperatures.csv")
        st.warning("Fictional demonstration data — not research findings.")
    elif uploaded_file.name.lower().endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)
except Exception as exc:
    st.error(f"Unable to read input: {exc}")
    st.stop()

st.success("Data loaded successfully!")
st.dataframe(df.head())


df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace(" ", "_")
    .str.replace("/", "", regex=False)
)

rename_map = {
    "date": "date",
    "time_of_day": "time",
    "ambient_air_temperature": "ambient_temp",
    "cloud_cover": "cloud_cover",
    "wind_speed": "wind_speed",
    "black_aggregate__asphalt": "black_asphalt",
    "black_aggregate_asphalt": "black_asphalt",
    "light_gray_aggregate": "light_gray",
    "2_coats_white_cooling_sealant": "white_2_coats",
    "4_coats_white_cooling_sealant": "white_4_coats",
    "dirt": "dirt",
    "vegetation": "vegetation",
}

df.rename(columns=rename_map, inplace=True)

surface_cols = [
    "black_asphalt",
    "light_gray",
    "white_2_coats",
    "white_4_coats",
    "dirt",
    "vegetation",
]

surface_cols = [c for c in surface_cols if c in df.columns]
if not surface_cols:
    st.error("No recognized surface-temperature columns found.")
    st.stop()
if "unit" in df.columns:
    units = df["unit"].astype(str).str.strip().str.upper().str.replace("°", "", regex=False)
    if not units.isin(["F", "C"]).all():
        st.error("Temperature units must be F or C.")
        st.stop()
else:
    units = pd.Series("F", index=df.index)
    st.caption("No unit column supplied; assuming Fahrenheit.")

if "date" in df.columns:
    df["date"] = pd.to_datetime(df["date"], errors="coerce")

for col in ["ambient_temp"] + surface_cols:
    if col in df.columns:
        df[col] = (
            df[col]
            .astype(str)
            .str.replace("F", "", regex=False)
            .str.strip()
        )
        df[col] = pd.to_numeric(df[col], errors="coerce")
        df.loc[units.eq("C"), col] = df.loc[units.eq("C"), col] * 9 / 5 + 32

if "time" in df.columns:
    df["time"] = df["time"].astype(str).str.strip().str.lower()
    df["time"] = pd.Categorical(
        df["time"],
        categories=["8a", "3p", "7p"],
        ordered=True,
    )

id_vars = [
    c for c in ["date", "time", "ambient_temp", "cloud_cover", "wind_speed"]
    if c in df.columns
]

long_df = df.melt(
    id_vars=id_vars,
    value_vars=surface_cols,
    var_name="surface",
    value_name="surface_temp",
)

surface_names = {
    "black_asphalt": "Black Aggregate / Asphalt",
    "light_gray": "Light Gray Aggregate",
    "white_2_coats": "2 Coats White Cooling Sealant",
    "white_4_coats": "4 Coats White Cooling Sealant",
    "dirt": "Dirt",
    "vegetation": "Vegetation",
}

long_df["surface"] = long_df["surface"].map(surface_names)
long_df = long_df.dropna(subset=["surface", "surface_temp"])
if long_df.empty:
    st.error("No valid numeric surface temperatures found.")
    st.stop()


def style_figure(fig):
    fig.update_layout(
        title=dict(text=""),
        font=dict(size=15),
        legend_title_text="Surface Type",
        margin=dict(t=20, b=190, l=80, r=40),
        hovermode="closest",
        height=750,
    )

    fig.update_xaxes(
        title_font=dict(size=16),
        tickfont=dict(size=12),
        tickangle=0,
        automargin=True,
    )

    fig.update_yaxes(
        title_font=dict(size=16),
        tickfont=dict(size=13),
        automargin=True,
    )

    return fig


def top_bottom_text(data, value_col):
    top = data.loc[data[value_col].idxmax()]
    bottom = data.loc[data[value_col].idxmin()]
    return top, bottom


def create_download_jpg(fig, black_and_white=False):
    fig = style_figure(fig)

    fig.update_layout(
        width=1800,
        height=1000,
        margin=dict(t=30, b=260, l=100, r=60),
    )

    if black_and_white:
        fig.update_layout(
            colorway=[
                "#000000",
                "#333333",
                "#666666",
                "#888888",
                "#AAAAAA",
                "#CCCCCC",
            ]
        )

        for trace in fig.data:
            if hasattr(trace, "marker"):
                trace.marker.color = None
            if hasattr(trace, "line"):
                trace.line.color = "black"

    chart_bytes = fig.to_image(
        format="jpg",
        width=1800,
        height=1000,
        scale=2,
    )

    output = BytesIO(chart_bytes)
    output.seek(0)
    return output


def show_figure(title, fig, purpose, finding):
    st.markdown(
        f"<h1 style='text-align:center; font-size:48px;'>{title}</h1>",
        unsafe_allow_html=True,
    )

    st.markdown("### What this figure shows")
    st.write(purpose)

    fig = style_figure(fig)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Key Findings / Why This Figure Is Important")
    st.write(finding)

    try:
        download_type = st.radio(
            "Download Style",
            ["Color", "Black & White"],
            horizontal=True,
        )

        black_and_white = download_type == "Black & White"

        jpg = create_download_jpg(
            fig,
            black_and_white=black_and_white,
        )

        file_style = "BW" if black_and_white else "COLOR"

        st.download_button(
            label=f"Download {download_type} Figure",
            data=jpg,
            file_name=title.replace(" ", "_").replace("/", "_") + f"_{file_style}.jpg",
            mime="image/jpeg",
        )

    except Exception as e:
        st.error("JPG download failed.")
        st.caption(str(e))


figure_choice = st.selectbox(
    "Choose a figure",
    [
        "1. Average Surface Temperature Bar Chart",
        "2. Surface Temperature by Time of Day",
        "3. Temperature Spread by Surface",
    ],
)


if figure_choice == "1. Average Surface Temperature Bar Chart":
    title = "Average Surface Temperature Bar Chart"

    summary = (
        long_df.groupby("surface", as_index=False)["surface_temp"]
        .mean()
        .sort_values("surface_temp", ascending=False)
    )

    fig = px.bar(
        summary,
        x="surface",
        y="surface_temp",
        text="surface_temp",
        labels={
            "surface": "Surface Type",
            "surface_temp": "Average Surface Temperature (°F)",
        },
    )

    fig.update_traces(texttemplate="%{text:.1f}°F", textposition="outside")

    top, bottom = top_bottom_text(summary, "surface_temp")
    difference = top["surface_temp"] - bottom["surface_temp"]

    purpose = (
        "This figure compares the overall average temperature for each surface type "
        "using the uploaded data."
    )

    finding = (
        f"The hottest surface was {top['surface']} with an average temperature of "
        f"{top['surface_temp']:.1f}°F. The coolest surface was {bottom['surface']} "
        f"with an average temperature of {bottom['surface_temp']:.1f}°F. The difference "
        f"between the hottest and coolest surfaces was {difference:.1f}°F."
    )

    show_figure(title, fig, purpose, finding)


elif figure_choice == "2. Surface Temperature by Time of Day":
    title = "Surface Temperature by Time of Day"
    if "time" not in long_df or long_df["time"].dropna().empty:
        st.warning("No recognized time-of-day values available.")
        st.stop()

    summary = (
        long_df.groupby(["time", "surface"], as_index=False)["surface_temp"]
        .mean()
    )

    fig = px.bar(
        summary,
        x="time",
        y="surface_temp",
        color="surface",
        barmode="group",
        labels={
            "time": "Time of Day",
            "surface_temp": "Average Surface Temperature (°F)",
            "surface": "Surface Type",
        },
    )

    time_summary = (
        long_df.groupby("time", as_index=False)["surface_temp"]
        .mean()
        .dropna()
    )

    top_time, bottom_time = top_bottom_text(time_summary, "surface_temp")

    surface_summary = (
        long_df.groupby("surface", as_index=False)["surface_temp"]
        .mean()
        .sort_values("surface_temp", ascending=False)
    )

    hottest_surface = surface_summary.iloc[0]

    purpose = (
        "This figure shows how average surface temperatures changed by time of day "
        "for each surface type."
    )

    finding = (
        f"The warmest time of day overall was {top_time['time']} with an average surface "
        f"temperature of {top_time['surface_temp']:.1f}°F. The coolest time was "
        f"{bottom_time['time']} with an average of {bottom_time['surface_temp']:.1f}°F. "
        f"Across the uploaded data, {hottest_surface['surface']} had the highest overall "
        f"average temperature."
    )

    show_figure(title, fig, purpose, finding)


elif figure_choice == "3. Temperature Spread by Surface":
    title = "Temperature Spread by Surface"

    fig = px.box(
        long_df,
        x="surface",
        y="surface_temp",
        color="surface",
        labels={
            "surface": "Surface Type",
            "surface_temp": "Surface Temperature (°F)",
        },
    )

    spread = (
        long_df.groupby("surface")["surface_temp"]
        .agg(["min", "max", "mean"])
        .reset_index()
    )

    spread["range"] = spread["max"] - spread["min"]

    widest = spread.loc[spread["range"].idxmax()]
    narrowest = spread.loc[spread["range"].idxmin()]
    hottest = spread.loc[spread["mean"].idxmax()]

    purpose = (
        "This box plot shows the spread, median, and variability of temperatures "
        "for each surface type."
    )

    finding = (
        f"{widest['surface']} had the widest temperature spread, ranging "
        f"{widest['range']:.1f}°F between its lowest and highest recorded values. "
        f"{narrowest['surface']} had the smallest spread, ranging "
        f"{narrowest['range']:.1f}°F. Based on average temperature, "
        f"{hottest['surface']} was the hottest surface overall."
    )

    show_figure(title, fig, purpose, finding)

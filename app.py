# INSTRUCTIONS:
# 1. Open a "Terminal" by: View --> Terminal OR just the "Terminal" through the hamburger menu
# 2. run in terminal with: streamlit run app.py
# 3. click the "Open in Browser" link that pops up OR click on "Ports" and copy the URL
# 4. Open a Simple Browswer with View --> Command Palette --> Simple Browser: Show
# 5. use the URL from prior steps as intput into this simple browser


import streamlit as st
import pandas as pd
import altair as alt

st.title("Streamlit App for IS445: ID23358")

st.text("The URL for this app is: https://is445demo-snc3cjgwbgx6bkelfbrkyr.streamlit.app")

# -----------------------------------------------------------------------------
# Load the BFRO Bigfoot sighting reports dataset.
# Note: this is the SAME dataset I used in Homework #5, but the visualizations
# below are new — I am NOT reusing the plots from Homework #5.
# -----------------------------------------------------------------------------
@st.cache_data
def load_data():
    url = "https://raw.githubusercontent.com/UIUC-iSchool-DataViz/is445_data/main/bfro_reports_fall2022.csv"
    df = pd.read_csv(url)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["year"] = df["date"].dt.year
    df = df.dropna(subset=["year", "classification", "state", "season", "latitude", "longitude"])
    df["year"] = df["year"].astype(int)
    return df

df = load_data()

st.header("BFRO Bigfoot Sighting Reports")
st.markdown(
    "The Bigfoot Field Researchers Organization (BFRO) collects public reports of "
    "alleged Bigfoot sightings across the United States. This app presents two new "
    "views of that dataset that I did NOT use in Homework #5: a seasonal breakdown "
    "by report classification, and an interactive year-filtered sightings map."
)

# =============================================================================
# PLOT 1 (static): Reports by Season and BFRO Classification
# =============================================================================
st.subheader("Plot 1: Reports by Season and Classification")

season_order = ["Spring", "Summer", "Fall", "Winter"]
season_data = df[df["season"].isin(season_order)]

chart1 = (
    alt.Chart(season_data)
    .mark_bar()
    .encode(
        x=alt.X("season:N", sort=season_order, title="Season"),
        y=alt.Y("count():Q", title="Number of Reports"),
        color=alt.Color(
            "classification:N",
            scale=alt.Scale(scheme="tableau10"),
            title="Classification",
        ),
        xOffset=alt.XOffset("classification:N"),
        tooltip=["season", "classification", alt.Tooltip("count():Q", title="Reports")],
    )
    .properties(width=600, height=400, title="BFRO Reports by Season and Classification")
)

st.altair_chart(chart1, use_container_width=True)

st.markdown(
    "**About Plot 1.** This grouped bar chart breaks the BFRO reports down by **season** "
    "(nominal, ordered Spring → Winter) and splits each season's bar by BFRO **classification** "
    "(Class A = clear sighting, Class B = indirect evidence, Class C = secondhand). I chose a "
    "grouped bar instead of a stacked bar so viewers can compare Class A, B, and C counts "
    "side-by-side within one season, which a stack would make harder. Season is on the x-axis "
    "with an explicit sort so winter does not land before spring alphabetically, and the "
    "`tableau10` categorical scheme gives three clearly distinct hues without implying a ranking "
    "between classifications. The chart surfaces a clear seasonal pattern: Summer and Fall see "
    "the most reports overall, and Class A (visual) and Class B (indirect) stay roughly tied "
    "across seasons, while Class C is almost invisible. If I had more time I would add a "
    "normalized version (percentage of each season) so seasons with very different totals could "
    "be compared on the same scale."
)

# =============================================================================
# PLOT 2 (interactive via Streamlit): Sightings map filtered by year range
# =============================================================================
st.subheader("Plot 2: Sightings Map Filtered by Year")

min_year = int(df["year"].min())
max_year = int(df["year"].max())

# The interactivity comes from a Streamlit slider that filters the data before
# it is passed to Altair. This goes beyond Altair's built-in pan/zoom/tooltip.
year_range = st.slider(
    "Select year range for the map:",
    min_value=min_year,
    max_value=max_year,
    value=(2000, 2015),
    step=1,
)

filtered = df[(df["year"] >= year_range[0]) & (df["year"] <= year_range[1])]

st.text(f"Showing {len(filtered):,} reports from {year_range[0]} to {year_range[1]}.")

chart2 = (
    alt.Chart(filtered)
    .mark_circle(opacity=0.5)
    .encode(
        longitude="longitude:Q",
        latitude="latitude:Q",
        color=alt.Color(
            "classification:N",
            scale=alt.Scale(scheme="tableau10"),
            title="Classification",
        ),
        size=alt.value(40),
        tooltip=["state", "season", "year", "classification"],
    )
    .properties(width=700, height=450, title="BFRO Sightings in the Selected Year Range")
    .project(type="albersUsa")
)

st.altair_chart(chart2, use_container_width=True)

st.markdown(
    "**About Plot 2.** This map plots every BFRO report in the selected year range as a "
    "point positioned by its reported **latitude** and **longitude** (both quantitative), "
    "colored by **classification** (nominal, same `tableau10` palette as Plot 1 for "
    "consistency). The interactivity is a **Streamlit year-range slider** that filters the "
    "dataframe before it reaches Altair — this is real interactivity beyond Altair's built-in "
    "pan/zoom or tooltip, because it changes which rows are drawn at all. I used an "
    "`albersUsa` projection because it preserves area for the continental US, and I set "
    "opacity to 0.5 so overlapping markers in dense regions (the Pacific Northwest, the Ohio "
    "Valley) read as darker clusters rather than one solid blob. Dragging the slider makes a "
    "real pattern visible: reports concentrate on the West Coast and the eastern half of the "
    "country throughout, but the 2004–2008 window shows a noticeable jump in total density. "
    "If I had more time I would add a state-level choropleth layer behind the points so the "
    "viewer could also see per-state rates, and I would clip stray points outside the US bounds."
)

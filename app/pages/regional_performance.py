import plotly.express as px
import streamlit as st


st.header("Regional performance")
filtered = st.session_state["filtered_claims"]

st.subheader("Claim duration by region")
located = filtered[
    filtered["latitude"].between(-90, 90)
    & filtered["longitude"].between(-180, 180)
    & (filtered["region"] != "Unknown")
]
markers = located.groupby("region", as_index=False).agg(
    latitude=("latitude", "mean"),
    longitude=("longitude", "mean"),
    claims=("region", "size"),
    median_days=("days_open", "median"),
).dropna(subset=["median_days"])
if markers.empty:
    st.info("No regional locations with duration data match the selected filters.")
else:
    st.caption("Marker size shows claim count. Colour shows median days open for mapped claims.")
    st.plotly_chart(px.scatter_map(
        markers, lat="latitude", lon="longitude", color="median_days", size="claims",
        hover_name="region",
        hover_data={"latitude": False, "longitude": False, "median_days": ":.1f"},
        labels={"claims": "Mapped claims", "median_days": "Median days open"},
        color_continuous_scale="Teal", map_style="carto-positron", center={"lat": 54.5, "lon": -3.5}, zoom=4.5,
    ))

st.subheader("Regional breakdown")
regional = filtered.groupby("region", as_index=False).agg(
    claims=("region", "size"),
    total_paid=("total_paid", lambda amounts: amounts.sum(min_count=1)),
    median_days_open=("days_open", "median"),
    median_days_to_report=("days_to_report", "median"),
).sort_values(["claims", "region"], ascending=[False, True])
st.dataframe(
    regional,
    hide_index=True,
    column_config={
        "region": "Region",
        "claims": st.column_config.NumberColumn("Claims", format="localized"),
        "total_paid": st.column_config.NumberColumn("Total paid", format="%.2f"),
        "median_days_open": st.column_config.NumberColumn("Median days open", format="%.1f"),
        "median_days_to_report": st.column_config.NumberColumn("Median days to report", format="%.1f"),
    },
)

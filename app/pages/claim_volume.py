import plotly.express as px
import streamlit as st


COLORS = ["#2563EB", "#0F766E", "#B45309", "#7C3AED", "#BE185D"]

st.header("Claim volume")
filtered = st.session_state["filtered_claims"]

trend, breakdown = st.columns([2, 1])
with trend:
    st.subheader("Claims reported over time")
    dated = filtered.dropna(subset=["reported_date"])
    if dated.empty:
        st.info("No report dates for the selected claims.")
    else:
        interval = st.segmented_control("Group by", ["Month", "Year"], default="Month",
                                        selection_mode="single")
        frequency = "Y" if interval == "Year" else "M"
        periods = dated["reported_date"].dt.to_period(frequency).dt.start_time
        counts = periods.value_counts().sort_index().rename_axis("period").reset_index(name="Claims")
        chart = px.bar(counts, x="period", y="Claims", color_discrete_sequence=COLORS,
                       labels={"period": "Report period"})
        date_format = "%Y" if frequency == "Y" else "%b %Y"
        chart.update_traces(hovertemplate=f"%{{x|{date_format}}}<br>Claims: %{{y:,}}<extra></extra>")
        chart.update_xaxes(tickformat=date_format)
        chart.update_yaxes(rangemode="tozero")
        st.plotly_chart(chart)
    missing_dates = len(filtered) - len(dated)
    if missing_dates:
        st.caption(f"{missing_dates:,} claims without a report date are excluded from this chart.")
with breakdown:
    st.subheader("Claims by status")
    status = filtered["status"].value_counts().sort_values().rename_axis("Status").reset_index(name="Claims")
    chart = px.bar(status, x="Claims", y="Status", orientation="h", text_auto=True,
                   color_discrete_sequence=[COLORS[1]])
    st.plotly_chart(chart)

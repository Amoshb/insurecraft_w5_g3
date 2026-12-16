import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


COLORS = ["#2563EB", "#0F766E", "#B45309", "#7C3AED", "#BE185D"]

st.header("Processing times")
filtered = st.session_state["filtered_claims"]

st.caption("Days open runs from report to closure or the model cut-off. "
           "Status is the claim’s current status. Measuring time in a status requires stage history.")
st.caption("The 90th percentile is the time at or below which 90% of measured claims fall.")
measure = st.segmented_control(
    "Duration", ["Days open", "Days to report"], default="Days open", selection_mode="single",
)
measure = measure or "Days open"
field = "days_to_report" if measure == "Days to report" else "days_open"
measured = filtered.dropna(subset=[field])
if measured.empty:
    st.info("No timing data for the selected claims and duration.")
else:
    st.subheader("Timing by peril and current status")
    statistic = st.selectbox("Compare by", ["Median", "90th percentile"])
    groups = measured.groupby(["peril", "status"])[field].agg(
        median_days="median", p90_days=lambda days: days.quantile(0.9), claims="size",
    ).reset_index()
    value = "median_days" if statistic == "Median" else "p90_days"
    days = groups.pivot(index="peril", columns="status", values=value)
    counts = groups.pivot(index="peril", columns="status", values="claims").reindex_like(days)
    heatmap = go.Figure(go.Heatmap(
        x=days.columns, y=days.index, z=days.to_numpy(dtype=float),
        customdata=counts.to_numpy(dtype=float),
        colorscale="YlOrRd", zmin=0, colorbar={"title": "Days"},
        hoverongaps=False,
        hovertemplate=(
            "Peril: %{y}<br>Status: %{x}<br>"
            f"{statistic}: %{{z:.1f}} days<br>"
            "Measured claims: %{customdata:,.0f}<extra></extra>"
        ),
    ))
    heatmap.update_layout(
        xaxis_title="Current status", yaxis_title="Peril",
        height=max(340, 120 + 35 * len(days)),
    )
    heatmap.update_yaxes(autorange="reversed")
    st.plotly_chart(heatmap)

    with st.expander("Rank peril and status groups"):
        st.dataframe(
            groups.sort_values([value, "claims"], ascending=False),
            hide_index=True,
            column_config={
                "peril": "Peril",
                "status": "Current status",
                "median_days": st.column_config.NumberColumn("Median days", format="%.1f"),
                "p90_days": st.column_config.NumberColumn("90th-percentile days", format="%.1f"),
                "claims": "Measured claims",
            },
        )

    st.subheader("Claim timing by status")
    summary = measured.groupby("status")[field].agg(
        Median="median", p90=lambda days: days.quantile(0.9), Measured="size",
    ).reset_index()
    timing = summary.rename(columns={"p90": "90th percentile"}).melt(
        id_vars=["status", "Measured"], var_name="Statistic", value_name="Days",
    )
    chart = px.bar(
        timing, x="Days", y="status", color="Statistic", barmode="group",
        labels={"status": "Status", "Days": measure}, color_discrete_sequence=COLORS,
        hover_data={"Measured": ":,", "Days": ":.1f"},
    )
    st.plotly_chart(chart)

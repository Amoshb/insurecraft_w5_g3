import plotly.express as px
import streamlit as st


st.header("Payments")
claims = st.session_state["filtered_claims"].dropna(subset=["total_paid"])
if claims.empty:
    st.info("No payment amounts are available for the selected claims.")
else:
    label = st.selectbox("Compare payments by", ["Peril", "Region", "Status"])
    column = label.lower()
    totals = (
        claims.groupby(column, as_index=False)["total_paid"].sum()
        .sort_values("total_paid")
    )
    st.subheader("Total paid")
    st.plotly_chart(px.bar(
        totals, x="total_paid", y=column, orientation="h",
        labels={"total_paid": "Total paid", column: label},
        color_discrete_sequence=["#2563EB"],
    ))

    positive = claims[claims["total_paid"] > 0]
    st.subheader("Typical payout")
    if positive.empty:
        st.info("No claims with a positive payment amount match the current filters.")
    else:
        typical = positive.groupby(column)["total_paid"].agg(
            median_paid="median", claims="size",
        ).reset_index().sort_values("median_paid")
        st.caption("Median total paid per claim, for claims with a positive payment amount.")
        st.plotly_chart(px.bar(
            typical, x="median_paid", y=column, orientation="h",
            labels={"median_paid": "Median paid", column: label, "claims": "Claims"},
            hover_data={"claims": ":,", "median_paid": ":,.2f"},
            color_discrete_sequence=["#0F766E"],
        ))

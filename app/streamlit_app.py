import pandas as pd
import streamlit as st
from sqlalchemy.exc import ArgumentError, DBAPIError, OperationalError

from config import get_settings
from db import COLUMNS, load_claims


st.set_page_config(page_title="InsureCraft Claims Dashboard", page_icon="📊", layout="wide")


@st.cache_data(ttl=300, show_spinner="Loading claims…")
def load_data(source_db_url: str, schema: str, source: str) -> pd.DataFrame:
    return load_claims(source_db_url, schema, source)


def demo_claims():
    return pd.DataFrame(
        [
            ("London", "Flood", "Closed", "2025-02-14", 2, 22, 2600, 51.51, -0.12),
            ("North West", "Storm", "Closed", "2025-11-08", 4, 36, 7200, 53.48, -2.24),
            ("London", "Storm", "Open", "2026-01-19", 1, 56, 800, 51.49, -0.08),
            ("North West", "Flood", "Open", "2026-04-21", 5, 18, 0, 53.45, -2.28),
            ("South West", "Storm", "Closed", "2026-06-10", 2, 13, 3700, 51.45, -2.58),
            (None, "Flood", "Open", "2026-07-01", 3, 9, 0, None, None),
        ],
        columns=COLUMNS,
    )


page = st.navigation([
    st.Page("pages/claim_volume.py", title="Claim volume", default=True),
    st.Page("pages/processing_times.py", title="Processing times", url_path="processing"),
    st.Page("pages/payments.py", title="Payments", url_path="payments"),
    st.Page("pages/regional_performance.py", title="Regional performance", url_path="regions"),
])

st.title("InsureCraft Claims Dashboard")
settings = get_settings()
if settings.source_db_url:
    try:
        claims = load_data(settings.source_db_url, settings.target_schema, settings.claims_table)
    except (ArgumentError, ValueError):
        st.error("Check that the database setting contains a valid PostgreSQL connection URL.")
        st.stop()
    except DBAPIError as error:
        code = getattr(error.orig, "pgcode", None)
        if isinstance(error, OperationalError) and not code:
            st.error("Could not connect to PostgreSQL. Check your connection URL against DBeaver.")
        else:
            messages = {
                "42P01": "PostgreSQL could not find the configured table or view.",
                "3F000": "PostgreSQL could not find the configured schema.",
                "42703": "The source is missing a column required by the dashboard.",
                "42501": "The database user lacks permission to read the source.",
            }
            st.error(messages.get(code, f"PostgreSQL could not load claims (SQLSTATE {code or 'unavailable'})."))
            st.text(f"Configured source: {settings.target_schema}.{settings.claims_table}")
        st.stop()
else:
    st.info("Demo data · Synthetic claims for reviewing the dashboard.")
    claims = demo_claims()

if claims.empty:
    st.info("No claims are available.")
    st.stop()

claims["reported_date"] = pd.to_datetime(claims["reported_date"], errors="coerce")
claims["year"] = claims["reported_date"].dt.year.astype("Int64")
for column in ("region", "peril", "status"):
    claims[column] = claims[column].astype("string").str.strip().replace("", pd.NA).fillna("Unknown")
for column in ("days_to_report", "days_open", "total_paid", "latitude", "longitude"):
    claims[column] = pd.to_numeric(claims[column], errors="coerce")

for column in ("days_to_report", "days_open"):
    claims[column] = claims[column].where(claims[column].ge(0))

FILTERS = (
    ("region", "Region", "regions"),
    ("peril", "Peril", "perils"),
    ("status", "Status", "statuses"),
    ("year", "Report year", "years"),
)


def reset_filters():
    for column, _, _ in FILTERS:
        st.session_state.pop(f"filter_{column}", None)


st.sidebar.header("Dashboard filters")
st.sidebar.caption("These filters apply to all pages. Leave a filter blank to include all values.")
st.sidebar.button("Reset filters", on_click=reset_filters)
filtered = claims
for column, label, plural in FILTERS:
    options = sorted(claims[column].dropna().unique())
    selected = st.sidebar.multiselect(
        label, options, placeholder=f"All {plural}", key=f"filter_{column}",
    )
    if selected:
        filtered = filtered[filtered[column].isin(selected)]

st.caption(f"Showing {len(filtered):,} of {len(claims):,} claims")
if filtered.empty:
    st.info("No claims match the selected filters.")
    st.stop()


def format_days(days):
    return f"{days:,.1f} days" if pd.notna(days) else "N/A"


def format_amount(amount):
    return f"{amount:,.2f}" if pd.notna(amount) else "N/A"


count, paid, duration, reporting = st.columns(4)
count.metric("Total claims", f"{len(filtered):,}", border=True)
paid.metric("Total paid", format_amount(filtered["total_paid"].sum(min_count=1)), border=True)
duration.metric(
    "Median days open", format_days(filtered["days_open"].median()), border=True,
    help="From report to closure, or to the model’s cut-off date for claims without a closure date.",
)
reporting.metric(
    "Median time to report", format_days(filtered["days_to_report"].median()), border=True,
    help="From loss to report. Missing or negative durations are excluded from timing metrics.",
)

st.session_state["filtered_claims"] = filtered
page.run()

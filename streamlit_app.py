import os
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import create_engine, text


BASE_DIR = Path(__file__).parent
DEFAULT_DB_URL = f"sqlite:///{(BASE_DIR / 'phonepe.db').as_posix()}"


@st.cache_resource
def get_engine():
    db_url = os.environ.get("DATABASE_URL", DEFAULT_DB_URL)
    return create_engine(db_url, future=True)


def qdf(sql: str, **params) -> pd.DataFrame:
    eng = get_engine()
    with eng.connect() as conn:
        return pd.read_sql(text(sql), conn, params=params)


st.set_page_config(page_title="PhonePe Transaction Insights", layout="wide")
st.title("PhonePe Transaction Insights Dashboard")

st.caption(
    "Backed by SQL tables loaded from `data/`. "
    "Run `python etl_load_to_db.py` first to build `phonepe.db` (or set `DATABASE_URL` for Postgres)."
)


years = qdf("SELECT DISTINCT year FROM Aggregated_transaction ORDER BY year")["year"].dropna().astype(int).tolist()
if not years:
    st.error("No data found in DB. Run `python etl_load_to_db.py` first.")
    st.stop()

cols = st.columns(4)
with cols[0]:
    year = st.selectbox("Year", years, index=len(years) - 1)
with cols[1]:
    quarter = st.selectbox("Quarter", [1, 2, 3, 4], index=3)
with cols[2]:
    view = st.selectbox("View", ["India overview", "State drilldown", "Districts (map)", "Top pincodes"])
with cols[3]:
    metric = st.selectbox("Metric", ["txn_amount", "txn_count"], index=0)


if view == "India overview":
    st.subheader("India overview")

    trend = qdf(
        """
        SELECT year, quarter,
               SUM(txn_amount) AS txn_amount,
               SUM(txn_count) AS txn_count
        FROM Aggregated_transaction
        GROUP BY year, quarter
        ORDER BY year, quarter
        """
    )
    trend["period"] = trend["year"].astype(int).astype(str) + "-Q" + trend["quarter"].astype(int).astype(str)
    fig = px.line(trend, x="period", y=metric, markers=True, title=f"Trend over time ({metric})")
    st.plotly_chart(fig, width="stretch")

    cat = qdf(
        """
        SELECT category,
               SUM(txn_amount) AS txn_amount,
               SUM(txn_count) AS txn_count
        FROM Aggregated_transaction
        GROUP BY category
        ORDER BY txn_amount DESC
        """
    )
    fig2 = px.bar(cat, x=metric, y="category", orientation="h", title=f"Category contribution ({metric})")
    st.plotly_chart(fig2, width="stretch")

    top_states = qdf(
        """
        SELECT state,
               SUM(txn_amount) AS txn_amount,
               SUM(txn_count) AS txn_count
        FROM Aggregated_transaction
        GROUP BY state
        ORDER BY txn_amount DESC
        LIMIT 15
        """
    )
    fig3 = px.bar(top_states, x=metric, y="state", orientation="h", title=f"Top states overall ({metric})")
    st.plotly_chart(fig3, width="stretch")


elif view == "State drilldown":
    st.subheader("State drilldown")
    states = qdf("SELECT DISTINCT state FROM Aggregated_transaction ORDER BY state")["state"].dropna().tolist()
    state = st.selectbox("State", states, index=0)

    st.write("**State-quarter totals (all categories)**")
    sq = qdf(
        """
        SELECT year, quarter,
               SUM(txn_amount) AS txn_amount,
               SUM(txn_count) AS txn_count
        FROM Aggregated_transaction
        WHERE state = :state
        GROUP BY year, quarter
        ORDER BY year, quarter
        """,
        state=state,
    )
    sq["period"] = sq["year"].astype(int).astype(str) + "-Q" + sq["quarter"].astype(int).astype(str)
    st.plotly_chart(px.line(sq, x="period", y=metric, markers=True, title=f"{state}: trend ({metric})"), width="stretch")

    st.write("**Category split for selected year/quarter**")
    cat = qdf(
        """
        SELECT category,
               SUM(txn_amount) AS txn_amount,
               SUM(txn_count) AS txn_count
        FROM Aggregated_transaction
        WHERE state = :state AND year = :year AND quarter = :quarter
        GROUP BY category
        ORDER BY txn_amount DESC
        """,
        state=state, year=int(year), quarter=int(quarter)
    )
    st.plotly_chart(px.bar(cat, x=metric, y="category", orientation="h", title=f"{state} {year}-Q{quarter}: category ({metric})"), width="stretch")

    st.write("**User brands (if available)**")
    brands = qdf(
        """
        SELECT brand, SUM(user_count) AS user_count
        FROM Aggregated_user
        WHERE state = :state AND year = :year AND quarter = :quarter AND brand IS NOT NULL
        GROUP BY brand
        ORDER BY user_count DESC
        LIMIT 15
        """,
        state=state, year=int(year), quarter=int(quarter)
    )
    if brands.empty:
        st.info("No Aggregated_user rows for this state-quarter in DB.")
    else:
        st.plotly_chart(px.bar(brands, x="user_count", y="brand", orientation="h", title="Top device brands by users"), width="stretch")

    st.write("**Insurance (if available)**")
    ins = qdf(
        """
        SELECT SUM(ins_amount) AS ins_amount, SUM(ins_count) AS ins_count
        FROM Aggregated_insurance
        WHERE state = :state AND year = :year AND quarter = :quarter
        """,
        state=state, year=int(year), quarter=int(quarter)
    )
    st.dataframe(ins, width="stretch")


elif view == "Districts (map)":
    st.subheader("Districts (map hover data)")
    states = qdf("SELECT DISTINCT state FROM Map_map ORDER BY state")["state"].dropna().tolist()
    if not states:
        st.error("No Map_map data loaded. Ensure `data/map/transaction/...` exists then rerun ETL.")
        st.stop()
    state = st.selectbox("State", states, index=0)

    dist = qdf(
        """
        SELECT district,
               SUM(txn_amount) AS txn_amount,
               SUM(txn_count) AS txn_count
        FROM Map_map
        WHERE state = :state AND year = :year AND quarter = :quarter
        GROUP BY district
        ORDER BY txn_amount DESC
        """,
        state=state, year=int(year), quarter=int(quarter)
    )
    if dist.empty:
        st.info("No district rows for this selection.")
    else:
        st.plotly_chart(px.bar(dist.head(20), x=metric, y="district", orientation="h", title=f"{state} {year}-Q{quarter}: top districts ({metric})"), width="stretch")
        st.dataframe(dist, width="stretch")


else:  # Top pincodes
    st.subheader("Top pincodes (Top_map)")
    pins = qdf(
        """
        SELECT entity AS pincode,
               SUM(txn_amount) AS txn_amount,
               SUM(txn_count) AS txn_count
        FROM Top_map
        WHERE level = 'pincode' AND year = :year AND quarter = :quarter
        GROUP BY entity
        ORDER BY txn_amount DESC
        LIMIT 20
        """,
        year=int(year), quarter=int(quarter)
    )
    st.plotly_chart(px.bar(pins, x=metric, y="pincode", orientation="h", title=f"{year}-Q{quarter}: top pincodes ({metric})"), width="stretch")
    st.dataframe(pins, width="stretch")


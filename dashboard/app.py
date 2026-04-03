from __future__ import annotations

import os

import pandas as pd
import requests
import streamlit as st

API_BASE = os.getenv("DASHBOARD_API_BASE", "http://api:8000")

st.set_page_config(page_title="Career Intelligence Dashboard", layout="wide")
st.title("Career Intelligence Dashboard")
st.caption("Demo dashboard for SQL-backed resume/job analytics.")

left, right = st.columns(2)

with left:
    st.subheader("Latest Matches")
    try:
        response = requests.get(f"{API_BASE}/api/v1/reports/latest-matches", timeout=10)
        response.raise_for_status()
        payload = response.json()
        rows = payload.get("rows", [])
        if rows:
            st.dataframe(pd.DataFrame(rows), use_container_width=True)
        else:
            st.info("No match rows yet. Seed the database and run a match.")
    except Exception as exc:  # pragma: no cover - dashboard runtime only
        st.warning(f"Could not load latest matches: {exc}")

with right:
    st.subheader("Top Missing Skills")
    role_family = st.selectbox(
        "Role family",
        ["quantum-software", "quantum-networking", "ml-platform", "backend-data", "nlp-recruiting"],
        index=0,
    )
    try:
        response = requests.get(
            f"{API_BASE}/api/v1/reports/top-missing-skills",
            params={"role_family": role_family, "limit": 10},
            timeout=10,
        )
        response.raise_for_status()
        payload = response.json()
        rows = payload.get("rows", [])
        if rows:
            st.dataframe(pd.DataFrame(rows), use_container_width=True)
        else:
            st.info("No missing skill rows yet.")
    except Exception as exc:  # pragma: no cover - dashboard runtime only
        st.warning(f"Could not load missing skills: {exc}")
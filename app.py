# -*- coding: utf-8 -*-
"""
Created on Mon Aug 11 17:10:32 2025

@author: INSS08529
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from io import BytesIO
import os

os.chdir("C:/Users/INSS08529/OneDrive - WSP O365/Desktop/Share_point_Automate")

# --------------------------
# Page Config & Theme
# --------------------------
st.set_page_config(page_title="Digital Catalog Dashboard", layout="wide")

PRIMARY_COLOR = "#000000"
SECONDARY_COLOR = "#ffffff"
HIGHLIGHT_COLOR = "#ff372f"

# --------------------------
# Load Data
# --------------------------
@st.cache_data
def load_data():
    df = pd.read_excel("data.xlsx")
    return df

df = load_data()

# --------------------------
# Header
# --------------------------
st.markdown(
    f"""
    <div style='background-color:{PRIMARY_COLOR};padding:20px;border-radius:10px;'>
        <h1 style='color:{SECONDARY_COLOR};margin:0;'>Digital Initiatives Dashboard</h1>
        <h3 style='color:{HIGHLIGHT_COLOR};margin:0;'>Live view of our digital projects</h3>
    </div>
    """,
    unsafe_allow_html=True
)
st.write("")

# --------------------------
# Sidebar Filters
# --------------------------
st.sidebar.header("Filter Data")
digital_lead_filter = st.sidebar.multiselect("Digital Lead", options=df["Digital Lead"].unique())
status_filter = st.sidebar.multiselect("Status", options=df["Status"].unique())
platform_filter = st.sidebar.multiselect("Platform", options=df["Platform"].unique())
client_filter = st.sidebar.multiselect("Clients served", options=df["Clients served"].unique())

filtered_df = df.copy()

if digital_lead_filter:
    filtered_df = filtered_df[filtered_df["Digital Lead"].isin(digital_lead_filter)]
if status_filter:
    filtered_df = filtered_df[filtered_df["Status"].isin(status_filter)]
if platform_filter:
    filtered_df = filtered_df[filtered_df["Platform"].isin(platform_filter)]
if client_filter:
    filtered_df = filtered_df[filtered_df["Clients served"].isin(client_filter)]

# --------------------------
# KPI Section
# --------------------------
total_projects = len(filtered_df)
active_projects = filtered_df["Status"].value_counts(normalize=True).get("Active", 0) * 100
top_platform = filtered_df["Platform"].mode()[0] if not filtered_df.empty else "N/A"
common_status = filtered_df["Status"].mode()[0] if not filtered_df.empty else "N/A"
unique_clients = filtered_df["Clients served"].nunique()

kpi_cols = st.columns(5)
kpi_cols[0].metric("Total Projects", total_projects)
kpi_cols[1].metric("Active Projects (%)", f"{active_projects:.1f}%")
kpi_cols[2].metric("Top Platform", top_platform)
kpi_cols[3].metric("Most Common Status", common_status)
kpi_cols[4].metric("Unique Clients served", unique_clients)

# --------------------------
# Charts
# --------------------------
col1, col2 = st.columns(2)

# Status Distribution Pie Chart
status_counts = filtered_df["Status"].value_counts().reset_index()
status_counts.columns = ["Status", "count"]
fig1 = px.pie(status_counts, names="Status", values="count",
              color_discrete_sequence=[HIGHLIGHT_COLOR, "#888888", "#cccccc"])
col1.plotly_chart(fig1, use_container_width=True)

# Platform Share Horizontal Bar Chart
platform_counts = filtered_df["Platform"].value_counts().reset_index()
platform_counts.columns = ["Platform", "count"]
fig2 = px.bar(platform_counts, x="count", y="Platform", orientation="h",
              color_discrete_sequence=[HIGHLIGHT_COLOR])
col2.plotly_chart(fig2, use_container_width = True)

# Clients served by Platform
clients_platform = filtered_df.groupby(["Platform", "Clients served"]).size().reset_index(name="count")
fig3 = px.bar(clients_platform, x="Platform", y="count", color="Clients served", barmode="group")
st.plotly_chart(fig3, use_container_width=True)

# Sector Distribution
if "Sector" in filtered_df.columns:
    sector_counts = filtered_df["Sector"].value_counts().reset_index()
    sector_counts.columns = ["Sector", "count"]
    fig4 = px.bar(sector_counts, x="Sector", y="count", color_discrete_sequence=[HIGHLIGHT_COLOR])
    st.plotly_chart(fig4, use_container_width=True)

# --------------------------
# Data Table + Download
# --------------------------
st.subheader("Filtered Data")
st.dataframe(filtered_df)

# Download filtered data as Excel
def to_excel(df):
    output = BytesIO()
    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        df.to_excel(writer, index=False, sheet_name="Filtered Data")
    processed_data = output.getvalue()
    return processed_data

excel_data = to_excel(filtered_df)

st.download_button(
    label="Download Filtered Data as Excel",
    data=excel_data,
    file_name="filtered_data.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)

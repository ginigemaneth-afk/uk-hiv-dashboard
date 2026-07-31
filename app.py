import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px

st.set_page_config(
    page_title="HIV/AIDS Trendlines in the UK",
    page_icon="🎗️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
    <style>
    .main-header { font-size: 2.2rem; font-weight: 700; color: #D32F2F; margin-bottom: 0.2rem; }
    .sub-header { font-size: 1rem; color: #555555; margin-bottom: 1.5rem; }
    </style>
""", unsafe_allow_html=True)

@st.cache_data
def load_uk_hiv_data():
    df_annual = pd.DataFrame([
        {"Year": 2015, "New Diagnoses": 4506, "Rate per 100k": 8.22, "Late Diagnoses %": 39.0},
        {"Year": 2016, "New Diagnoses": 3825, "Rate per 100k": 6.92, "Late Diagnoses %": 40.1},
        {"Year": 2017, "New Diagnoses": 3299, "Rate per 100k": 5.93, "Late Diagnoses %": 42.5},
        {"Year": 2018, "New Diagnoses": 3183, "Rate per 100k": 5.69, "Late Diagnoses %": 43.0},
        {"Year": 2019, "New Diagnoses": 2823, "Rate per 100k": 5.02, "Late Diagnoses %": 41.0},
        {"Year": 2020, "New Diagnoses": 2240, "Rate per 100k": 3.96, "Late Diagnoses %": 44.0},
        {"Year": 2021, "New Diagnoses": 2280, "Rate per 100k": 4.03, "Late Diagnoses %": 46.0},
        {"Year": 2022, "New Diagnoses": 2493, "Rate per 100k": 4.37, "Late Diagnoses %": 44.2},
        {"Year": 2023, "New Diagnoses": 2838, "Rate per 100k": 4.92, "Late Diagnoses %": 42.1},
        {"Year": 2024, "New Diagnoses": 2773, "Rate per 100k": 4.73, "Late Diagnoses %": 40.8},
    ])

    group_demographics = pd.DataFrame([
        {"Year": 2024, "Demographic Group": "White Gay & Bisexual Men", "Diagnoses": 461},
        {"Year": 2024, "Demographic Group": "Ethnic Minority Gay & Bisexual Men", "Diagnoses": 285},
        {"Year": 2024, "Demographic Group": "Black African Heterosexual Women", "Diagnoses": 418},
        {"Year": 2024, "Demographic Group": "Black African Heterosexual Men", "Diagnoses": 265},
        {"Year": 2024, "Demographic Group": "Other Ethnic Minority Heterosexuals", "Diagnoses": 277},
        {"Year": 2023, "Demographic Group": "White Gay & Bisexual Men", "Diagnoses": 488},
        {"Year": 2023, "Demographic Group": "Ethnic Minority Gay & Bisexual Men", "Diagnoses": 290},
        {"Year": 2023, "Demographic Group": "Black African Heterosexual Women", "Diagnoses": 441},
        {"Year": 2023, "Demographic Group": "Black African Heterosexual Men", "Diagnoses": 231},
        {"Year": 2023, "Demographic Group": "Other Ethnic Minority Heterosexuals", "Diagnoses": 264},
    ])

    continuum_data = pd.DataFrame({
        "Stage": ["Diagnosed (% living with HIV)", "On Treatment (% of diagnosed)", "Virally Suppressed (% on ART)"],
        "Percentage": [95.0, 99.0, 98.0]
    })

    return df_annual, group_demographics, continuum_data

df_annual, df_groups, df_continuum = load_uk_hiv_data()

# --- SIDEBAR ---
st.sidebar.title("🎛️ Data Controls")

uploaded_file = st.sidebar.file_uploader("Upload UKHSA CSV File", type=["csv"])
if uploaded_file is not None:
    try:
        df_annual = pd.read_csv(uploaded_file)
        st.sidebar.success("Custom CSV Loaded!")
    except Exception as e:
        st.sidebar.error(f"Error reading CSV: {e}")

min_year, max_year = int(df_annual["Year"].min()), int(df_annual["Year"].max())
selected_years = st.sidebar.slider("Historical View Range:", min_value=min_year, max_value=max_year, value=(min_year, max_year))
selected_metric = st.sidebar.radio("Primary Metric:", ["New Diagnoses", "Rate per 100k", "Late Diagnoses %"])

# --- HEADER ---
st.markdown('<div class="main-header">HIV/AIDS Trendlines in the UK</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">UK Health Security Agency (UKHSA) Surveillance & 2030 Zero-Transmission Forecast</div>', unsafe_allow_html=True)

latest = df_annual.iloc[-1]
prev = df_annual.iloc[-2]
diagnoses_change = ((latest["New Diagnoses"] - prev["New Diagnoses"]) / prev["New Diagnoses"]) * 100

col1, col2, col3 = st.columns(3)
col1.metric("Latest Diagnoses", f"{int(latest['New Diagnoses']):,}", f"{diagnoses_change:.1f}% YoY", delta_color="inverse")
col2.metric("Diagnosis Rate", f"{latest['Rate per 100k']} / 100k")
col3.metric("Late Diagnosis Rate", f"{latest['Late Diagnoses %']}%")

st.markdown("---")

# --- TABS ---
tab1, tab2, tab3, tab4 = st.tabs(["📉 Trendlines", "🔮 2030 Target Forecast", "👥 Demographics", "🎯 UNAIDS Targets"])

df_annual_filtered = df_annual[(df_annual["Year"] >= selected_years[0]) & (df_annual["Year"] <= selected_years[1])]

with tab1:
    st.subheader(f"UK Historical Trendline: {selected_metric}")
    fig_line = px.line(df_annual_filtered, x="Year", y=selected_metric, markers=True, title=f"Annual {selected_metric} in the UK")
    st.plotly_chart(fig_line, width="stretch")

with tab2:
    st.subheader("2030 Zero-Transmission Target Forecast Model")
    st.write("Linear regression projection ($y = mx + c$) fitted against historical diagnoses to evaluate progress toward zero transmissions by 2030.")

    X = df_annual["Year"].values
    y = df_annual["New Diagnoses"].values

    slope, intercept = np.polyfit(X, y, 1)

    future_years = np.arange(min(X), 2031)
    projected_diagnoses = slope * future_years + intercept
    projected_diagnoses = np.maximum(projected_diagnoses, 0)

    fig_forecast = go.Figure()

    fig_forecast.add_trace(go.Scatter(
        x=df_annual["Year"], 
        y=df_annual["New Diagnoses"], 
        mode="lines+markers", 
        name="Historical Diagnoses",
        line=dict(color="#D32F2F", width=3)
    ))

    fig_forecast.add_trace(go.Scatter(
        x=future_years, 
        y=projected_diagnoses, 
        mode="lines", 
        name="Linear Regression Trend (2030)",
        line=dict(color="#1976D2", width=2, dash="dash")
    ))

    fig_forecast.add_trace(go.Scatter(
        x=[2030], 
        y=[0], 
        mode="markers+text", 
        name="UK 2030 Target (0)",
        text=["2030 Target (0)"],
        textposition="top center",
        marker=dict(color="#2E7D32", size=12, symbol="star")
    ))

    fig_forecast.update_layout(
        title="Diagnoses Trajectory vs. 2030 Zero-Transmission Target",
        xaxis_title="Year",
        yaxis_title="New Diagnoses",
        hovermode="x unified"
    )

    st.plotly_chart(fig_forecast, width="stretch")

    projected_2030_val = int(projected_diagnoses[-1])
    if projected_2030_val == 0:
        st.success("🎉 Linear projection indicates trajectory is on track for zero new transmissions by 2030.")
    else:
        st.warning(f"⚠️ At current rates, projected diagnoses in 2030 will be approximately **{projected_2030_val:,}**, indicating additional public health intervention is needed.")

with tab3:
    st.subheader("New HIV Diagnoses by Demographic Group")
    fig_bar = px.bar(df_groups, x="Year", y="Diagnoses", color="Demographic Group", barmode="group")
    st.plotly_chart(fig_bar, width="stretch")

with tab4:
    st.subheader("UK Progress Towards UNAIDS 95-95-95 Targets")
    fig_continuum = px.bar(df_continuum, x="Stage", y="Percentage", text="Percentage", title="UNAIDS Target Continuum (%)")
    st.plotly_chart(fig_continuum, width="stretch")

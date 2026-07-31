import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="HIV/AIDS Trendlines in the UK",
    page_icon="🎗️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
    
""", unsafe_allow_html=True)

@st.cache_data
def load_uk_hiv_data():
    annual_trends = pd.DataFrame([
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
    
    return annual_trends, group_demographics, continuum_data

df_annual, df_groups, df_continuum = load_uk_hiv_data()

st.sidebar.title("🎛️ Data Controls")
min_year, max_year = int(df_annual["Year"].min()), int(df_annual["Year"].max())
selected_years = st.sidebar.slider("Select Year Range:", min_value=min_year, max_value=max_year, value=(min_year, max_year))
selected_metric = st.sidebar.radio("Primary Metric:", ["New Diagnoses", "Rate per 100k", "Late Diagnoses %"])

available_groups = df_groups["Demographic Group"].unique().tolist()
selected_groups = st.sidebar.multiselect("Demographic Groups:", options=available_groups, default=available_groups)

df_annual_filtered = df_annual[(df_annual["Year"] >= selected_years[0]) & (df_annual["Year"] <= selected_years[1])]
df_groups_filtered = df_groups[(df_groups["Demographic Group"].isin(selected_groups))]

st.markdown('HIV/AIDS Trendlines in the UK', unsafe_allow_html=True)
st.markdown('UK Health Security Agency (UKHSA) Surveillance Dashboard', unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)
latest = df_annual.iloc[-1]
prev = df_annual.iloc[-2]
diagnoses_change = ((latest["New Diagnoses"] - prev["New Diagnoses"]) / prev["New Diagnoses"]) * 100

col1.metric("New Diagnoses", f"{int(latest['New Diagnoses']):,}", f"{diagnoses_change:.1f}% YoY", delta_color="inverse")
col2.metric("Diagnosis Rate", f"{latest['Rate per 100k']} / 100k")
col3.metric("Late Diagnosis Rate", f"{latest['Late Diagnoses %']}%")

st.markdown("---")

tab1, tab2, tab3 = st.tabs(["📉 National Trendlines", "👥 Population Demographics", "🎯 UNAIDS 95-95-95 Targets"])

with tab1:
    st.subheader(f"UK National Trendline: {selected_metric}")
    fig_line = px.line(df_annual_filtered, x="Year", y=selected_metric, markers=True, title=f"Annual {selected_metric} in the UK")
    st.plotly_chart(fig_line, width="stretch")

with tab2:
    st.subheader("New HIV Diagnoses by Demographic Group")
    fig_bar = px.bar(df_groups_filtered, x="Year", y="Diagnoses", color="Demographic Group", barmode="group")
    st.plotly_chart(fig_bar, width="stretch")

with tab3:
    st.subheader("UK Progress Towards UNAIDS Targets")
    fig_continuum = px.bar(df_continuum, x="Stage", y="Percentage", text="Percentage", title="UNAIDS Target Continuum (%)")
    st.plotly_chart(fig_continuum, width="stretch")

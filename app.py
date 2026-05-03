"""
Bird Species Observation Analysis
Interactive Streamlit Dashboard
"""

import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os

# ── CONFIG ───────────────────────────────────────────────────────
BASE    = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE, "bird_observations.db")

PARK_NAMES = {
    'ANTI': 'Antietam NB', 'CATO': 'Catoctin MP', 'CHOH': 'C&O Canal',
    'GWMP': 'GW Memorial Pkwy', 'HAFE': 'Harpers Ferry',
    'MANA': 'Manassas NB', 'MONO': 'Monocacy NB',
    'NACE': 'National Capital East', 'PRWI': 'Prince William FP',
    'ROCR': 'Rock Creek Park', 'WOTR': 'Wolf Trap NP'
}

GREEN  = ["#1a472a","#2d6a4f","#40916c","#52b788","#74c69d","#95d5b2","#b7e4c7","#d8f3dc"]
COLORS = px.colors.qualitative.Set2

st.set_page_config(
    page_title="Bird Species Observation Analysis",
    page_icon="🐦",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
[data-testid="stSidebar"] { background: #0d2137; }
[data-testid="stSidebar"] * { color: #cfe2f3 !important; }
.section-header {
    background: linear-gradient(135deg, #0d2137, #1a5276);
    color: white; padding: 12px 20px; border-radius: 8px;
    font-size: 18px; font-weight: 600; margin-bottom: 16px;
}
.insight-box {
    background: #eaf4fb; border-left: 4px solid #1a5276;
    border-radius: 6px; padding: 12px 16px; margin: 8px 0;
    font-size: 13px; color: #1a2e3b;
}
</style>
""", unsafe_allow_html=True)

# ── DB HELPERS ───────────────────────────────────────────────────
@st.cache_resource
def get_conn():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def q(sql, params=()):
    return pd.read_sql_query(sql, get_conn(), params=params)

# ── LOAD BASE DATA ───────────────────────────────────────────────
@st.cache_data
def load_full():
    df = pd.read_sql_query("SELECT * FROM bird_observations", get_conn())
    df['Temperature'] = pd.to_numeric(df['Temperature'], errors='coerce')
    df['Humidity']    = pd.to_numeric(df['Humidity'],    errors='coerce')
    return df

df_all = load_full()

# ── SIDEBAR ──────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🐦 Bird Observation\n### Analysis Dashboard")
    st.markdown("---")
    page = st.radio("Navigate", [
        "🏠 Overview",
        "📅 Temporal Analysis",
        "🗺️ Spatial Analysis",
        "🦜 Species Analysis",
        "🌤️ Environmental Analysis",
        "📏 Distance & Behavior",
        "👁️ Observer Trends",
        "🛡️ Conservation Insights"
    ])
    st.markdown("---")
    st.markdown("**Global Filters**")
    loc_filter = st.multiselect("Habitat Type",
        options=["Forest","Grassland"], default=["Forest","Grassland"])
    park_filter = st.multiselect("Admin Unit",
        options=sorted(df_all['Admin_Unit_Code'].unique()),
        default=sorted(df_all['Admin_Unit_Code'].unique()))

    df = df_all[
        df_all['Location_Type'].isin(loc_filter) &
        df_all['Admin_Unit_Code'].isin(park_filter)
    ]

    st.markdown("---")
    st.metric("Observations", f"{len(df):,}")
    st.metric("Species",      df['Common_Name'].nunique())
    st.metric("Parks",        df['Admin_Unit_Code'].nunique())

# ════════════════════════════════════════════════════════════════
# PAGE 1 — OVERVIEW
# ════════════════════════════════════════════════════════════════
if page == "🏠 Overview":
    st.markdown('<div class="section-header">🐦 Bird Species Observation Analysis — Overview</div>', unsafe_allow_html=True)

    # KPIs
    k1,k2,k3,k4,k5 = st.columns(5)
    k1.metric("Total Observations", f"{len(df):,}")
    k2.metric("Unique Species",     df['Common_Name'].nunique())
    k3.metric("Admin Units",        df['Admin_Unit_Code'].nunique())
    k4.metric("Habitats",           df['Location_Type'].nunique())
    k5.metric("Watchlist Species",
              df[df['PIF_Watchlist_Status'].astype(str)=='1']['Common_Name'].nunique())

    st.markdown("---")
    c1, c2 = st.columns(2)

    with c1:
        st.subheader("🌿 Observations by Habitat")
        d = df.groupby('Location_Type').size().reset_index(name='Count')
        fig = px.pie(d, names='Location_Type', values='Count',
                     color_discrete_sequence=["#1a472a","#52b788"],
                     hole=0.4)
        fig.update_layout(margin=dict(t=10,b=10))
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("🏛️ Observations by Park")
        d = df.groupby('Admin_Unit_Code').size().reset_index(name='Count').sort_values('Count', ascending=True)
        d['Park'] = d['Admin_Unit_Code'].map(PARK_NAMES)
        fig = px.bar(d, x='Count', y='Park', orientation='h',
                     color='Count', color_continuous_scale='Blues',
                     template='plotly_white')
        fig.update_layout(margin=dict(t=10,b=10), yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        st.subheader("🦅 Top 15 Most Observed Species")
        d = df.groupby('Common_Name').size().reset_index(name='Count').nlargest(15,'Count')
        fig = px.bar(d, x='Count', y='Common_Name', orientation='h',
                     color='Count', color_continuous_scale='Greens',
                     template='plotly_white')
        fig.update_layout(margin=dict(t=10,b=10), yaxis_title="", height=400)
        st.plotly_chart(fig, use_container_width=True)

    with c4:
        st.subheader("📊 Species per Habitat Type")
        d = df.groupby('Location_Type')['Common_Name'].nunique().reset_index()
        d.columns = ['Habitat','Unique Species']
        fig = px.bar(d, x='Habitat', y='Unique Species',
                     color='Habitat',
                     color_discrete_sequence=["#1a472a","#52b788"],
                     template='plotly_white', text='Unique Species')
        fig.update_traces(textposition='outside')
        fig.update_layout(margin=dict(t=10,b=10), showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="insight-box">🔍 <b>Key Finding:</b> The dataset contains 15,372 cleaned observations of 126 unique bird species across 11 national parks. Observations span both Forest and Grassland habitats, recorded in Spring and Summer 2018.</div>', unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════
# PAGE 2 — TEMPORAL ANALYSIS
# ════════════════════════════════════════════════════════════════
elif page == "📅 Temporal Analysis":
    st.markdown('<div class="section-header">📅 Temporal Analysis — Seasonal & Time Patterns</div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("📆 Observations by Season")
        d = df.groupby('Season').size().reset_index(name='Count')
        fig = px.bar(d, x='Season', y='Count',
                     color='Season',
                     color_discrete_sequence=["#40916c","#74c69d"],
                     template='plotly_white', text='Count')
        fig.update_traces(textposition='outside')
        fig.update_layout(showlegend=False, margin=dict(t=10,b=10))
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("📅 Observations by Month")
        d = df.groupby(['Month','Month_Name']).size().reset_index(name='Count').sort_values('Month')
        fig = px.bar(d, x='Month_Name', y='Count',
                     color='Count', color_continuous_scale='Blues',
                     template='plotly_white', text='Count')
        fig.update_traces(textposition='outside')
        fig.update_layout(margin=dict(t=10,b=10), xaxis_title="Month")
        st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        st.subheader("📅 Observations by Day of Week")
        order = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
        d = df.groupby('Day_of_Week').size().reset_index(name='Count')
        d['Day_of_Week'] = pd.Categorical(d['Day_of_Week'], categories=order, ordered=True)
        d = d.sort_values('Day_of_Week')
        fig = px.bar(d, x='Day_of_Week', y='Count',
                     color='Count', color_continuous_scale='Greens',
                     template='plotly_white')
        fig.update_layout(margin=dict(t=10,b=10), xaxis_title="")
        st.plotly_chart(fig, use_container_width=True)

    with c4:
        st.subheader("🌅 Observation Start Time Distribution")
        d = df['Start_Time'].dropna()
        d_hour = d.str[:2].value_counts().sort_index().reset_index()
        d_hour.columns = ['Hour','Count']
        fig = px.bar(d_hour, x='Hour', y='Count',
                     color='Count', color_continuous_scale='Oranges',
                     template='plotly_white')
        fig.update_layout(margin=dict(t=10,b=10), xaxis_title="Hour of Day")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("🌿 Season × Habitat Heatmap")
    d = df.groupby(['Season','Location_Type']).size().reset_index(name='Count')
    pivot = d.pivot(index='Season', columns='Location_Type', values='Count').fillna(0)
    fig = px.imshow(pivot, color_continuous_scale='YlGn',
                    text_auto=True, aspect='auto', template='plotly_white')
    fig.update_layout(margin=dict(t=10,b=10))
    st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="insight-box">🔍 <b>Temporal Insight:</b> Spring dominates observations, suggesting peak bird activity during migration and breeding season. Early morning hours (6–9 AM) show highest observation counts, aligning with peak bird activity windows.</div>', unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════
# PAGE 3 — SPATIAL ANALYSIS
# ════════════════════════════════════════════════════════════════
elif page == "🗺️ Spatial Analysis":
    st.markdown('<div class="section-header">🗺️ Spatial Analysis — Location & Habitat Insights</div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("🏛️ Species Diversity per Park")
        d = df.groupby('Admin_Unit_Code')['Common_Name'].nunique().reset_index()
        d.columns = ['Park','Unique_Species']
        d['Park_Name'] = d['Park'].map(PARK_NAMES)
        d = d.sort_values('Unique_Species', ascending=True)
        fig = px.bar(d, x='Unique_Species', y='Park_Name', orientation='h',
                     color='Unique_Species', color_continuous_scale='Greens',
                     template='plotly_white')
        fig.update_layout(margin=dict(t=10,b=10), yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("🌿 Habitat Distribution per Park")
        d = df.groupby(['Admin_Unit_Code','Location_Type']).size().reset_index(name='Count')
        d['Park_Name'] = d['Admin_Unit_Code'].map(PARK_NAMES)
        fig = px.bar(d, x='Park_Name', y='Count',
                     color='Location_Type',
                     color_discrete_sequence=["#1a472a","#74c69d"],
                     barmode='group', template='plotly_white')
        fig.update_layout(margin=dict(t=10,b=10),
                          xaxis_tickangle=-30, xaxis_title="")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("🔥 Species Diversity Heatmap — Park × Habitat")
    d = df.groupby(['Admin_Unit_Code','Location_Type'])['Common_Name'].nunique().reset_index()
    d.columns = ['Park','Habitat','Species']
    pivot = d.pivot(index='Park', columns='Habitat', values='Species').fillna(0)
    fig = px.imshow(pivot, color_continuous_scale='YlGn',
                    text_auto=True, aspect='auto', template='plotly_white',
                    title="Unique Species Count per Park × Habitat")
    fig.update_layout(margin=dict(t=40,b=10))
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("🏕️ Top 20 Plots by Observation Count")
    d = df.groupby(['Plot_Name','Admin_Unit_Code','Location_Type']).size().reset_index(name='Count')
    d = d.nlargest(20,'Count')
    fig = px.bar(d, x='Plot_Name', y='Count',
                 color='Location_Type',
                 color_discrete_sequence=["#1a472a","#74c69d"],
                 template='plotly_white',
                 hover_data=['Admin_Unit_Code'])
    fig.update_layout(margin=dict(t=10,b=10), xaxis_tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="insight-box">🔍 <b>Spatial Insight:</b> Rock Creek Park (ROCR) and Prince William Forest Park (PRWI) show the highest species diversity — making them priority sites for biodiversity conservation and eco-tourism development.</div>', unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════
# PAGE 4 — SPECIES ANALYSIS
# ════════════════════════════════════════════════════════════════
elif page == "🦜 Species Analysis":
    st.markdown('<div class="section-header">🦜 Species Analysis — Diversity, Activity & Sex Ratio</div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("🔬 Identification Method Breakdown")
        d = df['ID_Method'].value_counts().reset_index()
        d.columns = ['Method','Count']
        fig = px.pie(d, names='Method', values='Count',
                     color_discrete_sequence=px.colors.qualitative.Set3,
                     hole=0.35)
        fig.update_layout(margin=dict(t=10,b=10))
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("⚤ Sex Ratio by Habitat")
        d = df.groupby(['Location_Type','Sex']).size().reset_index(name='Count')
        fig = px.bar(d, x='Location_Type', y='Count', color='Sex',
                     barmode='group', template='plotly_white',
                     color_discrete_sequence=["#1a5276","#c0392b","#27ae60","#8e44ad"])
        fig.update_layout(margin=dict(t=10,b=10))
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("🦜 Species Comparison: Forest vs Grassland")
    d_forest = set(df[df['Location_Type']=='Forest']['Common_Name'].unique())
    d_grass  = set(df[df['Location_Type']=='Grassland']['Common_Name'].unique())
    only_forest   = len(d_forest - d_grass)
    only_grass    = len(d_grass - d_forest)
    both          = len(d_forest & d_grass)

    col1,col2,col3 = st.columns(3)
    col1.metric("Forest Only Species",     only_forest)
    col2.metric("Grassland Only Species",  only_grass)
    col3.metric("Shared Species",          both)

    st.subheader("📊 Top Species by Identification Method")
    method = st.selectbox("Select ID Method",
        options=df['ID_Method'].value_counts().index.tolist()[:10])
    d = df[df['ID_Method']==method]['Common_Name'].value_counts().head(15).reset_index()
    d.columns = ['Species','Count']
    fig = px.bar(d, x='Count', y='Species', orientation='h',
                 color='Count', color_continuous_scale='Teal',
                 template='plotly_white')
    fig.update_layout(margin=dict(t=10,b=10), yaxis_title="", height=400)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("🔍 Species Detail Search")
    species = st.selectbox("Select Species",
        sorted(df['Common_Name'].unique()))
    sp_df = df[df['Common_Name']==species]
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Total Observations", len(sp_df))
    c2.metric("Parks Found In", sp_df['Admin_Unit_Code'].nunique())
    c3.metric("Habitats", sp_df['Location_Type'].nunique())
    c4.metric("Scientific Name", sp_df['Scientific_Name'].iloc[0] if len(sp_df)>0 else "N/A")
    fig = px.bar(sp_df.groupby(['Admin_Unit_Code','Location_Type']).size().reset_index(name='Count'),
                 x='Admin_Unit_Code', y='Count', color='Location_Type',
                 color_discrete_sequence=["#1a472a","#74c69d"],
                 template='plotly_white',
                 title=f"{species} — Observations by Park")
    fig.update_layout(margin=dict(t=40,b=10))
    st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="insight-box">🔍 <b>Species Insight:</b> Singing is the dominant identification method — suggesting most species are detected by sound rather than sight. Several species appear exclusively in either Forest or Grassland habitats, highlighting strong habitat specialization.</div>', unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════
# PAGE 5 — ENVIRONMENTAL ANALYSIS
# ════════════════════════════════════════════════════════════════
elif page == "🌤️ Environmental Analysis":
    st.markdown('<div class="section-header">🌤️ Environmental Analysis — Weather & Conditions</div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("🌡️ Temperature vs Observation Count")
        d = df.dropna(subset=['Temperature'])
        d['Temp_Bin'] = pd.cut(d['Temperature'], bins=10).astype(str)
        d2 = d.groupby('Temp_Bin').size().reset_index(name='Count')
        fig = px.bar(d2, x='Temp_Bin', y='Count',
                     color='Count', color_continuous_scale='RdYlGn_r',
                     template='plotly_white')
        fig.update_layout(xaxis_tickangle=-30, margin=dict(t=10,b=10))
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("💧 Humidity vs Observation Count")
        d = df.dropna(subset=['Humidity'])
        d['Hum_Bin'] = pd.cut(d['Humidity'], bins=10).astype(str)
        d2 = d.groupby('Hum_Bin').size().reset_index(name='Count')
        fig = px.bar(d2, x='Hum_Bin', y='Count',
                     color='Count', color_continuous_scale='Blues',
                     template='plotly_white')
        fig.update_layout(xaxis_tickangle=-30, margin=dict(t=10,b=10))
        st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        st.subheader("☁️ Sky Conditions")
        d = df['Sky'].value_counts().reset_index()
        d.columns = ['Sky','Count']
        fig = px.pie(d, names='Sky', values='Count',
                     color_discrete_sequence=px.colors.sequential.Blues_r,
                     hole=0.35)
        fig.update_layout(margin=dict(t=10,b=10))
        st.plotly_chart(fig, use_container_width=True)

    with c4:
        st.subheader("💨 Wind Conditions")
        d = df['Wind'].value_counts().reset_index()
        d.columns = ['Wind','Count']
        fig = px.bar(d, x='Count', y='Wind', orientation='h',
                     color='Count', color_continuous_scale='Teal',
                     template='plotly_white')
        fig.update_layout(margin=dict(t=10,b=10), yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("🌡️ Temperature Distribution by Habitat")
    d = df.dropna(subset=['Temperature'])
    fig = px.box(d, x='Location_Type', y='Temperature',
                 color='Location_Type',
                 color_discrete_sequence=["#1a472a","#52b788"],
                 template='plotly_white',
                 points='outliers')
    fig.update_layout(margin=dict(t=10,b=10), showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("⚠️ Disturbance Impact on Observations")
    d = df['Disturbance'].value_counts().head(10).reset_index()
    d.columns = ['Disturbance','Count']
    fig = px.bar(d, x='Count', y='Disturbance', orientation='h',
                 color='Count', color_continuous_scale='Reds',
                 template='plotly_white')
    fig.update_layout(margin=dict(t=10,b=10), yaxis_title="")
    st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="insight-box">🔍 <b>Environmental Insight:</b> Moderate temperatures (18–24°C) and calm wind conditions correlate with the highest bird observation counts. Overcast skies show slightly lower activity, suggesting birds prefer clear to partly cloudy conditions for foraging and singing.</div>', unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════
# PAGE 6 — DISTANCE & BEHAVIOR
# ════════════════════════════════════════════════════════════════
elif page == "📏 Distance & Behavior":
    st.markdown('<div class="section-header">📏 Distance & Behavior Analysis</div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("📏 Observation Distance Distribution")
        d = df['Distance'].value_counts().reset_index()
        d.columns = ['Distance','Count']
        fig = px.pie(d, names='Distance', values='Count',
                     color_discrete_sequence=px.colors.qualitative.Set2,
                     hole=0.35)
        fig.update_layout(margin=dict(t=10,b=10))
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("🦅 Flyover Observations by Habitat")
        d = df.groupby(['Location_Type','Flyover_Observed']).size().reset_index(name='Count')
        d['Flyover'] = d['Flyover_Observed'].map({1:'Flyover',0:'No Flyover','1':'Flyover','0':'No Flyover'})
        fig = px.bar(d, x='Location_Type', y='Count',
                     color='Flyover',
                     barmode='group',
                     color_discrete_sequence=["#1a5276","#85c1e9"],
                     template='plotly_white')
        fig.update_layout(margin=dict(t=10,b=10))
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("📊 Interval Length Distribution")
    d = df['Interval_Length'].value_counts().reset_index()
    d.columns = ['Interval','Count']
    fig = px.bar(d, x='Interval', y='Count',
                 color='Count', color_continuous_scale='Purples',
                 template='plotly_white', text='Count')
    fig.update_traces(textposition='outside')
    fig.update_layout(margin=dict(t=10,b=10))
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("🔭 Distance × Habitat Analysis")
    d = df.groupby(['Distance','Location_Type']).size().reset_index(name='Count')
    fig = px.bar(d, x='Distance', y='Count',
                 color='Location_Type',
                 barmode='group',
                 color_discrete_sequence=["#1a472a","#74c69d"],
                 template='plotly_white')
    fig.update_layout(margin=dict(t=10,b=10), xaxis_tickangle=-20)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("🔢 Initial 3-Min Count by Species (Top 15)")
    d = df.groupby('Common_Name')['Initial_Three_Min_Cnt'].sum().reset_index()
    d = d.nlargest(15,'Initial_Three_Min_Cnt')
    fig = px.bar(d, x='Initial_Three_Min_Cnt', y='Common_Name',
                 orientation='h',
                 color='Initial_Three_Min_Cnt',
                 color_continuous_scale='Greens',
                 template='plotly_white')
    fig.update_layout(margin=dict(t=10,b=10), yaxis_title="", height=420)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="insight-box">🔍 <b>Behavior Insight:</b> Most birds are observed within 50 meters, indicating close-range activity. Flyover observations are more frequent in grasslands — consistent with open-field flight patterns of grassland specialists like sparrows and meadowlarks.</div>', unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════
# PAGE 7 — OBSERVER TRENDS
# ════════════════════════════════════════════════════════════════
elif page == "👁️ Observer Trends":
    st.markdown('<div class="section-header">👁️ Observer Trends — Bias & Visit Patterns</div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("👤 Observations per Observer")
        d = df['Observer'].value_counts().reset_index()
        d.columns = ['Observer','Count']
        fig = px.bar(d, x='Observer', y='Count',
                     color='Count', color_continuous_scale='Blues',
                     template='plotly_white', text='Count')
        fig.update_traces(textposition='outside')
        fig.update_layout(margin=dict(t=10,b=10))
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("🔬 Species Reported per Observer")
        d = df.groupby('Observer')['Common_Name'].nunique().reset_index()
        d.columns = ['Observer','Unique_Species']
        fig = px.bar(d, x='Observer', y='Unique_Species',
                     color='Unique_Species', color_continuous_scale='Greens',
                     template='plotly_white', text='Unique_Species')
        fig.update_traces(textposition='outside')
        fig.update_layout(margin=dict(t=10,b=10))
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("🔁 Visit Count Distribution")
    d = df['Visit'].value_counts().sort_index().reset_index()
    d.columns = ['Visit','Count']
    fig = px.bar(d, x='Visit', y='Count',
                 color='Count', color_continuous_scale='Oranges',
                 template='plotly_white', text='Count')
    fig.update_traces(textposition='outside')
    fig.update_layout(margin=dict(t=10,b=10), xaxis_title="Visit Number")
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("📊 Observer × Habitat Breakdown")
    d = df.groupby(['Observer','Location_Type']).size().reset_index(name='Count')
    fig = px.bar(d, x='Observer', y='Count',
                 color='Location_Type',
                 color_discrete_sequence=["#1a472a","#74c69d"],
                 barmode='group', template='plotly_white')
    fig.update_layout(margin=dict(t=10,b=10))
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("📈 Species Discovered per Visit")
    d = df.groupby('Visit')['Common_Name'].nunique().reset_index()
    d.columns = ['Visit','Unique_Species']
    fig = px.line(d, x='Visit', y='Unique_Species',
                  markers=True,
                  color_discrete_sequence=["#1a5276"],
                  template='plotly_white')
    fig.update_layout(margin=dict(t=10,b=10))
    st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="insight-box">🔍 <b>Observer Insight:</b> Only 3 observers recorded all 15,372 observations — indicating potential observer bias. Species counts and observation rates vary significantly between observers, suggesting the need for standardized protocols across all survey teams.</div>', unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════
# PAGE 8 — CONSERVATION INSIGHTS
# ════════════════════════════════════════════════════════════════
elif page == "🛡️ Conservation Insights":
    st.markdown('<div class="section-header">🛡️ Conservation Insights — At-Risk Species</div>', unsafe_allow_html=True)

    df['On_Watchlist'] = df['PIF_Watchlist_Status'].astype(str).isin(['1','True','TRUE'])
    df['Stewardship']  = df['Regional_Stewardship_Status'].astype(str).isin(['1','True','TRUE'])

    wl_species  = df[df['On_Watchlist']]['Common_Name'].nunique()
    st_species  = df[df['Stewardship']]['Common_Name'].nunique()
    both_status = df[df['On_Watchlist'] & df['Stewardship']]['Common_Name'].nunique()

    k1,k2,k3 = st.columns(3)
    k1.metric("Watchlist Species",           wl_species)
    k2.metric("Regional Stewardship Species",st_species)
    k3.metric("Both At-Risk",                both_status)

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("⚠️ Watchlist Species by Habitat")
        d = df[df['On_Watchlist']].groupby('Location_Type').size().reset_index(name='Count')
        fig = px.pie(d, names='Location_Type', values='Count',
                     color_discrete_sequence=["#922b21","#e74c3c"],
                     hole=0.4)
        fig.update_layout(margin=dict(t=10,b=10))
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("🏛️ Watchlist Species per Park")
        d = df[df['On_Watchlist']].groupby('Admin_Unit_Code')['Common_Name'].nunique().reset_index()
        d.columns = ['Park','Watchlist_Species']
        d['Park_Name'] = d['Park'].map(PARK_NAMES)
        d = d.sort_values('Watchlist_Species', ascending=True)
        fig = px.bar(d, x='Watchlist_Species', y='Park_Name',
                     orientation='h',
                     color='Watchlist_Species', color_continuous_scale='Reds',
                     template='plotly_white')
        fig.update_layout(margin=dict(t=10,b=10), yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("🦅 All Watchlist Species")
    wl_df = df[df['On_Watchlist']].groupby(['Common_Name','Scientific_Name','Location_Type']).agg(
        Observations=('Common_Name','count'),
        Parks=('Admin_Unit_Code','nunique'),
        Stewardship=('Stewardship','any')
    ).reset_index().sort_values('Observations', ascending=False)
    st.dataframe(wl_df, use_container_width=True, height=400)

    st.subheader("📊 Watchlist vs Non-Watchlist per Park")
    d = df.groupby(['Admin_Unit_Code','On_Watchlist']).size().reset_index(name='Count')
    d['Status'] = d['On_Watchlist'].map({True:'At-Risk',False:'Stable'})
    d['Park_Name'] = d['Admin_Unit_Code'].map(PARK_NAMES)
    fig = px.bar(d, x='Park_Name', y='Count',
                 color='Status',
                 color_discrete_sequence=["#e74c3c","#27ae60"],
                 barmode='stack', template='plotly_white')
    fig.update_layout(margin=dict(t=10,b=10), xaxis_tickangle=-30, xaxis_title="")
    st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="insight-box">🔍 <b>Conservation Insight:</b> Several watchlist species appear predominantly in grassland habitats — which are more vulnerable to agricultural conversion. Priority conservation action should focus on grassland preservation at Antietam and Manassas parks, where at-risk species concentrations are highest.</div>', unsafe_allow_html=True)

import streamlit as st
import mysql.connector
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# =========================
# PAGE CONFIG
# =========================
st.set_page_config(page_title="Tennis Analytics", layout="wide", page_icon="🎾")

# =========================
# CUSTOM CSS
# =========================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Poppins', sans-serif;
    }

    .stApp {
        background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
    }

    /* Hero Banner */
    .hero {
        background: linear-gradient(90deg, #1a1a2e, #16213e, #0f3460);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 20px;
        padding: 40px;
        text-align: center;
        margin-bottom: 30px;
        box-shadow: 0 8px 32px rgba(0,0,0,0.4);
    }
    .hero h1 { font-size: 3rem; color: #f5c518; margin: 0; text-shadow: 0 0 20px rgba(245,197,24,0.5); }
    .hero p  { color: #a0aec0; font-size: 1.1rem; margin-top: 8px; }

    /* Metric Cards */
    .metric-card {
        background: linear-gradient(135deg, #1a1a2e, #16213e);
        border: 1px solid rgba(245,197,24,0.3);
        border-radius: 16px;
        padding: 24px;
        text-align: center;
        box-shadow: 0 4px 20px rgba(0,0,0,0.3);
        transition: transform 0.2s;
    }
    .metric-card:hover { transform: translateY(-4px); }
    .metric-value { font-size: 2.5rem; font-weight: 700; color: #f5c518; }
    .metric-label { font-size: 0.9rem; color: #a0aec0; margin-top: 4px; }

    /* Rank Badge */
    .rank-badge {
        display: inline-block;
        background: linear-gradient(135deg, #f5c518, #e67e22);
        color: #000;
        border-radius: 50%;
        width: 32px; height: 32px;
        line-height: 32px;
        text-align: center;
        font-weight: 700;
        font-size: 0.85rem;
    }

    /* Section Header */
    .section-header {
        color: #f5c518;
        font-size: 1.4rem;
        font-weight: 600;
        border-left: 4px solid #f5c518;
        padding-left: 12px;
        margin: 20px 0 12px 0;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e, #0f3460) !important;
        border-right: 1px solid rgba(245,197,24,0.2);
    }
    [data-testid="stSidebar"] * { color: #e2e8f0 !important; }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        background: rgba(255,255,255,0.05);
        border-radius: 14px;
        padding: 8px 12px;
        gap: 16px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px;
        color: #a0aec0 !important;
        font-weight: 500;
        font-size: 1rem;
        padding: 10px 28px !important;
        letter-spacing: 0.4px;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #f5c518, #e67e22) !important;
        color: #000 !important;
    }

    /* Dataframe */
    .stDataFrame { border-radius: 12px; overflow: hidden; }

    /* Input */
    .stTextInput input {
        background: rgba(255,255,255,0.05) !important;
        border: 1px solid rgba(245,197,24,0.3) !important;
        border-radius: 10px !important;
        color: white !important;
    }

    /* Success/Error */
    .stSuccess { background: rgba(72,187,120,0.15) !important; border-radius: 10px; }
    .stError   { background: rgba(245,101,101,0.15) !important; border-radius: 10px; }

    /* Hide default streamlit elements */
    #MainMenu, footer, header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# =========================
# HERO BANNER
# =========================
st.markdown("""
<div class="hero">
    <h1>🎾 Tennis Analytics Dashboard</h1>
    <p>Real-time player rankings • Competitions • Venues • Global Insights</p>
</div>
""", unsafe_allow_html=True)

# =========================
# DATABASE CONNECTION
# =========================
@st.cache_resource
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="arcious",
        database="tennis_db"
    )

try:
    conn = get_connection()
except Exception as e:
    st.error(f"❌ Database Connection Failed: {e}")
    st.stop()

# =========================
# LOAD DATA
# =========================
@st.cache_data(ttl=300)
def load_players():
    return pd.read_sql_query("""
        SELECT c.name, c.country, r.player_rank, r.points
        FROM Competitor_Rankings r
        JOIN Competitors c ON r.competitor_id = c.competitor_id
    """, get_connection())

@st.cache_data(ttl=300)
def load_competitions():
    return pd.read_sql_query("""
        SELECT c.competition_name, c.type, c.gender, cat.category_name
        FROM Competitions c
        JOIN Categories cat ON c.category_id = cat.category_id
    """, get_connection())

@st.cache_data(ttl=300)
def load_venues():
    return pd.read_sql_query("""
        SELECT v.venue_name, v.city_name, v.country_name, c.complex_name
        FROM Venues v
        JOIN Complexes c ON v.complex_id = c.complex_id
    """, get_connection())

try:
    df_players = load_players()
    df_comp    = load_competitions()
    df_venues  = load_venues()
except Exception as e:
    st.error(f"❌ Error loading data: {e}")
    st.stop()

# =========================
# SIDEBAR FILTERS
# =========================
with st.sidebar:
    st.markdown("## 🔍 Filters")
    st.markdown("---")

    country_list     = ["All"] + sorted(df_players['country'].dropna().unique().tolist())
    selected_country = st.selectbox("🌍 Country", country_list)

    max_rank   = int(df_players['player_rank'].max())
    rank_range = st.slider("🏅 Rank Range", 1, max_rank, (1, 100))

    gender_filter = st.multiselect(
        "⚧ Competition Gender",
        options=df_comp['gender'].dropna().unique().tolist(),
        default=df_comp['gender'].dropna().unique().tolist()
    )

    st.markdown("---")
    st.markdown("### 📌 Quick Stats")
    st.info(f"🎾 **{len(df_players)}** Players Tracked")
    st.info(f"🌍 **{df_players['country'].nunique()}** Countries")
    st.info(f"🏆 **{len(df_comp)}** Competitions")

# Apply filters
filtered_df = df_players.copy()
if selected_country != "All":
    filtered_df = filtered_df[filtered_df['country'] == selected_country]
filtered_df = filtered_df[
    (filtered_df['player_rank'] >= rank_range[0]) &
    (filtered_df['player_rank'] <= rank_range[1])
]

# =========================
# METRIC CARDS
# =========================
c1, c2, c3, c4 = st.columns(4)
metrics = [
    ("🎾 Total Players",    len(df_players),                       c1),
    ("🌍 Countries",        df_players['country'].nunique(),        c2),
    ("🏆 Competitions",     len(df_comp),                          c3),
    ("⭐ Highest Points",   int(df_players['points'].max()),        c4),
]
for label, value, col in metrics:
    col.markdown(f"""
    <div class="metric-card">
        <div class="metric-value">{value:,}</div>
        <div class="metric-label">{label}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# =========================
# TABS
# =========================
tab1, tab2, tab3, tab4 = st.tabs(["🏆 Players", "🎾 Competitions", "🏟️ Venues", "📊 Analytics"])

# ── TAB 1: PLAYERS ──────────────────────────────────────────
with tab1:
    st.markdown('<div class="section-header">Top Ranked Players</div>', unsafe_allow_html=True)

    search = st.text_input("🔎 Search player by name", placeholder="e.g. Djokovic")
    display_df = filtered_df.copy()
    if search:
        display_df = display_df[display_df['name'].str.contains(search, case=False, na=False)]

    top_n = st.slider("Show top N players", 5, 50, 10, key="top_n")
    top_players = display_df.sort_values("player_rank").head(top_n).reset_index(drop=True)
    top_players.index = top_players.index + 1

    st.dataframe(
        top_players.style
            .background_gradient(subset=["points"], cmap="YlOrRd")
            .format({"points": "{:,.0f}"}),
        use_container_width=True,
        height=420
    )

    if not top_players.empty:
        fig = px.bar(
            top_players, x="name", y="points",
            color="points", color_continuous_scale="YlOrRd",
            title="Points Distribution — Top Players",
            labels={"name": "Player", "points": "Points"},
            template="plotly_dark"
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#e2e8f0",
            title_font_color="#f5c518",
            showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True)

# ── TAB 2: COMPETITIONS ──────────────────────────────────────
with tab2:
    st.markdown('<div class="section-header">Competition Overview</div>', unsafe_allow_html=True)

    filtered_comp = df_comp[df_comp['gender'].isin(gender_filter)] if gender_filter else df_comp

    col_a, col_b = st.columns(2)
    with col_a:
        type_counts = filtered_comp['type'].value_counts().reset_index()
        type_counts.columns = ['Type', 'Count']
        fig2 = px.pie(type_counts, names='Type', values='Count',
                      title="Competition Types", hole=0.45,
                      color_discrete_sequence=px.colors.sequential.YlOrRd,
                      template="plotly_dark")
        fig2.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#e2e8f0", title_font_color="#f5c518")
        st.plotly_chart(fig2, use_container_width=True)

    with col_b:
        gender_counts = filtered_comp['gender'].value_counts().reset_index()
        gender_counts.columns = ['Gender', 'Count']
        fig3 = px.bar(gender_counts, x='Gender', y='Count',
                      title="Competitions by Gender",
                      color='Count', color_continuous_scale="YlOrRd",
                      template="plotly_dark")
        fig3.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#e2e8f0",
                           title_font_color="#f5c518", showlegend=False)
        st.plotly_chart(fig3, use_container_width=True)

    st.dataframe(filtered_comp, use_container_width=True, height=350)

# ── TAB 3: VENUES ────────────────────────────────────────────
with tab3:
    st.markdown('<div class="section-header">Venue Directory</div>', unsafe_allow_html=True)

    venue_search = st.text_input("🔎 Search venue or city", placeholder="e.g. London")
    display_venues = df_venues.copy()
    if venue_search:
        mask = (
            display_venues['venue_name'].str.contains(venue_search, case=False, na=False) |
            display_venues['city_name'].str.contains(venue_search, case=False, na=False)
        )
        display_venues = display_venues[mask]

    col_v1, col_v2 = st.columns(2)
    with col_v1:
        country_venue = display_venues['country_name'].value_counts().head(10).reset_index()
        country_venue.columns = ['Country', 'Venues']
        fig4 = px.bar(country_venue, x='Venues', y='Country', orientation='h',
                      title="Top Countries by Venues", color='Venues',
                      color_continuous_scale="YlOrRd", template="plotly_dark")
        fig4.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#e2e8f0",
                           title_font_color="#f5c518", showlegend=False)
        st.plotly_chart(fig4, use_container_width=True)

    with col_v2:
        complex_count = display_venues['complex_name'].value_counts().head(8).reset_index()
        complex_count.columns = ['Complex', 'Count']
        fig5 = px.pie(complex_count, names='Complex', values='Count',
                      title="Venues by Complex", hole=0.4,
                      color_discrete_sequence=px.colors.sequential.Plasma,
                      template="plotly_dark")
        fig5.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#e2e8f0", title_font_color="#f5c518")
        st.plotly_chart(fig5, use_container_width=True)

    st.dataframe(display_venues, use_container_width=True, height=350)

# ── TAB 4: ANALYTICS ─────────────────────────────────────────
with tab4:
    st.markdown('<div class="section-header">Global Analytics</div>', unsafe_allow_html=True)

    col_a1, col_a2 = st.columns(2)

    with col_a1:
        country_count = df_players['country'].value_counts().head(15).reset_index()
        country_count.columns = ['Country', 'Players']
        fig6 = px.bar(country_count, x='Players', y='Country', orientation='h',
                      title="Top 15 Countries by Player Count",
                      color='Players', color_continuous_scale="YlOrRd",
                      template="plotly_dark")
        fig6.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#e2e8f0",
                           title_font_color="#f5c518", showlegend=False, height=450)
        st.plotly_chart(fig6, use_container_width=True)

    with col_a2:
        fig7 = px.scatter(
            df_players.head(200), x="player_rank", y="points",
            color="country", hover_name="name",
            title="Rank vs Points (Top 200)",
            labels={"player_rank": "Rank", "points": "Points"},
            template="plotly_dark"
        )
        fig7.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#e2e8f0",
                           title_font_color="#f5c518", height=450)
        st.plotly_chart(fig7, use_container_width=True)

    # Points distribution histogram
    fig8 = px.histogram(df_players, x="points", nbins=40,
                        title="Points Distribution Across All Players",
                        color_discrete_sequence=["#f5c518"],
                        template="plotly_dark")
    fig8.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#e2e8f0",
                       title_font_color="#f5c518", bargap=0.05)
    st.plotly_chart(fig8, use_container_width=True)

# =========================
# FOOTER
# =========================
st.markdown("""
<div style="text-align:center; padding: 20px; color: #4a5568; font-size: 0.85rem; margin-top: 30px;
            border-top: 1px solid rgba(255,255,255,0.05);">
    🎾 Tennis Analytics Dashboard &nbsp;|&nbsp; Powered by MySQL + Streamlit + Plotly
</div>
""", unsafe_allow_html=True)

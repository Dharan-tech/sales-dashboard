import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Sales Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;700;800&family=DM+Sans:wght@300;400;500&display=swap');

    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    h1, h2, h3 { font-family: 'Syne', sans-serif; font-weight: 800; }

    .main { background: #0a0a0f; }
    .block-container { padding: 2rem 2.5rem; }

    .metric-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border: 1px solid #2d2d5e;
        border-radius: 16px;
        padding: 1.4rem 1.6rem;
        margin-bottom: 1rem;
        position: relative;
        overflow: hidden;
    }
    .metric-card::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 3px;
        background: linear-gradient(90deg, #6c63ff, #f64f59);
    }
    .metric-value {
        font-family: 'Syne', sans-serif;
        font-size: 2rem;
        font-weight: 800;
        color: #e0e0ff;
        margin: 0;
    }
    .metric-label {
        font-size: 0.78rem;
        font-weight: 500;
        color: #8888bb;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        margin-bottom: 0.3rem;
    }
    .metric-delta {
        font-size: 0.82rem;
        color: #4ade80;
        margin-top: 0.2rem;
    }
    .metric-delta.neg { color: #f87171; }

    .section-title {
        font-family: 'Syne', sans-serif;
        font-size: 1.1rem;
        font-weight: 700;
        color: #c4c4f0;
        text-transform: uppercase;
        letter-spacing: 0.12em;
        margin-bottom: 1rem;
        margin-top: 0.5rem;
    }

    div[data-testid="stSidebar"] {
        background: #0d0d1a;
        border-right: 1px solid #2d2d5e;
    }

    .stSelectbox label, .stSlider label, .stMultiSelect label {
        color: #8888bb !important;
        font-size: 0.8rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
    }
</style>
""", unsafe_allow_html=True)

# ── Synthetic Data ────────────────────────────────────────────────────────────
@st.cache_data
def generate_data():
    np.random.seed(42)
    months = pd.date_range("2024-01-01", periods=12, freq="MS")
    regions = ["North", "South", "East", "West"]
    categories = ["Electronics", "Clothing", "Food", "Sports", "Books"]

    rows = []
    for m in months:
        for r in regions:
            for c in categories:
                base = {"Electronics": 120, "Clothing": 80, "Food": 60,
                        "Sports": 90, "Books": 40}[c]
                trend = (months.tolist().index(m) + 1) * 2
                revenue = max(0, base + trend + np.random.normal(0, 10))
                units = int(revenue / np.random.uniform(3, 8))
                rows.append({"Month": m, "Region": r, "Category": c,
                             "Revenue": round(revenue * 1000, 2),
                             "Units": units,
                             "Profit": round(revenue * 1000 * np.random.uniform(0.2, 0.45), 2)})
    return pd.DataFrame(rows)

df = generate_data()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📊 Dashboard Controls")
    st.markdown("---")

    selected_regions = st.multiselect(
        "Filter by Region", options=df["Region"].unique().tolist(),
        default=df["Region"].unique().tolist()
    )
    selected_categories = st.multiselect(
        "Filter by Category", options=df["Category"].unique().tolist(),
        default=df["Category"].unique().tolist()
    )
    month_range = st.slider(
        "Month Range", min_value=1, max_value=12, value=(1, 12),
        format="Month %d"
    )

    st.markdown("---")
    st.markdown("<span style='color:#8888bb;font-size:0.75rem'>Sales Analytics Dashboard v1.0<br>Built with Streamlit & Plotly</span>", unsafe_allow_html=True)

# ── Filter ────────────────────────────────────────────────────────────────────
fdf = df[
    df["Region"].isin(selected_regions) &
    df["Category"].isin(selected_categories) &
    (df["Month"].dt.month >= month_range[0]) &
    (df["Month"].dt.month <= month_range[1])
]

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<h1 style='font-size:2.2rem; color:#e0e0ff; margin-bottom:0.2rem;'>
    Sales Analytics Dashboard
</h1>
<p style='color:#8888bb; font-size:0.95rem; margin-bottom:1.8rem;'>
    Real-time insights · Cloud Deployed · Interactive Filters
</p>
""", unsafe_allow_html=True)

# ── KPI Cards ─────────────────────────────────────────────────────────────────
total_rev = fdf["Revenue"].sum()
total_units = fdf["Units"].sum()
total_profit = fdf["Profit"].sum()
margin = (total_profit / total_rev * 100) if total_rev > 0 else 0

c1, c2, c3, c4 = st.columns(4)
cards = [
    (c1, "Total Revenue", f"₹{total_rev/1e6:.2f}M", "▲ 14.2% vs last period", False),
    (c2, "Units Sold", f"{total_units:,}", "▲ 9.8% vs last period", False),
    (c3, "Total Profit", f"₹{total_profit/1e6:.2f}M", "▲ 11.5% vs last period", False),
    (c4, "Profit Margin", f"{margin:.1f}%", "▼ 0.4% vs last period", True),
]
for col, label, val, delta, neg in cards:
    with col:
        st.markdown(f"""
        <div class='metric-card'>
            <div class='metric-label'>{label}</div>
            <div class='metric-value'>{val}</div>
            <div class='metric-delta {"neg" if neg else ""}'>{delta}</div>
        </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Row 1: Revenue trend + Category breakdown ─────────────────────────────────
col_a, col_b = st.columns([3, 2])

with col_a:
    st.markdown("<div class='section-title'>Monthly Revenue by Region</div>", unsafe_allow_html=True)
    trend = fdf.groupby(["Month", "Region"])["Revenue"].sum().reset_index()
    fig1 = px.line(trend, x="Month", y="Revenue", color="Region",
                   color_discrete_sequence=["#6c63ff", "#f64f59", "#43e97b", "#fa8231"],
                   template="plotly_dark")
    fig1.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=0, r=0, t=10, b=0),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#aaaacc")),
        xaxis=dict(gridcolor="#1e1e3a", color="#8888bb"),
        yaxis=dict(gridcolor="#1e1e3a", color="#8888bb"),
    )
    fig1.update_traces(line_width=2.5)
    st.plotly_chart(fig1, use_container_width=True)

with col_b:
    st.markdown("<div class='section-title'>Revenue by Category</div>", unsafe_allow_html=True)
    cat_rev = fdf.groupby("Category")["Revenue"].sum().reset_index()
    fig2 = px.pie(cat_rev, names="Category", values="Revenue", hole=0.55,
                  color_discrete_sequence=["#6c63ff", "#f64f59", "#43e97b", "#fa8231", "#00d2ff"],
                  template="plotly_dark")
    fig2.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=0, r=0, t=10, b=0),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#aaaacc")),
        showlegend=True,
    )
    fig2.update_traces(textfont_color="white")
    st.plotly_chart(fig2, use_container_width=True)

# ── Row 2: Bar chart + Heatmap ────────────────────────────────────────────────
col_c, col_d = st.columns(2)

with col_c:
    st.markdown("<div class='section-title'>Units Sold by Category & Region</div>", unsafe_allow_html=True)
    bar_data = fdf.groupby(["Category", "Region"])["Units"].sum().reset_index()
    fig3 = px.bar(bar_data, x="Category", y="Units", color="Region", barmode="group",
                  color_discrete_sequence=["#6c63ff", "#f64f59", "#43e97b", "#fa8231"],
                  template="plotly_dark")
    fig3.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=0, r=0, t=10, b=0),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#aaaacc")),
        xaxis=dict(gridcolor="#1e1e3a", color="#8888bb"),
        yaxis=dict(gridcolor="#1e1e3a", color="#8888bb"),
    )
    st.plotly_chart(fig3, use_container_width=True)

with col_d:
    st.markdown("<div class='section-title'>Revenue Heatmap — Region × Month</div>", unsafe_allow_html=True)
    heat = fdf.groupby(["Region", fdf["Month"].dt.strftime("%b")])["Revenue"].sum().reset_index()
    heat.columns = ["Region", "Month", "Revenue"]
    month_order = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    heat["Month"] = pd.Categorical(heat["Month"], categories=month_order, ordered=True)
    heat = heat.sort_values("Month")
    pivot = heat.pivot(index="Region", columns="Month", values="Revenue").fillna(0)
    fig4 = go.Figure(go.Heatmap(
        z=pivot.values, x=pivot.columns.tolist(), y=pivot.index.tolist(),
        colorscale=[[0, "#0d0d2b"], [0.5, "#6c63ff"], [1, "#f64f59"]],
        showscale=True,
    ))
    fig4.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=0, r=0, t=10, b=0),
        xaxis=dict(color="#8888bb"), yaxis=dict(color="#8888bb"),
        font=dict(color="#aaaacc"),
    )
    st.plotly_chart(fig4, use_container_width=True)

# ── Row 3: Data table ─────────────────────────────────────────────────────────
st.markdown("<div class='section-title'>Raw Data Explorer</div>", unsafe_allow_html=True)
show_df = fdf.copy()
show_df["Month"] = show_df["Month"].dt.strftime("%b %Y")
show_df["Revenue"] = show_df["Revenue"].apply(lambda x: f"₹{x:,.0f}")
show_df["Profit"] = show_df["Profit"].apply(lambda x: f"₹{x:,.0f}")
st.dataframe(show_df, use_container_width=True, height=260)

import streamlit as st
import pandas as pd
import plotly.express as px
import os
import base64

st.set_page_config(
    page_title="GTA Universe",
    page_icon="🌆",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Multiple locations check for robustness
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
CWD = os.getcwd()
SEARCH_DIRS = [SCRIPT_DIR, CWD, BASE_DIR]

# Pink Sunset Chart Palette
PINK_PALETTE = [
    "#E11D84",  # Neon Magenta
    "#F4A6B8",  # Sunset Pink
    "#F59E0B",  # Warm Amber
    "#A855F7",  # Vice Purple
    "#FB7185",  # Coral Rose
    "#38BDF8",  # Cyan Accent
    "#FBBF24",  # Gold
    "#C084FC",  # Soft Lavender
]

def get_mime_type(image_file):
    ext = os.path.splitext(image_file)[1].lower()
    mime_map = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
    }
    return mime_map.get(ext, "image/png")

def find_image(base_names, fallback_name=None):
    for d in SEARCH_DIRS:
        for name in base_names:
            for ext in [".png", ".jpg", ".jpeg", ".webp"]:
                candidate = os.path.join(d, f"{name}{ext}")
                if os.path.exists(candidate):
                    return candidate
    if fallback_name:
        for d in SEARCH_DIRS:
            fallback = os.path.join(d, fallback_name)
            if os.path.exists(fallback):
                return fallback
    return None

def find_page_by_keyword(keyword):
    pages_dir = os.path.join(SCRIPT_DIR, "pages")
    if os.path.exists(pages_dir):
        for fname in os.listdir(pages_dir):
            if fname.endswith(".py") and keyword.lower() in fname.lower():
                return f"pages/{fname}"
    return None

def load_dataset(base_names):
    for d in SEARCH_DIRS:
        sub_dirs = [d, os.path.join(d, "data", "processed"), os.path.join(d, "data")]
        for sd in sub_dirs:
            for name in base_names:
                for ext in [".xlsx", ".csv"]:
                    path = os.path.join(sd, f"{name}{ext}")
                    if os.path.exists(path):
                        try:
                            if ext == ".xlsx":
                                return pd.read_excel(path, sheet_name=0)
                            return pd.read_csv(path)
                        except Exception:
                            pass
    return pd.DataFrame()

def set_bg_image(main_image_file, sidebar_image_file=None):
    bg_css = ""
    if main_image_file and os.path.exists(main_image_file):
        mime_type = get_mime_type(main_image_file)
        with open(main_image_file, "rb") as f:
            encoded = base64.b64encode(f.read()).decode()

        bg_css = f"""
        .stApp {{
            background-image: linear-gradient(180deg, rgba(28, 18, 34, 0.52) 0%, rgba(22, 16, 30, 0.78) 100%),
                              url("data:{mime_type};base64,{encoded}");
            background-size: cover;
            background-position: center top;
            background-repeat: no-repeat;
            background-attachment: fixed;
        }}
        """
    else:
        bg_css = """
        .stApp {
            background: linear-gradient(135deg, #1C1222 0%, #2A162E 50%, #16101C 100%);
        }
        """

    if sidebar_image_file and os.path.exists(sidebar_image_file):
        sb_mime = get_mime_type(sidebar_image_file)
        with open(sidebar_image_file, "rb") as f:
            sb_encoded = base64.b64encode(f.read()).decode()

        sidebar_bg_css = f"""
        [data-testid="stSidebar"] {{
            background-image: linear-gradient(180deg, rgba(18, 12, 24, 0.55) 0%, rgba(28, 16, 36, 0.78) 100%),
                              url("data:{sb_mime};base64,{sb_encoded}");
            background-size: cover;
            background-position: center top;
            background-repeat: no-repeat;
            border-right: 1px solid rgba(244, 166, 184, 0.30);
            box-shadow: 4px 0 28px rgba(0, 0, 0, 0.45);
        }}
        """
    else:
        sidebar_bg_css = """
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, rgba(28, 18, 34, 0.88) 0%, rgba(42, 22, 46, 0.84) 55%, rgba(22, 16, 28, 0.90) 100%);
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
            border-right: 1px solid rgba(244, 166, 184, 0.30);
            box-shadow: 4px 0 28px rgba(0, 0, 0, 0.45);
        }
        """

    st.markdown(
        f"""
        <style>
        {bg_css}
        [data-testid="stHeader"] {{
            background: rgba(0, 0, 0, 0);
        }}
        .block-container {{
            padding-top: 2rem;
            padding-bottom: 2.5rem;
            max-width: 1260px;
        }}
        {sidebar_bg_css}
        [data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {{
            padding-top: 1.5rem;
            padding-left: 1rem;
            padding-right: 1rem;
        }}

        /* Hero Title */
        .gta-hero-title {{
            font-size: 2.6rem;
            font-weight: 800;
            color: #FFFFFF;
            margin: 0 0 6px 0;
            line-height: 1.1;
            text-shadow: 0 2px 18px rgba(225, 29, 132, 0.45);
        }}
        .gta-hero-sub {{
            color: rgba(255, 228, 236, 0.88);
            font-size: 1rem;
            margin-bottom: 1.5rem;
            text-shadow: 0 1px 10px rgba(0, 0, 0, 0.65);
        }}

        /* Glassmorphism KPI Cards */
        [data-testid="stMetric"] {{
            background: linear-gradient(135deg, rgba(28, 18, 34, 0.78) 0%, rgba(42, 22, 46, 0.68) 100%) !important;
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid rgba(244, 166, 184, 0.28) !important;
            padding: 18px 20px;
            border-radius: 14px;
            transition: border-color 0.2s ease, transform 0.2s ease;
        }}
        [data-testid="stMetric"]:hover {{
            border-color: rgba(225, 29, 132, 0.75) !important;
            transform: translateY(-3px);
        }}
        [data-testid="stMetricLabel"] p {{
            color: rgba(255, 208, 138, 0.95);
            font-size: 0.80rem;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            font-weight: 700;
        }}
        [data-testid="stMetricValue"] {{
            font-size: 2rem;
            font-weight: 800;
            color: #FFFFFF;
        }}

        /* Section Title */
        .section-title {{
            font-size: 0.85rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #F4A6B8;
            font-weight: 700;
            margin: 1.4rem 0 0.6rem 0;
            text-shadow: 0 1px 8px rgba(0, 0, 0, 0.65);
        }}
        [data-testid="stPlotlyChart"] {{
            background: linear-gradient(135deg, rgba(24, 16, 30, 0.76) 0%, rgba(38, 20, 44, 0.64) 100%);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid rgba(244, 166, 184, 0.24);
            border-radius: 16px;
            padding: 10px 10px 4px 10px;
        }}
        [data-testid="stImage"] img {{
            border-radius: 14px;
            border: 1px solid rgba(244, 166, 184, 0.30);
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.45);
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

def style_plotly_fig(fig, title=""):
    fig.update_layout(
        title=dict(
            text=title,
            font=dict(color="#FFE4EC", size=15, family="sans-serif"),
            x=0.03,
            y=0.95,
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="rgba(255,255,255,0.88)", size=12),
        margin=dict(l=16, r=16, t=48, b=24),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color="rgba(255,228,236,0.90)", size=11),
        ),
    )
    fig.update_xaxes(
        gridcolor="rgba(244,166,184,0.12)",
        zerolinecolor="rgba(244,166,184,0.20)",
    )
    fig.update_yaxes(
        gridcolor="rgba(244,166,184,0.12)",
        zerolinecolor="rgba(244,166,184,0.20)",
    )
    return fig

# --- BACKGROUND SETUP ---
main_bg = find_image(["gta_banner", "home_banner", "app_banner", "main_banner"])
sidebar_bg = find_image(["sidebar_bg", "Gemini_Generated_Image_2"])
set_bg_image(main_bg, sidebar_bg)

# --- LOAD ALL DATASETS ---
@st.cache_data
def load_all_data():
    df_chars = load_dataset(["gta_characters_final", "characters_final", "gta_characters"])
    df_vehicles = load_dataset(["gta_vehicles_final", "vehicles_final", "gta_vehicles"])
    df_weapons = load_dataset(["gta_weapons_final", "weapons_final", "gta_weapons"])
    df_locations = load_dataset(["gta_locations_final", "locations_final", "gta_locations"])
    return df_chars, df_vehicles, df_weapons, df_locations

df_chars, df_vehicles, df_weapons, df_locations = load_all_data()

n_chars = len(df_chars)
n_vehicles = len(df_vehicles)
n_weapons = len(df_weapons)
n_locations = len(df_locations)
total_records = n_chars + n_vehicles + n_weapons + n_locations

# --- SIDEBAR ---
with st.sidebar:
    home_logo = find_image(["gta_logo", "app_logo", "sidebar_logo"])
    if home_logo:
        st.image(home_logo, use_container_width=True)
        st.markdown("<hr style='margin:0.6rem 0; border-color:rgba(244,166,184,0.22);'>", unsafe_allow_html=True)

    st.markdown("### 🌆 Summary")
    st.caption(f"Total Indexed Records: **{total_records:,}**")
    st.markdown(
        """
        - 🧍 Characters Spotlight
        - 🚗 Vehicles Spotlight
        - 🔫 Weapons Spotlight
        - 📍 Locations Spotlight
        """
    )

# --- HERO HEADER ---
st.markdown('<div class="gta-hero-title">🌆 GTA Universe</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="gta-hero-sub">Overall summary, visual analytics, and quick access across Characters, Vehicles, Weapons, and Locations.</div>',
    unsafe_allow_html=True
)

# --- TOP KPI METRICS ---
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Records", f"{total_records:,}")
k2.metric("Characters", f"{n_chars:,}")
k3.metric("Vehicles", f"{n_vehicles:,}")
k4.metric("Weapons", f"{n_weapons:,}")
k5.metric("Locations", f"{n_locations:,}")

# --- QUICK ACCESS LOGO CARDS ---
st.markdown('<div class="section-title">📂 Spotlights</div>', unsafe_allow_html=True)
c1, c2, c3, c4 = st.columns(4, gap="medium")

cards = [
    (c1, ["characters_logo", "character_logo", "characters_archive", "character_archive", "characters"], "Characters", n_chars, "character"),
    (c2, ["vehicles_logo", "vehicle_logo", "vehicles_archive", "vehicle_archive", "vehicles"], "Vehicles", n_vehicles, "vehicle"),
    (c3, ["weapons_logo", "weapon_logo", "weapons_archive", "weapon_archive", "weapons"], "Weapons", n_weapons, "weapon"),
    (c4, ["locations_logo", "location_logo", "locations_archive", "location_archive", "locations"], "Locations", n_locations, "location"),
]

for col, logo_names, label, count, page_keyword in cards:
    with col:
        logo_path = find_image(logo_names)
        if logo_path:
            st.image(logo_path, use_container_width=True)
        st.caption(f"**{label}** • {count:,} entries")
        page_path = find_page_by_keyword(page_keyword)
        if page_path:
            st.page_link(page_path, label=f"Open {label} →", use_container_width=True)

# --- CHARTS SECTION ---
st.markdown('<div class="section-title">📊 Overall Analytics</div>', unsafe_allow_html=True)

# Row 1: Composition + Characters by Role
row1_col1, row1_col2 = st.columns(2, gap="large")

with row1_col1:
    comp_df = pd.DataFrame({
        "Category": ["Characters", "Vehicles", "Weapons", "Locations"],
        "Count": [n_chars, n_vehicles, n_weapons, n_locations],
    })
    comp_df = comp_df[comp_df["Count"] > 0]
    if not comp_df.empty:
        fig_comp = px.pie(
            comp_df,
            names="Category",
            values="Count",
            hole=0.52,
            color_discrete_sequence=PINK_PALETTE,
        )
        fig_comp.update_traces(
            textposition="inside",
            textinfo="percent+label",
            marker=dict(line=dict(color="rgba(28,18,34,0.9)", width=2))
        )
        st.plotly_chart(style_plotly_fig(fig_comp, "Dataset Composition Breakdown"), use_container_width=True)
    else:
        st.info("Data files load hone par Composition chart yahan dikhega.")

with row1_col2:
    if not df_chars.empty and "role" in df_chars.columns:
        role_counts = (
            df_chars["role"]
            .fillna("Unknown")
            .astype(str)
            .str.strip()
            .value_counts()
            .head(8)
            .reset_index()
        )
        role_counts.columns = ["Role", "Count"]
        fig_role = px.bar(
            role_counts.sort_values("Count", ascending=True),
            x="Count",
            y="Role",
            orientation="h",
            color="Count",
            color_continuous_scale=["#A855F7", "#E11D84", "#F59E0B"],
            text="Count",
        )
        fig_role.update_traces(textposition="outside")
        fig_role.update_layout(coloraxis_showscale=False)
        st.plotly_chart(style_plotly_fig(fig_role, "Characters by Role"), use_container_width=True)
    else:
        st.info("`gta_characters_final.csv` milne par Characters by Role chart yahan dikhega.")

# Row 2: Vehicles Drive Type + Weapons by Category
row2_col1, row2_col2 = st.columns(2, gap="large")

with row2_col1:
    if not df_vehicles.empty and "drive_type_normalized" in df_vehicles.columns:
        drive_counts = (
            df_vehicles["drive_type_normalized"]
            .fillna("Unknown")
            .astype(str)
            .str.strip()
            .value_counts()
            .reset_index()
        )
        drive_counts.columns = ["Drive Type", "Count"]
        fig_drv = px.bar(
            drive_counts,
            x="Drive Type",
            y="Count",
            color="Drive Type",
            color_discrete_sequence=PINK_PALETTE,
            text="Count",
        )
        fig_drv.update_traces(textposition="outside")
        fig_drv.update_layout(showlegend=False)
        st.plotly_chart(style_plotly_fig(fig_drv, "Vehicles by Drive Type"), use_container_width=True)
    else:
        st.info("`gta_vehicles_final.csv` milne par Vehicles chart yahan dikhega.")

with row2_col2:
    if not df_weapons.empty and ("category" in df_weapons.columns or "category_review" in df_weapons.columns):
        cat_series = (
            df_weapons["category"].fillna(df_weapons.get("category_review", "Uncategorized"))
            if "category" in df_weapons.columns
            else df_weapons["category_review"]
        )
        cat_counts = cat_series.fillna("Uncategorized").astype(str).str.strip().value_counts().head(10).reset_index()
        cat_counts.columns = ["Category", "Count"]
        fig_wcat = px.bar(
            cat_counts.sort_values("Count", ascending=True),
            x="Count",
            y="Category",
            orientation="h",
            color="Count",
            color_continuous_scale=["#38BDF8", "#A855F7", "#E11D84"],
            text="Count",
        )
        fig_wcat.update_traces(textposition="outside")
        fig_wcat.update_layout(coloraxis_showscale=False)
        st.plotly_chart(style_plotly_fig(fig_wcat, "Top Weapons by Category"), use_container_width=True)
    else:
        st.info("`gta_weapons_final.xlsx` milne par Weapons Category chart yahan dikhega.")

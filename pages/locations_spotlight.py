import streamlit as st
import pandas as pd
import os
import base64
import json
import urllib.request
import urllib.parse

st.set_page_config(page_title="Locations Spotlight", page_icon="📍", layout="wide")

# Multiple locations check for robustness
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CWD = os.getcwd()
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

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
    search_dirs = [BASE_DIR, CWD, SCRIPT_DIR]
    for d in search_dirs:
        for name in base_names:
            for ext in [".png", ".jpg", ".jpeg", ".webp"]:
                candidate = os.path.join(d, f"{name}{ext}")
                if os.path.exists(candidate):
                    return candidate
    if fallback_name:
        for d in search_dirs:
            fallback = os.path.join(d, fallback_name)
            if os.path.exists(fallback):
                return fallback
    return None

def set_bg_image(main_image_file, sidebar_image_file=None):
    bg_css = ""
    if main_image_file and os.path.exists(main_image_file):
        mime_type = get_mime_type(main_image_file)
        with open(main_image_file, "rb") as f:
            encoded = base64.b64encode(f.read()).decode()

        bg_css = f"""
        .stApp {{
            background-image: linear-gradient(180deg, rgba(28, 18, 34, 0.42) 0%, rgba(28, 24, 36, 0.65) 100%),
                              url("data:{mime_type};base64,{encoded}");
            background-size: cover;
            background-position: center top;
            background-repeat: no-repeat;
            background-attachment: fixed;
        }}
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
            padding-bottom: 2rem;
            max-width: 1200px;
        }}

        /* === Sidebar Background === */
        {sidebar_bg_css}
        [data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {{
            padding-top: 1.5rem;
            padding-left: 1rem;
            padding-right: 1rem;
        }}
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2,
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h3 {{
            font-size: 0.82rem;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            color: #F4A6B8;
            margin: 0.5rem 0 0.4rem 0;
            font-weight: 700;
        }}
        [data-testid="stSidebar"] hr {{
            border-color: rgba(244, 166, 184, 0.16);
            margin: 0.8rem 0;
        }}
        [data-testid="stSidebar"] div[data-baseweb="select"] > div {{
            background: rgba(28, 18, 34, 0.72);
            border: 1px solid rgba(244, 166, 184, 0.35);
            border-radius: 8px;
            color: #FFFFFF;
        }}
        [data-testid="stSidebar"] div[data-baseweb="select"] > div:hover {{
            border-color: rgba(225, 29, 132, 0.70);
        }}

        /* Location Image Card */
        [data-testid="stImage"] img {{
            border-radius: 16px;
            border: 1px solid rgba(244, 166, 184, 0.35);
            box-shadow: 0 12px 32px rgba(0, 0, 0, 0.55);
            background: rgba(28, 18, 34, 0.55);
            object-fit: cover;
            max-height: 460px;
        }}
        [data-testid="stImage"] figcaption {{
            color: rgba(255, 228, 236, 0.78);
            font-size: 0.85rem;
            margin-top: 6px;
            text-align: center;
        }}

        /* Glassmorphism Metric Cards */
        [data-testid="stMetric"] {{
            background: rgba(28, 20, 36, 0.65) !important;
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid rgba(244, 166, 184, 0.20) !important;
            padding: 14px 16px;
            border-radius: 12px;
            transition: border-color 0.2s ease, transform 0.2s ease;
        }}
        [data-testid="stMetric"]:hover {{
            border-color: rgba(225, 29, 132, 0.65) !important;
            transform: translateY(-2px);
        }}
        [data-testid="stMetricLabel"] p {{
            color: rgba(255, 208, 138, 0.92);
            font-size: 0.78rem;
            letter-spacing: 0.05em;
            text-transform: uppercase;
            font-weight: 600;
        }}
        [data-testid="stMetricValue"] {{
            font-size: 1.25rem;
            font-weight: 700;
            color: #FFFFFF;
            white-space: normal;
            line-height: 1.25;
        }}

        /* Badges & Typography */
        .gta-loc-title {{
            font-size: 2.2rem;
            font-weight: 800;
            color: #FFFFFF;
            margin: 0 0 8px 0;
            line-height: 1.1;
            text-shadow: 0 2px 14px rgba(0, 0, 0, 0.65);
        }}
        .gta-page-subtitle {{
            color: rgba(255, 255, 255, 0.78);
            font-size: 0.92rem;
            margin-bottom: 18px;
            text-shadow: 0 1px 8px rgba(0, 0, 0, 0.55);
        }}
        .gta-badge-row {{
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin-bottom: 14px;
        }}
        .gta-badge {{
            background: rgba(244, 166, 184, 0.18);
            color: #FFE4EC;
            border: 1px solid rgba(244, 166, 184, 0.50);
            padding: 4px 12px;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
            letter-spacing: 0.03em;
        }}
        .gta-badge-amber {{
            background: rgba(245, 158, 11, 0.18);
            color: #FFD08A;
            border: 1px solid rgba(245, 158, 11, 0.50);
        }}
        .gta-badge-magenta {{
            background: rgba(225, 29, 132, 0.22);
            color: #FFD6E8;
            border: 1px solid rgba(225, 29, 132, 0.55);
        }}

        /* Location Glass Box */
        .location-glass-box {{
            background: linear-gradient(135deg, rgba(28, 18, 34, 0.78) 0%, rgba(42, 22, 46, 0.66) 100%);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid rgba(244, 166, 184, 0.28);
            border-radius: 14px;
            padding: 16px 20px;
            margin-top: 12px;
            margin-bottom: 14px;
            color: rgba(255, 255, 255, 0.90);
            line-height: 1.55;
        }}
        .location-section-label {{
            font-size: 0.74rem;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #F4A6B8;
            font-weight: 700;
            margin-bottom: 6px;
        }}

        /* Styled Link Button */
        div[data-testid="stLinkButton"] > a {{
            margin-top: 8px !important;
            background: linear-gradient(135deg, rgba(225, 29, 132, 0.28), rgba(245, 158, 11, 0.18)) !important;
            color: #FFE4EC !important;
            border: 1px solid rgba(244, 166, 184, 0.50) !important;
            border-radius: 10px !important;
            font-weight: 600 !important;
            transition: all 0.2s ease !important;
        }}
        div[data-testid="stLinkButton"] > a:hover {{
            background: linear-gradient(135deg, rgba(225, 29, 132, 0.48), rgba(245, 158, 11, 0.32)) !important;
            border-color: #F4A6B8 !important;
            color: #FFFFFF !important;
            box-shadow: 0 4px 18px rgba(225, 29, 132, 0.35) !important;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

main_bg = find_image(["locations_banner"], fallback_name="gta_banner.png")
sidebar_bg = find_image(["sidebar_bg", "Gemini_Generated_Image_2"])
set_bg_image(main_bg, sidebar_bg)

@st.cache_data
def load_locations():
    search_paths = [
        "gta_locations_final.xlsx",
        "gta_locations_final.csv",
        os.path.join(BASE_DIR, "gta_locations_final.xlsx"),
        os.path.join(BASE_DIR, "gta_locations_final.csv"),
        os.path.join(CWD, "gta_locations_final.xlsx"),
        os.path.join(CWD, "gta_locations_final.csv"),
        os.path.join(SCRIPT_DIR, "gta_locations_final.xlsx"),
        os.path.join(BASE_DIR, "data", "processed", "gta_locations_final.xlsx"),
        os.path.join(BASE_DIR, "data", "processed", "gta_locations_final.csv"),
        os.path.join(CWD, "data", "processed", "gta_locations_final.xlsx"),
        os.path.join(CWD, "data", "processed", "gta_locations_final.csv"),
    ]

    df = None
    for path in search_paths:
        if os.path.exists(path):
            if path.endswith(".xlsx"):
                try:
                    df = pd.read_excel(path, sheet_name=0)
                    break
                except Exception:
                    pass
            elif path.endswith(".csv"):
                try:
                    df = pd.read_csv(path)
                    break
                except Exception:
                    pass

    if df is None:
        return pd.DataFrame()

    df["location_name"] = df["location_name"].astype(str).str.strip()
    df["location_name_clean"] = df["location_name_clean"].fillna(df["location_name"]).astype(str).str.strip()
    df["game_clean"] = df["game"].fillna("General / Multi-Game").astype(str).str.strip()
    df["category_clean"] = df["location_category"].fillna("General Location").astype(str).str.strip()
    df["listing_type_clean"] = (
        df["listing_type"]
        .fillna("location")
        .astype(str)
        .str.replace("_", " ", regex=False)
        .str.title()
        .str.strip()
    )
    df["visible_card_text"] = df["visible_card_text"].fillna("").astype(str).str.strip()
    df["profile_url"] = df["profile_url"].fillna("").astype(str).str.strip()
    df["source_name"] = df["source_name"].fillna("GrandTheftAuto.World").astype(str).str.strip()

    # Handle duplicate display names cleanly
    counts = df["location_name_clean"].value_counts()
    labels = []
    for _, row in df.iterrows():
        name = row["location_name_clean"]
        if counts[name] > 1:
            labels.append(f"{name} ({row['game_clean']})")
        else:
            labels.append(name)
    df["display_name"] = labels

    return df

@st.cache_data(show_spinner=False)
def fetch_image_bytes(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            if resp.status == 200:
                return resp.read()
    except Exception:
        return None
    return None

@st.cache_data(show_spinner=False)
def fetch_location_wiki_image(location_name):
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        # 1. GTA Wiki pageimage lookup
        page_params = urllib.parse.urlencode({
            "action": "query",
            "titles": location_name,
            "redirects": 1,
            "prop": "pageimages",
            "pithumbsize": 800,
            "format": "json"
        })
        page_url = f"https://gta.fandom.com/api.php?{page_params}"
        req = urllib.request.Request(page_url, headers=headers)
        with urllib.request.urlopen(req, timeout=8) as resp:
            p_data = json.loads(resp.read().decode("utf-8"))

        for page in p_data.get("query", {}).get("pages", {}).values():
            thumb = page.get("thumbnail", {})
            if "source" in thumb:
                return fetch_image_bytes(thumb["source"])

        # 2. Fallback: Search article pageimage
        search_params = urllib.parse.urlencode({
            "action": "query",
            "list": "search",
            "srsearch": f"{location_name} GTA",
            "srnamespace": 0,
            "srlimit": 3,
            "format": "json"
        })
        search_url = f"https://gta.fandom.com/api.php?{search_params}"
        req2 = urllib.request.Request(search_url, headers=headers)
        with urllib.request.urlopen(req2, timeout=8) as resp2:
            s_data = json.loads(resp2.read().decode("utf-8"))

        results = s_data.get("query", {}).get("search", [])
        if results:
            best_title = results[0].get("title", "")
            img_params = urllib.parse.urlencode({
                "action": "query",
                "titles": best_title,
                "redirects": 1,
                "prop": "pageimages",
                "pithumbsize": 800,
                "format": "json"
            })
            img_url = f"https://gta.fandom.com/api.php?{img_params}"
            req3 = urllib.request.Request(img_url, headers=headers)
            with urllib.request.urlopen(req3, timeout=8) as resp3:
                img_data = json.loads(resp3.read().decode("utf-8"))
            for page in img_data.get("query", {}).get("pages", {}).values():
                thumb = page.get("thumbnail", {})
                if "source" in thumb:
                    return fetch_image_bytes(thumb["source"])
    except Exception:
        return None
    return None

df = load_locations()

if df.empty:
    st.error("`gta_locations_final.xlsx` (ya `.csv`) file project folder mein nahi mili. Please ensure `gta_locations_final.xlsx` is placed in your project directory.")
    st.stop()

# --- SIDEBAR ---
with st.sidebar:
    logo_path = find_image(["locations_logo", "location_logo", "locations_archive", "location_archive"])
    if logo_path:
        st.image(logo_path, use_container_width=True)
        st.markdown("---")

    st.subheader("🎛️ Location Filters")

    game_options = ["All Games"] + sorted(df["game_clean"].unique().tolist())
    selected_game = st.selectbox(
        "Filter by Game",
        game_options,
        key="loc_game_filter"
    )

    filtered_df = df.copy()
    if selected_game != "All Games":
        filtered_df = filtered_df[filtered_df["game_clean"] == selected_game]

    cat_options = ["All Categories"] + sorted(filtered_df["category_clean"].unique().tolist())
    selected_cat = st.selectbox(
        "Filter by Category",
        cat_options,
        key="loc_cat_filter"
    )

    if selected_cat != "All Categories":
        filtered_df = filtered_df[filtered_df["category_clean"] == selected_cat]

    if filtered_df.empty:
        st.warning("Is filter mein koi location nahi mili.")
        st.stop()

    selected_display = st.selectbox(
        "Select a Location",
        sorted(filtered_df["display_name"].tolist()),
        key="loc_name_select"
    )

loc_data = filtered_df[filtered_df["display_name"] == selected_display].iloc[0]
loc_name = loc_data["location_name_clean"]

# --- HEADER ---
st.markdown("## 📍 Locations Spotlight")
st.markdown(
    '<div class="gta-page-subtitle">Explore cities, districts, and iconic landmarks across the GTA universe.</div>',
    unsafe_allow_html=True
)

# --- 2-COLUMN HERO LAYOUT ---
img_col, info_col = st.columns([1.0, 1.4], gap="large")

with img_col:
    img_path = None
    for ext in [".png", ".jpg", ".jpeg", ".webp"]:
        for search_dir in [BASE_DIR, CWD, SCRIPT_DIR]:
            candidate = os.path.join(search_dir, "location_images", f"{loc_name}{ext}")
            if os.path.exists(candidate):
                img_path = candidate
                break
        if img_path:
            break

    caption_text = f"{loc_name} • {loc_data['category_clean']}"

    if img_path:
        st.image(img_path, caption=caption_text, width="stretch")
    else:
        with st.spinner("Loading location image..."):
            img_bytes = fetch_location_wiki_image(loc_name)
        if img_bytes:
            st.image(img_bytes, caption=caption_text, width="stretch")
        else:
            st.info(f"Add `{loc_name}.jpg` or `.png` to `location_images/` folder.")

with info_col:
    st.markdown(f'<div class="gta-loc-title">{loc_name}</div>', unsafe_allow_html=True)

    st.markdown(
        f"""
        <div class="gta-badge-row">
            <span class="gta-badge gta-badge-amber">{loc_data["category_clean"]}</span>
            <span class="gta-badge gta-badge-magenta">{loc_data["game_clean"]}</span>
            <span class="gta-badge">{loc_data["listing_type_clean"]}</span>
        </div>
        """,
        unsafe_allow_html=True
    )

    m1, m2 = st.columns(2)
    m1.metric("Category", loc_data["category_clean"])
    m2.metric("Game / Scope", loc_data["game_clean"])

    m3, m4 = st.columns(2)
    m3.metric("Listing Type", loc_data["listing_type_clean"])
    m4.metric("Source", loc_data["source_name"])

    card_text = (
        loc_data["visible_card_text"]
        if loc_data["visible_card_text"]
        else "No additional listing details available for this location."
    )
    st.markdown(
        f"""
        <div class="location-glass-box">
            <div class="location-section-label">Listing Context</div>
            <div>{card_text}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
        <div class="location-glass-box">
            <div class="location-section-label">Full Listing Label</div>
            <div class="gta-badge-row" style="margin-bottom:0;">
                <span class="gta-badge">{loc_data["location_name"]}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    if loc_data["profile_url"]:
        st.link_button(
            f"🌐 Open {loc_name} on GrandTheftAuto.World",
            loc_data["profile_url"],
            use_container_width=False
        )

import streamlit as st
import pandas as pd
import os
import base64
import re
import json
import urllib.request
import urllib.parse

st.set_page_config(page_title="Vehicle Spotlight", page_icon="🚘", layout="wide")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def find_image(base_names, fallback_name=None):
    for name in base_names:
        for ext in [".png", ".jpg", ".jpeg", ".webp"]:
            candidate = os.path.join(BASE_DIR, f"{name}{ext}")
            if os.path.exists(candidate):
                return candidate
    if fallback_name:
        fallback = os.path.join(BASE_DIR, fallback_name)
        if os.path.exists(fallback):
            return fallback
    return None

def set_bg_image(image_file):
    bg_css = ""
    if image_file and os.path.exists(image_file):
        ext = os.path.splitext(image_file)[1].lower()
        mime_map = {
            ".png": "image/png",
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".webp": "image/webp",
        }
        mime_type = mime_map.get(ext, "image/png")

        with open(image_file, "rb") as f:
            encoded = base64.b64encode(f.read()).decode()

        bg_css = f"""
        .stApp {{
            background-image: linear-gradient(180deg, rgba(28, 18, 34, 0.35) 0%, rgba(28, 24, 36, 0.55) 100%),
                              url("data:{mime_type};base64,{encoded}");
            background-size: cover;
            background-position: center center;
            background-repeat: no-repeat;
            background-attachment: fixed;
        }}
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

        /* === Pink Sunset Matching Sidebar === */
        [data-testid="stSidebar"] {{
            background: linear-gradient(180deg, rgba(28, 18, 34, 0.88) 0%, rgba(42, 22, 46, 0.84) 55%, rgba(22, 16, 28, 0.90) 100%);
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
            border-right: 1px solid rgba(244, 166, 184, 0.30);
            box-shadow: 4px 0 28px rgba(0, 0, 0, 0.45);
        }}
        [data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {{
            padding-top: 1rem;
            padding-left: 1rem;
            padding-right: 1rem;
        }}
        .sidebar-logo-container {{
            text-align: center;
            padding: 10px 5px 15px 5px;
            border-bottom: 1px solid rgba(244, 166, 184, 0.16);
            margin-bottom: 12px;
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
            background: rgba(244, 166, 184, 0.08);
            border: 1px solid rgba(244, 166, 184, 0.25);
            border-radius: 8px;
            color: #FFFFFF;
        }}
        [data-testid="stSidebar"] div[data-baseweb="select"] > div:hover {{
            border-color: rgba(225, 29, 132, 0.70);
        }}

        /* Hero vehicle image card */
        [data-testid="stImage"] img {{
            border-radius: 14px;
            border: 1px solid rgba(244, 166, 184, 0.35);
            box-shadow: 0 12px 32px rgba(0, 0, 0, 0.55);
            object-fit: cover;
        }}
        [data-testid="stImage"] figcaption {{
            color: rgba(255, 228, 236, 0.78);
            font-size: 0.85rem;
            margin-top: 6px;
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
            font-size: 1.35rem;
            font-weight: 700;
            color: #FFFFFF;
            white-space: normal;
            overflow: visible;
            text-overflow: unset;
            line-height: 1.25;
        }}

        /* Custom Pink Sunset Badges */
        .gta-badge-row {{
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin-bottom: 18px;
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

        .gta-car-title {{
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

        /* Styled Link Button */
        div[data-testid="stLinkButton"] > a {{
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

set_bg_image(find_image(["vehicle_banner", "vehicles_banner"], fallback_name="gta_banner.png"))

def normalize_name(name):
    return re.sub(r"[^a-z0-9]", "", str(name).lower())

@st.cache_data(show_spinner=False)
def fetch_image_bytes(url):
    try:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0"}
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            if resp.status == 200:
                return resp.read()
    except Exception:
        return None
    return None

@st.cache_data(show_spinner=False)
def fetch_sa_wiki_image(vehicle_name):
    """GTA San Andreas ke liye GTA Wiki (Fandom) File namespace se front photo fetch karta hai."""
    headers = {"User-Agent": "Mozilla/5.0"}
    query_name = str(vehicle_name).strip().title()

    try:
        params = urllib.parse.urlencode({
            "action": "query",
            "list": "search",
            "srsearch": f"{query_name} GTASA",
            "srnamespace": 6,
            "srlimit": 10,
            "format": "json"
        })
        search_url = f"https://gta.fandom.com/api.php?{params}"
        req = urllib.request.Request(search_url, headers=headers)
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))

        results = [item.get("title", "") for item in data.get("query", {}).get("search", [])]
        valid = [
            t for t in results
            if t.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
            and "colors" not in t.lower()
            and "logo" not in t.lower()
            and "icon" not in t.lower()
        ]
        if not valid:
            return None

        chosen_title = next(
            (t for t in valid if "front" in t.lower() and "gtasa" in t.lower()),
            next((t for t in valid if "gtasa" in t.lower()), valid[0])
        )

        info_params = urllib.parse.urlencode({
            "action": "query",
            "titles": chosen_title,
            "prop": "imageinfo",
            "iiprop": "url",
            "format": "json"
        })
        info_url = f"https://gta.fandom.com/api.php?{info_params}"
        req2 = urllib.request.Request(info_url, headers=headers)
        with urllib.request.urlopen(req2, timeout=8) as resp2:
            info_data = json.loads(resp2.read().decode("utf-8"))

        info_pages = info_data.get("query", {}).get("pages", {})
        for page in info_pages.values():
            img_info = page.get("imageinfo", [])
            if img_info and "url" in img_info[0]:
                return fetch_image_bytes(img_info[0]["url"])
    except Exception:
        return None
    return None

@st.cache_data
def load_all_vehicles():
    frames = []

    img_map = {}
    img_csv_path = os.path.join(BASE_DIR, "gta_5_vehicles.csv")
    if os.path.exists(img_csv_path):
        img_df = pd.read_csv(img_csv_path)
        for _, row in img_df.iterrows():
            thumb = row.get("thumbnail", "")
            if pd.notna(thumb) and str(thumb).startswith("http"):
                thumb_url = str(thumb).strip()
                raw_name = str(row.get("name", "")).strip()
                raw_mfg = str(row.get("Manufacturer", "")).strip()

                key_name = normalize_name(raw_name)
                if key_name:
                    img_map[key_name] = thumb_url

                if raw_mfg and raw_mfg.lower() != "nan":
                    key_full = normalize_name(f"{raw_mfg} {raw_name}")
                    img_map[key_full] = thumb_url

    def find_gta5_image(full_name, mfg):
        k1 = normalize_name(full_name)
        if k1 in img_map:
            return img_map[k1]

        if pd.notna(mfg) and str(mfg).strip():
            mfg_str = str(mfg).strip()
            stripped = re.sub(rf"^{re.escape(mfg_str)}\s+", "", str(full_name), flags=re.IGNORECASE).strip()
            k2 = normalize_name(stripped)
            if k2 in img_map:
                return img_map[k2]

        parts = str(full_name).split()
        if len(parts) > 1:
            k3 = normalize_name(" ".join(parts[1:]))
            if k3 in img_map:
                return img_map[k3]

        return ""

    # 1. GTA San Andreas
    sa_path = os.path.join(BASE_DIR, "gta_vehicles_final.csv")
    if os.path.exists(sa_path):
        sa = pd.read_csv(sa_path)
        sa_clean = pd.DataFrame({
            "game": "GTA San Andreas",
            "vehicle_name": sa["vehicle_model"].astype(str).str.strip(),
            "vehicle_class": "Classic",
            "drive_type": sa["drive_type_normalized"].fillna("N/A"),
            "engine_or_mfg": sa["engine_type_normalized"].fillna("N/A"),
            "max_speed": sa["max_velocity_kmh"].apply(lambda x: f"{x:.1f} km/h" if pd.notna(x) else "N/A"),
            "mass": sa["mass_kg"].apply(lambda x: f"{x:,.0f} kg" if pd.notna(x) else "N/A"),
            "price": sa["monetary_value_usd"].apply(lambda x: f"${x:,.0f}" if pd.notna(x) else "N/A"),
            "image_url": "",
            "vehicle_url": "",
        })
        frames.append(sa_clean)

    # 2. GTA V
    gta5_files = [
        os.path.join(BASE_DIR, "gta_data_batch_1.csv"),
        os.path.join(BASE_DIR, "gta_data_batch_2.csv"),
        os.path.join(BASE_DIR, "gta_data_batch_3.csv"),
    ]
    g5_parts = [pd.read_csv(p) for p in gta5_files if os.path.exists(p)]
    if g5_parts:
        g5 = pd.concat(g5_parts, ignore_index=True).drop_duplicates(subset=["title"])

        def clean_name(val):
            return re.sub(r"^GTA\s*5:\s*", "", str(val)).strip()

        def clean_weight(val):
            return str(val).replace("\t", " ").strip() if pd.notna(val) else "N/A"

        def clean_speed(val):
            s = str(val)
            m = re.search(r"\(([\d.]+\s*km/h)\)", s)
            return m.group(1) if m else s

        def clean_url(val):
            if pd.isna(val):
                return ""
            return str(val).replace(".com//", ".com/").strip()

        names = g5["title"].apply(clean_name)
        mfgs = g5["manufacturer"].fillna("Unknown")
        urls = g5["vehicle_url"].apply(clean_url) if "vehicle_url" in g5.columns else ""
        thumbs = [find_gta5_image(n, m) for n, m in zip(names, mfgs)]

        g5_clean = pd.DataFrame({
            "game": "GTA V",
            "vehicle_name": names,
            "vehicle_class": g5["vehicle_class"].fillna("N/A"),
            "drive_type": g5["drive_train"].fillna("N/A"),
            "engine_or_mfg": mfgs,
            "max_speed": g5["top_speed_in_game"].apply(clean_speed),
            "mass": g5["weight_in_kg"].apply(clean_weight),
            "price": g5["price"].fillna("N/A").astype(str),
            "image_url": thumbs,
            "vehicle_url": urls,
        })
        frames.append(g5_clean)

    return pd.concat(frames, ignore_index=True)

df = load_all_vehicles()

# Sidebar Filters with Brand Logo
with st.sidebar:
    logo_path = find_image(["vehicles_logo", "vehicle_logo", "vehicles_archive", "vehicle_archive"])
    if logo_path:
        st.image(logo_path, use_container_width=True)
    else:
        st.markdown(
            '<div class="sidebar-logo-container"><h2 style="color:#FFF; margin:0;">🏎️ GTA GARAGE</h2></div>',
            unsafe_allow_html=True
        )

    st.markdown("---")
    st.subheader("🎛️ Filters")
    selected_game = st.selectbox(
        "Select Game Version",
        sorted(df["game"].dropna().unique()),
        key="spotlight_game_select"
    )
    game_df = df[df["game"] == selected_game]
    selected_car = st.selectbox(
        "Select a Vehicle",
        sorted(game_df["vehicle_name"].dropna().unique()),
        key="spotlight_car_select"
    )

car_data = game_df[game_df["vehicle_name"] == selected_car].iloc[0]

# Header
st.markdown("## 🚘 Single Vehicle Spotlight")
st.markdown(
    '<div class="gta-page-subtitle">Explore detailed specifications, performance stats, and official imagery across GTA titles.</div>',
    unsafe_allow_html=True
)

# 2-Column Hero Layout
img_col, info_col = st.columns([1.05, 1.35], gap="large")

with img_col:
    img_path = None
    for ext in [".png", ".jpg", ".jpeg", ".webp"]:
        candidate = os.path.join(BASE_DIR, "vehicle_images", f"{selected_car}{ext}")
        if os.path.exists(candidate):
            img_path = candidate
            break

    if img_path:
        st.image(img_path, caption=f"{selected_car} • {selected_game}", width="stretch")
    elif selected_game == "GTA San Andreas":
        with st.spinner("Loading vehicle photo..."):
            img_bytes = fetch_sa_wiki_image(selected_car)
        if img_bytes:
            st.image(img_bytes, caption=f"{selected_car} • {selected_game}", width="stretch")
        else:
            st.info(f"Add `{selected_car}.jpg` or `.png` to `vehicle_images/` folder.")
    elif car_data["image_url"]:
        with st.spinner("Loading vehicle photo..."):
            img_bytes = fetch_image_bytes(car_data["image_url"])
        if img_bytes:
            st.image(img_bytes, caption=f"{selected_car} • {selected_game}", width="stretch")
        elif car_data["vehicle_url"]:
            st.link_button(f"🔗 View {selected_car} on GTABase", car_data["vehicle_url"], use_container_width=True)
        else:
            st.info(f"Add `{selected_car}.jpg` or `.png` to `vehicle_images/` folder.")
    else:
        if car_data["vehicle_url"]:
            st.link_button(f"🔗 View {selected_car} on GTABase", car_data["vehicle_url"], use_container_width=True)
        else:
            st.info(f"Add `{selected_car}.jpg` or `.png` to `vehicle_images/` folder.")

with info_col:
    st.markdown(f'<div class="gta-car-title">{selected_car}</div>', unsafe_allow_html=True)

    badge_two = car_data["engine_or_mfg"] if selected_game == "GTA San Andreas" else car_data["vehicle_class"]
    st.markdown(
        f"""
        <div class="gta-badge-row">
            <span class="gta-badge">{selected_game}</span>
            <span class="gta-badge gta-badge-amber">{badge_two}</span>
            <span class="gta-badge">{car_data["drive_type"]}</span>
        </div>
        """,
        unsafe_allow_html=True
    )

    r1c1, r1c2 = st.columns(2)
    r1c1.metric("Max Speed", car_data["max_speed"])
    r1c2.metric("Price (USD)", car_data["price"])

    r2c1, r2c2 = st.columns(2)
    second_label = "Engine Type" if selected_game == "GTA San Andreas" else "Manufacturer"
    r2c1.metric(second_label, car_data["engine_or_mfg"])
    r2c2.metric("Mass / Weight", car_data["mass"])

    r3c1, r3c2 = st.columns(2)
    r3c1.metric("Drive Type", car_data["drive_type"])
    r3c2.metric(
        "Class" if selected_game == "GTA V" else "Game Edition",
        car_data["vehicle_class"] if selected_game == "GTA V" else selected_game
    )

    if selected_game == "GTA V" and car_data["vehicle_url"]:
        st.write("")
        st.link_button(f"🌐 Open {selected_car} on GTABase", car_data["vehicle_url"])

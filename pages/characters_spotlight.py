import streamlit as st
import pandas as pd
import os
import base64
import json
import urllib.request
import urllib.parse

st.set_page_config(page_title="Character Spotlight", page_icon="🕶️", layout="wide")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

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

def set_bg_image(main_image_file, sidebar_image_file=None):
    bg_css = ""
    if main_image_file and os.path.exists(main_image_file):
        mime_type = get_mime_type(main_image_file)
        with open(main_image_file, "rb") as f:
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

        /* Character Portrait (Full Image Without Cropping) */
        [data-testid="stImage"] img {{
            border-radius: 16px;
            border: 1px solid rgba(244, 166, 184, 0.35);
            box-shadow: 0 12px 32px rgba(0, 0, 0, 0.55);
            background: rgba(28, 18, 34, 0.45);
            object-fit: contain;
            max-height: 550px;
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
        .gta-char-title {{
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

        /* Bio Glass Box */
        .char-glass-box {{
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
        .char-section-label {{
            font-size: 0.74rem;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #F4A6B8;
            font-weight: 700;
            margin-bottom: 6px;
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

main_bg = find_image(["character_banner"], fallback_name="gta_banner.png")
sidebar_bg = find_image(["sidebar_bg", "Gemini_Generated_Image_2"])
set_bg_image(main_bg, sidebar_bg)

@st.cache_data
def load_characters():
    csv_candidates = [
        os.path.join(BASE_DIR, "gta_characters_final.csv"),
        os.path.join(BASE_DIR, "data", "processed", "gta_characters_final.csv"),
    ]
    xlsx_candidates = [
        os.path.join(BASE_DIR, "gta_characters_final.xlsx"),
        os.path.join(BASE_DIR, "data", "processed", "gta_characters_final.xlsx"),
    ]

    df = None
    for path in csv_candidates:
        if os.path.exists(path):
            df = pd.read_csv(path)
            break
    if df is None:
        for path in xlsx_candidates:
            if os.path.exists(path):
                df = pd.read_excel(path, sheet_name=0)
                break

    if df is None:
        return pd.DataFrame()

    df["character_name"] = df["character_name"].astype(str).str.strip()
    df["role"] = df["role"].fillna("Unknown").astype(str).str.strip()
    df["recurrence_group"] = df["recurrence_group"].fillna("Single-Game").astype(str).str.strip()
    df["games_appeared"] = df["games_appeared"].fillna("").astype(str).str.strip()
    df["description"] = df["description"].fillna("").astype(str).str.strip()
    df["portrait_alt_text"] = df["portrait_alt_text"].fillna("").astype(str).str.strip()
    df["character_profile_url"] = df["character_profile_url"].fillna("").astype(str).str.strip()

    # Handle duplicate character name ("Mike") cleanly in dropdown
    name_counts = df["character_name"].value_counts()
    labels = []
    for _, row in df.iterrows():
        name = row["character_name"]
        if name_counts[name] > 1:
            first_game = row["games_appeared"].split(" · ")[0]
            labels.append(f"{name} ({first_game})")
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
def fetch_character_wiki_image(character_name):
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        # 1. Pehle full-body artwork / render search karo (PNG priority)
        for keyword in [f"{character_name} artwork", f"{character_name} render"]:
            art_params = urllib.parse.urlencode({
                "action": "query",
                "list": "search",
                "srsearch": keyword,
                "srnamespace": 6,
                "srlimit": 8,
                "format": "json"
            })
            art_url = f"https://gta.fandom.com/api.php?{art_params}"
            req = urllib.request.Request(art_url, headers=headers)
            with urllib.request.urlopen(req, timeout=8) as resp:
                data = json.loads(resp.read().decode("utf-8"))

            results = [item.get("title", "") for item in data.get("query", {}).get("search", [])]
            valid = [
                t for t in results
                if t.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))
                and character_name.lower().split()[0] in t.lower()
                and "logo" not in t.lower()
                and "icon" not in t.lower()
                and "map" not in t.lower()
            ]
            if valid:
                chosen = next((t for t in valid if t.lower().endswith(".png")), valid[0])
                info_params = urllib.parse.urlencode({
                    "action": "query",
                    "titles": chosen,
                    "prop": "imageinfo",
                    "iiprop": "url",
                    "format": "json"
                })
                info_url = f"https://gta.fandom.com/api.php?{info_params}"
                req_info = urllib.request.Request(info_url, headers=headers)
                with urllib.request.urlopen(req_info, timeout=8) as resp_info:
                    info_data = json.loads(resp_info.read().decode("utf-8"))
                for page in info_data.get("query", {}).get("pages", {}).values():
                    img_info = page.get("imageinfo", [])
                    if img_info and "url" in img_info[0]:
                        return fetch_image_bytes(img_info[0]["url"])

        # 2. Fallback: Direct character page ka main infobox portrait fetch karo
        page_params = urllib.parse.urlencode({
            "action": "query",
            "titles": character_name,
            "redirects": 1,
            "prop": "pageimages",
            "pithumbsize": 600,
            "format": "json"
        })
        page_url = f"https://gta.fandom.com/api.php?{page_params}"
        req2 = urllib.request.Request(page_url, headers=headers)
        with urllib.request.urlopen(req2, timeout=8) as resp2:
            p_data = json.loads(resp2.read().decode("utf-8"))

        for page in p_data.get("query", {}).get("pages", {}).values():
            thumb = page.get("thumbnail", {})
            if "source" in thumb:
                return fetch_image_bytes(thumb["source"])

        # 3. Last fallback: Article search karke uska pageimage lo
        search_params = urllib.parse.urlencode({
            "action": "query",
            "list": "search",
            "srsearch": character_name,
            "srnamespace": 0,
            "srlimit": 3,
            "format": "json"
        })
        search_url = f"https://gta.fandom.com/api.php?{search_params}"
        req3 = urllib.request.Request(search_url, headers=headers)
        with urllib.request.urlopen(req3, timeout=8) as resp3:
            s_data = json.loads(resp3.read().decode("utf-8"))

        results = s_data.get("query", {}).get("search", [])
        if results:
            best_title = results[0].get("title", "")
            img_params = urllib.parse.urlencode({
                "action": "query",
                "titles": best_title,
                "redirects": 1,
                "prop": "pageimages",
                "pithumbsize": 600,
                "format": "json"
            })
            img_url = f"https://gta.fandom.com/api.php?{img_params}"
            req4 = urllib.request.Request(img_url, headers=headers)
            with urllib.request.urlopen(req4, timeout=8) as resp4:
                img_data = json.loads(resp4.read().decode("utf-8"))
            for page in img_data.get("query", {}).get("pages", {}).values():
                thumb = page.get("thumbnail", {})
                if "source" in thumb:
                    return fetch_image_bytes(thumb["source"])
    except Exception:
        return None
    return None

df = load_characters()

if df.empty:
    st.error("`gta_characters_final.csv` ya `gta_characters_final.xlsx` project folder (ya `data/processed/`) mein nahi mili.")
    st.stop()

# Build list of all 17 GTA games
all_games = sorted(
    df["games_appeared"]
    .str.split(" · ")
    .explode()
    .str.strip()
    .dropna()
    .unique()
    .tolist()
)

# --- SIDEBAR ---
with st.sidebar:
    logo_path = find_image(["characters_logo", "character_logo", "characters_archive", "character_archive"])
    if logo_path:
        st.image(logo_path, use_container_width=True)
        st.markdown("---")

    st.subheader("🎛️ Character Filters")

    selected_game = st.selectbox(
        "Filter by GTA Game",
        ["All Games"] + all_games,
        key="char_game_filter"
    )

    filtered_df = df.copy()
    if selected_game != "All Games":
        filtered_df = filtered_df[
            filtered_df["games_appeared"].apply(
                lambda g: selected_game in [x.strip() for x in str(g).split(" · ")]
            )
        ]

    role_options = ["All Roles"] + sorted(filtered_df["role"].unique().tolist())
    selected_role = st.selectbox(
        "Filter by Role",
        role_options,
        key="char_role_filter"
    )

    if selected_role != "All Roles":
        filtered_df = filtered_df[filtered_df["role"] == selected_role]

    if filtered_df.empty:
        st.warning("Is filter mein koi character nahi mila.")
        st.stop()

    selected_display = st.selectbox(
        "Select a Character",
        sorted(filtered_df["display_name"].tolist()),
        key="char_name_select"
    )

char_data = filtered_df[filtered_df["display_name"] == selected_display].iloc[0]
char_name = char_data["character_name"]
games_list = [g.strip() for g in char_data["games_appeared"].split(" · ") if g.strip()]

# --- HEADER ---
st.markdown("## 🕶️ Character Spotlight")
st.markdown(
    '<div class="gta-page-subtitle">Explore profiles, roles, and game appearances across 17 GTA titles.</div>',
    unsafe_allow_html=True
)

# --- 2-COLUMN HERO LAYOUT ---
img_col, info_col = st.columns([1.0, 1.4], gap="large")

with img_col:
    img_path = None
    for ext in [".png", ".jpg", ".jpeg", ".webp"]:
        candidate = os.path.join(BASE_DIR, "character_images", f"{char_name}{ext}")
        if os.path.exists(candidate):
            img_path = candidate
            break

    caption_text = char_data["portrait_alt_text"] if char_data["portrait_alt_text"] else f"{char_name} • {char_data['role']}"

    if img_path:
        st.image(img_path, caption=caption_text, width="stretch")
    else:
        with st.spinner("Loading character portrait..."):
            img_bytes = fetch_character_wiki_image(char_name)
        if img_bytes:
            st.image(img_bytes, caption=caption_text, width="stretch")
        else:
            st.info(f"Add `{char_name}.jpg` or `.png` to `character_images/` folder.")

with info_col:
    st.markdown(f'<div class="gta-char-title">{char_name}</div>', unsafe_allow_html=True)

    st.markdown(
        f"""
        <div class="gta-badge-row">
            <span class="gta-badge gta-badge-amber">{char_data["role"]}</span>
            <span class="gta-badge gta-badge-magenta">{char_data["recurrence_group"]}</span>
            <span class="gta-badge">{int(char_data["game_appearance_count"])} Game{"s" if int(char_data["game_appearance_count"]) != 1 else ""}</span>
        </div>
        """,
        unsafe_allow_html=True
    )

    m1, m2 = st.columns(2)
    m1.metric("Role", char_data["role"])
    m2.metric("Game Appearances", f"{int(char_data['game_appearance_count'])} Titles")

    bio_text = (
        char_data["description"]
        if char_data["description"]
        else "No description available for this character in the dataset."
    )
    st.markdown(
        f"""
        <div class="char-glass-box">
            <div class="char-section-label">Character Bio</div>
            <div>{bio_text}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    game_badges_html = "".join(
        f'<span class="gta-badge">{g}</span>' for g in games_list
    )
    st.markdown(
        f"""
        <div class="char-glass-box">
            <div class="char-section-label">Games Appeared In</div>
            <div class="gta-badge-row" style="margin-bottom:0;">{game_badges_html}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    if char_data["character_profile_url"]:
        st.link_button(
            f"🌐 Open {char_name}'s Full Profile",
            char_data["character_profile_url"],
            use_container_width=False
        )

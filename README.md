# 🌆 GTA Universe Dashboard

An interactive multi-page **Streamlit** dashboard exploring the Grand Theft Auto universe across **Characters, Vehicles, Weapons, and Locations**, built with **Plotly** analytics and a custom **Pink Sunset Glassmorphism UI**.

## 🚀 Live Demo
**[Open GTA Universe Dashboard →](https://gta-universe-dashboard.streamlit.app)**

*(Replace the URL above if you chose a different custom subdomain during deployment.)*

---

## 📊 Dataset Overview
Total Indexed Records: **821**

| Category | Records | Description |
| :--- | :---: | :--- |
| **Characters** | 364 | Protagonists, antagonists, and supporting characters across GTA titles |
| **Vehicles** | 162 | Vehicle specifications, drive types, and performance metrics |
| **Weapons** | 169 | Weapon categories, stats, and recurrence details |
| **Locations** | 126 | Iconic cities, districts, and landmarks across the GTA universe |

---

## ✨ Key Features
- **Home Overview (`app.py`)**: Top-level KPI cards, quick-access spotlight links, and a balanced **4-chart analytics layout**:
  - Dataset Composition Breakdown (Donut Chart)
  - Characters by Role (Horizontal Bar Chart)
  - Vehicles by Drive Type (Bar Chart)
  - Top Weapons by Category (Horizontal Bar Chart)
- **Multi-Page Spotlights (`pages/`)**:
  - **Characters Spotlight**
  - **Vehicles Spotlight**
  - **Weapons Spotlight**
  - **Locations Spotlight**
- **Custom UI/UX**: Pink Sunset glassmorphism theme using custom CSS for background banners, translucent KPI cards, sidebar styling, and themed Plotly charts.
- **Resilient File Loading**: Automatically searches across project directories to load CSV/XLSX datasets and visual assets seamlessly both locally and on Streamlit Community Cloud.

---

## 🛠️ Tech Stack
- **Language:** Python
- **Web Framework:** Streamlit
- **Data Processing:** Pandas, OpenPyXL
- **Visualizations:** Plotly Express
- **Deployment:** GitHub & Streamlit Community Cloud

---

## 💻 Run Locally

1. **Clone the repository**
   ```bash
   git clone [https://github.com/nimbareshruti08/gta-universe-dashboard.git](https://github.com/nimbareshruti08/gta-universe-dashboard.git)
   cd gta-universe-dashboard
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the dashboard**
   ```bash
   streamlit run app.py
   ```

---

## 📁 Project Structure
```text
gta-universe-dashboard/
├── app.py                 # Main Home Dashboard
├── requirements.txt       # Python dependencies
├── pages/                 # Multi-page Spotlights (Characters, Vehicles, Weapons, Locations)
├── data/                  # Processed CSV / XLSX datasets (or root-level data files)
└── README.md              # Project documentation
```

---

## 👤 Author
**Shruti Nimbare**
- GitHub: [@nimbareshruti08](https://github.com/nimbareshruti08)

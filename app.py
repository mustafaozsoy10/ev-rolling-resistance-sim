import streamlit as st
import streamlit.components.v1 as components
import numpy as np
import plotly.graph_objects as go

st.set_page_config(
    page_title="EV Telemetri & 3D Araç Simülasyonu",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Araç Teknik Veritabanı ---
EV_PROFILES = {
    "Togg T10X V2 Uzun Menzil": {
        "body": "suv",
        "segment": "C-SUV • RWD",
        "mass": 2126,
        "battery": 88.5,
        "cd": 0.29,
        "area": 2.55,
        "ref_bar": 2.5,
        "ref_psi": 36.0,
        "c_rr_ref": 0.0105,
        "wltp_km": 523,
        "tire": "235/50 R19",
        "accent": "#0284c7",
        "fill_rgba": "rgba(2, 132, 199, 0.14)"
    },
    "Opel Corsa-e (50 kWh / 136 hp)": {
        "body": "hatch",
        "segment": "B-Hatchback • FWD",
        "mass": 1530,
        "battery": 45.0,
        "cd": 0.29,
        "area": 2.13,
        "ref_bar": 2.5,
        "ref_psi": 36.0,
        "c_rr_ref": 0.0102,
        "wltp_km": 337,
        "tire": "195/55 R16 • Tam yük arka: 3.1 bar / 45 PSI",
        "accent": "#d97706",
        "fill_rgba": "rgba(217, 119, 6, 0.14)"
    },
    "Hyundai Ioniq 5 Long Range": {
        "body": "suv",
        "segment": "C-Crossover • RWD",
        "mass": 1990,
        "battery": 77.4,
        "cd": 0.288,
        "area": 2.58,
        "ref_bar": 2.4,
        "ref_psi": 35.0,
        "c_rr_ref": 0.0095,
        "wltp_km": 507,
        "tire": "235/55 R19",
        "accent": "#4f46e5",
        "fill_rgba": "rgba(79, 70, 229, 0.14)"
    },
    "Tesla Model 3 Long Range": {
        "body": "sedan",
        "segment": "D-Sedan • AWD",
        "mass": 1828,
        "battery": 75.0,
        "cd": 0.219,
        "area": 2.22,
        "ref_bar": 2.9,
        "ref_psi": 42.0,
        "c_rr_ref": 0.0085,
        "wltp_km": 629,
        "tire": "235/45 R18",
        "accent": "#e11d48",
        "fill_rgba": "rgba(225, 29, 72, 0.14)"
    },
    "BYD Seal Excellence AWD": {
        "body": "sedan",
        "segment": "D-Sedan • AWD",
        "mass": 2185,
        "battery": 82.5,
        "cd": 0.219,
        "area": 2.28,
        "ref_bar": 2.7,
        "ref_psi": 39.0,
        "c_rr_ref": 0.0090,
        "wltp_km": 520,
        "tire": "235/45 R19",
        "accent": "#0d9488",
        "fill_rgba": "rgba(13, 148, 136, 0.14)"
    },
    "Porsche Taycan Performance Plus": {
        "body": "sport",
        "segment": "Sport Sedan • RWD",
        "mass": 2220,
        "battery": 83.7,
        "cd": 0.22,
        "area": 2.33,
        "ref_bar": 2.7,
        "ref_psi": 39.0,
        "c_rr_ref": 0.0100,
        "wltp_km": 503,
        "tire": "245/45 R20",
        "accent": "#b45309",
        "fill_rgba": "rgba(180, 83, 9, 0.14)"
    },
    "Kia EV6 Long Range RWD": {
        "body": "suv",
        "segment": "C-Crossover • RWD",
        "mass": 1985,
        "battery": 77.4,
        "cd": 0.28,
        "area": 2.54,
        "ref_bar": 2.5,
        "ref_psi": 36.0,
        "c_rr_ref": 0.0095,
        "wltp_km": 528,
        "tire": "235/55 R19",
        "accent": "#2563eb",
        "fill_rgba": "rgba(37, 99, 235, 0.14)"
    },
    "Volvo EX30 Single Motor Extended": {
        "body": "suv",
        "segment": "B-SUV • RWD",
        "mass": 1830,
        "battery": 64.0,
        "cd": 0.28,
        "area": 2.42,
        "ref_bar": 2.6,
        "ref_psi": 38.0,
        "c_rr_ref": 0.0098,
        "wltp_km": 476,
        "tire": "225/55 R18",
        "accent": "#0891b2",
        "fill_rgba": "rgba(8, 145, 178, 0.14)"
    },
    "Renault Megane E-Tech EV60": {
        "body": "hatch",
        "segment": "C-Hatchback • FWD",
        "mass": 1636,
        "battery": 60.0,
        "cd": 0.29,
        "area": 2.31,
        "ref_bar": 2.4,
        "ref_psi": 35.0,
        "c_rr_ref": 0.0098,
        "wltp_km": 450,
        "tire": "195/60 R18",
        "accent": "#ca8a04",
        "fill_rgba": "rgba(202, 138, 4, 0.14)"
    },
    "Özel Araç (Manuel Ayar)": {
        "body": "sedan",
        "segment": "Özel Konfigürasyon",
        "mass": 1900,
        "battery": 75.0,
        "cd": 0.26,
        "area": 2.40,
        "ref_bar": 2.5,
        "ref_psi": 36.0,
        "c_rr_ref": 0.0100,
        "wltp_km": 480,
        "tire": "Standart EV Lastiği",
        "accent": "#7c3aed",
        "fill_rgba": "rgba(124, 58, 237, 0.14)"
    }
}

# --- Kenar Çubuğu ---
st.sidebar.markdown("### Telemetri Ayarları")

theme_mode = st.sidebar.radio(
    "Görünüm",
    ["Carbon Dark", "Studio Light"],
    horizontal=True,
    label_visibility="collapsed"
)
is_dark = theme_mode == "Carbon Dark"

selected_car = st.sidebar.selectbox(
    "Araç Modeli",
    list(EV_PROFILES.keys()),
    index=0
)
car = EV_PROFILES[selected_car]
accent = car["accent"]
fill_rgba = car["fill_rgba"]
is_custom = selected_car == "Özel Araç (Manuel Ayar)"

st.sidebar.caption(f"{car['segment']}  •  {car['tire']}")
st.sidebar.divider()

unit = st.sidebar.radio("Basınç Birimi", ["PSI", "bar"], horizontal=True)

if unit == "PSI":
    ref_pressure = float(car["ref_psi"])
    st.sidebar.caption(f"Fabrika referansı: **{ref_pressure:g} PSI** ({car['ref_bar']} bar)")
    current_pressure = st.sidebar.slider(
        "Lastik Basıncı (PSI)",
        min_value=24.0, max_value=46.0, value=ref_pressure, step=0.5
    )
else:
    ref_pressure = float(car["ref_bar"])
    st.sidebar.caption(f"Fabrika referansı: **{ref_pressure:g} bar** ({car['ref_psi']:g} PSI)")
    current_pressure = st.sidebar.slider(
        "Lastik Basıncı (bar)",
        min_value=1.6, max_value=3.2, value=ref_pressure, step=0.05
    )

st.sidebar.divider()

speed_kmh = st.sidebar.slider("Seyir Hızı (km/s)", min_value=30, max_value=150, value=90, step=5)
slope_deg = st.sidebar.slider("Eğim (°)", min_value=-5.0, max_value=8.0, value=0.0, step=0.5)
temp_c = st.sidebar.slider("Sıcaklık (°C)", min_value=-10, max_value=40, value=20, step=5)
aux_kw = st.sidebar.slider("Kabin / Klima (kW)", min_value=0.0, max_value=5.0, value=0.8, step=0.2)

with st.sidebar.expander("Teknik Spesifikasyonlar"):
    if is_custom:
        mass = st.number_input("Kütle (kg)", min_value=1000, max_value=3500, value=int(car["mass"]), step=25)
        battery_kwh = st.number_input("Net Batarya (kWh)", min_value=20.0, max_value=140.0, value=float(car["battery"]), step=1.0)
        cd = st.number_input("Cd", min_value=0.18, max_value=0.45, value=float(car["cd"]), step=0.005, format="%.3f")
        frontal_area = st.number_input("Ön Alan (m²)", min_value=1.80, max_value=3.50, value=float(car["area"]), step=0.05)
        c_rr_ref = st.number_input("Referans C_rr", min_value=0.006, max_value=0.018, value=float(car["c_rr_ref"]), step=0.0005, format="%.4f")
    else:
        mass = int(car["mass"])
        battery_kwh = float(car["battery"])
        cd = float(car["cd"])
        frontal_area = float(car["area"])
        c_rr_ref = float(car["c_rr_ref"])
        st.markdown(
            f"- **Kütle:** `{mass} kg`\n"
            f"- **Net Batarya:** `{battery_kwh:.1f} kWh`\n"
            f"- **Cd / Ön Alan:** `{cd:.3f}` / `{frontal_area:.2f} m²`\n"
            f"- **İdeal C_rr:** `{c_rr_ref:.4f}`\n"
            f"- **WLTP:** `{car['wltp_km']} km`"
        )
    drivetrain_eff = 0.89

show_3d = st.sidebar.checkbox("3D Kodlu Araç Görünümünü Göster", value=True)

# --- Tema Değişkenleri ---
if is_dark:
    bg_main = "#090b10"
    bg_sidebar = "#0d1018"
    bg_card = "#11151f"
    bg_elev = "#171c29"
    line_col = "#232a3b"
    fg_main = "#f3f6fb"
    fg_sub = "#94a0b8"
    grid_col = "#1e2536"
    tpl = "plotly_dark"
    pos_col = "#34d399"
    neg_col = "#f87171"
    warn_col = "#fbbf24"
    band_rgba = "rgba(52, 211, 153, 0.12)"
    pill_bg = "rgba(255, 255, 255, 0.04)"
else:
    bg_main = "#f4f6fa"
    bg_sidebar = "#ffffff"
    bg_card = "#ffffff"
    bg_elev = "#eef2f7"
    line_col = "#dce2ec"
    fg_main = "#0f172a"
    fg_sub = "#475569"
    grid_col = "#e6ebf2"
    tpl = "plotly_white"
    pos_col = "#059669"
    neg_col = "#dc2626"
    warn_col = "#d97706"
    band_rgba = "rgba(5, 150, 105, 0.11)"
    pill_bg = "rgba(15, 23, 42, 0.03)"

st.markdown(f"""
<style>
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {{
        background-color: {bg_main} !important;
        color: {fg_main} !important;
    }}
    [data-testid="stSidebar"] {{
        background-color: {bg_sidebar} !important;
        border-right: 1px solid {line_col};
    }}
    [data-testid="stSidebar"] * {{
        color: {fg_main};
    }}
    [data-testid="stSidebar"] .stCaption, [data-testid="stSidebar"] small {{
        color: {fg_sub} !important;
    }}
    [data-testid="stExpander"] {{
        background-color: {bg_elev} !important;
        border: 1px solid {line_col} !important;
        border-radius: 12px !important;
    }}
    .hero-strip {{
        background: linear-gradient(120deg, {bg_card} 0%, {bg_elev} 100%);
        border: 1px solid {line_col};
        border-radius: 14px;
        padding: 1.2rem 1.45rem;
        margin-bottom: 1.15rem;
        display: flex;
        flex-direction: column;
        gap: 0.4rem;
    }}
    .hero-top {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1rem;
        flex-wrap: wrap;
    }}
    .hero-title {{
        font-size: 1.5rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        color: {fg_main};
        margin: 0;
    }}
    .hero-pill {{
        font-size: 0.78rem;
        font-weight: 600;
        color: {accent};
        border: 1px solid {accent};
        background-color: {pill_bg};
        padding: 0.24rem 0.75rem;
        border-radius: 999px;
    }}
    .hero-specs {{
        font-size: 0.86rem;
        color: {fg_sub};
        font-variant-numeric: tabular-nums;
    }}
    .stat-card {{
        background-color: {bg_card};
        border: 1px solid {line_col};
        border-radius: 14px;
        padding: 1.1rem 1.25rem;
        position: relative;
        overflow: hidden;
    }}
    .stat-card::before {{
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background-color: {accent};
    }}
    .stat-label {{
        font-size: 0.72rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.07em;
        color: {fg_sub};
    }}
    .stat-val {{
        font-size: 1.65rem;
        font-weight: 700;
        color: {fg_main};
        margin-top: 0.3rem;
        line-height: 1.15;
        font-variant-numeric: tabular-nums;
    }}
    .stat-foot {{
        font-size: 0.81rem;
        color: {fg_sub};
        margin-top: 0.4rem;
        font-variant-numeric: tabular-nums;
    }}
    .pressure-bar-wrap {{
        background-color: {bg_card};
        border: 1px solid {line_col};
        border-radius: 12px;
        padding: 0.95rem 1.25rem;
        margin-bottom: 1.15rem;
    }}
    .pressure-bar-head {{
        display: flex;
        justify-content: space-between;
        font-size: 0.84rem;
        color: {fg_sub};
        margin-bottom: 0.5rem;
        font-variant-numeric: tabular-nums;
    }}
    .track {{
        width: 100%;
        height: 8px;
        background-color: {bg_elev};
        border-radius: 999px;
        overflow: hidden;
    }}
    .fill {{
        height: 100%;
        border-radius: 999px;
        transition: width 0.2s ease;
    }}
    .info-card {{
        background-color: {bg_card};
        border: 1px solid {line_col};
        border-radius: 14px;
        padding: 1.15rem 1.35rem;
        margin-top: 0.5rem;
    }}
    .info-item {{
        margin-bottom: 0.85rem;
    }}
    .info-item:last-child {{
        margin-bottom: 0;
    }}
    .info-term {{
        font-size: 0.88rem;
        font-weight: 700;
        color: {fg_main};
        margin-bottom: 0.2rem;
    }}
    .info-desc {{
        font-size: 0.84rem;
        line-height: 1.45;
        color: {fg_sub};
    }}
</style>
""", unsafe_allow_html=True)

# --- Fizik ve İstatistik Hesabı ---
def simulate_ev(p_curr, p_ref, v_kmh, m_kg, bat_kwh, cd_val, area_m2, crr0, grade_deg, temp_celsius, aux_power_kw, eff):
    g = 9.81
    rho = 1.293 * (273.15 / (273.15 + temp_celsius))
    theta = np.radians(grade_deg)
    v_ms = v_kmh / 3.6

    p_arr = np.asarray(p_curr, dtype=float)
    ratio = np.maximum(p_arr, 0.1) / max(p_ref, 0.1)

    over_ratio = np.maximum(ratio - 1.0, 0.0)
    c_rr_base = crr0 * (ratio ** (-0.55))
    overinflation_penalty = 1.0 + (over_ratio ** 2) * 1.35
    c_rr = c_rr_base * overinflation_penalty

    f_rr = c_rr * m_kg * g * np.cos(theta)
    f_aero = 0.5 * rho * cd_val * area_m2 * (v_ms ** 2)
    f_grade = m_kg * g * np.sin(theta)

    p_rr_kw = (f_rr * v_ms) / 1000.0
    p_aero_kw = (f_aero * v_ms) / 1000.0
    p_grade_kw = (f_grade * v_ms) / 1000.0

    eff_adj = np.maximum(eff * (1.0 - (over_ratio ** 2) * 0.18), 0.72)

    mech_power_kw = p_rr_kw + p_aero_kw + p_grade_kw
    bat_drive_kw = np.where(mech_power_kw >= 0, mech_power_kw / eff_adj, mech_power_kw * 0.65)

    cold_loss = np.where(temp_celsius < 15, (15 - temp_celsius) * 0.004, 0.0)
    effective_bat_kwh = bat_kwh * (1.0 - cold_loss)

    total_bat_kw = np.maximum(bat_drive_kw + aux_power_kw, 1.0)
    cons_100km = (total_bat_kw / v_kmh) * 100.0
    range_km = (effective_bat_kwh / cons_100km) * 100.0

    return {
        "c_rr": c_rr,
        "f_rr": f_rr,
        "f_aero": f_aero,
        "p_rr_kw": p_rr_kw,
        "p_aero_kw": p_aero_kw,
        "p_grade_kw": p_grade_kw,
        "total_kw": total_bat_kw,
        "cons_100km": cons_100km,
        "range_km": range_km
    }

curr = simulate_ev(
    current_pressure, ref_pressure, speed_kmh, mass, battery_kwh,
    cd, frontal_area, c_rr_ref, slope_deg, temp_c, aux_kw, drivetrain_eff
)
ideal = simulate_ev(
    ref_pressure, ref_pressure, speed_kmh, mass, battery_kwh,
    cd, frontal_area, c_rr_ref, slope_deg, temp_c, aux_kw, drivetrain_eff
)

range_km = float(curr["range_km"])
ideal_km = float(ideal["range_km"])
cons_kwh = float(curr["cons_100km"])
total_kw = float(curr["total_kw"])
c_rr_now = float(curr["c_rr"])
f_rr_now = float(curr["f_rr"])
p_rr_now = float(curr["p_rr_kw"])
p_aero_now = float(curr["p_aero_kw"])

diff_km = range_km - ideal_km
diff_pct = (diff_km / max(ideal_km, 1.0)) * 100.0
p_ratio_now = current_pressure / max(ref_pressure, 0.1)
p_diff_pct = (p_ratio_now - 1.0) * 100.0

if abs(p_diff_pct) <= 3.0:
    status_label = "İdeal Aralık"
    status_col = pos_col
elif p_diff_pct < -3.0:
    status_label = f"Düşük Basınç ({p_diff_pct:+.1f}%)"
    status_col = neg_col if p_diff_pct <= -15.0 else warn_col
else:
    status_label = f"Yüksek Basınç ({p_diff_pct:+.1f}%)"
    status_col = warn_col

# --- Üst Başlık ---
st.markdown(f"""
<div class="hero-strip">
    <div class="hero-top">
        <h1 class="hero-title">{selected_car}</h1>
        <span class="hero-pill">{status_label}</span>
    </div>
    <div class="hero-specs">
        {car['segment']} &nbsp;•&nbsp; {battery_kwh:.1f} kWh net &nbsp;•&nbsp; {mass} kg &nbsp;•&nbsp;
        Cd {cd:.3f} &nbsp;•&nbsp; İdeal: {ref_pressure:g} {unit}
    </div>
</div>
""", unsafe_allow_html=True)

# --- 100% Kodla Üretilen 3D Otomobil Sahnesi (Dış Model Dosyası Yok) ---
if show_3d:
    scene_bg = "#11151f" if is_dark else "#ffffff"
    floor_col = "#1a2030" if is_dark else "#e6ebf3"
    grid_line = "#262f45" if is_dark else "#cfd7e6"
    label_col = "#f3f6fb" if is_dark else "#0f172a"
    tire_alert = "#f87171" if p_ratio_now < 0.85 else ("#fbbf24" if p_ratio_now < 0.96 else "#1f242d")
    squash = float(np.clip(1.0 - (1.0 - p_ratio_now) * 0.14, 0.90, 1.04))
    bulge = float(np.clip(1.0 + (1.0 - p_ratio_now) * 0.35, 0.92, 1.20))

    components.html(f"""
    <div id="car3d" style="width:100%;height:330px;border-radius:14px;overflow:hidden;border:1px solid {line_col};background:{scene_bg};position:relative;">
      <div style="position:absolute;top:11px;left:15px;z-index:2;font-family:Inter,sans-serif;font-size:12px;font-weight:600;color:{label_col};">
        3D Kodlu Araç Modeli ({car['segment']}) • Sürükleyerek 360° döndür
      </div>
      <div style="position:absolute;bottom:10px;right:15px;z-index:2;font-family:Inter,sans-serif;font-size:11px;color:{label_col};opacity:0.75;">
        Basınç: {current_pressure:g} {unit} • Hız: {speed_kmh} km/s
      </div>
    </div>
    <script type="importmap">
      {{
        "imports": {{
          "three": "https://unpkg.com/three@0.160.0/build/three.module.js",
          "three/addons/": "https://unpkg.com/three@0.160.0/examples/jsm/"
        }}
      }}
    </script>
    <script type="module">
      import * as THREE from 'three';
      import {{ OrbitControls }} from 'three/addons/controls/OrbitControls.js';

      const container = document.getElementById('car3d');
      const scene = new THREE.Scene();
      scene.background = new THREE.Color('{scene_bg}');

      const camera = new THREE.PerspectiveCamera(40, container.clientWidth / container.clientHeight, 0.1, 100);
      camera.position.set(4.6, 2.0, 4.8);

      const renderer = new THREE.WebGLRenderer({{ antialias: true }});
      renderer.setSize(container.clientWidth, container.clientHeight);
      renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
      renderer.shadowMap.enabled = true;
      container.appendChild(renderer.domElement);

      const controls = new OrbitControls(camera, renderer.domElement);
      controls.enableDamping = true;
      controls.target.set(0, 0.65, 0);
      controls.autoRotate = true;
      controls.autoRotateSpeed = 1.1;

      scene.add(new THREE.AmbientLight(0xffffff, 1.3));
      const keyLight = new THREE.DirectionalLight(0xffffff, 1.8);
      keyLight.position.set(6, 10, 6);
      keyLight.castShadow = true;
      scene.add(keyLight);

      const rimLight = new THREE.DirectionalLight(0xffffff, 0.8);
      rimLight.position.set(-6, 5, -6);
      scene.add(rimLight);

      const grid = new THREE.GridHelper(10, 20, '{grid_line}', '{grid_line}');
      grid.position.y = 0.002;
      scene.add(grid);

      const bodyType = '{car["body"]}';
      const paintMat = new THREE.MeshStandardMaterial({{
        color: '{accent}',
        metalness: 0.45,
        roughness: 0.28
      }});
      const darkTrimMat = new THREE.MeshStandardMaterial({{
        color: '#141820',
        metalness: 0.2,
        roughness: 0.65
      }});
      const glassMat = new THREE.MeshPhysicalMaterial({{
        color: '#0f172a',
        metalness: 0.1,
        roughness: 0.08,
        clearcoat: 1.0
      }});
      const tireMat = new THREE.MeshStandardMaterial({{
        color: '{tire_alert}',
        roughness: 0.85,
        metalness: 0.05
      }});
      const rimMat = new THREE.MeshStandardMaterial({{
        color: '#e2e8f0',
        metalness: 0.85,
        roughness: 0.2
      }});
      const lightMat = new THREE.MeshStandardMaterial({{
        color: '#ffffff',
        emissive: '#e0f2fe',
        emissiveIntensity: 0.6
      }});

      const carGroup = new THREE.Group();

      const cfg = {{
        suv:   {{ len: 4.3, wid: 1.85, lowerH: 0.52, cabLen: 2.1, cabH: 0.56, cabZ: 0.12, wheelR: 0.37, axleX: 1.35 }},
        hatch: {{ len: 3.9, wid: 1.74, lowerH: 0.46, cabLen: 1.95, cabH: 0.48, cabZ: 0.08, wheelR: 0.32, axleX: 1.22 }},
        sport: {{ len: 4.6, wid: 1.92, lowerH: 0.38, cabLen: 2.05, cabH: 0.42, cabZ: 0.05, wheelR: 0.35, axleX: 1.42 }},
        sedan: {{ len: 4.45, wid: 1.82, lowerH: 0.44, cabLen: 2.05, cabH: 0.46, cabZ: 0.06, wheelR: 0.34, axleX: 1.38 }}
      }}[bodyType] || {{ len: 4.4, wid: 1.8, lowerH: 0.45, cabLen: 2.0, cabH: 0.46, cabZ: 0.06, wheelR: 0.34, axleX: 1.35 }};

      const baseY = cfg.wheelR * {squash} * 0.72;

      // Alt şasi ve marşpiyel
      const chassis = new THREE.Mesh(new THREE.BoxGeometry(cfg.len * 0.94, 0.14, cfg.wid * 0.94), darkTrimMat);
      chassis.position.y = baseY;
      chassis.castShadow = true;
      carGroup.add(chassis);

      // Gövde alt kısmı
      const lowerBody = new THREE.Mesh(new THREE.BoxGeometry(cfg.len, cfg.lowerH, cfg.wid), paintMat);
      lowerBody.position.y = baseY + 0.07 + cfg.lowerH / 2;
      lowerBody.castShadow = true;
      carGroup.add(lowerBody);

      // Kabin ve cam bölümü
      const cabinTopY = baseY + 0.07 + cfg.lowerH + cfg.cabH / 2;
      const cabin = new THREE.Mesh(new THREE.BoxGeometry(cfg.cabLen, cfg.cabH, cfg.wid * 0.84), glassMat);
      cabin.position.set(cfg.cabZ, cabinTopY, 0);
      cabin.castShadow = true;
      carGroup.add(cabin);

      // Gövde renginde tavan paneli
      const roof = new THREE.Mesh(new THREE.BoxGeometry(cfg.cabLen * 0.86, 0.05, cfg.wid * 0.80), paintMat);
      roof.position.set(cfg.cabZ, cabinTopY + cfg.cabH / 2 + 0.015, 0);
      carGroup.add(roof);

      // Ön far şeridi
      for (const zSide of [-1, 1]) {{
        const lamp = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.07, 0.36), lightMat);
        lamp.position.set(cfg.len / 2 + 0.01, baseY + 0.07 + cfg.lowerH * 0.65, zSide * (cfg.wid * 0.33));
        carGroup.add(lamp);
      }}

      // 4 Tekerlek + Jant (Basınca göre esneme ve genişleme)
      const wheelGeom = new THREE.CylinderGeometry(cfg.wheelR, cfg.wheelR, 0.24 * {bulge}, 28);
      wheelGeom.rotateX(Math.PI / 2);
      const rimGeom = new THREE.CylinderGeometry(cfg.wheelR * 0.58, cfg.wheelR * 0.58, 0.25 * {bulge}, 20);
      rimGeom.rotateX(Math.PI / 2);

      const wheels = [];
      for (const xPos of [-cfg.axleX, cfg.axleX]) {{
        for (const zPos of [-cfg.wid * 0.48, cfg.wid * 0.48]) {{
          const wGroup = new THREE.Group();
          const tire = new THREE.Mesh(wheelGeom, tireMat);
          tire.scale.set(1, {squash}, 1);
          tire.castShadow = true;
          const rim = new THREE.Mesh(rimGeom, rimMat);
          rim.scale.set(1, {squash}, 1);
          wGroup.add(tire, rim);
          wGroup.position.set(xPos, cfg.wheelR * {squash}, zPos);
          carGroup.add(wGroup);
          wheels.push(wGroup);
        }}
      }}

      scene.add(carGroup);

      const spinSpeed = ({speed_kmh} / 90.0) * 0.06;
      function animate() {{
        requestAnimationFrame(animate);
        for (const w of wheels) {{
          w.rotation.z -= spinSpeed;
        }}
        controls.update();
        renderer.render(scene, camera);
      }}
      animate();
    </script>
    """, height=340)
    st.write("")

# --- İnce Basınç Sapma Çubuğu ---
p_min_bar, p_max_bar = (24.0, 46.0) if unit == "PSI" else (1.6, 3.2)
bar_fill_pct = float(np.clip(((current_pressure - p_min_bar) / (p_max_bar - p_min_bar)) * 100.0, 4.0, 100.0))
delta_color = pos_col if diff_km >= 0 else neg_col

st.markdown(f"""
<div class="pressure-bar-wrap">
    <div class="pressure-bar-head">
        <span>Basınç: <strong style="color:{fg_main};">{current_pressure:g} {unit}</strong> (Referans: {ref_pressure:g} {unit})</span>
        <span>Menzil Etkisi: <strong style="color:{delta_color};">{diff_km:+.0f} km ({diff_pct:+.1f}%)</strong></span>
    </div>
    <div class="track">
        <div class="fill" style="width:{bar_fill_pct:.1f}%; background-color:{status_col};"></div>
    </div>
</div>
""", unsafe_allow_html=True)

# --- 4 İstatistik Kartı ---
c1, c2, c3, c4 = st.columns(4)
rr_share = (p_rr_now / max(p_rr_now + p_aero_now, 0.01)) * 100.0

with c1:
    st.markdown(f"""
    <div class="stat-card">
        <div class="stat-label">Tahmini Menzil</div>
        <div class="stat-val">{range_km:.0f} <span style="font-size:1rem;font-weight:500;color:{fg_sub};">km</span></div>
        <div class="stat-foot" style="color:{delta_color};">{diff_km:+.0f} km vs. ideal ({ideal_km:.0f} km)</div>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown(f"""
    <div class="stat-card">
        <div class="stat-label">Enerji Tüketimi</div>
        <div class="stat-val">{cons_kwh:.1f} <span style="font-size:0.95rem;font-weight:500;color:{fg_sub};">kWh/100km</span></div>
        <div class="stat-foot">Anlık çekiş + kabin: {total_kw:.1f} kW</div>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown(f"""
    <div class="stat-card">
        <div class="stat-label">Yuvarlanma Direnci</div>
        <div class="stat-val">{c_rr_now:.4f} <span style="font-size:0.95rem;font-weight:500;color:{fg_sub};">C_rr</span></div>
        <div class="stat-foot">{f_rr_now:.0f} N &nbsp;•&nbsp; {p_rr_now:.2f} kW (%{rr_share:.0f} pay)</div>
    </div>
    """, unsafe_allow_html=True)

with c4:
    st.markdown(f"""
    <div class="stat-card">
        <div class="stat-label">Aerodinamik Yük</div>
        <div class="stat-val">{p_aero_now:.2f} <span style="font-size:1rem;font-weight:500;color:{fg_sub};">kW</span></div>
        <div class="stat-foot">{curr['f_aero']:.0f} N @ {speed_kmh} km/s (%{100 - rr_share:.0f} pay)</div>
    </div>
    """, unsafe_allow_html=True)

st.write("")
st.write("")

# --- Yenilenmiş İstatistik Grafikleri ---
g_left, g_right = st.columns([1.35, 1], gap="large")
chart_font = dict(family="Inter, -apple-system, BlinkMacSystemFont, sans-serif", color=fg_main, size=12)

with g_left:
    p_axis = np.linspace(24.0, 46.0, 180) if unit == "PSI" else np.linspace(1.6, 3.2, 180)
    curve = simulate_ev(
        p_axis, ref_pressure, speed_kmh, mass, battery_kwh,
        cd, frontal_area, c_rr_ref, slope_deg, temp_c, aux_kw, drivetrain_eff
    )
    y_vals = curve["range_km"]
    y_pad = max((float(np.max(y_vals)) - float(np.min(y_vals))) * 0.25, 4.0)

    fig_line = go.Figure()
    fig_line.add_vrect(
        x0=ref_pressure * 0.97,
        x1=ref_pressure * 1.03,
        fillcolor=band_rgba,
        line_width=0,
        annotation_text="İdeal Bant",
        annotation_position="top left",
        annotation_font=dict(size=11, color=pos_col)
    )
    fig_line.add_vline(
        x=ref_pressure,
        line_dash="dash",
        line_width=1.5,
        line_color=pos_col
    )
    fig_line.add_trace(go.Scatter(
        x=p_axis,
        y=y_vals,
        mode="lines",
        line=dict(color=accent, width=3.2, shape="spline"),
        fill="tozeroy",
        fillcolor=fill_rgba,
        hovertemplate=f"Basınç: %{{x:.1f}} {unit}<br>Menzil: %{{y:.0f}} km<extra></extra>",
        name="Tahmini Menzil"
    ))
    fig_line.add_trace(go.Scatter(
        x=[current_pressure],
        y=[range_km],
        mode="markers",
        marker=dict(size=12, color=accent, line=dict(color=bg_card, width=2.5)),
        hovertemplate=f"Seçili: {current_pressure:g} {unit} → {range_km:.0f} km<extra></extra>",
        name="Mevcut Basınç"
    ))
    fig_line.update_layout(
        title=dict(text="Basınç–Menzil Eğrisi", font=dict(size=15, color=fg_main)),
        xaxis=dict(
            title=f"Lastik Basıncı ({unit})",
            gridcolor=grid_col,
            zeroline=False,
            showline=True,
            linecolor=line_col
        ),
        yaxis=dict(
            title="Tahmini Menzil (km)",
            gridcolor=grid_col,
            zeroline=False,
            range=[float(np.min(y_vals)) - y_pad, float(np.max(y_vals)) + y_pad]
        ),
        font=chart_font,
        template=tpl,
        paper_bgcolor=bg_card,
        plot_bgcolor=bg_card,
        height=375,
        margin=dict(l=16, r=16, t=52, b=16),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    st.plotly_chart(fig_line, use_container_width=True)

with g_right:
    if unit == "PSI":
        scenarios = [
            ("Düşük\n28 PSI", 28.0),
            ("İdeal\nFabrika", ref_pressure),
            ("Yüksek\n44 PSI", 44.0)
        ]
    else:
        scenarios = [
            ("Düşük\n1.9 bar", 1.9),
            ("İdeal\nFabrika", ref_pressure),
            ("Yüksek\n3.0 bar", 3.0)
        ]

    s_names = [s[0] for s in scenarios]
    s_ranges = [
        float(simulate_ev(s[1], ref_pressure, speed_kmh, mass, battery_kwh, cd, frontal_area, c_rr_ref, slope_deg, temp_c, aux_kw, drivetrain_eff)["range_km"])
        for s in scenarios
    ]
    s_cons = [
        float(simulate_ev(s[1], ref_pressure, speed_kmh, mass, battery_kwh, cd, frontal_area, c_rr_ref, slope_deg, temp_c, aux_kw, drivetrain_eff)["cons_100km"])
        for s in scenarios
    ]

    fig_sc = go.Figure()
    fig_sc.add_trace(go.Bar(
        x=s_names,
        y=s_ranges,
        width=0.46,
        marker=dict(color=[warn_col, pos_col, accent], line=dict(width=0)),
        text=[f"{v:.0f} km<br><span style='font-size:11px;color:{fg_sub};'>{c:.1f} kWh/100</span>" for v, c in zip(s_ranges, s_cons)],
        textposition="outside",
        hovertemplate="%{x}<br>Menzil: %{y:.0f} km<extra></extra>",
        name="Menzil"
    ))
    fig_sc.update_layout(
        title=dict(text="Basınç Senaryoları", font=dict(size=15, color=fg_main)),
        yaxis=dict(
            title="Tahmini Menzil (km)",
            gridcolor=grid_col,
            zeroline=False,
            range=[0, max(s_ranges) * 1.24]
        ),
        xaxis=dict(gridcolor="rgba(0,0,0,0)", zeroline=False, showline=True, linecolor=line_col),
        font=chart_font,
        template=tpl,
        paper_bgcolor=bg_card,
        plot_bgcolor=bg_card,
        height=375,
        margin=dict(l=16, r=16, t=52, b=16),
        showlegend=False
    )
    st.plotly_chart(fig_sc, use_container_width=True)

st.write("")

# --- Senaryo Özet Tablosu ---
summary_rows = []
table_scenarios = [
    ("Düşük Basınç", 28.0 if unit == "PSI" else 1.9),
    ("Fabrika İdeal", ref_pressure),
    ("Yüksek Basınç", 44.0 if unit == "PSI" else 3.0)
]
for label_s, p_val in table_scenarios:
    res_s = simulate_ev(p_val, ref_pressure, speed_kmh, mass, battery_kwh, cd, frontal_area, c_rr_ref, slope_deg, temp_c, aux_kw, drivetrain_eff)
    r_s = float(res_s["range_km"])
    c_s = float(res_s["cons_100km"])
    crr_s = float(res_s["c_rr"])
    summary_rows.append({
        "Senaryo": label_s,
        f"Basınç ({unit})": f"{p_val:g}",
        "C_rr": f"{crr_s:.4f}",
        "Tüketim": f"{c_s:.1f} kWh/100km",
        "Tahmini Menzil": f"{r_s:.0f} km",
        "İdeale Göre Fark": f"{r_s - ideal_km:+.0f} km"
    })

st.dataframe(summary_rows, use_container_width=True, hide_index=True)

st.write("")

# --- Net ve Ferah Terimler Rehberi ---
st.markdown("### Teknik Terimler")
t_left, t_right = st.columns(2, gap="large")

with t_left:
    st.markdown(f"""
    <div class="info-card">
        <div class="info-item">
            <div class="info-term">Cd / Ön Alan ({cd:.3f} • {frontal_area:.2f} m²)</div>
            <div class="info-desc">
                Aracın havayı ne kadar kolay yardığını (Cd) ve rüzgara çarpan ön yüzey büyüklüğünü (m²) gösterir.
                Hız arttıkça hava direnci karesel olarak yükselir.
            </div>
        </div>
        <div class="info-item">
            <div class="info-term">İdeal C_rr ({c_rr_ref:.4f})</div>
            <div class="info-desc">
                Lastiğin ideal basınçtayken zeminde yuvarlanırken gösterdiği direnç katsayısıdır.
                Basınç düştüğünde lastik daha fazla esner ve bu direnç artar.
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

with t_right:
    st.markdown(f"""
    <div class="info-card">
        <div class="info-item">
            <div class="info-term">WLTP ({car['wltp_km']} km)</div>
            <div class="info-desc">
                Aracın standart test döngüsüne göre ölçülen fabrika karma menzilidir.
                Gerçek menzil; hız, eğim, dış sıcaklık ve klima kullanımına göre değişir.
            </div>
        </div>
        <div class="info-item">
            <div class="info-term">Net Batarya ({battery_kwh:.1f} kWh)</div>
            <div class="info-desc">
                Batarya sağlığı ve alt/üst tampon payı düşüldükten sonra sürüş için fiilen kullanılabilen enerjidir.
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

import streamlit as st
import numpy as np
import plotly.graph_objects as go

st.set_page_config(
    page_title="EV Batarya Modellemesi, Rota Maliyeti & Telemetri",
    page_icon="🔋",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Araç & Gerçek Batarya Sistemi Veritabanı ---
EV_PROFILES = {
    "Togg T10X V2 Uzun Menzil": {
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
        "fill_rgba": "rgba(2, 132, 199, 0.14)",
        "bat_model": {
            "pack_name": "Siro / Farasis Yüksek Enerji Paketi",
            "chemistry": "NMC (Nikel Manganez Kobalt)",
            "architecture": "400 V",
            "nominal_v": "360–400 V",
            "form_factor": "Pouch (Kese Tipi)",
            "topology": "8 Modül • Sıvı Soğutmalı Taban Plakası",
            "rows": 2,
            "cols": 4,
            "dc_max": "180 kW DC (%20-80 ~28 dk)",
            "note": "Günlük kullanımda %80 şarj sınırı NMC katot ömrünü korur; yüksek enerji yoğunluğu sunar."
        }
    },
    "Opel Corsa-e (50 kWh / 136 hp)": {
        "segment": "B-Hatchback • FWD",
        "mass": 1530,
        "battery": 46.3,
        "cd": 0.29,
        "area": 2.13,
        "ref_bar": 2.5,
        "ref_psi": 36.0,
        "c_rr_ref": 0.0102,
        "wltp_km": 337,
        "tire": "195/55 R16 • Tam yük arka: 3.1 bar / 45 PSI",
        "accent": "#d97706",
        "fill_rgba": "rgba(217, 119, 6, 0.14)",
        "bat_model": {
            "pack_name": "Stellantis e-CMP 50 kWh (Brüt) / 46.3 kWh (Net)",
            "chemistry": "NCM 523 Lityum-İyon",
            "architecture": "400 V",
            "nominal_v": "400 V (Hücre başına ~3.6 V)",
            "form_factor": "Prizmatik (216 Hücre)",
            "topology": "12 Modül × 18 Hücre (108s2p)",
            "rows": 3,
            "cols": 4,
            "dc_max": "100 kW DC (%10-80 ~28-30 dk)",
            "note": "Koltuk altı ve şaft tüneline dağıtılmış 12 bağımsız prizmatik modülden oluşur."
        }
    },
    "Hyundai Ioniq 5 Long Range": {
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
        "fill_rgba": "rgba(79, 70, 229, 0.14)",
        "bat_model": {
            "pack_name": "Hyundai E-GMP 800V Modüler Paket",
            "chemistry": "NCM (SK On / LGES)",
            "architecture": "800 V",
            "nominal_v": "697 V",
            "form_factor": "Pouch (384 Hücre)",
            "topology": "32 Modül (192s2p Dizilim)",
            "rows": 4,
            "cols": 8,
            "dc_max": "233 kW DC (%10-80 ~18 dk)",
            "note": "697V yüksek gerilim sayesinde düşük akımla ultra hızlı şarj ve V2L güç çıkışı sağlar."
        }
    },
    "Tesla Model 3 Long Range": {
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
        "fill_rgba": "rgba(225, 29, 72, 0.14)",
        "bat_model": {
            "pack_name": "Tesla 2170 Silindirik Uzun Menzil Paketi",
            "chemistry": "NMC / NCA Yüksek Nikel",
            "architecture": "400 V",
            "nominal_v": "357 V",
            "form_factor": "Silindirik 21700 (4.416 Hücre)",
            "topology": "4 Uzun Modül • 96s46p Dizilim",
            "rows": 1,
            "cols": 4,
            "dc_max": "250 kW DC (Supercharger V3/V4)",
            "note": "4 adet tam boy modül içinde 96 seri × 46 paralel silindirik hücre ve şerit soğutma bulunur."
        }
    },
    "BYD Seal Excellence AWD": {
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
        "fill_rgba": "rgba(13, 148, 136, 0.14)",
        "bat_model": {
            "pack_name": "BYD Blade CTB (Cell-to-Body) Paketi",
            "chemistry": "LFP (Lityum Demir Fosfat)",
            "architecture": "800 V Sınıfı",
            "nominal_v": "550.4 V",
            "form_factor": "Uzun Prizmatik Blade (172 Hücre)",
            "topology": "Modülsüz CTB • 172s1p Tek Sıra",
            "rows": 1,
            "cols": 12,
            "dc_max": "150 kW DC (%10-80 ~36-37 dk)",
            "note": "Ara modül olmadan doğrudan şasiye entegre 172 bıçak hücre; yüksek ısıl güvenlik ve %100 şarj uyumu."
        }
    },
    "Porsche Taycan Performance Plus": {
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
        "fill_rgba": "rgba(180, 83, 9, 0.14)",
        "bat_model": {
            "pack_name": "Porsche J1 Performance Battery Plus (93.4 kWh Brüt)",
            "chemistry": "NMC 721",
            "architecture": "800 V",
            "nominal_v": "725 V",
            "form_factor": "Pouch (396 Hücre)",
            "topology": "33 Modül × 12 Hücre (198s2p)",
            "rows": 3,
            "cols": 11,
            "dc_max": "270 kW DC (%5-80 ~22.5 dk)",
            "note": "Arka yolcu ayak boşluğu için 'foot garage' oyuklu çift katlı 33 modüllü 800V performans paketi."
        }
    },
    "Kia EV6 Long Range RWD": {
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
        "fill_rgba": "rgba(37, 99, 235, 0.14)",
        "bat_model": {
            "pack_name": "Kia E-GMP 800V Yüksek Yoğunluklu Paket",
            "chemistry": "NCM (Nikel Kobalt Manganez)",
            "architecture": "800 V",
            "nominal_v": "697 V",
            "form_factor": "Pouch (384 Hücre)",
            "topology": "32 Modül (192s2p Dizilim)",
            "rows": 4,
            "cols": 8,
            "dc_max": "233 kW DC (%10-80 ~18 dk)",
            "note": "Ön koşullandırmalı 697V batarya paketi; 32 modül ve 384 kese hücre ile sürekli yüksek DC şarj eğrisi sunar."
        }
    },
    "Volvo EX30 Single Motor Extended": {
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
        "fill_rgba": "rgba(8, 145, 178, 0.14)",
        "bat_model": {
            "pack_name": "Geely SEA2 Extended Range 69 kWh (Brüt) / 64 kWh (Net)",
            "chemistry": "NMC (Nikel Manganez Kobalt)",
            "architecture": "400 V",
            "nominal_v": "400 V",
            "form_factor": "Prizmatik Hücreler",
            "topology": "Çok Modüllü SEA2 Zemin Paketi",
            "rows": 2,
            "cols": 6,
            "dc_max": "153 kW DC (%10-80 ~27 dk)",
            "note": "Standart menzildeki LFP yerine Extended Range versiyonda daha hafif ve yüksek yoğunluklu NMC kullanılır."
        }
    },
    "Renault Megane E-Tech EV60": {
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
        "fill_rgba": "rgba(202, 138, 4, 0.14)",
        "bat_model": {
            "pack_name": "AmpR Medium (CMF-EV) 110 mm Ultra İnce Paket",
            "chemistry": "NMC (LG Energy Solution)",
            "architecture": "400 V",
            "nominal_v": "352–400 V",
            "form_factor": "Pouch (288 Hücre)",
            "topology": "12 Modül × 24 Hücre (96s3p)",
            "rows": 3,
            "cols": 4,
            "dc_max": "130 kW DC (%15-80 ~32 dk)",
            "note": "Sadece 11 cm kalınlığındaki 394 kg'lık paket; düşük ağırlık merkezi ve 12 modüllü kompakt yapı sunar."
        }
    },
    "Özel Araç (Manuel Ayar)": {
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
        "fill_rgba": "rgba(124, 58, 237, 0.14)",
        "bat_model": {
            "pack_name": "Kullanıcı Tanımlı EV Batarya Paketi",
            "chemistry": "NMC / LFP Seçilebilir Mimari",
            "architecture": "400 V / 800 V",
            "nominal_v": "400 V",
            "form_factor": "Modüler Paket",
            "topology": "10 Modül • Sıvı Soğutmalı",
            "rows": 2,
            "cols": 5,
            "dc_max": "150 kW DC",
            "note": "Sol menüdeki Teknik Spesifikasyonlar bölümünden net batarya kapasitesini özelleştirebilirsin."
        }
    }
}

CITY_ROUTES = {
    "Bursa → İstanbul (Osmangazi)": 155,
    "Bursa → Eskişehir": 150,
    "Bursa → İzmir": 330,
    "Bursa → Ankara": 385,
    "Bursa → Antalya": 540,
    "İstanbul → Ankara": 450,
    "İstanbul → İzmir": 480,
    "İstanbul → Bodrum": 695,
    "Ankara → Antalya": 485,
    "Ankara → Trabzon": 735,
    "Özel Mesafe Gir (Manuel)": 250
}

# --- Sabit Karanlık Tema (Carbon Dark) ---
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
warn_box_bg = "rgba(251, 191, 36, 0.08)"
crit_box_bg = "rgba(248, 113, 113, 0.10)"

# --- Kenar Çubuğu ---
st.sidebar.markdown("### Telemetri & Şarj Ayarları")
st.sidebar.caption("Ana ekrandaki seçiciden veya buradan araç değiştirebilirsin.")
st.sidebar.divider()

unit = st.sidebar.radio("Basınç Birimi", ["PSI", "bar"], horizontal=True)

if "selected_car" not in st.session_state:
    st.session_state["selected_car"] = list(EV_PROFILES.keys())[0]

selected_car = st.session_state["selected_car"]
car = EV_PROFILES[selected_car]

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

speed_kmh = st.sidebar.slider("Seyir Hızı (km/s)", min_value=30, max_value=150, value=95, step=5)
slope_deg = st.sidebar.slider("Eğim (°)", min_value=-5.0, max_value=8.0, value=0.0, step=0.5)
temp_c = st.sidebar.slider("Sıcaklık (°C)", min_value=-10, max_value=40, value=20, step=5)
aux_kw = st.sidebar.slider("Kabin / Klima (kW)", min_value=0.0, max_value=5.0, value=0.8, step=0.2)

st.sidebar.divider()
st.sidebar.markdown("### Elektrik Tarife Ayarı")
tariff_mode = st.sidebar.selectbox(
    "Şarj Kaynağı",
    [
        "Yüksek Hızlı DC İstasyon (~11.50 TL/kWh)",
        "Standart AC / Yavaş İstasyon (~8.90 TL/kWh)",
        "Evde Gece / Mesken Tarifesi (~3.20 TL/kWh)",
        "Özel Birim Fiyat Gir"
    ]
)
if tariff_mode == "Yüksek Hızlı DC İstasyon (~11.50 TL/kWh)":
    kwh_price = 11.50
elif tariff_mode == "Standart AC / Yavaş İstasyon (~8.90 TL/kWh)":
    kwh_price = 8.90
elif tariff_mode == "Evde Gece / Mesken Tarifesi (~3.20 TL/kWh)":
    kwh_price = 3.20
else:
    kwh_price = st.sidebar.number_input("Birim Elektrik Fiyatı (TL/kWh)", min_value=1.0, max_value=30.0, value=11.50, step=0.25)

is_custom = selected_car == "Özel Araç (Manuel Ayar)"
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

# --- Fizik ve Batarya Yük Simülasyonu ---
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
        "range_km": range_km,
        "eff_bat_kwh": effective_bat_kwh
    }

# --- EN ÜSTTE ARAÇ SEÇİMİ ---
top_sel_col, top_badge_col = st.columns([2.2, 1], vertical_alignment="bottom")
with top_sel_col:
    chosen = st.selectbox(
        "Ana Araç Modelini Seçin (Batarya Modellemesi, Rota Maliyeti ve Telemetri)",
        list(EV_PROFILES.keys()),
        key="selected_car"
    )
car = EV_PROFILES[chosen]
accent = car["accent"]
fill_rgba = car["fill_rgba"]
bat = car["bat_model"]

if not is_custom:
    mass = int(car["mass"])
    battery_kwh = float(car["battery"])
    cd = float(car["cd"])
    frontal_area = float(car["area"])
    c_rr_ref = float(car["c_rr_ref"])
    ref_pressure = float(car["ref_psi"] if unit == "PSI" else car["ref_bar"])

curr = simulate_ev(
    current_pressure, ref_pressure, speed_kmh, mass, battery_kwh,
    cd, frontal_area, c_rr_ref, slope_deg, temp_c, aux_kw, drivetrain_eff
)
ideal_p = simulate_ev(
    ref_pressure, ref_pressure, speed_kmh, mass, battery_kwh,
    cd, frontal_area, c_rr_ref, slope_deg, temp_c, aux_kw, drivetrain_eff
)
base_cond = simulate_ev(
    ref_pressure, ref_pressure, 90.0, mass, battery_kwh,
    cd, frontal_area, c_rr_ref, 0.0, 20.0, 0.8, drivetrain_eff
)

range_km = float(curr["range_km"])
ideal_p_km = float(ideal_p["range_km"])
base_km = float(base_cond["range_km"])

cons_kwh = float(curr["cons_100km"])
ideal_cons_kwh = float(ideal_p["cons_100km"])
total_kw = float(curr["total_kw"])
eff_bat_now = float(curr["eff_bat_kwh"])
c_rr_now = float(curr["c_rr"])
f_rr_now = float(curr["f_rr"])
p_rr_now = float(curr["p_rr_kw"])
p_aero_now = float(curr["p_aero_kw"])

diff_p_km = range_km - ideal_p_km
diff_p_pct = (diff_p_km / max(ideal_p_km, 1.0)) * 100.0

diff_base_km = range_km - base_km
diff_base_pct = (diff_base_km / max(base_km, 1.0)) * 100.0

p_diff_pct = ((current_pressure - ref_pressure) / ref_pressure) * 100.0

if abs(p_diff_pct) <= 3.0:
    status_label = "İdeal Basınç"
    status_col = pos_col
elif p_diff_pct < -3.0:
    status_label = f"Düşük Basınç ({p_diff_pct:+.1f}%)"
    status_col = neg_col if p_diff_pct <= -15.0 else warn_col
else:
    status_label = f"Yüksek Basınç ({p_diff_pct:+.1f}%)"
    status_col = neg_col if p_diff_pct >= 15.0 else warn_col

if round(diff_base_km) != 0:
    main_diff_text = f"{diff_base_km:+.0f} km vs. baz koşul ({base_km:.0f} km • {diff_base_pct:+.1f}%)"
    main_diff_col = neg_col if diff_base_km < 0 else pos_col
elif round(diff_p_km) != 0:
    main_diff_text = f"{diff_p_km:+.0f} km vs. ideal basınç ({ideal_p_km:.0f} km)"
    main_diff_col = neg_col if diff_p_km < 0 else pos_col
else:
    main_diff_text = f"0 km fark (Baz koşul: {base_km:.0f} km)"
    main_diff_col = fg_sub

with top_badge_col:
    st.markdown(
        f"<div style='text-align:right;padding-bottom:0.45rem;'>"
        f"<span class='bat-tag'>{car['segment']} &nbsp;•&nbsp; {status_label}</span>"
        f"</div>",
        unsafe_allow_html=True
    )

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
    [data-baseweb="tab-list"] {{
        gap: 0.6rem;
        background-color: {bg_card};
        padding: 0.35rem 0.5rem;
        border-radius: 12px;
        border: 1px solid {line_col};
        margin-bottom: 1rem;
    }}
    [data-baseweb="tab"] {{
        border-radius: 8px !important;
        padding: 0.45rem 1rem !important;
        color: {fg_sub} !important;
        font-weight: 600 !important;
    }}
    [aria-selected="true"] {{
        background-color: {bg_elev} !important;
        color: {fg_main} !important;
        border-bottom: 2px solid {accent} !important;
    }}
    .bat-panel {{
        background: linear-gradient(135deg, {bg_card} 0%, {bg_elev} 100%);
        border: 1px solid {line_col};
        border-left: 4px solid {accent};
        border-radius: 14px;
        padding: 1.15rem 1.35rem;
        margin-bottom: 1rem;
    }}
    .bat-header {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 0.6rem;
        margin-bottom: 0.75rem;
    }}
    .bat-title {{
        font-size: 1.12rem;
        font-weight: 700;
        color: {fg_main};
        margin: 0;
    }}
    .bat-tag {{
        font-size: 0.76rem;
        font-weight: 600;
        color: {accent};
        border: 1px solid {accent};
        background-color: {pill_bg};
        padding: 0.2rem 0.65rem;
        border-radius: 999px;
    }}
    .bat-grid {{
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 0.65rem;
        margin-bottom: 0.7rem;
    }}
    @media (max-width: 768px) {{
        .bat-grid {{
            grid-template-columns: 1fr;
        }}
    }}
    .bat-cell-box {{
        background-color: {bg_card};
        border: 1px solid {line_col};
        border-radius: 10px;
        padding: 0.6rem 0.8rem;
    }}
    .bat-k {{
        font-size: 0.68rem;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: {fg_sub};
    }}
    .bat-v {{
        font-size: 0.92rem;
        font-weight: 600;
        color: {fg_main};
        margin-top: 0.15rem;
    }}
    .bat-note {{
        font-size: 0.82rem;
        color: {fg_sub};
        line-height: 1.4;
    }}
    .over-alert-box {{
        border-radius: 14px;
        padding: 1rem 1.25rem;
        margin-bottom: 1.15rem;
    }}
    .over-alert-title {{
        font-size: 0.96rem;
        font-weight: 700;
        margin-bottom: 0.6rem;
    }}
    .over-grid {{
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 0.65rem;
    }}
    @media (max-width: 900px) {{
        .over-grid {{
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }}
    }}
    @media (max-width: 560px) {{
        .over-grid {{
            grid-template-columns: 1fr;
        }}
    }}
    .over-item {{
        background-color: {bg_card};
        border: 1px solid {line_col};
        border-radius: 10px;
        padding: 0.65rem 0.8rem;
    }}
    .over-item-title {{
        font-size: 0.83rem;
        font-weight: 700;
        color: {fg_main};
        margin-bottom: 0.2rem;
    }}
    .over-item-desc {{
        font-size: 0.78rem;
        color: {fg_sub};
        line-height: 1.38;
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
        font-weight: 600;
        margin-top: 0.42rem;
        line-height: 1.35;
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
        flex-wrap: wrap;
        gap: 0.5rem;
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
    .cmp-card {{
        background-color: {bg_card};
        border: 1px solid {line_col};
        border-radius: 14px;
        padding: 1.25rem 1.35rem;
    }}
    .cmp-title {{
        font-size: 1.05rem;
        font-weight: 700;
        color: {fg_main};
        margin-bottom: 0.25rem;
    }}
    .cmp-sub {{
        font-size: 0.82rem;
        color: {fg_sub};
        margin-bottom: 0.95rem;
    }}
    .cmp-metrics {{
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 0.7rem;
    }}
    @media (max-width: 600px) {{
        .cmp-metrics {{
            grid-template-columns: 1fr;
        }}
    }}
    .cmp-box {{
        background-color: {bg_elev};
        border: 1px solid {line_col};
        border-radius: 10px;
        padding: 0.7rem 0.85rem;
    }}
    .cmp-k {{
        font-size: 0.69rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: {fg_sub};
    }}
    .cmp-v {{
        font-size: 1.04rem;
        font-weight: 700;
        color: {fg_main};
        margin-top: 0.2rem;
        font-variant-numeric: tabular-nums;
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

chart_font = dict(family="Inter, -apple-system, BlinkMacSystemFont, sans-serif", color=fg_main, size=12)

# --- 3 ANA SEKME ---
tab_tele, tab_route, tab_compare = st.tabs([
    "🔋 Batarya & Telemetri",
    "🗺️ Şehirler Arası Rota & Maliyet",
    "⚖️ İki Araç Kıyaslama"
])

# ==============================================================================
# SEKME 1: BATARYA & TELEMETRİ
# ==============================================================================
with tab_tele:
    b_left, b_right = st.columns([1.45, 1], gap="large")

    with b_left:
        st.markdown(f"""
        <div class="bat-panel">
            <div class="bat-header">
                <h2 class="bat-title">🔋 {bat['pack_name']}</h2>
                <span class="bat-tag">{bat['architecture']} Mimari • {battery_kwh:.1f} kWh Net</span>
            </div>
            <div class="bat-grid">
                <div class="bat-cell-box">
                    <div class="bat-k">Hücre Kimyası</div>
                    <div class="bat-v">{bat['chemistry']}</div>
                </div>
                <div class="bat-cell-box">
                    <div class="bat-k">Nominal Voltaj</div>
                    <div class="bat-v">{bat['nominal_v']}</div>
                </div>
                <div class="bat-cell-box">
                    <div class="bat-k">Hücre Formu</div>
                    <div class="bat-v">{bat['form_factor']}</div>
                </div>
                <div class="bat-cell-box">
                    <div class="bat-k">Paket Topolojisi</div>
                    <div class="bat-v">{bat['topology']}</div>
                </div>
                <div class="bat-cell-box">
                    <div class="bat-k">Maks. Hızlı Şarj</div>
                    <div class="bat-v">{bat['dc_max']}</div>
                </div>
                <div class="bat-cell-box">
                    <div class="bat-k">Sıcaklıkta Kullanılabilir ({temp_c}°C)</div>
                    <div class="bat-v">{eff_bat_now:.1f} kWh ({total_kw:.1f} kW yük)</div>
                </div>
            </div>
            <div class="bat-note">{bat['note']}</div>
        </div>
        """, unsafe_allow_html=True)

    with b_right:
        rows = bat["rows"]
        cols = bat["cols"]
        c_rate = total_kw / max(battery_kwh, 1.0)
        mod_kwh = eff_bat_now / max(rows * cols, 1)

        fig_pack = go.Figure()
        for r in range(rows):
            for c in range(cols):
                idx = r * cols + c + 1
                fig_pack.add_shape(
                    type="rect",
                    x0=c + 0.08, x1=c + 0.92,
                    y0=rows - r - 0.88, y1=rows - r - 0.12,
                    fillcolor=accent,
                    opacity=0.82,
                    line=dict(color=bg_card, width=1.5)
                )
                fig_pack.add_trace(go.Scatter(
                    x=[c + 0.5],
                    y=[rows - r - 0.5],
                    mode="text",
                    text=[f"M{idx}" if cols <= 8 else f"B{idx}"],
                    textfont=dict(color="#ffffff", size=10 if cols <= 8 else 8),
                    hovertemplate=(
                        f"{'Modül' if cols <= 8 else 'Blade Grubu'} #{idx}<br>"
                        f"Kullanılabilir Enerji: {mod_kwh:.2f} kWh<br>"
                        f"Anlık Deşarj Oranı: {c_rate:.2f} C ({total_kw:.1f} kW)<extra></extra>"
                    ),
                    showlegend=False
                ))

        fig_pack.update_layout(
            title=dict(
                text=f"Paket Topolojisi ({rows * cols} {'Modül' if cols <= 8 else 'Blade Bloğu'} • {c_rate:.2f}C Deşarj)",
                font=dict(size=13, color=fg_main)
            ),
            xaxis=dict(range=[0, cols], showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(range=[0, rows], showgrid=False, zeroline=False, showticklabels=False),
            paper_bgcolor=bg_card,
            plot_bgcolor=bg_elev,
            height=235,
            margin=dict(l=12, r=12, t=42, b=12)
        )
        st.plotly_chart(fig_pack, use_container_width=True)

    # --- YÜKSEK LASTİK BASINCI SORUNLARI UYARI PANELİ ---
    if p_diff_pct > 3.0:
        is_high_risk = p_diff_pct >= 15.0
        box_bg = crit_box_bg if is_high_risk else warn_box_bg
        box_border = neg_col if is_high_risk else warn_col
        sev_text = "Yüksek Riskli Fazla Basınç Uyarısı" if is_high_risk else "Fazla Basınç Sorunları ve Riskleri"

        grip_loss_est = min((p_diff_pct - 3.0) * 0.65, 22.0)
        comfort_loss_est = min((p_diff_pct - 3.0) * 1.15, 38.0)

        st.markdown(f"""
        <div class="over-alert-box" style="background-color:{box_bg}; border:1px solid {box_border}; border-left:4px solid {box_border};">
            <div class="over-alert-title" style="color:{box_border};">
                ⚠️ {sev_text} ({current_pressure:g} {unit} • Referansa göre {p_diff_pct:+.1f}%)
            </div>
            <div class="over-grid">
                <div class="over-item">
                    <div class="over-item-title">1. Orta Sırt Aşınması</div>
                    <div class="over-item-desc">Lastik sırtının orta kısmı zemine daha çok basar; merkez dişler yanaklara göre daha hızlı erir.</div>
                </div>
                <div class="over-item">
                    <div class="over-item-title">2. Tutunma & Fren Kaybı (~%{grip_loss_est:.0f})</div>
                    <div class="over-item-desc">Zemin temas alanı küçülür; ıslak/kaygan yolda yanal tutunma azalır ve fren mesafesi uzayabilir.</div>
                </div>
                <div class="over-item">
                    <div class="over-item-title">3. Sert Süspansiyon & Darbe (~%{comfort_loss_est:.0f} sertlik)</div>
                    <div class="over-item-desc">Esneklik azaldığı için kasis ve çukur darbeleri süspansiyon ile janta daha sert iletilir.</div>
                </div>
                <div class="over-item">
                    <div class="over-item-title">4. Isı / Basınç Artışı Riski</div>
                    <div class="over-item-desc">Uzun yol, yüksek hız ({speed_kmh} km/s) veya sıcak havada ({temp_c}°C) iç basınç daha da yükselir.</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # --- İnce Basınç Sapma Çubuğu ---
    p_min_bar, p_max_bar = (24.0, 46.0) if unit == "PSI" else (1.6, 3.2)
    bar_fill_pct = float(np.clip(((current_pressure - p_min_bar) / (p_max_bar - p_min_bar)) * 100.0, 4.0, 100.0))
    p_diff_col = neg_col if diff_p_km < 0 else (pos_col if diff_p_km > 0 else fg_sub)

    st.markdown(f"""
    <div class="pressure-bar-wrap">
        <div class="pressure-bar-head">
            <span>Lastik Basıncı: <strong style="color:{fg_main};">{current_pressure:g} {unit}</strong> (Fabrika Referansı: {ref_pressure:g} {unit} • {car['tire']})</span>
            <span>
                Basınç Farkı: <strong style="color:{p_diff_col};">{diff_p_km:+.0f} km ({diff_p_pct:+.1f}%)</strong>
                &nbsp;•&nbsp;
                Baz Koşul Farkı: <strong style="color:{main_diff_col};">{diff_base_km:+.0f} km ({diff_base_pct:+.1f}%)</strong>
            </span>
        </div>
        <div class="track">
            <div class="fill" style="width:{bar_fill_pct:.1f}%; background-color:{status_col};"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # --- 4 İstatistik Kartı ---
    c1, c2, c3, c4 = st.columns(4)
    rr_share = (p_rr_now / max(p_rr_now + p_aero_now, 0.01)) * 100.0

    if p_diff_pct > 3.0:
        rr_foot = f"{f_rr_now:.0f} N • Yüksek basınçta sırt ortası aşınır"
        rr_foot_col = box_border
    else:
        rr_foot = f"{f_rr_now:.0f} N • {p_rr_now:.2f} kW (%{rr_share:.0f} pay)"
        rr_foot_col = fg_sub

    with c1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">Tahmini Menzil</div>
            <div class="stat-val">{range_km:.0f} <span style="font-size:1rem;font-weight:500;color:{fg_sub};">km</span></div>
            <div class="stat-foot" style="color:{main_diff_col};">{main_diff_text}</div>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">Enerji Tüketimi</div>
            <div class="stat-val">{cons_kwh:.1f} <span style="font-size:0.95rem;font-weight:500;color:{fg_sub};">kWh/100km</span></div>
            <div class="stat-foot" style="color:{fg_sub};">100 km Maliyeti: {(cons_kwh * kwh_price):.1f} TL ({kwh_price:.2f} TL/kWh)</div>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">Yuvarlanma Direnci</div>
            <div class="stat-val">{c_rr_now:.4f} <span style="font-size:0.95rem;font-weight:500;color:{fg_sub};">C_rr</span></div>
            <div class="stat-foot" style="color:{rr_foot_col};">{rr_foot}</div>
        </div>
        """, unsafe_allow_html=True)

    with c4:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">Aerodinamik Yük</div>
            <div class="stat-val">{p_aero_now:.2f} <span style="font-size:1rem;font-weight:500;color:{fg_sub};">kW</span></div>
            <div class="stat-foot" style="color:{fg_sub};">{curr['f_aero']:.0f} N @ {speed_kmh} km/s (%{100 - rr_share:.0f} pay)</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    st.write("")

    g_left, g_right = st.columns([1.35, 1], gap="large")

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
            "100 km Maliyeti": f"{(c_s * kwh_price):.1f} TL"
        })

    st.dataframe(summary_rows, use_container_width=True, hide_index=True)

    st.write("")
    st.markdown("### Teknik Terimler & Basınç Etkileri")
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
                    Basınç düştüğünde lastik daha fazla esner; aşırı arttığında ise orta sırt aşınır ve tutunma azalır.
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
                <div class="info-term">Fazla Basınçta Konfor & Güvenlik</div>
                <div class="info-desc">
                    Referansın %3'ten fazla üzerine çıkıldığında temas alanı daralır, süspansiyon sertleşir ve bozuk yollarda darbe/aşınma riski artar.
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

# ==============================================================================
# SEKME 2: ŞEHİRLER ARASI ROTA & MALİYET
# ==============================================================================
with tab_route:
    st.markdown(f"### 🗺️ {chosen} — Şehirler Arası Yolculuk & Şarj Maliyeti")
    st.caption(
        f"Mevcut telemetri koşullarına göre hesaplanır: **{speed_kmh} km/s** hız, **{temp_c}°C** sıcaklık, "
        f"**{current_pressure:g} {unit}** lastik basıncı ve **{kwh_price:.2f} TL/kWh** elektrik birim fiyatı."
    )

    r_sel_col, r_dist_col = st.columns([1.6, 1], gap="large")
    with r_sel_col:
        selected_route = st.selectbox("Güzergah / Şehir Seçin", list(CITY_ROUTES.keys()), index=2)
    with r_dist_col:
        if selected_route == "Özel Mesafe Gir (Manuel)":
            route_km = st.number_input("Mesafe (km)", min_value=20, max_value=2000, value=250, step=10)
        else:
            route_km = CITY_ROUTES[selected_route]
            st.metric("Rota Mesafesi", f"{route_km} km")

    trip_kwh = (cons_kwh / 100.0) * route_km
    trip_cost_tl = trip_kwh * kwh_price
    ideal_trip_kwh = (ideal_cons_kwh / 100.0) * route_km
    ideal_trip_cost_tl = ideal_trip_kwh * kwh_price
    cost_diff_tl = trip_cost_tl - ideal_trip_cost_tl

    # %10 güvenlik payı ile tek şarj menzili
    safe_single_charge_km = range_km * 0.90
    if route_km <= safe_single_charge_km:
        stops_needed = 0
        stop_label = "Tek Şarjla Varır (0 Mola)"
        stop_color = pos_col
    else:
        stops_needed = int(np.ceil((route_km - safe_single_charge_km) / max(range_km * 0.70, 50.0)))
        stop_label = f"En Az {stops_needed} Şarj Molası Gerekir"
        stop_color = warn_col

    rc1, rc2, rc3, rc4 = st.columns(4)
    with rc1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">Toplam Yolculuk Maliyeti</div>
            <div class="stat-val">{trip_cost_tl:,.0f} <span style="font-size:1rem;font-weight:500;color:{fg_sub};">TL</span></div>
            <div class="stat-foot" style="color:{fg_sub};">Kilometre başı {(trip_cost_tl / max(route_km, 1)):.2f} TL</div>
        </div>
        """, unsafe_allow_html=True)

    with rc2:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">Toplam Enerji İhtiyacı</div>
            <div class="stat-val">{trip_kwh:.1f} <span style="font-size:1rem;font-weight:500;color:{fg_sub};">kWh</span></div>
            <div class="stat-foot" style="color:{fg_sub};">Kullanılabilir bataryanın %{(trip_kwh / max(eff_bat_now, 1.0)) * 100:.0f}'i</div>
        </div>
        """, unsafe_allow_html=True)

    with rc3:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">Mola & Menzil Durumu</div>
            <div class="stat-val" style="font-size:1.3rem;">{stop_label}</div>
            <div class="stat-foot" style="color:{stop_color};">Güvenli tek şarj menzili: {safe_single_charge_km:.0f} km</div>
        </div>
        """, unsafe_allow_html=True)

    with rc4:
        diff_tl_col = neg_col if cost_diff_tl > 1.0 else (pos_col if cost_diff_tl < -1.0 else fg_sub)
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-label">Basınç Maliyet Etkisi</div>
            <div class="stat-val" style="color:{diff_tl_col};">{cost_diff_tl:+.1f} <span style="font-size:1rem;font-weight:500;color:{fg_sub};">TL</span></div>
            <div class="stat-foot" style="color:{fg_sub};">İdeal basınç maliyeti: {ideal_trip_cost_tl:,.0f} TL</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    st.markdown(f"#### 📍 {chosen} İçin Tüm Şehir Rotaları ve Maliyet Tablosu")

    city_table = []
    for r_name, dist in CITY_ROUTES.items():
        if r_name == "Özel Mesafe Gir (Manuel)":
            continue
        kwh_r = (cons_kwh / 100.0) * dist
        cost_r = kwh_r * kwh_price
        if dist <= safe_single_charge_km:
            durum_r = "✅ Tek şarjla direkt varış"
        else:
            mola_r = int(np.ceil((dist - safe_single_charge_km) / max(range_km * 0.70, 50.0)))
            durum_r = f"⚡ {mola_r} şarj molası"
        city_table.append({
            "Güzergah": r_name,
            "Mesafe": f"{dist} km",
            "Gereken Enerji": f"{kwh_r:.1f} kWh",
            "Yolculuk Tutarı": f"{cost_r:,.0f} TL",
            "KM Başına": f"{(cost_r / dist):.2f} TL/km",
            "Şarj Planı": durum_r
        })

    st.dataframe(city_table, use_container_width=True, hide_index=True)

# ==============================================================================
# SEKME 3: İKİ ARAÇ KIYASLAMA (EN ALTTA)
# ==============================================================================
with tab_compare:
    st.markdown("### ⚖️ İki Araç Yan Yana Kıyaslama")
    st.caption(
        f"Seçilen iki araç aynı sürüş ve tarife koşullarında (**{speed_kmh} km/s**, **{temp_c}°C**, "
        f"**{route_km} km** rota, **{kwh_price:.2f} TL/kWh**) karşılaştırılır."
    )

    all_cars = list(EV_PROFILES.keys())
    default_b_idx = 4 if all_cars[0] != "BYD Seal Excellence AWD" else 2
    compare_car_name = st.selectbox(
        "Karşılaştırılacak İkinci Aracı Seçin (Araç B)",
        all_cars,
        index=default_b_idx,
        key="compare_car_select"
    )
    car_b = EV_PROFILES[compare_car_name]
    bat_b = car_b["bat_model"]

    ref_p_b = float(car_b["ref_psi"] if unit == "PSI" else car_b["ref_bar"])
    sim_b = simulate_ev(
        ref_p_b, ref_p_b, speed_kmh, int(car_b["mass"]), float(car_b["battery"]),
        float(car_b["cd"]), float(car_b["area"]), float(car_b["c_rr_ref"]),
        slope_deg, temp_c, aux_kw, drivetrain_eff
    )
    range_b = float(sim_b["range_km"])
    cons_b = float(sim_b["cons_100km"])
    kw_b = float(sim_b["total_kw"])
    trip_cost_b = ((cons_b / 100.0) * route_km) * kwh_price

    cmp_col_a, cmp_col_b = st.columns(2, gap="large")

    with cmp_col_a:
        st.markdown(f"""
        <div class="cmp-card" style="border-left:4px solid {accent};">
            <div class="cmp-title">Araç A: {chosen}</div>
            <div class="cmp-sub">{car['segment']} • {bat['architecture']} • {bat['chemistry']}</div>
            <div class="cmp-metrics">
                <div class="cmp-box">
                    <div class="cmp-k">Tahmini Menzil</div>
                    <div class="cmp-v">{range_km:.0f} km</div>
                </div>
                <div class="cmp-box">
                    <div class="cmp-k">Enerji Tüketimi</div>
                    <div class="cmp-v">{cons_kwh:.1f} kWh/100km</div>
                </div>
                <div class="cmp-box">
                    <div class="cmp-k">{route_km} km Rota Maliyeti</div>
                    <div class="cmp-v">{trip_cost_tl:,.0f} TL</div>
                </div>
                <div class="cmp-box">
                    <div class="cmp-k">Maks. DC Şarj</div>
                    <div class="cmp-v">{bat['dc_max'].split(' ')[0]} {bat['dc_max'].split(' ')[1]}</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with cmp_col_b:
        st.markdown(f"""
        <div class="cmp-card" style="border-left:4px solid {car_b['accent']};">
            <div class="cmp-title">Araç B: {compare_car_name}</div>
            <div class="cmp-sub">{car_b['segment']} • {bat_b['architecture']} • {bat_b['chemistry']}</div>
            <div class="cmp-metrics">
                <div class="cmp-box">
                    <div class="cmp-k">Tahmini Menzil</div>
                    <div class="cmp-v">{range_b:.0f} km ({range_b - range_km:+.0f} km)</div>
                </div>
                <div class="cmp-box">
                    <div class="cmp-k">Enerji Tüketimi</div>
                    <div class="cmp-v">{cons_b:.1f} kWh/100km ({cons_b - cons_kwh:+.1f})</div>
                </div>
                <div class="cmp-box">
                    <div class="cmp-k">{route_km} km Rota Maliyeti</div>
                    <div class="cmp-v">{trip_cost_b:,.0f} TL ({trip_cost_b - trip_cost_tl:+.0f} TL)</div>
                </div>
                <div class="cmp-box">
                    <div class="cmp-k">Maks. DC Şarj</div>
                    <div class="cmp-v">{bat_b['dc_max'].split(' ')[0]} {bat_b['dc_max'].split(' ')[1]}</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")

    cmp_rows = [
        {"Kriter": "Batarya Kimyası", "Araç A": bat["chemistry"], "Araç B": bat_b["chemistry"]},
        {"Kriter": "Voltaj Mimarisi", "Araç A": f"{bat['architecture']} ({bat['nominal_v']})", "Araç B": f"{bat_b['architecture']} ({bat_b['nominal_v']})"},
        {"Kriter": "Paket Topolojisi", "Araç A": bat["topology"], "Araç B": bat_b["topology"]},
        {"Kriter": "Net Batarya / Kütle", "Araç A": f"{battery_kwh:.1f} kWh / {mass} kg", "Araç B": f"{float(car_b['battery']):.1f} kWh / {int(car_b['mass'])} kg"},
        {"Kriter": "Cd / Ön Alan", "Araç A": f"{cd:.3f} / {frontal_area:.2f} m²", "Araç B": f"{float(car_b['cd']):.3f} / {float(car_b['area']):.2f} m²"},
        {"Kriter": "Tahmini Menzil", "Araç A": f"{range_km:.0f} km", "Araç B": f"{range_b:.0f} km ({range_b - range_km:+.0f} km)"},
        {"Kriter": "Enerji Tüketimi", "Araç A": f"{cons_kwh:.1f} kWh/100km", "Araç B": f"{cons_b:.1f} kWh/100km ({cons_b - cons_kwh:+.1f})"},
        {"Kriter": f"{route_km} km Yolculuk Tutarı", "Araç A": f"{trip_cost_tl:,.0f} TL", "Araç B": f"{trip_cost_b:,.0f} TL ({trip_cost_b - trip_cost_tl:+.0f} TL)"},
    ]
    st.dataframe(cmp_rows, use_container_width=True, hide_index=True)

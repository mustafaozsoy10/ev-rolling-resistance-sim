import streamlit as st
import numpy as np
import plotly.graph_objects as go

st.set_page_config(
    page_title="EV Menzil & Lastik Basıncı Analizi",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Araç Teknik Veritabanı ---
EV_PROFILES = {
    "Opel Corsa-e (50 kWh / 136 hp)": {
        "segment": "B-Hatchback • Önden Çekiş",
        "mass": 1530,
        "battery": 45.0,
        "cd": 0.29,
        "area": 2.13,
        "ref_bar": 2.5,
        "ref_psi": 36.0,
        "c_rr_ref": 0.0102,
        "wltp_km": 337,
        "tire": "195/55 R16 • Tam yük arka: 3.1 bar / 45 PSI",
        "accent": "#d97706"
    },
    "Togg T10X V2 Uzun Menzil": {
        "segment": "C-SUV • Arkadan İtiş",
        "mass": 2126,
        "battery": 88.5,
        "cd": 0.29,
        "area": 2.55,
        "ref_bar": 2.5,
        "ref_psi": 36.0,
        "c_rr_ref": 0.0105,
        "wltp_km": 523,
        "tire": "235/50 R19",
        "accent": "#0284c7"
    },
    "Hyundai Ioniq 5 Long Range": {
        "segment": "C-Crossover • Arkadan İtiş",
        "mass": 1990,
        "battery": 77.4,
        "cd": 0.288,
        "area": 2.58,
        "ref_bar": 2.4,
        "ref_psi": 35.0,
        "c_rr_ref": 0.0095,
        "wltp_km": 507,
        "tire": "235/55 R19",
        "accent": "#4f46e5"
    },
    "Tesla Model 3 Long Range": {
        "segment": "D-Sedan • Çift Motor AWD",
        "mass": 1828,
        "battery": 75.0,
        "cd": 0.219,
        "area": 2.22,
        "ref_bar": 2.9,
        "ref_psi": 42.0,
        "c_rr_ref": 0.0085,
        "wltp_km": 629,
        "tire": "235/45 R18",
        "accent": "#dc2626"
    },
    "BYD Seal Excellence AWD": {
        "segment": "D-Sedan • Çift Motor AWD",
        "mass": 2185,
        "battery": 82.5,
        "cd": 0.219,
        "area": 2.28,
        "ref_bar": 2.7,
        "ref_psi": 39.0,
        "c_rr_ref": 0.0090,
        "wltp_km": 520,
        "tire": "235/45 R19",
        "accent": "#0d9488"
    },
    "Porsche Taycan Performance Plus": {
        "segment": "Spor Sedan • Arkadan İtiş",
        "mass": 2220,
        "battery": 83.7,
        "cd": 0.22,
        "area": 2.33,
        "ref_bar": 2.7,
        "ref_psi": 39.0,
        "c_rr_ref": 0.0100,
        "wltp_km": 503,
        "tire": "245/45 R20",
        "accent": "#b45309"
    },
    "Özel Araç (Manuel Ayar)": {
        "segment": "Kullanıcı Tanımlı Profil",
        "mass": 1900,
        "battery": 75.0,
        "cd": 0.26,
        "area": 2.40,
        "ref_bar": 2.5,
        "ref_psi": 36.0,
        "c_rr_ref": 0.0100,
        "wltp_km": 480,
        "tire": "Standart EV Lastiği",
        "accent": "#475569"
    }
}

# --- Kenar Çubuğu ---
st.sidebar.markdown("### Parametreler")

theme_mode = st.sidebar.radio(
    "Tema",
    ["Koyu Panel", "Açık Panel"],
    horizontal=True,
    label_visibility="collapsed"
)
is_dark = theme_mode == "Koyu Panel"

selected_car = st.sidebar.selectbox(
    "Model",
    list(EV_PROFILES.keys()),
    index=0
)
car = EV_PROFILES[selected_car]
accent = car["accent"]
is_custom = selected_car == "Özel Araç (Manuel Ayar)"

st.sidebar.caption(f"{car['segment']}  •  {car['tire']}")
st.sidebar.divider()

unit = st.sidebar.radio("Basınç Birimi", ["PSI", "bar"], horizontal=True)

if unit == "PSI":
    ref_pressure = float(car["ref_psi"])
    st.sidebar.caption(f"Fabrika ideal soğuk basınç: **{ref_pressure:g} PSI** ({car['ref_bar']} bar)")
    current_pressure = st.sidebar.slider(
        "Mevcut Lastik Basıncı (PSI)",
        min_value=24.0, max_value=46.0, value=ref_pressure, step=0.5
    )
else:
    ref_pressure = float(car["ref_bar"])
    st.sidebar.caption(f"Fabrika ideal soğuk basınç: **{ref_pressure:g} bar** ({car['ref_psi']:g} PSI)")
    current_pressure = st.sidebar.slider(
        "Mevcut Lastik Basıncı (bar)",
        min_value=1.6, max_value=3.2, value=ref_pressure, step=0.05
    )

st.sidebar.divider()

speed_kmh = st.sidebar.slider("Seyir Hızı (km/s)", min_value=30, max_value=150, value=90, step=5)
slope_deg = st.sidebar.slider("Eğim (derece)", min_value=-5.0, max_value=8.0, value=0.0, step=0.5)
temp_c = st.sidebar.slider("Dış Sıcaklık (°C)", min_value=-10, max_value=40, value=20, step=5)
aux_kw = st.sidebar.slider("Klima / Kabin Yükü (kW)", min_value=0.0, max_value=5.0, value=0.8, step=0.2)

with st.sidebar.expander("Araç Teknik Verileri"):
    if is_custom:
        mass = st.number_input("Boş Kütle (kg)", min_value=1000, max_value=3500, value=int(car["mass"]), step=25)
        battery_kwh = st.number_input("Net Batarya (kWh)", min_value=20.0, max_value=140.0, value=float(car["battery"]), step=1.0)
        cd = st.number_input("Cd", min_value=0.18, max_value=0.45, value=float(car["cd"]), step=0.005, format="%.3f")
        frontal_area = st.number_input("Ön Alan (m²)", min_value=1.80, max_value=3.50, value=float(car["area"]), step=0.05)
        c_rr_ref = st.number_input("İdeal C_rr", min_value=0.006, max_value=0.018, value=float(car["c_rr_ref"]), step=0.0005, format="%.4f")
    else:
        mass = int(car["mass"])
        battery_kwh = float(car["battery"])
        cd = float(car["cd"])
        frontal_area = float(car["area"])
        c_rr_ref = float(car["c_rr_ref"])
        st.markdown(
            f"- Kütle: **{mass} kg**\n"
            f"- Net Batarya: **{battery_kwh:.1f} kWh**\n"
            f"- Cd / Alan: **{cd:.3f}** / **{frontal_area:.2f} m²**\n"
            f"- İdeal C_rr: **{c_rr_ref:.4f}**\n"
            f"- WLTP: **{car['wltp_km']} km**"
        )
    drivetrain_eff = 0.89

# --- Sade Panel Stili ---
if is_dark:
    page_bg = "#0e1015"
    surface_bg = "#161922"
    border_col = "#262b38"
    text_primary = "#eef1f6"
    text_secondary = "#8f98ad"
    grid_col = "#222736"
    plotly_tpl = "plotly_dark"
    ref_line_col = "#22c55e"
    ideal_bar_col = "#3b4254"
else:
    page_bg = "#f4f5f8"
    surface_bg = "#ffffff"
    border_col = "#e2e6ee"
    text_primary = "#111827"
    text_secondary = "#5b6475"
    grid_col = "#ebedf2"
    plotly_tpl = "plotly_white"
    ref_line_col = "#16a34a"
    ideal_bar_col = "#cbd5e1"

st.markdown(f"""
<style>
    .stApp {{
        background-color: {page_bg};
        color: {text_primary};
    }}
    .top-bar {{
        background-color: {surface_bg};
        border: 1px solid {border_col};
        border-left: 4px solid {accent};
        border-radius: 10px;
        padding: 1rem 1.35rem;
        margin-bottom: 1rem;
    }}
    .top-bar-title {{
        font-size: 1.45rem;
        font-weight: 700;
        color: {text_primary};
        margin: 0;
        letter-spacing: -0.015em;
    }}
    .top-bar-meta {{
        font-size: 0.86rem;
        color: {text_secondary};
        margin-top: 0.3rem;
    }}
    .kpi-box {{
        background-color: {surface_bg};
        border: 1px solid {border_col};
        border-radius: 10px;
        padding: 0.95rem 1.1rem;
    }}
    .kpi-title {{
        font-size: 0.74rem;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: {text_secondary};
        font-weight: 600;
    }}
    .kpi-num {{
        font-size: 1.55rem;
        font-weight: 700;
        color: {text_primary};
        margin-top: 0.2rem;
        font-variant-numeric: tabular-nums;
    }}
    .kpi-note {{
        font-size: 0.8rem;
        color: {text_secondary};
        margin-top: 0.25rem;
        font-variant-numeric: tabular-nums;
    }}
</style>
""", unsafe_allow_html=True)

# --- Fizik ve Menzil Hesabı ---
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

curr_res = simulate_ev(
    current_pressure, ref_pressure, speed_kmh, mass, battery_kwh,
    cd, frontal_area, c_rr_ref, slope_deg, temp_c, aux_kw, drivetrain_eff
)
ideal_res = simulate_ev(
    ref_pressure, ref_pressure, speed_kmh, mass, battery_kwh,
    cd, frontal_area, c_rr_ref, slope_deg, temp_c, aux_kw, drivetrain_eff
)

range_val = float(curr_res["range_km"])
ideal_range_val = float(ideal_res["range_km"])
cons_val = float(curr_res["cons_100km"])
total_kw_val = float(curr_res["total_kw"])
c_rr_val = float(curr_res["c_rr"])
f_rr_val = float(curr_res["f_rr"])
p_rr_val = float(curr_res["p_rr_kw"])
p_aero_val = float(curr_res["p_aero_kw"])
p_grade_val = float(curr_res["p_grade_kw"])

range_diff = range_val - ideal_range_val
pct_diff = ((current_pressure - ref_pressure) / ref_pressure) * 100.0

# --- Başlık Çubuğu ---
st.markdown(f"""
<div class="top-bar">
    <div class="top-bar-title">{selected_car}</div>
    <div class="top-bar-meta">
        {car['segment']} &nbsp;•&nbsp; {battery_kwh:.1f} kWh net &nbsp;•&nbsp; {mass} kg &nbsp;•&nbsp;
        Cd {cd:.3f} &nbsp;•&nbsp; İdeal basınç {ref_pressure:g} {unit}
    </div>
</div>
""", unsafe_allow_html=True)

# --- Durum Bildirimi ---
if pct_diff <= -15:
    st.error(f"Düşük basınç (idealin %{abs(pct_diff):.0f} altı): yuvarlanma direnci yükseldi, menzil {abs(range_diff):.0f} km azaldı.")
elif pct_diff < -3:
    st.warning(f"Basınç idealin altında: tahmini menzil {abs(range_diff):.0f} km daha düşük.")
elif pct_diff >= 15:
    st.warning(f"Yüksek basınç (idealin %{pct_diff:.0f} üzeri): orta sırt aşınması ve sertlik artışı beklenir; menzil farkı {range_diff:+.0f} km.")
else:
    st.caption(f"Mevcut lastik basıncı: {current_pressure:g} {unit} • İdeal basınca göre menzil farkı: {range_diff:+.0f} km")

# --- 4 Temel Gösterge ---
k1, k2, k3, k4 = st.columns(4)
delta_txt = f"{range_diff:+.0f} km (ideal: {ideal_range_val:.0f} km)"

with k1:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">Tahmini Menzil</div>
        <div class="kpi-num">{range_val:.0f} km</div>
        <div class="kpi-note">{delta_txt}</div>
    </div>
    """, unsafe_allow_html=True)

with k2:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">Tüketim</div>
        <div class="kpi-num">{cons_val:.1f} <span style="font-size:0.95rem;font-weight:500;">kWh/100km</span></div>
        <div class="kpi-note">Çekiş + kabin: {total_kw_val:.1f} kW</div>
    </div>
    """, unsafe_allow_html=True)

with k3:
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">Yuvarlanma Katsayısı</div>
        <div class="kpi-num">{c_rr_val:.4f}</div>
        <div class="kpi-note">F_rr: {f_rr_val:.0f} N ({p_rr_val:.2f} kW)</div>
    </div>
    """, unsafe_allow_html=True)

with k4:
    aero_share = (p_aero_val / max(p_rr_val + p_aero_val, 0.01)) * 100
    st.markdown(f"""
    <div class="kpi-box">
        <div class="kpi-title">Aerodinamik Payı</div>
        <div class="kpi-num">%{aero_share:.0f}</div>
        <div class="kpi-note">F_aero: {curr_res['f_aero']:.0f} N ({p_aero_val:.2f} kW)</div>
    </div>
    """, unsafe_allow_html=True)

st.write("")

# --- Ana Grafik: Basınca Göre Menzil Eğrisi ---
p_range = np.linspace(24.0, 46.0, 120) if unit == "PSI" else np.linspace(1.6, 3.2, 120)
curve_res = simulate_ev(
    p_range, ref_pressure, speed_kmh, mass, battery_kwh,
    cd, frontal_area, c_rr_ref, slope_deg, temp_c, aux_kw, drivetrain_eff
)

fig_curve = go.Figure()
fig_curve.add_trace(go.Scatter(
    x=p_range,
    y=curve_res["range_km"],
    mode="lines",
    line=dict(color=accent, width=3),
    name="Menzil (km)"
))
fig_curve.add_vline(
    x=ref_pressure,
    line_dash="dot",
    line_color=ref_line_col,
    annotation_text=f"İdeal ({ref_pressure:g} {unit})",
    annotation_position="top left"
)
fig_curve.add_trace(go.Scatter(
    x=[current_pressure],
    y=[range_val],
    mode="markers",
    marker=dict(size=11, color=text_primary, line=dict(width=2.5, color=accent)),
    name="Seçili Basınç"
))
fig_curve.update_layout(
    title=f"Lastik Basıncına Göre Tahmini Menzil ({speed_kmh} km/s)",
    xaxis_title=f"Basınç ({unit})",
    yaxis_title="Menzil (km)",
    xaxis=dict(gridcolor=grid_col),
    yaxis=dict(gridcolor=grid_col),
    template=plotly_tpl,
    paper_bgcolor=surface_bg,
    plot_bgcolor=surface_bg,
    height=360,
    margin=dict(l=16, r=16, t=46, b=16),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
)
st.plotly_chart(fig_curve, use_container_width=True)

# --- Alt İkili Panel: Güç Bileşenleri ve Hız Karşılaştırması ---
left_col, right_col = st.columns(2)

with left_col:
    comp_labels = ["Yuvarlanma", "Aerodinamik", "Kabin / Klima"]
    comp_vals = [max(p_rr_val, 0.0), max(p_aero_val, 0.0), max(float(aux_kw), 0.0)]
    if p_grade_val > 0:
        comp_labels.append("Eğim")
        comp_vals.append(p_grade_val)

    fig_comp = go.Figure(go.Bar(
        x=comp_vals,
        y=comp_labels,
        orientation="h",
        marker_color=accent
    ))
    fig_comp.update_layout(
        title="Güç Bileşenleri (kW)",
        xaxis_title="Güç (kW)",
        xaxis=dict(gridcolor=grid_col),
        yaxis=dict(gridcolor=grid_col),
        template=plotly_tpl,
        paper_bgcolor=surface_bg,
        plot_bgcolor=surface_bg,
        height=310,
        margin=dict(l=16, r=16, t=44, b=16)
    )
    st.plotly_chart(fig_comp, use_container_width=True)

with right_col:
    speeds = [50, 70, 90, 110, 130]
    r_curr_s = [
        float(simulate_ev(current_pressure, ref_pressure, s, mass, battery_kwh, cd, frontal_area, c_rr_ref, slope_deg, temp_c, aux_kw, drivetrain_eff)["range_km"])
        for s in speeds
    ]
    r_ideal_s = [
        float(simulate_ev(ref_pressure, ref_pressure, s, mass, battery_kwh, cd, frontal_area, c_rr_ref, slope_deg, temp_c, aux_kw, drivetrain_eff)["range_km"])
        for s in speeds
    ]

    fig_spd = go.Figure()
    fig_spd.add_trace(go.Bar(
        x=[f"{s}" for s in speeds],
        y=r_ideal_s,
        name="İdeal Basınç",
        marker_color=ideal_bar_col
    ))
    fig_spd.add_trace(go.Bar(
        x=[f"{s}" for s in speeds],
        y=r_curr_s,
        name="Mevcut Basınç",
        marker_color=accent
    ))
    fig_spd.update_layout(
        title="Hıza Göre Menzil (km/s)",
        xaxis_title="Hız (km/s)",
        yaxis_title="Menzil (km)",
        barmode="group",
        xaxis=dict(gridcolor=grid_col),
        yaxis=dict(gridcolor=grid_col),
        template=plotly_tpl,
        paper_bgcolor=surface_bg,
        plot_bgcolor=surface_bg,
        height=310,
        margin=dict(l=16, r=16, t=44, b=16),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    st.plotly_chart(fig_spd, use_container_width=True)

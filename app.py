import streamlit as st
import numpy as np
import plotly.graph_objects as go

st.set_page_config(
    page_title="EV Lastik Basıncı & Menzil Simülatörü",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Özel CSS ile Modern Görünüm ---
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 60%, #0284c7 100%);
        padding: 1.4rem 1.8rem;
        border-radius: 16px;
        color: white;
        margin-bottom: 1.2rem;
        box-shadow: 0 10px 25px rgba(2, 132, 199, 0.2);
    }
    .main-header h1 {
        margin: 0;
        font-size: 1.75rem;
        font-weight: 700;
    }
    .main-header p {
        margin: 0.4rem 0 0 0;
        color: #cbd5e1;
        font-size: 0.95rem;
    }
    .car-badge {
        display: inline-block;
        background: rgba(56, 189, 248, 0.2);
        border: 1px solid rgba(56, 189, 248, 0.5);
        color: #7dd3fc;
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        font-size: 0.82rem;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }
    .metric-card {
        background-color: #1e293b;
        border: 1px solid #334155;
        border-radius: 14px;
        padding: 1rem 1.1rem;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        min-height: 118px;
    }
    .metric-label {
        color: #94a3b8;
        font-size: 0.8rem;
        font-weight: 600;
        letter-spacing: 0.03em;
        margin-bottom: 0.25rem;
    }
    .metric-value {
        color: #f8fafc;
        font-size: 1.5rem;
        font-weight: 700;
        line-height: 1.2;
    }
    .metric-sub {
        font-size: 0.8rem;
        margin-top: 0.3rem;
        line-height: 1.25;
    }
</style>
""", unsafe_allow_html=True)

# --- Gerçekçi Elektrikli Araç Veritabanı ---
EV_PROFILES = {
    "Togg T10X V2 Uzun Menzil": {
        "segment": "C-SUV • Arkadan İtiş",
        "mass": 2126,
        "battery": 88.5,
        "cd": 0.29,
        "area": 2.55,
        "ref_bar": 2.5,
        "ref_psi": 36.0,
        "c_rr_ref": 0.0105,
        "tire": "235/50 R19"
    },
    "Hyundai Ioniq 5 Long Range": {
        "segment": "C-Crossover • Arkadan İtiş",
        "mass": 1990,
        "battery": 77.4,
        "cd": 0.288,
        "area": 2.58,
        "ref_bar": 2.5,
        "ref_psi": 36.0,
        "c_rr_ref": 0.0095,
        "tire": "235/55 R19"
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
        "tire": "235/45 R18"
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
        "tire": "235/45 R19"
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
        "tire": "245/45 R20"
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
        "tire": "Standart EV Lastiği"
    }
}

# --- Kenar Çubuğu ---
st.sidebar.title("🚘 Araç ve Sürüş Ayarları")

selected_car = st.sidebar.selectbox(
    "Elektrikli Araç Seçin",
    list(EV_PROFILES.keys()),
    index=1
)
car = EV_PROFILES[selected_car]

st.sidebar.caption(f"📌 {car['segment']} | Lastik: {car['tire']}")
st.sidebar.divider()

st.sidebar.subheader("🛞 Lastik Basıncı (Soğuk)")
unit = st.sidebar.radio("Birim", ["PSI", "bar"], horizontal=True)

if unit == "PSI":
    ref_pressure = st.sidebar.number_input(
        "Fabrika İdeal Basıncı (PSI)",
        min_value=28.0, max_value=48.0, value=float(car["ref_psi"]), step=1.0
    )
    current_pressure = st.sidebar.slider(
        "Mevcut Lastik Basıncı (PSI)",
        min_value=24.0, max_value=46.0, value=float(car["ref_psi"]), step=0.5
    )
else:
    ref_pressure = st.sidebar.number_input(
        "Fabrika İdeal Basıncı (bar)",
        min_value=1.9, max_value=3.3, value=float(car["ref_bar"]), step=0.1
    )
    current_pressure = st.sidebar.slider(
        "Mevcut Lastik Basıncı (bar)",
        min_value=1.6, max_value=3.2, value=float(car["ref_bar"]), step=0.05
    )

st.sidebar.divider()

st.sidebar.subheader("🛣️ Sürüş Koşulları")
speed_kmh = st.sidebar.slider("Ortalama Hız (km/s)", min_value=30, max_value=150, value=90, step=5)
slope_deg = st.sidebar.slider("Yol Eğimi (derece)", min_value=-5.0, max_value=8.0, value=0.0, step=0.5)
temp_c = st.sidebar.slider("Ortam Sıcaklığı (°C)", min_value=-10, max_value=40, value=20, step=5)
aux_kw = st.sidebar.slider("Klima / Multimedya Gücü (kW)", min_value=0.0, max_value=5.0, value=0.8, step=0.2)

with st.sidebar.expander("🔧 Gelişmiş Araç Teknik Verileri"):
    mass = st.number_input("Araç Kütlesi (kg)", min_value=1000, max_value=3500, value=int(car["mass"]), step=25)
    battery_kwh = st.number_input("Batarya Kapasitesi (kWh)", min_value=20.0, max_value=140.0, value=float(car["battery"]), step=1.0)
    cd = st.number_input("Hava Sürtünme Katsayısı (Cd)", min_value=0.18, max_value=0.45, value=float(car["cd"]), step=0.005, format="%.3f")
    frontal_area = st.number_input("Ön Kesit Alanı (m²)", min_value=1.80, max_value=3.50, value=float(car["area"]), step=0.05)
    c_rr_ref = st.number_input("İdeal Basınçta C_rr", min_value=0.006, max_value=0.018, value=float(car["c_rr_ref"]), step=0.0005, format="%.4f")
    drivetrain_eff = st.slider("Aktarma Organı Verimi (%)", min_value=82, max_value=95, value=90) / 100.0

# --- Gerçekçi Fizik ve Menzil Modeli ---
def simulate_ev(p_curr, p_ref, v_kmh, m_kg, bat_kwh, cd_val, area_m2, crr0, grade_deg, temp_celsius, aux_power_kw, eff):
    g = 9.81
    rho = 1.293 * (273.15 / (273.15 + temp_celsius))
    theta = np.radians(grade_deg)
    v_ms = v_kmh / 3.6

    p_arr = np.asarray(p_curr, dtype=float)
    ratio = np.maximum(p_arr, 0.1) / max(p_ref, 0.1)

    # Düşük basınçta yuvarlanma direnci artar; idealin çok üzerinde taban/tutunma kaybı ve mikro-patinaj/verim cezası oluşur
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

    # Aşırı yüksek basınçta çekiş/verim kaybı
    eff_adj = np.maximum(eff * (1.0 - (over_ratio ** 2) * 0.18), 0.72)

    mech_power_kw = p_rr_kw + p_aero_kw + p_grade_kw
    bat_drive_kw = np.where(mech_power_kw >= 0, mech_power_kw / eff_adj, mech_power_kw * 0.65)

    total_bat_kw = np.maximum(bat_drive_kw + aux_power_kw, 1.0)
    cons_100km = (total_bat_kw / v_kmh) * 100.0
    range_km = (bat_kwh / cons_100km) * 100.0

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

# --- Üst Başlık Kartı ---
st.markdown(f"""
<div class="main-header">
    <div class="car-badge">⚡ {selected_car} • {car['segment']}</div>
    <h1>Lastik Basıncı ve Menzil Simülatörü</h1>
    <p>Batarya: <b>{battery_kwh:.1f} kWh</b> &nbsp;|&nbsp; Kütle: <b>{mass} kg</b> &nbsp;|&nbsp; Cd: <b>{cd:.3f}</b> &nbsp;|&nbsp; Fabrika İdeal Basıncı: <b>{ref_pressure:g} {unit}</b></p>
</div>
""", unsafe_allow_html=True)

# --- Gerçekçi Durum Uyarısı ---
if pct_diff <= -15:
    st.error(f"⚠️ Lastik basıncı fabrika ideal değerinin **%{abs(pct_diff):.0f} altında**! Yuvarlanma direnci arttı ve menzil **{abs(range_diff):.0f} km** azaldı.")
elif pct_diff < -3:
    st.warning(f"🟡 Düşük lastik basıncı nedeniyle ideal basınca göre **{abs(range_diff):.0f} km** menzil kaybı oluşuyor.")
elif pct_diff >= 15:
    st.warning(f"⚠️ Lastik basıncı fabrika ideal değerinin **%{pct_diff:.0f} üzerinde**! Aşırı şişik lastik orta sırt aşınması, sert sürüş ve zayıf yol tutuşu yaratır; menzil kazancı sınırlanır (**{range_diff:+.0f} km**).")
else:
    st.success(f"✅ Lastik basıncı fabrika ideal bandında ({current_pressure:g} {unit}). Tahmini menzil: **{range_val:.0f} km**.")

# --- 4 Ana Metrik Kartı ---
c1, c2, c3, c4 = st.columns(4)
diff_color = "#4ade80" if range_diff >= 0 else "#f87171"

with c1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">TAHMİNİ MENZİL</div>
        <div class="metric-value">{range_val:.0f} km</div>
        <div class="metric-sub" style="color:{diff_color};">{range_diff:+.0f} km (ideale göre)</div>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">ENERJİ TÜKETİMİ</div>
        <div class="metric-value">{cons_val:.1f} <span style="font-size:0.95rem;">kWh/100km</span></div>
        <div class="metric-sub" style="color:#94a3b8;">Toplam Güç: {total_kw_val:.1f} kW</div>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">YUVARLANMA (C_rr)</div>
        <div class="metric-value">{c_rr_val:.4f}</div>
        <div class="metric-sub" style="color:#94a3b8;">{f_rr_val:.0f} N ({p_rr_val:.2f} kW)</div>
    </div>
    """, unsafe_allow_html=True)

with c4:
    rr_share = (p_rr_val / max(p_rr_val + p_aero_val, 0.01)) * 100
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">YUVARLANMA PAYI</div>
        <div class="metric-value">%{rr_share:.0f}</div>
        <div class="metric-sub" style="color:#94a3b8;">Aero Güç: {p_aero_val:.2f} kW</div>
    </div>
    """, unsafe_allow_html=True)

st.write("")

# --- Grafikler ---
col_left, col_right = st.columns([1.4, 1])

with col_left:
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
        line=dict(color="#38bdf8", width=3.5),
        fill="tozeroy",
        fillcolor="rgba(56, 189, 248, 0.12)",
        name="Menzil Eğrisi"
    ))
    fig_curve.add_vline(
        x=ref_pressure,
        line_dash="dash",
        line_color="#4ade80",
        annotation_text="İdeal Basınç",
        annotation_position="top left"
    )
    fig_curve.add_trace(go.Scatter(
        x=[current_pressure],
        y=[range_val],
        mode="markers+text",
        marker=dict(size=13, color="#f43f5e", line=dict(width=2, color="white")),
        text=[f"{range_val:.0f} km"],
        textposition="top center",
        name="Mevcut Durum"
    ))
    fig_curve.update_layout(
        title=f"Lastik Basıncına Göre Menzil Eğrisi ({speed_kmh} km/s)",
        xaxis_title=f"Lastik Basıncı ({unit})",
        yaxis_title="Tahmini Menzil (km)",
        template="plotly_dark",
        height=390,
        margin=dict(l=20, r=20, t=50, b=20),
        showlegend=False
    )
    st.plotly_chart(fig_curve, use_container_width=True)

with col_right:
    max_gauge = max(round(ideal_range_val * 1.2, -1), 100)
    fig_gauge = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=round(range_val),
        delta={"reference": round(ideal_range_val), "suffix": " km"},
        number={"suffix": " km", "font": {"size": 36}},
        title={"text": f"{selected_car} Menzil Göstergesi", "font": {"size": 16}},
        gauge={
            "axis": {"range": [0, max_gauge]},
            "bar": {"color": "#0284c7"},
            "steps": [
                {"range": [0, max_gauge * 0.5], "color": "rgba(248, 113, 113, 0.25)"},
                {"range": [max_gauge * 0.5, max_gauge * 0.8], "color": "rgba(250, 204, 21, 0.2)"},
                {"range": [max_gauge * 0.8, max_gauge], "color": "rgba(74, 222, 128, 0.2)"}
            ],
            "threshold": {
                "line": {"color": "#4ade80", "width": 4},
                "thickness": 0.75,
                "value": ideal_range_val
            }
        }
    ))
    fig_gauge.update_layout(
        template="plotly_dark",
        height=390,
        margin=dict(l=20, r=20, t=55, b=20)
    )
    st.plotly_chart(fig_gauge, use_container_width=True)

# --- Alt Grafikler ---
col_b1, col_b2 = st.columns(2)

with col_b1:
    labels = ["Yuvarlanma Direnci", "Hava Sürtünmesi (Aero)", "Klima & Sistemler"]
    values = [max(p_rr_val, 0.0), max(p_aero_val, 0.0), max(float(aux_kw), 0.0)]
    if p_grade_val > 0:
        labels.append("Yokuş Tırmanma")
        values.append(p_grade_val)

    fig_pie = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=0.52,
        marker=dict(colors=["#38bdf8", "#818cf8", "#fbbf24", "#f87171"])
    )])
    fig_pie.update_layout(
        title="Enerji Tüketim Dağılımı (kW)",
        template="plotly_dark",
        height=340,
        margin=dict(l=20, r=20, t=50, b=20)
    )
    st.plotly_chart(fig_pie, use_container_width=True)

with col_b2:
    speeds = [50, 70, 90, 110, 130, 150]
    r_curr_speeds = [
        float(simulate_ev(current_pressure, ref_pressure, s, mass, battery_kwh, cd, frontal_area, c_rr_ref, slope_deg, temp_c, aux_kw, drivetrain_eff)["range_km"])
        for s in speeds
    ]
    r_ideal_speeds = [
        float(simulate_ev(ref_pressure, ref_pressure, s, mass, battery_kwh, cd, frontal_area, c_rr_ref, slope_deg, temp_c, aux_kw, drivetrain_eff)["range_km"])
        for s in speeds
    ]

    fig_bar = go.Figure()
    fig_bar.add_trace(go.Bar(x=[f"{s} km/s" for s in speeds], y=r_ideal_speeds, name="İdeal Basınçta Menzil", marker_color="#4ade80"))
    fig_bar.add_trace(go.Bar(x=[f"{s} km/s" for s in speeds], y=r_curr_speeds, name="Seçili Basınçta Menzil", marker_color="#38bdf8"))
    fig_bar.update_layout(
        title="Hıza Göre İdeal vs. Mevcut Basınç Menzili",
        yaxis_title="Menzil (km)",
        barmode="group",
        template="plotly_dark",
        height=340,
        margin=dict(l=20, r=20, t=50, b=20)
    )
    st.plotly_chart(fig_bar, use_container_width=True)

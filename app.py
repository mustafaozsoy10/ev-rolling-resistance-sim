import streamlit as st
import numpy as np
import plotly.graph_objects as go

st.set_page_config(
    page_title="EV Lastik Basıncı & Menzil Simülatörü",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Gerçekçi Elektrikli Araç Veritabanı (Sabit Fabrika Verileri) ---
EV_PROFILES = {
    "Opel Corsa-e (50 kWh / 136 hp)": {
        "segment": "B-Hatchback • Önden Çekiş",
        "mass": 1530,          # EU boş ağırlık (sürücü dahil 1530 kg, sürücüsüz 1455 kg)
        "battery": 45.0,       # 50 kWh brüt / 45.0 kWh kullanılabilir net batarya
        "cd": 0.29,            # Resmi Cd: 0.29
        "area": 2.13,          # Resmi ön alan: 2.13 m²
        "ref_bar": 2.5,        # Fabrika ideal (yüksüz): Ön/Arka 2.5 bar
        "ref_psi": 36.0,       # Fabrika ideal (yüksüz): Ön/Arka 36 PSI (Tam yük arka: 45 PSI)
        "c_rr_ref": 0.0102,    # Michelin Primacy 4 / e-Primacy 195/55 R16
        "wltp_km": 337,
        "tire": "195/55 R16 (Tam yük arka: 3.1 bar / 45 PSI)",
        "accent": "#eab308",
        "accent2": "#f97316"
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
        "accent": "#00b4d8",
        "accent2": "#3b82f6"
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
        "accent": "#a855f7",
        "accent2": "#ec4899"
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
        "accent": "#f43f5e",
        "accent2": "#fb7185"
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
        "accent": "#10b981",
        "accent2": "#06b6d4"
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
        "accent": "#f59e0b",
        "accent2": "#ef4444"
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
        "accent": "#6366f1",
        "accent2": "#14b8a6"
    }
}

# --- Kenar Çubuğu ---
st.sidebar.title("🚘 Araç ve Sürüş Ayarları")

theme_mode = st.sidebar.radio(
    "🎨 Görünüm Teması",
    ["Neon EV (Canlı Koyu)", "Gün Işığı (Modern Açık)"],
    horizontal=True
)
is_dark = theme_mode == "Neon EV (Canlı Koyu)"

selected_car = st.sidebar.selectbox(
    "Elektrikli Araç Seçin",
    list(EV_PROFILES.keys()),
    index=0
)
car = EV_PROFILES[selected_car]
accent = car["accent"]
accent2 = car["accent2"]
is_custom = selected_car == "Özel Araç (Manuel Ayar)"

st.sidebar.caption(f"📌 {car['segment']}")
st.sidebar.caption(f"🛞 Lastik: {car['tire']}")
st.sidebar.divider()

st.sidebar.subheader("🛞 Lastik Basıncı (Soğuk)")
unit = st.sidebar.radio("Birim", ["PSI", "bar"], horizontal=True)

if unit == "PSI":
    ref_pressure = float(car["ref_psi"])
    st.sidebar.info(f"🏭 Fabrika İdeal Basıncı: **{ref_pressure:g} PSI** ({car['ref_bar']} bar)")
    current_pressure = st.sidebar.slider(
        "Mevcut Lastik Basıncı (PSI)",
        min_value=24.0, max_value=46.0, value=ref_pressure, step=0.5
    )
else:
    ref_pressure = float(car["ref_bar"])
    st.sidebar.info(f"🏭 Fabrika İdeal Basıncı: **{ref_pressure:g} bar** ({car['ref_psi']:g} PSI)")
    current_pressure = st.sidebar.slider(
        "Mevcut Lastik Basıncı (bar)",
        min_value=1.6, max_value=3.2, value=ref_pressure, step=0.05
    )

st.sidebar.divider()

st.sidebar.subheader("🛣️ Sürüş Koşulları")
speed_kmh = st.sidebar.slider("Ortalama Hız (km/s)", min_value=30, max_value=150, value=90, step=5)
slope_deg = st.sidebar.slider("Yol Eğimi (derece)", min_value=-5.0, max_value=8.0, value=0.0, step=0.5)
temp_c = st.sidebar.slider("Ortam Sıcaklığı (°C)", min_value=-10, max_value=40, value=20, step=5)
aux_kw = st.sidebar.slider("Klima / Multimedya Gücü (kW)", min_value=0.0, max_value=5.0, value=0.8, step=0.2)

with st.sidebar.expander("📋 Fabrika Teknik Verileri (Sabit)"):
    if is_custom:
        mass = st.number_input("Araç Kütlesi (kg)", min_value=1000, max_value=3500, value=int(car["mass"]), step=25)
        battery_kwh = st.number_input("Net Batarya Kapasitesi (kWh)", min_value=20.0, max_value=140.0, value=float(car["battery"]), step=1.0)
        cd = st.number_input("Hava Sürtünme Katsayısı (Cd)", min_value=0.18, max_value=0.45, value=float(car["cd"]), step=0.005, format="%.3f")
        frontal_area = st.number_input("Ön Kesit Alanı (m²)", min_value=1.80, max_value=3.50, value=float(car["area"]), step=0.05)
        c_rr_ref = st.number_input("İdeal Basınçta C_rr", min_value=0.006, max_value=0.018, value=float(car["c_rr_ref"]), step=0.0005, format="%.4f")
    else:
        mass = int(car["mass"])
        battery_kwh = float(car["battery"])
        cd = float(car["cd"])
        frontal_area = float(car["area"])
        c_rr_ref = float(car["c_rr_ref"])
        st.markdown(f"""
        - **Boş Ağırlık (EU):** `{mass} kg`
        - **Kullanılabilir Batarya:** `{battery_kwh:.1f} kWh`
        - **Sürtünme Katsayısı (Cd):** `{cd:.3f}`
        - **Ön Kesit Alanı:** `{frontal_area:.2f} m²`
        - **İdeal C_rr:** `{c_rr_ref:.4f}`
        - **WLTP Karma Menzil:** `{car['wltp_km']} km`
        """)
    drivetrain_eff = 0.89

# --- Dinamik Renkli CSS ---
if is_dark:
    app_bg = "radial-gradient(circle at 15% 15%, #172554 0%, #090d16 45%, #05070c 100%)"
    card_bg = "rgba(15, 23, 42, 0.78)"
    card_border = "rgba(148, 163, 184, 0.18)"
    text_main = "#f8fafc"
    text_muted = "#94a3b8"
    plotly_template = "plotly_dark"
    chart_paper_bg = "rgba(15, 23, 42, 0.65)"
else:
    app_bg = "linear-gradient(135deg, #f0f9ff 0%, #eef2ff 50%, #fdf2f8 100%)"
    card_bg = "rgba(255, 255, 255, 0.88)"
    card_border = "rgba(99, 102, 241, 0.18)"
    text_main = "#0f172a"
    text_muted = "#475569"
    plotly_template = "plotly_white"
    chart_paper_bg = "rgba(255, 255, 255, 0.82)"

st.markdown(f"""
<style>
    .stApp {{
        background: {app_bg};
    }}
    .main-header {{
        background: linear-gradient(120deg, {accent} 0%, {accent2} 55%, #1e1b4b 100%);
        padding: 1.5rem 2rem;
        border-radius: 20px;
        color: white;
        margin-bottom: 1.2rem;
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.25);
        border: 1px solid rgba(255, 255, 255, 0.22);
    }}
    .main-header h1 {{
        margin: 0;
        font-size: 1.8rem;
        font-weight: 800;
        letter-spacing: -0.02em;
    }}
    .main-header p {{
        margin: 0.45rem 0 0 0;
        color: rgba(255, 255, 255, 0.92);
        font-size: 0.95rem;
    }}
    .car-badge {{
        display: inline-block;
        background: rgba(255, 255, 255, 0.2);
        backdrop-filter: blur(6px);
        border: 1px solid rgba(255, 255, 255, 0.35);
        color: #ffffff;
        padding: 0.28rem 0.85rem;
        border-radius: 999px;
        font-size: 0.82rem;
        font-weight: 700;
        margin-bottom: 0.55rem;
    }}
    .metric-card {{
        background: {card_bg};
        backdrop-filter: blur(12px);
        border: 1px solid {card_border};
        border-top: 4px solid {accent};
        border-radius: 16px;
        padding: 1.05rem 1.15rem;
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.12);
        min-height: 122px;
    }}
    .metric-card-2 {{ border-top-color: {accent2}; }}
    .metric-card-3 {{ border-top-color: #10b981; }}
    .metric-card-4 {{ border-top-color: #f59e0b; }}
    .metric-label {{
        color: {text_muted};
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.05em;
        margin-bottom: 0.3rem;
    }}
    .metric-value {{
        color: {text_main};
        font-size: 1.55rem;
        font-weight: 800;
        line-height: 1.2;
    }}
    .metric-sub {{
        font-size: 0.82rem;
        margin-top: 0.35rem;
        line-height: 1.25;
        font-weight: 500;
    }}
</style>
""", unsafe_allow_html=True)

# --- Gerçekçi Fizik ve Menzil Modeli ---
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

    # Soğuk havada batarya iç direnç / termal verim kaybı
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

# --- Üst Başlık Kartı ---
st.markdown(f"""
<div class="main-header">
    <div class="car-badge">⚡ {selected_car} • {car['segment']}</div>
    <h1>Lastik Basıncı ve Menzil Simülatörü</h1>
    <p>Net Batarya: <b>{battery_kwh:.1f} kWh</b> &nbsp;•&nbsp; Ağırlık: <b>{mass} kg</b> &nbsp;•&nbsp; Cd: <b>{cd:.3f}</b> &nbsp;•&nbsp; WLTP: <b>{car['wltp_km']} km</b> &nbsp;•&nbsp; Fabrika Basıncı: <b>{ref_pressure:g} {unit}</b></p>
</div>
""", unsafe_allow_html=True)

# --- Gerçekçi Durum Uyarısı ---
if pct_diff <= -15:
    st.error(f"⚠️ Lastik basıncı fabrika ideal değerinin **%{abs(pct_diff):.0f} altında**! Yuvarlanma direnci arttı ve menzil **{abs(range_diff):.0f} km** azaldı.")
elif pct_diff < -3:
    st.warning(f"🟡 Düşük lastik basıncı nedeniyle ideal basınca göre **{abs(range_diff):.0f} km** menzil kaybı oluşuyor.")
elif pct_diff >= 15:
    st.warning(f"⚠️ Lastik basıncı fabrika ideal değerinin **%{pct_diff:.0f} üzerinde**! Aşırı şişik lastik orta sırt aşınması ve zayıf yol tutuşu yaratır (**{range_diff:+.0f} km**).")
else:
    st.success(f"✅ Lastik basıncı fabrika ideal bandında ({current_pressure:g} {unit}). Tahmini menzil: **{range_val:.0f} km**.")

# --- 4 Renkli Metrik Kartı ---
c1, c2, c3, c4 = st.columns(4)
diff_color = "#10b981" if range_diff >= 0 else "#f43f5e"

with c1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">🔋 TAHMİNİ MENZİL</div>
        <div class="metric-value">{range_val:.0f} km</div>
        <div class="metric-sub" style="color:{diff_color};">{range_diff:+.0f} km (ideale göre)</div>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown(f"""
    <div class="metric-card metric-card-2">
        <div class="metric-label">⚡ ENERJİ TÜKETİMİ</div>
        <div class="metric-value">{cons_val:.1f} <span style="font-size:0.9rem;">kWh/100km</span></div>
        <div class="metric-sub" style="color:{text_muted};">Toplam Güç: {total_kw_val:.1f} kW</div>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown(f"""
    <div class="metric-card metric-card-3">
        <div class="metric-label">🛞 YUVARLANMA (C_rr)</div>
        <div class="metric-value">{c_rr_val:.4f}</div>
        <div class="metric-sub" style="color:{text_muted};">{f_rr_val:.0f} N ({p_rr_val:.2f} kW)</div>
    </div>
    """, unsafe_allow_html=True)

with c4:
    rr_share = (p_rr_val / max(p_rr_val + p_aero_val, 0.01)) * 100
    st.markdown(f"""
    <div class="metric-card metric-card-4">
        <div class="metric-label">🌬️ YUVARLANMA PAYI</div>
        <div class="metric-value">%{rr_share:.0f}</div>
        <div class="metric-sub" style="color:{text_muted};">Aero Güç: {p_aero_val:.2f} kW</div>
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
        line=dict(color=accent, width=4),
        fill="tozeroy",
        fillcolor="rgba(56, 189, 248, 0.16)",
        name="Menzil Eğrisi"
    ))
    fig_curve.add_vline(
        x=ref_pressure,
        line_dash="dash",
        line_color="#10b981",
        annotation_text="İdeal Basınç",
        annotation_position="top left"
    )
    fig_curve.add_trace(go.Scatter(
        x=[current_pressure],
        y=[range_val],
        mode="markers+text",
        marker=dict(size=14, color=accent2, line=dict(width=2.5, color="white")),
        text=[f"{range_val:.0f} km"],
        textposition="top center",
        name="Mevcut Durum"
    ))
    fig_curve.update_layout(
        title=f"📈 Lastik Basıncına Göre Menzil Eğrisi ({speed_kmh} km/s)",
        xaxis_title=f"Lastik Basıncı ({unit})",
        yaxis_title="Tahmini Menzil (km)",
        template=plotly_template,
        paper_bgcolor=chart_paper_bg,
        plot_bgcolor="rgba(0,0,0,0)",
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
        title={"text": f"🎯 {selected_car} Menzil", "font": {"size": 16}},
        gauge={
            "axis": {"range": [0, max_gauge]},
            "bar": {"color": accent},
            "steps": [
                {"range": [0, max_gauge * 0.5], "color": "rgba(244, 63, 94, 0.22)"},
                {"range": [max_gauge * 0.5, max_gauge * 0.8], "color": "rgba(245, 158, 11, 0.22)"},
                {"range": [max_gauge * 0.8, max_gauge], "color": "rgba(16, 185, 129, 0.22)"}
            ],
            "threshold": {
                "line": {"color": "#10b981", "width": 4},
                "thickness": 0.75,
                "value": ideal_range_val
            }
        }
    ))
    fig_gauge.update_layout(
        template=plotly_template,
        paper_bgcolor=chart_paper_bg,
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
        hole=0.55,
        marker=dict(colors=[accent, accent2, "#f59e0b", "#f43f5e"])
    )])
    fig_pie.update_layout(
        title="🍩 Enerji Tüketim Dağılımı (kW)",
        template=plotly_template,
        paper_bgcolor=chart_paper_bg,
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
    fig_bar.add_trace(go.Bar(x=[f"{s} km/s" for s in speeds], y=r_ideal_speeds, name="İdeal Basınçta Menzil", marker_color="#10b981"))
    fig_bar.add_trace(go.Bar(x=[f"{s} km/s" for s in speeds], y=r_curr_speeds, name="Seçili Basınçta Menzil", marker_color=accent))
    fig_bar.update_layout(
        title="📊 Hıza Göre İdeal vs. Mevcut Basınç Menzili",
        yaxis_title="Menzil (km)",
        barmode="group",
        template=plotly_template,
        paper_bgcolor=chart_paper_bg,
        plot_bgcolor="rgba(0,0,0,0)",
        height=340,
        margin=dict(l=20, r=20, t=50, b=20)
    )
    st.plotly_chart(fig_bar, use_container_width=True)

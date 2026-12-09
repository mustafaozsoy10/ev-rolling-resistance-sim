import streamlit as st
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(
    page_title="EV Lastik Basıncı & Menzil Simülasyonu",
    page_icon="🛞",
    layout="wide"
)

st.title("🛞 Lastik Basıncına Göre EV Yuvarlanma Direnci ve Menzil Simülasyonu")
st.markdown(
    "Lastik basıncı, araç kütlesi, batarya kapasitesi ve hıza göre **yuvarlanma direncini**, "
    "**enerji tüketimini (kWh/100 km)** ve **tahmini menzili (km)** inceleyebilirsiniz."
)

# --- Kenar Çubuğu Parametreleri ---
st.sidebar.header("⚙️ Araç ve Lastik Parametreleri")

pressure_unit = st.sidebar.radio("Basınç Birimi", ["bar", "PSI"], horizontal=True)

if pressure_unit == "bar":
    ref_pressure = st.sidebar.number_input(
        "Referans / İdeal Basınç (bar)", min_value=1.5, max_value=4.5, value=2.5, step=0.1
    )
    current_pressure = st.sidebar.slider(
        "Mevcut Lastik Basıncı (bar)", min_value=1.2, max_value=4.5, value=2.5, step=0.1
    )
else:
    ref_pressure = st.sidebar.number_input(
        "Referans / İdeal Basınç (PSI)", min_value=22.0, max_value=65.0, value=36.0, step=1.0
    )
    current_pressure = st.sidebar.slider(
        "Mevcut Lastik Basıncı (PSI)", min_value=18.0, max_value=65.0, value=36.0, step=1.0
    )

c_rr_ref = st.sidebar.slider(
    "İdeal Basınçta C_rr Katsayısı",
    min_value=0.005,
    max_value=0.025,
    value=0.010,
    step=0.001,
    format="%.3f"
)
pressure_exp = st.sidebar.slider(
    "Basınç Hassasiyet Üssü (α)",
    min_value=0.4,
    max_value=1.2,
    value=0.8,
    step=0.1,
    help="Basınç değişiminin yuvarlanma direncine etkisini belirler (tipik ~0.7 - 0.9)."
)

mass = st.sidebar.number_input(
    "Araç Kütlesi (kg)", min_value=800, max_value=4500, value=1850, step=50
)
battery_kwh = st.sidebar.number_input(
    "Kullanılabilir Batarya Kapasitesi (kWh)", min_value=20.0, max_value=150.0, value=75.0, step=5.0
)
speed_kmh = st.sidebar.slider(
    "Sabit Seyir Hızı (km/s)", min_value=20, max_value=160, value=90, step=5
)
slope_deg = st.sidebar.slider(
    "Yol Eğimi (derece)", min_value=-10.0, max_value=15.0, value=0.0, step=0.5
)
aux_kw = st.sidebar.slider(
    "Klima / Yardımcı Sistem Gücü (kW)", min_value=0.0, max_value=8.0, value=1.0, step=0.2
)

# --- Fizik ve Menzil Hesaplamaları ---
g = 9.81
theta = np.radians(slope_deg)
speed_ms = speed_kmh / 3.6

# Basınca göre etkin C_rr
effective_c_rr = c_rr_ref * ((ref_pressure / max(current_pressure, 0.1)) ** pressure_exp)

# Yuvarlanma kuvveti (N) ve gücü (kW)
f_rr = effective_c_rr * mass * g * np.cos(theta)
p_rr_kw = (f_rr * speed_ms) / 1000.0

# Toplam güç (yuvarlanma + sabit yardımcı yük; eğim varsa gravite bileşeni)
f_grade = mass * g * np.sin(theta)
p_grade_kw = (f_grade * speed_ms) / 1000.0
total_power_kw = max(p_rr_kw + p_grade_kw + aux_kw, 0.5)

consumption_kwh_per_100km = (total_power_kw / speed_kmh) * 100.0
estimated_range_km = (battery_kwh / consumption_kwh_per_100km) * 100.0

# İdeal basınçtaki menzil farkı
ideal_c_rr = c_rr_ref
ideal_f_rr = ideal_c_rr * mass * g * np.cos(theta)
ideal_power_kw = max(((ideal_f_rr * speed_ms) / 1000.0) + p_grade_kw + aux_kw, 0.5)
ideal_consumption = (ideal_power_kw / speed_kmh) * 100.0
ideal_range_km = (battery_kwh / ideal_consumption) * 100.0
range_diff_km = estimated_range_km - ideal_range_km

# --- Metrik Kartları ---
m1, m2, m3, m4 = st.columns(4)
m1.metric("Tahmini Menzil", f"{estimated_range_km:.0f} km", delta=f"{range_diff_km:+.0f} km (ideale göre)")
m2.metric("Enerji Tüketimi", f"{consumption_kwh_per_100km:.1f} kWh/100km")
m3.metric("Etkin C_rr Katsayısı", f"{effective_c_rr:.4f}")
m4.metric("Yuvarlanma Gücü", f"{p_rr_kw:.2f} kW", delta=f"{f_rr:.0f} N")

# --- Basınca Göre Menzil ve Tüketim Grafiği ---
if pressure_unit == "bar":
    p_min, p_max = 1.4, 4.2
else:
    p_min, p_max = 20.0, 60.0

p_values = np.linspace(p_min, p_max, 100)
c_rr_curve = c_rr_ref * ((ref_pressure / p_values) ** pressure_exp)
f_rr_curve = c_rr_curve * mass * g * np.cos(theta)
p_rr_curve_kw = (f_rr_curve * speed_ms) / 1000.0
total_p_curve_kw = np.maximum(p_rr_curve_kw + p_grade_kw + aux_kw, 0.5)
cons_curve = (total_p_curve_kw / speed_kmh) * 100.0
range_curve_km = (battery_kwh / cons_curve) * 100.0

fig = make_subplots(
    rows=1,
    cols=2,
    subplot_titles=(f"Basınca Göre Tahmini Menzil ({speed_kmh} km/s)", f"Basınca Göre Tüketim (kWh/100 km)")
)

fig.add_trace(
    go.Scatter(x=p_values, y=range_curve_km, mode="lines", name="Tahmini Menzil (km)"),
    row=1, col=1
)
fig.add_trace(
    go.Scatter(
        x=[current_pressure],
        y=[estimated_range_km],
        mode="markers",
        marker=dict(size=11, color="red"),
        name="Mevcut Basınç"
    ),
    row=1, col=1
)

fig.add_trace(
    go.Scatter(x=p_values, y=cons_curve, mode="lines", name="Tüketim (kWh/100km)"),
    row=1, col=2
)
fig.add_trace(
    go.Scatter(
        x=[current_pressure],
        y=[consumption_kwh_per_100km],
        mode="markers",
        marker=dict(size=11, color="red"),
        name="Mevcut Tüketim"
    ),
    row=1, col=2
)

fig.update_xaxes(title_text=f"Lastik Basıncı ({pressure_unit})", row=1, col=1)
fig.update_xaxes(title_text=f"Lastik Basıncı ({pressure_unit})", row=1, col=2)
fig.update_yaxes(title_text="Menzil (km)", row=1, col=1)
fig.update_yaxes(title_text="kWh / 100 km", row=1, col=2)
fig.update_layout(height=420, showlegend=True)

st.plotly_chart(fig, use_container_width=True)

# --- Senaryo Karşılaştırma Tablosu ---
st.subheader("📊 Farklı Lastik Basınçlarında Özet")
if pressure_unit == "bar":
    sample_pressures = [1.8, 2.2, 2.5, 2.8, 3.2]
else:
    sample_pressures = [26.0, 32.0, 36.0, 41.0, 46.0]

rows = []
for p in sample_pressures:
    c_val = c_rr_ref * ((ref_pressure / p) ** pressure_exp)
    f_val = c_val * mass * g * np.cos(theta)
    p_val_kw = max(((f_val * speed_ms) / 1000.0) + p_grade_kw + aux_kw, 0.5)
    cons_val = (p_val_kw / speed_kmh) * 100.0
    rng_val = (battery_kwh / cons_val) * 100.0
    rows.append({
        f"Basınç ({pressure_unit})": p,
        "C_rr": round(float(c_val), 4),
        "Tüketim (kWh/100km)": round(float(cons_val), 1),
        "Tahmini Menzil (km)": round(float(rng_val), 0)
    })

st.dataframe(rows, use_container_width=True)

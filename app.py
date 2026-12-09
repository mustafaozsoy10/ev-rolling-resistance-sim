import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="EV Yuvarlanma Direnci Simülasyonu",
    page_icon="🚗",
    layout="wide"
)

st.title("🚗 Elektrikli Araç Yuvarlanma Direnci Simülasyonu")
st.markdown(
    "Hız, araç kütlesi, yuvarlanma direnci katsayısı ($C_{rr}$) ve yol eğimine göre "
    "**yuvarlanma direnci kuvvetini ($F_{rr}$)** ve **gerekli gücü ($P_{rr}$)** inceleyebilirsiniz."
)

# --- Kenar Çubuğu (Parametreler) ---
st.sidebar.header("⚙️ Simülasyon Parametreleri")

mass = st.sidebar.number_input(
    "Araç Kütlesi (kg)", min_value=500, max_value=5000, value=1800, step=50
)
c_rr = st.sidebar.slider(
    "Yuvarlanma Direnci Katsayısı (C_rr)",
    min_value=0.004,
    max_value=0.030,
    value=0.010,
    step=0.001,
    format="%.3f",
    help="Asfalt/EV lastikleri için genellikle ~0.008 - 0.015 aralığındadır."
)
slope_deg = st.sidebar.slider(
    "Yol Eğimi (derece)", min_value=-10.0, max_value=15.0, value=0.0, step=0.5
)
max_speed_kmh = st.sidebar.slider(
    "Maksimum Hız (km/s)", min_value=30, max_value=220, value=130, step=10
)
selected_speed_kmh = st.sidebar.slider(
    "İncelenecek Sabit Hız (km/s)",
    min_value=1,
    max_value=max_speed_kmh,
    value=min(100, max_speed_kmh),
    step=1
)

g = 9.81  # Yerçekimi ivmesi (m/s^2)
theta = np.radians(slope_deg)

# --- Anlık Değer Hesaplama ---
v_selected_ms = selected_speed_kmh / 3.6
f_rr_selected = c_rr * mass * g * np.cos(theta)  # N
p_rr_selected_kw = (f_rr_selected * v_selected_ms) / 1000.0  # kW
energy_per_100km_kwh = (p_rr_selected_kw / max(selected_speed_kmh, 1e-6)) * 100.0  # kWh / 100 km

col1, col2, col3 = st.columns(3)
col1.metric("Yuvarlanma Direnci Kuvveti (F_rr)", f"{f_rr_selected:.1f} N")
col2.metric("Gerekli Güç (P_rr)", f"{p_rr_selected_kw:.2f} kW")
col3.metric("100 km'de Enerji Tüketimi", f"{energy_per_100km_kwh:.2f} kWh/100km")

# --- Hız Aralığı İçin Grafik ---
speeds_kmh = np.linspace(0, max_speed_kmh, 200)
speeds_ms = speeds_kmh / 3.6

f_rr_curve = np.full_like(speeds_kmh, f_rr_selected)
p_rr_curve_kw = (f_rr_selected * speeds_ms) / 1000.0

st.subheader("📈 Hıza Göre Güç ve Kuvvet Grafiği")

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.5))

# 1. Grafik: Güç (kW) vs Hız (km/s)
ax1.plot(speeds_kmh, p_rr_curve_kw, linewidth=2, label="Gerekli Güç (kW)")
ax1.scatter([selected_speed_kmh], [p_rr_selected_kw], zorder=5, label=f"{selected_speed_kmh} km/s")
ax1.set_title("Hıza Göre Yuvarlanma Gücü")
ax1.set_xlabel("Hız (km/s)")
ax1.set_ylabel("Güç (kW)")
ax1.grid(True, linestyle="--", alpha=0.5)
ax1.legend()

# 2. Grafik: Kuvvet (N) vs Hız (km/s)
ax2.plot(speeds_kmh, f_rr_curve, linewidth=2, label="Yuvarlanma Kuvveti (N)")
ax2.scatter([selected_speed_kmh], [f_rr_selected], zorder=5, label=f"{selected_speed_kmh} km/s")
ax2.set_title("Hıza Göre Yuvarlanma Direnci Kuvveti")
ax2.set_xlabel("Hız (km/s)")
ax2.set_ylabel("Kuvvet (N)")
ax2.grid(True, linestyle="--", alpha=0.5)
ax2.legend()

plt.tight_layout()
st.pyplot(fig)

# --- Özet Tablo ---
with st.expander("📋 Örnek Hız Değerleri Tablosu"):
    sample_speeds = np.array([30, 50, 70, 90, 110, 130])
    sample_speeds = sample_speeds[sample_speeds <= max_speed_kmh]
    df = pd.DataFrame({
        "Hız (km/s)": sample_speeds,
        "Kuvvet (N)": np.round(np.full_like(sample_speeds, f_rr_selected, dtype=float), 1),
        "Güç (kW)": np.round((f_rr_selected * (sample_speeds / 3.6)) / 1000.0, 2),
        "Tüketim (kWh/100km)": np.round(
            ((f_rr_selected * (sample_speeds / 3.6)) / 1000.0 / np.maximum(sample_speeds, 1)) * 100.0, 2
        )
    })
    st.dataframe(df, use_container_width=True)

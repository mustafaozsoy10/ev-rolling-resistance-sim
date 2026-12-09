import streamlit as st
import numpy as np
import plotly.graph_objects as go

st.set_page_config(
    page_title="EV Analiz ve Telemetri Platformu",
    page_icon="■",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Araç & Paket Veritabanı ---
EV_PROFILES = {
    "Togg T10F": {
        "segment": "C-Fastback • RWD / AWD",
        "ref_bar": 2.5,
        "ref_psi": 36.0,
        "c_rr_ref": 0.0095,
        "tire": "235/45 R19",
        "variants": {
            "Standart Menzil": {
                "mass": 1930,
                "battery": 52.4,
                "cd": 0.24,
                "area": 2.38,
                "wltp_km": 350,
                "dc_kw": 150.0,
                "ac_kw": 11.0,
                "charge_20_80_min": 28,
                "bat_model": {
                    "pack_name": "Siro / Farasis 52.4 kWh Standart Batarya Paketi",
                    "chemistry": "NMC (Nikel Manganez Kobalt)",
                    "architecture": "400 V",
                    "nominal_v": "360–400 V",
                    "form_factor": "Pouch (Kese Tipi)",
                    "topology": "6 Modül • Sıvı Soğutmalı Zemin Paketi",
                    "rows": 2,
                    "cols": 3,
                    "dc_max": "150 kW DC (%20-80 ~28 dk)",
                    "note": "52.4 kWh standart batarya ve 0.24 Cd fastback gövde ile dengeli menzil ve daha düşük kütle sunar."
                }
            },
            "Long Range": {
                "mass": 2090,
                "battery": 88.5,
                "cd": 0.24,
                "area": 2.38,
                "wltp_km": 623,
                "dc_kw": 180.0,
                "ac_kw": 11.0,
                "charge_20_80_min": 27,
                "bat_model": {
                    "pack_name": "Siro / Farasis 88.5 kWh Uzun Menzil Batarya Paketi",
                    "chemistry": "NMC (Nikel Manganez Kobalt)",
                    "architecture": "400 V",
                    "nominal_v": "360–400 V",
                    "form_factor": "Pouch (Kese Tipi)",
                    "topology": "8 Modül • Sıvı Soğutmalı Zemin Paketi",
                    "rows": 2,
                    "cols": 4,
                    "dc_max": "180 kW DC (%20-80 ~27 dk)",
                    "note": "0.24 Cd fastback gövde ve 88.5 kWh Siro batarya ile 623 km'ye kadar WLTP menzil sunar."
                }
            },
            "4More (AWD Long Range)": {
                "mass": 2219,
                "battery": 88.5,
                "cd": 0.24,
                "area": 2.38,
                "wltp_km": 523,
                "dc_kw": 180.0,
                "ac_kw": 11.0,
                "charge_20_80_min": 28,
                "bat_model": {
                    "pack_name": "Siro / Farasis 88.5 kWh Çift Motor Paketi",
                    "chemistry": "NMC (Nikel Manganez Kobalt)",
                    "architecture": "400 V",
                    "nominal_v": "360–400 V",
                    "form_factor": "Pouch (Kese Tipi)",
                    "topology": "8 Modül • Yüksek Deşarj Kapasiteli Paket",
                    "rows": 2,
                    "cols": 4,
                    "dc_max": "180 kW DC (%20-80 ~28 dk)",
                    "note": "320 kW (435 bg) ve 700 Nm tork üreten çift motorlu 4More versiyon; 0-100 km/s 4.1 sn."
                }
            }
        }
    },
    "Togg T10X": {
        "segment": "C-SUV • RWD",
        "ref_bar": 2.5,
        "ref_psi": 36.0,
        "c_rr_ref": 0.0105,
        "tire": "235/50 R19",
        "variants": {
            "Standart Menzil": {
                "mass": 1950,
                "battery": 52.4,
                "cd": 0.29,
                "area": 2.55,
                "wltp_km": 314,
                "dc_kw": 150.0,
                "ac_kw": 11.0,
                "charge_20_80_min": 28,
                "bat_model": {
                    "pack_name": "Siro / Farasis 52.4 kWh Standart Batarya Paketi",
                    "chemistry": "NMC (Nikel Manganez Kobalt)",
                    "architecture": "400 V",
                    "nominal_v": "360–400 V",
                    "form_factor": "Pouch (Kese Tipi)",
                    "topology": "6 Modül • Sıvı Soğutmalı Taban Plakası",
                    "rows": 2,
                    "cols": 3,
                    "dc_max": "150 kW DC (%20-80 ~28 dk)",
                    "note": "52.4 kWh batarya ile 314 km WLTP menzil sunar; şehir içi ve günlük kullanım odaklı pakettir."
                }
            },
            "Long Range": {
                "mass": 2126,
                "battery": 88.5,
                "cd": 0.29,
                "area": 2.55,
                "wltp_km": 523,
                "dc_kw": 180.0,
                "ac_kw": 11.0,
                "charge_20_80_min": 28,
                "bat_model": {
                    "pack_name": "Siro / Farasis 88.5 kWh Uzun Menzil Batarya Paketi",
                    "chemistry": "NMC (Nikel Manganez Kobalt)",
                    "architecture": "400 V",
                    "nominal_v": "360–400 V",
                    "form_factor": "Pouch (Kese Tipi)",
                    "topology": "8 Modül • Sıvı Soğutmalı Taban Plakası",
                    "rows": 2,
                    "cols": 4,
                    "dc_max": "180 kW DC (%20-80 ~28 dk)",
                    "note": "88.5 kWh batarya ile 523 km WLTP menzil sağlar; uzun yol ve yüksek enerji kapasitesi sunar."
                }
            }
        }
    },
    "Tesla Model Y": {
        "segment": "C-SUV • RWD / AWD",
        "ref_bar": 2.9,
        "ref_psi": 42.0,
        "c_rr_ref": 0.0088,
        "tire": "255/45 R19",
        "variants": {
            "Standart Menzil": {
                "mass": 1909,
                "battery": 60.0,
                "cd": 0.22,
                "area": 2.46,
                "wltp_km": 455,
                "dc_kw": 170.0,
                "ac_kw": 11.0,
                "charge_20_80_min": 25,
                "bat_model": {
                    "pack_name": "Tesla Standart Menzil LFP Paket (60 kWh Net)",
                    "chemistry": "LFP (Lityum Demir Fosfat)",
                    "architecture": "400 V",
                    "nominal_v": "345–360 V",
                    "form_factor": "Prizmatik LFP Hücreler",
                    "topology": "Yapısal / Modüler Zemin Paketi",
                    "rows": 1,
                    "cols": 4,
                    "dc_max": "170 kW DC (Supercharger)",
                    "note": "Standart menzil versiyonunda daha hafif gövde ve LFP kimyası yer alır."
                }
            },
            "Long Range": {
                "mass": 1997,
                "battery": 75.0,
                "cd": 0.22,
                "area": 2.46,
                "wltp_km": 542,
                "dc_kw": 250.0,
                "ac_kw": 11.0,
                "charge_20_80_min": 24,
                "bat_model": {
                    "pack_name": "Tesla Long Range Paket (75 kWh Net)",
                    "chemistry": "NMC Lityum-İyon",
                    "architecture": "400 V",
                    "nominal_v": "355–400 V",
                    "form_factor": "Silindirik Hücreler",
                    "topology": "4 Modül • Isı Pompalı Sıvı Soğutma",
                    "rows": 1,
                    "cols": 4,
                    "dc_max": "250 kW DC (Supercharger)",
                    "note": "0.22 Cd gövde yapısı ve 75 kWh Long Range batarya ile daha yüksek menzil ve şarj gücü sunar."
                }
            }
        }
    },
    "Tesla Model 3": {
        "segment": "D-Sedan • RWD / AWD",
        "ref_bar": 2.9,
        "ref_psi": 42.0,
        "c_rr_ref": 0.0085,
        "tire": "235/45 R18",
        "variants": {
            "Standart Menzil": {
                "mass": 1765,
                "battery": 57.5,
                "cd": 0.219,
                "area": 2.22,
                "wltp_km": 513,
                "dc_kw": 170.0,
                "ac_kw": 11.0,
                "charge_20_80_min": 24,
                "bat_model": {
                    "pack_name": "Tesla Standart Menzil LFP Paket (57.5 kWh Net)",
                    "chemistry": "LFP (Lityum Demir Fosfat)",
                    "architecture": "400 V",
                    "nominal_v": "345 V",
                    "form_factor": "Prizmatik LFP Hücreler",
                    "topology": "Tek Sıra Zemin Paketi",
                    "rows": 1,
                    "cols": 4,
                    "dc_max": "170 kW DC (Supercharger)",
                    "note": "Standart menzil versiyon; düşük kütle ve 0.219 Cd aerodinami ile yüksek verimlilik sunar."
                }
            },
            "Long Range": {
                "mass": 1828,
                "battery": 75.0,
                "cd": 0.219,
                "area": 2.22,
                "wltp_km": 629,
                "dc_kw": 250.0,
                "ac_kw": 11.0,
                "charge_20_80_min": 23,
                "bat_model": {
                    "pack_name": "Tesla 2170 Silindirik Long Range Paket (75 kWh Net)",
                    "chemistry": "NMC / NCA Yüksek Nikel",
                    "architecture": "400 V",
                    "nominal_v": "357 V",
                    "form_factor": "Silindirik 21700 (4.416 Hücre)",
                    "topology": "4 Uzun Modül • 96s46p Dizilim",
                    "rows": 1,
                    "cols": 4,
                    "dc_max": "250 kW DC (Supercharger V3/V4)",
                    "note": "4 adet tam boy modül içinde 96 seri × 46 paralel silindirik hücre ile 629 km WLTP menzil sağlar."
                }
            }
        }
    },
    "Tesla Model S": {
        "segment": "E-Sedan • AWD / Tri-Motor",
        "ref_bar": 2.9,
        "ref_psi": 42.0,
        "c_rr_ref": 0.0092,
        "tire": "265/35 R21 • Ön: 255/35 R21",
        "variants": {
            "Standart Menzil": {
                "mass": 2069,
                "battery": 75.0,
                "cd": 0.208,
                "area": 2.34,
                "wltp_km": 510,
                "dc_kw": 200.0,
                "ac_kw": 16.5,
                "charge_20_80_min": 26,
                "bat_model": {
                    "pack_name": "Tesla 75 kWh Sınıfı Standart Paket",
                    "chemistry": "NMC Lityum-İyon",
                    "architecture": "400 V Sınıfı",
                    "nominal_v": "350–400 V",
                    "form_factor": "Silindirik Hücreler",
                    "topology": "4 Modül • Sıvı Soğutmalı Paket",
                    "rows": 1,
                    "cols": 4,
                    "dc_max": "200 kW DC (Supercharger)",
                    "note": "Daha düşük batarya kütlesi ve 0.208 Cd aerodinamik yapı ile dengeli uzun yol performansı sunar."
                }
            },
            "Long Range (Plaid)": {
                "mass": 2197,
                "battery": 95.0,
                "cd": 0.208,
                "area": 2.34,
                "wltp_km": 611,
                "dc_kw": 250.0,
                "ac_kw": 16.5,
                "charge_20_80_min": 28,
                "bat_model": {
                    "pack_name": "Tesla Yüksek Güçlü 100 kWh (95 kWh Net) Paket",
                    "chemistry": "NCA / NMC Yüksek Deşarj",
                    "architecture": "400 V Sınıfı",
                    "nominal_v": "350–400 V",
                    "form_factor": "Silindirik Hücreler",
                    "topology": "5 Modül • Üç Motorlu Aktarma Uyumu",
                    "rows": 1,
                    "cols": 5,
                    "dc_max": "250 kW DC (Supercharger)",
                    "note": "0.208 Cd sürtünme katsayısı ve 95 kWh net kapasite ile yüksek hızda kararlı aerodinamik verim sunar."
                }
            }
        }
    },
    "Opel Corsa Electric": {
        "segment": "B-Hatchback • FWD",
        "ref_bar": 2.5,
        "ref_psi": 36.0,
        "c_rr_ref": 0.0102,
        "tire": "195/55 R16 • Tam yük arka: 3.1 bar / 45 PSI",
        "variants": {
            "Standart Menzil (50 kWh)": {
                "mass": 1530,
                "battery": 46.3,
                "cd": 0.29,
                "area": 2.13,
                "wltp_km": 337,
                "dc_kw": 100.0,
                "ac_kw": 7.4,
                "charge_20_80_min": 27,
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
            "Long Range (54 kWh)": {
                "mass": 1545,
                "battery": 50.8,
                "cd": 0.285,
                "area": 2.13,
                "wltp_km": 405,
                "dc_kw": 100.0,
                "ac_kw": 11.0,
                "charge_20_80_min": 26,
                "bat_model": {
                    "pack_name": "Stellantis Yeni Nesil 54 kWh (Brüt) / 50.8 kWh (Net)",
                    "chemistry": "NCM 811 Yüksek Yoğunluk",
                    "architecture": "400 V",
                    "nominal_v": "400 V",
                    "form_factor": "Prizmatik Hücreler",
                    "topology": "17 Modül • Yüksek Verimli Paket",
                    "rows": 3,
                    "cols": 6,
                    "dc_max": "100 kW DC (%20-80 ~25 dk)",
                    "note": "Güncellenmiş batarya kimyası ve daha verimli güç aktarımı ile 405 km WLTP menzile ulaşır."
                }
            }
        }
    },
    "Hyundai Ioniq 5": {
        "segment": "C-Crossover • RWD / AWD",
        "ref_bar": 2.5,
        "ref_psi": 36.0,
        "c_rr_ref": 0.0095,
        "tire": "235/55 R19",
        "variants": {
            "Standart Menzil": {
                "mass": 1885,
                "battery": 58.0,
                "cd": 0.288,
                "area": 2.58,
                "wltp_km": 384,
                "dc_kw": 175.0,
                "ac_kw": 11.0,
                "charge_20_80_min": 18,
                "bat_model": {
                    "pack_name": "Hyundai E-GMP Standart Paket (58 kWh Net)",
                    "chemistry": "NCM (SK On / LGES)",
                    "architecture": "800 V",
                    "nominal_v": "523 V",
                    "form_factor": "Pouch (288 Hücre)",
                    "topology": "24 Modül • 800V Mimari",
                    "rows": 3,
                    "cols": 8,
                    "dc_max": "175 kW DC (%10-80 ~18 dk)",
                    "note": "Daha hafif batarya kütlesi ile şehir içi çeviklik ve 800V hızlı şarj avantajı sunar."
                }
            },
            "Long Range": {
                "mass": 1990,
                "battery": 77.4,
                "cd": 0.288,
                "area": 2.58,
                "wltp_km": 507,
                "dc_kw": 233.0,
                "ac_kw": 11.0,
                "charge_20_80_min": 18,
                "bat_model": {
                    "pack_name": "Hyundai E-GMP 800V Long Range Paket (77.4 kWh Net)",
                    "chemistry": "NCM (SK On / LGES)",
                    "architecture": "800 V",
                    "nominal_v": "697 V",
                    "form_factor": "Pouch (384 Hücre)",
                    "topology": "32 Modül (192s2p Dizilim)",
                    "rows": 4,
                    "cols": 8,
                    "dc_max": "233 kW DC (%10-80 ~18 dk)",
                    "note": "697V yüksek gerilim ve 77.4 kWh kapasite ile uzun yol menzili ve V2L güç çıkışı sağlar."
                }
            }
        }
    },
    "BYD Seal": {
        "segment": "D-Sedan • RWD / AWD",
        "ref_bar": 2.7,
        "ref_psi": 39.0,
        "c_rr_ref": 0.0090,
        "tire": "235/45 R19",
        "variants": {
            "Standart Menzil (Design RWD)": {
                "mass": 1970,
                "battery": 61.4,
                "cd": 0.219,
                "area": 2.28,
                "wltp_km": 460,
                "dc_kw": 110.0,
                "ac_kw": 11.0,
                "charge_20_80_min": 27,
                "bat_model": {
                    "pack_name": "BYD Blade CTB 61.4 kWh Standart Paket",
                    "chemistry": "LFP (Lityum Demir Fosfat)",
                    "architecture": "400 V Sınıfı",
                    "nominal_v": "409.6 V",
                    "form_factor": "Uzun Prizmatik Blade",
                    "topology": "CTB Şasi Entegre Blade Paket",
                    "rows": 1,
                    "cols": 10,
                    "dc_max": "110 kW DC (%30-80 ~26 dk)",
                    "note": "Daha hafif RWD gövde ve Blade LFP batarya ile %100 şarj uyumlu, verimli sürüş sunar."
                }
            },
            "Long Range (Excellence AWD)": {
                "mass": 2185,
                "battery": 82.5,
                "cd": 0.219,
                "area": 2.28,
                "wltp_km": 520,
                "dc_kw": 150.0,
                "ac_kw": 11.0,
                "charge_20_80_min": 28,
                "bat_model": {
                    "pack_name": "BYD Blade CTB 82.5 kWh Yüksek Kapasite Paketi",
                    "chemistry": "LFP (Lityum Demir Fosfat)",
                    "architecture": "800 V Sınıfı",
                    "nominal_v": "550.4 V",
                    "form_factor": "Uzun Prizmatik Blade (172 Hücre)",
                    "topology": "Modülsüz CTB • 172s1p Tek Sıra",
                    "rows": 1,
                    "cols": 12,
                    "dc_max": "150 kW DC (%30-80 ~26 dk)",
                    "note": "82.5 kWh Blade batarya ve çift motorlu AWD çekiş ile 520 km WLTP karma menzil sunar."
                }
            }
        }
    },
    "Porsche Taycan": {
        "segment": "Sport Sedan • RWD / AWD",
        "ref_bar": 2.7,
        "ref_psi": 39.0,
        "c_rr_ref": 0.0100,
        "tire": "245/45 R20",
        "variants": {
            "Standart Menzil": {
                "mass": 2130,
                "battery": 71.0,
                "cd": 0.22,
                "area": 2.33,
                "wltp_km": 431,
                "dc_kw": 225.0,
                "ac_kw": 11.0,
                "charge_20_80_min": 21,
                "bat_model": {
                    "pack_name": "Porsche J1 Performance Battery (79.2 kWh Brüt / ~71 kWh Net)",
                    "chemistry": "NMC",
                    "architecture": "800 V",
                    "nominal_v": "725 V",
                    "form_factor": "Pouch Hücreler",
                    "topology": "28 Modül • 800V Mimari",
                    "rows": 3,
                    "cols": 10,
                    "dc_max": "225 kW DC (%5-80 ~22 dk)",
                    "note": "Daha hafif batarya paketi sayesinde viraj tepkileri daha çevik olan standart menzil versiyon."
                }
            },
            "Long Range (Performance Plus)": {
                "mass": 2220,
                "battery": 83.7,
                "cd": 0.22,
                "area": 2.33,
                "wltp_km": 503,
                "dc_kw": 270.0,
                "ac_kw": 11.0,
                "charge_20_80_min": 22,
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
            }
        }
    },
    "Kia EV6": {
        "segment": "C-Crossover • RWD / AWD",
        "ref_bar": 2.5,
        "ref_psi": 36.0,
        "c_rr_ref": 0.0095,
        "tire": "235/55 R19",
        "variants": {
            "Standart Menzil": {
                "mass": 1845,
                "battery": 58.0,
                "cd": 0.28,
                "area": 2.54,
                "wltp_km": 394,
                "dc_kw": 175.0,
                "ac_kw": 11.0,
                "charge_20_80_min": 18,
                "bat_model": {
                    "pack_name": "Kia E-GMP Standart Paket (58 kWh Net)",
                    "chemistry": "NCM (Nikel Kobalt Manganez)",
                    "architecture": "800 V",
                    "nominal_v": "523 V",
                    "form_factor": "Pouch (288 Hücre)",
                    "topology": "24 Modül • 800V Mimari",
                    "rows": 3,
                    "cols": 8,
                    "dc_max": "175 kW DC (%10-80 ~18 dk)",
                    "note": "Standart menzil 58 kWh paket; düşük kütle ve 800V hızlı şarj altyapısı sunar."
                }
            },
            "Long Range": {
                "mass": 1985,
                "battery": 77.4,
                "cd": 0.28,
                "area": 2.54,
                "wltp_km": 528,
                "dc_kw": 233.0,
                "ac_kw": 11.0,
                "charge_20_80_min": 18,
                "bat_model": {
                    "pack_name": "Kia E-GMP 800V Long Range Paket (77.4 kWh Net)",
                    "chemistry": "NCM (Nikel Kobalt Manganez)",
                    "architecture": "800 V",
                    "nominal_v": "697 V",
                    "form_factor": "Pouch (384 Hücre)",
                    "topology": "32 Modül (192s2p Dizilim)",
                    "rows": 4,
                    "cols": 8,
                    "dc_max": "233 kW DC (%10-80 ~18 dk)",
                    "note": "Ön koşullandırmalı 697V Long Range paket; 32 modül ve 384 kese hücre ile yüksek menzil sunar."
                }
            }
        }
    },
    "Volvo EX30": {
        "segment": "B-SUV • RWD / AWD",
        "ref_bar": 2.6,
        "ref_psi": 38.0,
        "c_rr_ref": 0.0098,
        "tire": "225/55 R18",
        "variants": {
            "Standart Menzil (LFP)": {
                "mass": 1795,
                "battery": 49.0,
                "cd": 0.28,
                "area": 2.42,
                "wltp_km": 337,
                "dc_kw": 134.0,
                "ac_kw": 11.0,
                "charge_20_80_min": 25,
                "bat_model": {
                    "pack_name": "Geely SEA2 Standart Menzil 51 kWh (Brüt) / 49 kWh (Net)",
                    "chemistry": "LFP (Lityum Demir Fosfat)",
                    "architecture": "400 V",
                    "nominal_v": "400 V",
                    "form_factor": "Prizmatik LFP Hücreler",
                    "topology": "SEA2 Standart Zemin Paketi",
                    "rows": 2,
                    "cols": 5,
                    "dc_max": "134 kW DC (%10-80 ~26 dk)",
                    "note": "Şehir içi kullanım ve günlük şarj rutinleri için uygun LFP standart paket."
                }
            },
            "Long Range (Extended)": {
                "mass": 1830,
                "battery": 64.0,
                "cd": 0.28,
                "area": 2.42,
                "wltp_km": 476,
                "dc_kw": 153.0,
                "ac_kw": 11.0,
                "charge_20_80_min": 27,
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
            }
        }
    },
    "Renault Megane E-Tech": {
        "segment": "C-Hatchback • FWD",
        "ref_bar": 2.4,
        "ref_psi": 35.0,
        "c_rr_ref": 0.0098,
        "tire": "195/60 R18",
        "variants": {
            "Standart Menzil (EV40)": {
                "mass": 1588,
                "battery": 40.0,
                "cd": 0.29,
                "area": 2.31,
                "wltp_km": 300,
                "dc_kw": 85.0,
                "ac_kw": 7.4,
                "charge_20_80_min": 29,
                "bat_model": {
                    "pack_name": "AmpR Medium EV40 (40 kWh Net)",
                    "chemistry": "NMC (LG Energy Solution)",
                    "architecture": "400 V",
                    "nominal_v": "352 V",
                    "form_factor": "Pouch Hücreler",
                    "topology": "8 Modül • İnce Zemin Paketi",
                    "rows": 2,
                    "cols": 4,
                    "dc_max": "85 kW DC (%15-80 ~35 dk)",
                    "note": "Düşük ağırlık ve kompakt batarya ile şehir içi pratik sürüş odaklı EV40 paketi."
                }
            },
            "Long Range (EV60)": {
                "mass": 1636,
                "battery": 60.0,
                "cd": 0.29,
                "area": 2.31,
                "wltp_km": 450,
                "dc_kw": 130.0,
                "ac_kw": 11.0,
                "charge_20_80_min": 31,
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
            }
        }
    },
    "Özel Araç (Manuel Ayar)": {
        "segment": "Özel Konfigürasyon",
        "ref_bar": 2.5,
        "ref_psi": 36.0,
        "c_rr_ref": 0.0100,
        "tire": "Standart EV Lastiği",
        "variants": {
            "Standart Menzil": {
                "mass": 1820,
                "battery": 60.0,
                "cd": 0.26,
                "area": 2.40,
                "wltp_km": 400,
                "dc_kw": 150.0,
                "ac_kw": 11.0,
                "charge_20_80_min": 27,
                "bat_model": {
                    "pack_name": "Kullanıcı Tanımlı Standart Paket",
                    "chemistry": "NMC / LFP Seçilebilir Mimari",
                    "architecture": "400 V / 800 V",
                    "nominal_v": "400 V",
                    "form_factor": "Modüler Paket",
                    "topology": "8 Modül • Sıvı Soğutmalı",
                    "rows": 2,
                    "cols": 4,
                    "dc_max": "150 kW DC",
                    "note": "Sol menüdeki Teknik Spesifikasyonlar bölümünden değerleri özelleştirebilirsin."
                }
            },
            "Long Range": {
                "mass": 1950,
                "battery": 80.0,
                "cd": 0.25,
                "area": 2.40,
                "wltp_km": 540,
                "dc_kw": 220.0,
                "ac_kw": 11.0,
                "charge_20_80_min": 25,
                "bat_model": {
                    "pack_name": "Kullanıcı Tanımlı Long Range Paket",
                    "chemistry": "NMC / LFP Seçilebilir Mimari",
                    "architecture": "400 V / 800 V",
                    "nominal_v": "400 V / 800 V",
                    "form_factor": "Modüler Paket",
                    "topology": "10 Modül • Sıvı Soğutmalı",
                    "rows": 2,
                    "cols": 5,
                    "dc_max": "220 kW DC",
                    "note": "Sol menüdeki Teknik Spesifikasyonlar bölümünden net batarya kapasitesini özelleştirebilirsin."
                }
            }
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

def estimate_charge_times(bat_kwh, dc_max_kw, min_20_80, temp_celsius):
    cold_factor = 1.0 + max(15.0 - temp_celsius, 0.0) * 0.015
    eff_kw = max(float(dc_max_kw), 10.0)
    t_20_80 = min_20_80 * cold_factor
    avg_dc_kw = max(eff_kw * 0.58, 15.0)
    t_full = ((bat_kwh * 0.90) / avg_dc_kw) * 60.0 * cold_factor
    return int(round(t_20_80)), int(round(t_full)), eff_kw

def build_charge_curve(bat_kwh, dc_max_kw, temp_celsius):
    soc = np.linspace(0.0, 100.0, 101)
    cold_scale = np.clip(1.0 - max(15.0 - temp_celsius, 0.0) * 0.012, 0.65, 1.0)
    peak_kw = max(float(dc_max_kw), 10.0) * cold_scale
    taper = np.where(
        soc <= 55.0,
        1.0,
        np.where(
            soc <= 80.0,
            1.0 - ((soc - 55.0) / 25.0) * 0.48,
            0.52 - ((soc - 80.0) / 20.0) * 0.37
        )
    )
    kw_curve = np.maximum(peak_kw * taper, 8.0)

    dsoc = np.diff(soc) / 100.0
    kwh_steps = dsoc * bat_kwh
    avg_kw_steps = 0.5 * (kw_curve[:-1] + kw_curve[1:])
    dt_mins = (kwh_steps / np.maximum(avg_kw_steps, 1.0)) * 60.0
    elapsed_mins = np.concatenate([[0.0], np.cumsum(dt_mins)])
    return soc, kw_curve, elapsed_mins

def format_mins(mins):
    mins = int(round(mins))
    if mins < 60:
        return f"{mins} dk"
    saat = mins // 60
    dk = mins % 60
    return f"{saat} sa {dk} dk" if dk > 0 else f"{saat} sa"

# --- Sabit İki Renkli Palet: Soğuk Mavi & Kırmızı ---
bg_main = "#0b0e13"
bg_sidebar = "#0f131a"
bg_card = "#131822"
bg_elev = "#19202d"
line_col = "#252e3f"
fg_main = "#f1f5f9"
fg_sub = "#94a3b8"
grid_col = "#1e2636"
tpl = "plotly_dark"

col_primary = "#38bdf8"     # Soğuk mavi
col_secondary = "#ef4444"   # Kırmızı

fill_primary = "rgba(56, 189, 248, 0.12)"
band_rgba = "rgba(148, 163, 184, 0.10)"

pos_col = "#38bdf8"
neg_col = "#ef4444"
warn_col = "#ef4444"
warn_box_bg = "rgba(239, 68, 68, 0.06)"
crit_box_bg = "rgba(239, 68, 68, 0.09)"

# --- Kenar Çubuğu ---
st.sidebar.markdown("## Parametreler")
st.sidebar.caption("Sürüş, basınç ve enerji tarifesi girdileri.")
st.sidebar.divider()

unit = st.sidebar.radio("Basınç Birimi", ["PSI", "bar"], horizontal=True)

if "selected_car" not in st.session_state:
    st.session_state["selected_car"] = list(EV_PROFILES.keys())[0]

selected_car = st.session_state["selected_car"]
car = EV_PROFILES[selected_car]
variant_names = list(car["variants"].keys())
default_var = "Long Range" if "Long Range" in variant_names else variant_names[0]
var_state_key = f"var_{selected_car}"
if var_state_key not in st.session_state or st.session_state[var_state_key] not in variant_names:
    st.session_state[var_state_key] = default_var
var_data = car["variants"][st.session_state[var_state_key]]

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
tariff_mode = st.sidebar.selectbox(
    "Elektrik Tarifesi",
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
        mass = st.number_input("Kütle (kg)", min_value=1000, max_value=3500, value=int(var_data["mass"]), step=25)
        battery_kwh = st.number_input("Net Batarya (kWh)", min_value=20.0, max_value=140.0, value=float(var_data["battery"]), step=1.0)
        cd = st.number_input("Cd", min_value=0.18, max_value=0.45, value=float(var_data["cd"]), step=0.005, format="%.3f")
        frontal_area = st.number_input("Ön Alan (m²)", min_value=1.80, max_value=3.50, value=float(var_data["area"]), step=0.05)
        c_rr_ref = st.number_input("Referans C_rr", min_value=0.006, max_value=0.018, value=float(car["c_rr_ref"]), step=0.0005, format="%.4f")
    else:
        mass = int(var_data["mass"])
        battery_kwh = float(var_data["battery"])
        cd = float(var_data["cd"])
        frontal_area = float(var_data["area"])
        c_rr_ref = float(car["c_rr_ref"])
        st.markdown(
            f"- **Paket:** `{st.session_state[var_state_key]}`\n"
            f"- **Kütle:** `{mass} kg`\n"
            f"- **Net Batarya:** `{battery_kwh:.1f} kWh`\n"
            f"- **Cd / Ön Alan:** `{cd:.3f}` / `{frontal_area:.2f} m²`\n"
            f"- **İdeal C_rr:** `{c_rr_ref:.4f}`\n"
            f"- **WLTP:** `{var_data['wltp_km']} km`"
        )
    drivetrain_eff = 0.89

# --- Fizik ve Batarya Simülasyonu ---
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

# --- Üst Araç & Paket Seçim Şeridi ---
h_col1, h_col2, h_col3 = st.columns([1.8, 1.1, 1.1], vertical_alignment="bottom")
with h_col1:
    chosen = st.selectbox(
        "Araç Modeli",
        list(EV_PROFILES.keys()),
        key="selected_car"
    )
car = EV_PROFILES[chosen]
variant_names = list(car["variants"].keys())
default_var = "Long Range" if "Long Range" in variant_names else variant_names[0]
var_state_key = f"var_{chosen}"
if var_state_key not in st.session_state or st.session_state[var_state_key] not in variant_names:
    st.session_state[var_state_key] = default_var

with h_col2:
    chosen_variant = st.selectbox(
        "Menzil / Batarya Paketi",
        variant_names,
        key=var_state_key
    )

var_data = car["variants"][chosen_variant]
bat = var_data["bat_model"]

if not is_custom:
    mass = int(var_data["mass"])
    battery_kwh = float(var_data["battery"])
    cd = float(var_data["cd"])
    frontal_area = float(var_data["area"])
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

t20_80_curr, t_full_curr, eff_charger_curr = estimate_charge_times(
    battery_kwh, float(var_data["dc_kw"]),
    int(var_data["charge_20_80_min"]), temp_c
)

diff_p_km = range_km - ideal_p_km
diff_p_pct = (diff_p_km / max(ideal_p_km, 1.0)) * 100.0
diff_base_km = range_km - base_km
diff_base_pct = (diff_base_km / max(base_km, 1.0)) * 100.0
p_diff_pct = ((current_pressure - ref_pressure) / ref_pressure) * 100.0

if abs(p_diff_pct) <= 3.0:
    status_label = "Referans Aralıkta"
    status_col = col_primary
elif p_diff_pct < -3.0:
    status_label = f"Düşük Basınç ({p_diff_pct:+.1f}%)"
    status_col = col_secondary
else:
    status_label = f"Yüksek Basınç ({p_diff_pct:+.1f}%)"
    status_col = col_secondary

with h_col3:
    st.markdown(f"""
    <div style="text-align:right;padding-bottom:0.4rem;">
        <span style="display:inline-block;padding:0.28rem 0.78rem;border-radius:999px;
        border:1px solid {line_col};color:{fg_sub};background:{bg_card};
        font-size:0.75rem;font-weight:600;">
            {chosen_variant} &nbsp;•&nbsp; <span style="color:{status_col};">{status_label}</span>
        </span>
    </div>
    """, unsafe_allow_html=True)

# --- Sade CSS: Modern Kapsül Sekmeler & Renk Çizgisiz Kutucuklar ---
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
        border-radius: 10px !important;
    }}

    /* Sekme Ayırma & Modern Kapsül Bar */
    .tab-zone-wrap {{
        margin-top: 0.9rem;
        padding-top: 0.85rem;
        border-top: 1px solid {line_col};
    }}
    .tab-zone-header {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 0.4rem;
        font-size: 0.69rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: {fg_sub};
        margin-bottom: 0.55rem;
    }}
    [data-testid="stTabHighlight"] {{
        display: none !important;
    }}
    [data-baseweb="tab-list"] {{
        display: flex !important;
        flex-direction: row !important;
        gap: 0.35rem !important;
        background-color: {bg_card} !important;
        padding: 0.32rem !important;
        border-radius: 12px !important;
        border: 1px solid {line_col} !important;
        margin-bottom: 1.3rem !important;
        overflow-x: auto !important;
    }}
    [data-baseweb="tab"] {{
        flex: 1 1 0 !important;
        min-width: max-content !important;
        justify-content: center !important;
        border: none !important;
        border-radius: 9px !important;
        padding: 0.5rem 1.05rem !important;
        background-color: transparent !important;
        color: {fg_sub} !important;
        font-weight: 600 !important;
        font-size: 0.83rem !important;
        white-space: nowrap !important;
        transition: background-color 0.15s ease, color 0.15s ease;
    }}
    [data-baseweb="tab"]:hover {{
        color: {fg_main} !important;
        background-color: rgba(255, 255, 255, 0.03) !important;
    }}
    [aria-selected="true"] {{
        background-color: {bg_elev} !important;
        color: {fg_main} !important;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.35), inset 0 -2px 0 {col_primary} !important;
    }}

    /* Sade Kutucuklar (Kenar/Üst Renk Çizgisi Yok) */
    .hud-strip {{
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 0.75rem;
        margin-bottom: 1.1rem;
    }}
    @media (max-width: 900px) {{
        .hud-strip {{
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }}
    }}
    .hud-tile {{
        background: {bg_card};
        border: 1px solid {line_col};
        border-radius: 10px;
        padding: 0.9rem 1.05rem;
    }}
    .hud-lbl {{
        font-size: 0.69rem;
        font-weight: 600;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        color: {fg_sub};
    }}
    .hud-num {{
        font-size: 1.6rem;
        font-weight: 700;
        color: {fg_main};
        margin-top: 0.25rem;
        font-variant-numeric: tabular-nums;
    }}
    .hud-sub {{
        font-size: 0.77rem;
        color: {fg_sub};
        margin-top: 0.3rem;
        font-variant-numeric: tabular-nums;
    }}
    .charge-box {{
        background: {bg_card};
        border: 1px solid {line_col};
        border-radius: 10px;
        padding: 0.95rem 1.15rem;
        margin-top: 0.9rem;
        margin-bottom: 1rem;
    }}
    .hud-panel {{
        background: {bg_card};
        border: 1px solid {line_col};
        border-radius: 10px;
        padding: 1.05rem 1.2rem;
        margin-bottom: 1rem;
        height: 100%;
    }}
    .hud-panel-head {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 0.5rem;
        padding-bottom: 0.6rem;
        margin-bottom: 0.75rem;
        border-bottom: 1px solid {line_col};
    }}
    .hud-panel-title {{
        font-size: 0.95rem;
        font-weight: 700;
        color: {fg_main};
    }}
    .spec-line {{
        display: flex;
        justify-content: space-between;
        padding: 0.4rem 0;
        border-bottom: 1px solid rgba(148, 163, 184, 0.09);
        font-size: 0.83rem;
    }}
    .spec-line:last-child {{
        border-bottom: none;
    }}
    .spec-k {{
        color: {fg_sub};
    }}
    .spec-v {{
        color: {fg_main};
        font-weight: 600;
        text-align: right;
    }}
    .over-alert-box {{
        border-radius: 10px;
        padding: 0.95rem 1.15rem;
        margin-bottom: 1.1rem;
    }}
    .over-alert-title {{
        font-size: 0.9rem;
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
        background-color: {bg_elev};
        border: 1px solid {line_col};
        border-radius: 8px;
        padding: 0.65rem 0.8rem;
    }}
    .over-item-title {{
        font-size: 0.81rem;
        font-weight: 700;
        color: {fg_main};
        margin-bottom: 0.2rem;
    }}
    .over-item-desc {{
        font-size: 0.76rem;
        color: {fg_sub};
        line-height: 1.38;
    }}
    .route-row-card {{
        background: {bg_card};
        border: 1px solid {line_col};
        border-radius: 10px;
        padding: 0.82rem 1.05rem;
        margin-bottom: 0.6rem;
    }}
    .route-top {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 0.5rem;
        margin-bottom: 0.42rem;
    }}
    .route-name {{
        font-weight: 600;
        font-size: 0.9rem;
        color: {fg_main};
    }}
    .route-price {{
        font-weight: 700;
        font-size: 0.92rem;
        color: {col_secondary};
        font-variant-numeric: tabular-nums;
    }}
    .route-bar-bg {{
        width: 100%;
        height: 5px;
        background: {bg_elev};
        border-radius: 999px;
        overflow: hidden;
        margin-bottom: 0.4rem;
    }}
    .route-bar-fill {{
        height: 100%;
        border-radius: 999px;
    }}
    .route-meta {{
        display: flex;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 0.4rem;
        font-size: 0.76rem;
        color: {fg_sub};
    }}
    .dual-card {{
        background: {bg_card};
        border: 1px solid {line_col};
        border-radius: 10px;
        padding: 1.1rem 1.25rem;
    }}
    .win-banner {{
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 0.75rem;
        margin-bottom: 1.1rem;
    }}
    @media (max-width: 850px) {{
        .win-banner {{
            grid-template-columns: 1fr;
        }}
    }}
    .win-box {{
        background: {bg_card};
        border: 1px solid {line_col};
        border-radius: 10px;
        padding: 0.8rem 1rem;
    }}
    .win-k {{
        font-size: 0.69rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: {fg_sub};
    }}
    .win-v {{
        font-size: 0.94rem;
        font-weight: 700;
        color: {fg_main};
        margin-top: 0.25rem;
    }}
    .win-d {{
        font-size: 0.77rem;
        font-weight: 600;
        margin-top: 0.15rem;
    }}
    .tug-card {{
        background: {bg_card};
        border: 1px solid {line_col};
        border-radius: 10px;
        padding: 0.8rem 1.05rem;
        margin-bottom: 0.55rem;
    }}
    .tug-head {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 0.82rem;
        margin-bottom: 0.42rem;
        font-variant-numeric: tabular-nums;
    }}
    .tug-bar-wrap {{
        display: flex;
        width: 100%;
        height: 6px;
        background: {bg_elev};
        border-radius: 999px;
        overflow: hidden;
        gap: 3px;
    }}
</style>
""", unsafe_allow_html=True)

chart_font = dict(family="Inter, system-ui, sans-serif", color=fg_main, size=12)

# --- Sekme Ayırma Başlığı & 3 Modern Sekme ---
st.markdown("""
<div class="tab-zone-wrap">
    <div class="tab-zone-header">
        <span>Modüller</span>
    </div>
</div>
""", unsafe_allow_html=True)

tab_hud, tab_city, tab_vs = st.tabs([
    "Menzil, Batarya & Lastik",
    "Şehir Maliyet Rehberi",
    "İki Araç Kıyaslama"
])

# ==============================================================================
# SEKME 1: MENZİL, BATARYA & LASTİK ANALİZİ
# ==============================================================================
with tab_hud:
    if p_diff_pct > 3.0:
        is_high_risk = p_diff_pct >= 15.0
        box_bg = crit_box_bg if is_high_risk else warn_box_bg
        box_border = col_secondary
        sev_text = "Kritik Fazla Basınç Uyarısı" if is_high_risk else "Yüksek Lastik Basıncı Riskleri"
        grip_loss_est = min((p_diff_pct - 3.0) * 0.65, 22.0)
        comfort_loss_est = min((p_diff_pct - 3.0) * 1.15, 38.0)

        st.markdown(f"""
        <div class="over-alert-box" style="background-color:{box_bg}; border:1px solid {box_border};">
            <div class="over-alert-title" style="color:{box_border};">
                {sev_text} — Mevcut: {current_pressure:g} {unit} (Referansa göre {p_diff_pct:+.1f}%)
            </div>
            <div class="over-grid">
                <div class="over-item">
                    <div class="over-item-title">Orta Sırt Aşınması</div>
                    <div class="over-item-desc">Lastik sırtının orta bölgesi zemine daha çok baskı yapar; merkez dişler yanaklara göre daha hızlı erir.</div>
                </div>
                <div class="over-item">
                    <div class="over-item-title">Tutunma ve Fren Kaybı (~%{grip_loss_est:.0f})</div>
                    <div class="over-item-desc">Temas alanı küçülür; ıslak veya kaygan yolda yanal tutunma düşer ve fren mesafesi uzayabilir.</div>
                </div>
                <div class="over-item">
                    <div class="over-item-title">Sert Süspansiyon ve Darbe (~%{comfort_loss_est:.0f} sertlik)</div>
                    <div class="over-item-desc">Esneklik azaldığı için kasis ve çukur darbeleri süspansiyon ile janta daha sert iletilir.</div>
                </div>
                <div class="over-item">
                    <div class="over-item-title">Isı ve Basınç Artışı Riski</div>
                    <div class="over-item-desc">Uzun yol, yüksek hız ({speed_kmh} km/s) veya sıcak havada ({temp_c}°C) lastik içi basınç daha da yükselir.</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # 1. ÖZET KUTUCUKLAR
    st.markdown(f"""
    <div class="hud-strip">
        <div class="hud-tile">
            <div class="hud-lbl">Tahmini Menzil</div>
            <div class="hud-num">{range_km:.0f} <span style="font-size:0.9rem;color:{fg_sub};">km</span></div>
            <div class="hud-sub">Baz koşula göre: <strong style="color:{col_primary if diff_base_km >= 0 else col_secondary};">{diff_base_km:+.0f} km</strong> ({diff_base_pct:+.1f}%)</div>
        </div>
        <div class="hud-tile">
            <div class="hud-lbl">Enerji Tüketimi & Maliyet</div>
            <div class="hud-num">{cons_kwh:.1f} <span style="font-size:0.88rem;color:{fg_sub};">kWh/100</span></div>
            <div class="hud-sub">100 km maliyeti: <strong style="color:{col_secondary};">{(cons_kwh * kwh_price):.1f} TL</strong> ({total_kw:.1f} kW)</div>
        </div>
        <div class="hud-tile">
            <div class="hud-lbl">%100 Tam Şarj (DC)</div>
            <div class="hud-num">{format_mins(t_full_curr)}</div>
            <div class="hud-sub">Maks: <strong>{eff_charger_curr:g} kW</strong> • %20–80: {t20_80_curr} dk</div>
        </div>
        <div class="hud-tile">
            <div class="hud-lbl">Lastik Basıncı & C_rr</div>
            <div class="hud-num">{current_pressure:g} <span style="font-size:0.88rem;color:{fg_sub};">{unit}</span></div>
            <div class="hud-sub">C_rr: <strong>{c_rr_now:.4f}</strong> • Ref: {ref_pressure:g} {unit}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # 2. YUKARIDA TOPLU BATARYA PAKETİ (Modül Dizilimi + Paket Özellikleri Yan Yana)
    rows = bat["rows"]
    cols = bat["cols"]
    c_rate = total_kw / max(battery_kwh, 1.0)
    mod_kwh = eff_bat_now / max(rows * cols, 1)

    bat_top_left, bat_top_right = st.columns([1.05, 1.25], gap="large")

    with bat_top_left:
        fig_pack = go.Figure()
        for r in range(rows):
            for c in range(cols):
                idx = r * cols + c + 1
                fig_pack.add_shape(
                    type="rect",
                    x0=c + 0.08, x1=c + 0.92,
                    y0=rows - r - 0.88, y1=rows - r - 0.12,
                    fillcolor=col_primary,
                    opacity=0.78,
                    line=dict(color=bg_card, width=1.5)
                )
                fig_pack.add_trace(go.Scatter(
                    x=[c + 0.5],
                    y=[rows - r - 0.5],
                    mode="text",
                    text=[f"M{idx}" if cols <= 8 else f"B{idx}"],
                    textfont=dict(color="#0b0e13", size=10 if cols <= 8 else 8),
                    hovertemplate=(
                        f"{'Modül' if cols <= 8 else 'Blade Grubu'} #{idx}<br>"
                        f"Enerji: {mod_kwh:.2f} kWh<br>"
                        f"Deşarj: {c_rate:.2f} C ({total_kw:.1f} kW)<extra></extra>"
                    ),
                    showlegend=False
                ))

        fig_pack.update_layout(
            title=dict(
                text=f"Paket Modül Dizilimi ({rows * cols} Birim • {c_rate:.2f}C)",
                font=dict(size=13, color=fg_main)
            ),
            xaxis=dict(range=[0, cols], showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(range=[0, rows], showgrid=False, zeroline=False, showticklabels=False),
            paper_bgcolor=bg_card,
            plot_bgcolor=bg_elev,
            height=265,
            margin=dict(l=12, r=12, t=42, b=12)
        )
        st.plotly_chart(fig_pack, use_container_width=True)

    with bat_top_right:
        st.markdown(f"""
        <div class="hud-panel">
            <div class="hud-panel-head">
                <div class="hud-panel-title">{bat['pack_name']}</div>
                <span style="color:{col_primary};font-weight:600;font-size:0.8rem;">{bat['architecture']} • {battery_kwh:.1f} kWh</span>
            </div>
            <div class="spec-line"><span class="spec-k">Paket & Kütle</span><span class="spec-v">{chosen_variant} ({mass} kg)</span></div>
            <div class="spec-line"><span class="spec-k">Hücre Kimyası & Form</span><span class="spec-v">{bat['chemistry']} • {bat['form_factor']}</span></div>
            <div class="spec-line"><span class="spec-k">Topoloji</span><span class="spec-v">{bat['topology']}</span></div>
            <div class="spec-line"><span class="spec-k">Nominal Gerilim</span><span class="spec-v">{bat['nominal_v']}</span></div>
            <div class="spec-line"><span class="spec-k">Sıcaklıkta Aktif Kapasite ({temp_c}°C)</span><span class="spec-v">{eff_bat_now:.1f} kWh</span></div>
            <div style="margin-top:0.65rem;font-size:0.78rem;color:{fg_sub};">{bat['note']}</div>
        </div>
        """, unsafe_allow_html=True)

    # 3. ORTADA: LASTİK BASINCINA GÖRE MENZİL EĞRİSİ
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
        annotation_text="Referans Bant",
        annotation_position="top left",
        annotation_font=dict(size=11, color=fg_sub)
    )
    fig_line.add_vline(x=ref_pressure, line_dash="dash", line_width=1.4, line_color=fg_sub)
    fig_line.add_trace(go.Scatter(
        x=p_axis, y=y_vals, mode="lines",
        line=dict(color=col_primary, width=2.5, shape="spline"),
        fill="tozeroy", fillcolor=fill_primary,
        name="Menzil Eğrisi"
    ))
    fig_line.add_trace(go.Scatter(
        x=[current_pressure], y=[range_km], mode="markers",
        marker=dict(size=10, color=col_secondary, line=dict(color=bg_card, width=2)),
        name="Mevcut Nokta"
    ))
    fig_line.update_layout(
        title=dict(text="Lastik Basıncına Göre Tahmini Menzil Eğrisi", font=dict(size=14, color=fg_main)),
        xaxis=dict(title=f"Basınç ({unit})", gridcolor=grid_col, zeroline=False),
        yaxis=dict(
            title="Menzil (km)", gridcolor=grid_col, zeroline=False,
            range=[float(np.min(y_vals)) - y_pad, float(np.max(y_vals)) + y_pad]
        ),
        font=chart_font, template=tpl, paper_bgcolor=bg_card, plot_bgcolor=bg_card,
        height=300, margin=dict(l=16, r=16, t=46, b=16),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    st.plotly_chart(fig_line, use_container_width=True)

    # 4. EN ALTTA: ŞARJ SÜRESİ & DOLUM EĞRİSİ GRAFİĞİ
    st.markdown(f"""
    <div class="charge-box">
        <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:0.4rem;margin-bottom:0.55rem;">
            <span style="font-size:0.72rem;font-weight:700;letter-spacing:0.06em;text-transform:uppercase;color:{fg_sub};">
                Şarj Süresi & Dolum Eğrisi — %100 Dolum: <span style="color:{col_primary};">{format_mins(t_full_curr)}</span> ({t_full_curr} dk)
            </span>
            <span style="font-size:0.8rem;color:{fg_sub};">
                Maks. DC: <strong style="color:{fg_main};">{int(var_data['dc_kw'])} kW</strong> •
                Maks. AC: <strong style="color:{fg_main};">{var_data['ac_kw']:g} kW</strong> •
                %20–80: <strong style="color:{col_primary};">{t20_80_curr} dk</strong>
            </span>
        </div>
    """, unsafe_allow_html=True)

    soc_axis, kw_axis, mins_axis = build_charge_curve(
        battery_kwh, float(var_data["dc_kw"]), temp_c
    )

    fig_chg = go.Figure()
    fig_chg.add_trace(go.Scatter(
        x=soc_axis,
        y=kw_axis,
        mode="lines",
        line=dict(color=col_primary, width=2.5, shape="spline"),
        fill="tozeroy",
        fillcolor=fill_primary,
        name="Şarj Gücü (kW)",
        customdata=np.round(mins_axis, 0),
        hovertemplate="Doluluk: %<b>%{x:.0f}%</b><br>Güç: <b>%{y:.1f} kW</b><br>Geçen Süre: <b>%{customdata:.0f} dk</b><extra></extra>"
    ))
    fig_chg.add_trace(go.Scatter(
        x=soc_axis,
        y=mins_axis,
        mode="lines",
        yaxis="y2",
        line=dict(color=col_secondary, width=2.0, dash="dash"),
        name="Kümülatif Süre (dk)",
        hovertemplate="Doluluk: %<b>%{x:.0f}%</b><br>Süre: <b>%{y:.0f} dk</b><extra></extra>"
    ))
    fig_chg.update_layout(
        title=dict(
            text=f"Batarya Dolum Eğrisi — {chosen} ({chosen_variant}) • Maks. {int(var_data['dc_kw'])} kW DC",
            font=dict(size=13, color=fg_main)
        ),
        xaxis=dict(title="Batarya Doluluk Oranı / SOC (%)", range=[0, 100], gridcolor=grid_col, zeroline=False),
        yaxis=dict(title="Şarj Gücü (kW)", gridcolor=grid_col, zeroline=False),
        yaxis2=dict(
            title=dict(text="Geçen Süre (dk)", font=dict(color=col_secondary)),
            overlaying="y",
            side="right",
            showgrid=False,
            zeroline=False,
            tickfont=dict(color=col_secondary)
        ),
        font=chart_font,
        template=tpl,
        paper_bgcolor=bg_card,
        plot_bgcolor=bg_card,
        height=285,
        margin=dict(l=16, r=16, t=44, b=16),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    st.plotly_chart(fig_chg, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

# ==============================================================================
# SEKME 2: ŞEHİR MALİYET REHBERİ
# ==============================================================================
with tab_city:
    st.markdown(f"### {chosen} ({chosen_variant}) — Şehirler Arası Maliyet ve Menzil Rehberi")
    st.caption(
        f"Araç: **{chosen} — {chosen_variant}** • Maks. DC: **{int(var_data['dc_kw'])} kW** • "
        f"Tarife: **{kwh_price:.2f} TL/kWh** • Menzil: **{range_km:.0f} km** • %100: **{format_mins(t_full_curr)}**"
    )

    rc_left, rc_right = st.columns([1.4, 1], gap="large")
    with rc_left:
        selected_route = st.selectbox("Güzergah Seçin", list(CITY_ROUTES.keys()), index=2)
    with rc_right:
        if selected_route == "Özel Mesafe Gir (Manuel)":
            route_km = st.number_input("Özel Mesafe (km)", min_value=20, max_value=2000, value=250, step=10)
        else:
            route_km = CITY_ROUTES[selected_route]
            st.markdown(f"<div style='padding-top:1.65rem;font-weight:600;color:{col_secondary};'>Mesafe: {route_km} km</div>", unsafe_allow_html=True)

    trip_kwh = (cons_kwh / 100.0) * route_km
    trip_cost_tl = trip_kwh * kwh_price
    ideal_trip_cost_tl = ((ideal_cons_kwh / 100.0) * route_km) * kwh_price
    cost_diff_tl = trip_cost_tl - ideal_trip_cost_tl
    safe_single_charge_km = range_km * 0.90

    if route_km <= safe_single_charge_km:
        mola_count_sel = 0
        mola_header_txt = "Tek Şarjla Varır"
        mola_sub_txt = f"%100 dolum: {format_mins(t_full_curr)}"
    else:
        mola_count_sel = int(np.ceil((route_km - safe_single_charge_km) / max(range_km * 0.70, 50.0)))
        mola_header_txt = f"~{mola_count_sel} Şarj Molası"
        mola_sub_txt = f"Tahmini mola: {format_mins(mola_count_sel * t20_80_curr)}"

    st.markdown(f"""
    <div class="hud-strip">
        <div class="hud-tile">
            <div class="hud-lbl">Rota Tutarı</div>
            <div class="hud-num">{trip_cost_tl:,.0f} <span style="font-size:0.88rem;color:{fg_sub};">TL</span></div>
            <div class="hud-sub">{route_km} km • {trip_kwh:.1f} kWh</div>
        </div>
        <div class="hud-tile">
            <div class="hud-lbl">Km Başı Maliyet</div>
            <div class="hud-num">{(trip_cost_tl / max(route_km, 1)):.2f} <span style="font-size:0.88rem;color:{fg_sub};">TL/km</span></div>
            <div class="hud-sub">Birim tarife: {kwh_price:.2f} TL/kWh</div>
        </div>
        <div class="hud-tile">
            <div class="hud-lbl">Şarj Mola & Süre</div>
            <div class="hud-num" style="font-size:1.2rem;">{mola_header_txt}</div>
            <div class="hud-sub">{mola_sub_txt}</div>
        </div>
        <div class="hud-tile">
            <div class="hud-lbl">Basınç Maliyet Farkı</div>
            <div class="hud-num" style="color:{col_secondary if cost_diff_tl > 1 else (col_primary if cost_diff_tl < -1 else fg_main)};">{cost_diff_tl:+.1f} <span style="font-size:0.88rem;color:{fg_sub};">TL</span></div>
            <div class="hud-sub">Referans basınçta: {ideal_trip_cost_tl:,.0f} TL</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    max_city_cost = max(((cons_kwh / 100.0) * d * kwh_price) for k, d in CITY_ROUTES.items() if k != "Özel Mesafe Gir (Manuel)")

    for r_name, dist in CITY_ROUTES.items():
        if r_name == "Özel Mesafe Gir (Manuel)":
            continue
        kwh_r = (cons_kwh / 100.0) * dist
        cost_r = kwh_r * kwh_price
        pct_bar = float(np.clip((cost_r / max(max_city_cost, 1.0)) * 100.0, 8.0, 100.0))

        if dist <= safe_single_charge_km:
            badge_txt = f"Tek şarjla varış • %100 {format_mins(t_full_curr)}"
            badge_col = col_primary
        else:
            mola_r = int(np.ceil((dist - safe_single_charge_km) / max(range_km * 0.70, 50.0)))
            mola_sure_r = format_mins(mola_r * t20_80_curr)
            badge_txt = f"~{mola_r} şarj molası ({mola_sure_r})"
            badge_col = col_secondary

        st.markdown(f"""
        <div class="route-row-card">
            <div class="route-top">
                <span class="route-name">{r_name} <span style="color:{fg_sub};font-weight:400;">({dist} km)</span></span>
                <span class="route-price">{cost_r:,.0f} TL</span>
            </div>
            <div class="route-bar-bg">
                <div class="route-bar-fill" style="width:{pct_bar:.1f}%;background:{col_secondary};"></div>
            </div>
            <div class="route-meta">
                <span>Enerji: <strong>{kwh_r:.1f} kWh</strong> • {(cost_r / dist):.2f} TL/km</span>
                <span style="color:{badge_col};font-weight:600;">{badge_txt}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

# ==============================================================================
# SEKME 3: İKİ ARAÇ KIYASLAMA (EN ALTTA)
# ==============================================================================
with tab_vs:
    st.markdown("### İki Araç Kıyaslama")
    st.caption(
        f"Ortak koşullar: **{speed_kmh} km/s** • "
        f"**{kwh_price:.2f} TL/kWh** • Rota: **{selected_route} ({route_km} km)**"
    )

    all_cars = list(EV_PROFILES.keys())
    idx_a = all_cars.index(chosen)
    idx_b = 2 if idx_a != 2 else 3

    sel_col_a, sel_col_b = st.columns(2, gap="large")

    with sel_col_a:
        va_c1, va_c2 = st.columns([1.3, 1])
        with va_c1:
            car_a_name = st.selectbox("Araç A", all_cars, index=idx_a, key="vs_car_a")
        car_a = EV_PROFILES[car_a_name]
        vars_a = list(car_a["variants"].keys())
        def_va = "Long Range" if "Long Range" in vars_a else vars_a[0]
        if "vs_var_a" not in st.session_state or st.session_state["vs_var_a"] not in vars_a:
            st.session_state["vs_var_a"] = def_va
        with va_c2:
            var_a_name = st.selectbox("Paket A", vars_a, key="vs_var_a")
        var_a = car_a["variants"][var_a_name]

        ref_a = float(car_a["ref_psi"] if unit == "PSI" else car_a["ref_bar"])
        if unit == "PSI":
            p_a = st.slider(
                f"Araç A Basınç (Ref: {ref_a:g} PSI)",
                min_value=24.0, max_value=46.0, value=ref_a, step=0.5, key="vs_p_a_psi"
            )
        else:
            p_a = st.slider(
                f"Araç A Basınç (Ref: {ref_a:g} bar)",
                min_value=1.6, max_value=3.2, value=ref_a, step=0.05, key="vs_p_a_bar"
            )

    with sel_col_b:
        vb_c1, vb_c2 = st.columns([1.3, 1])
        with vb_c1:
            car_b_name = st.selectbox("Araç B", all_cars, index=idx_b, key="vs_car_b")
        car_b = EV_PROFILES[car_b_name]
        vars_b = list(car_b["variants"].keys())
        def_vb = "Long Range" if "Long Range" in vars_b else vars_b[0]
        if "vs_var_b" not in st.session_state or st.session_state["vs_var_b"] not in vars_b:
            st.session_state["vs_var_b"] = def_vb
        with vb_c2:
            var_b_name = st.selectbox("Paket B", vars_b, key="vs_var_b")
        var_b = car_b["variants"][var_b_name]

        ref_b = float(car_b["ref_psi"] if unit == "PSI" else car_b["ref_bar"])
        if unit == "PSI":
            p_b = st.slider(
                f"Araç B Basınç (Ref: {ref_b:g} PSI)",
                min_value=24.0, max_value=46.0, value=ref_b, step=0.5, key="vs_p_b_psi"
            )
        else:
            p_b = st.slider(
                f"Araç B Basınç (Ref: {ref_b:g} bar)",
                min_value=1.6, max_value=3.2, value=ref_b, step=0.05, key="vs_p_b_bar"
            )

    sim_a = simulate_ev(
        p_a, ref_a, speed_kmh, int(var_a["mass"]), float(var_a["battery"]),
        float(var_a["cd"]), float(var_a["area"]), float(car_a["c_rr_ref"]),
        slope_deg, temp_c, aux_kw, drivetrain_eff
    )
    sim_b = simulate_ev(
        p_b, ref_b, speed_kmh, int(var_b["mass"]), float(var_b["battery"]),
        float(var_b["cd"]), float(var_b["area"]), float(car_b["c_rr_ref"]),
        slope_deg, temp_c, aux_kw, drivetrain_eff
    )

    label_a = f"{car_a_name} ({var_a_name})"
    label_b = f"{car_b_name} ({var_b_name})"

    r_a, r_b = float(sim_a["range_km"]), float(sim_b["range_km"])
    c_a, c_b = float(sim_a["cons_100km"]), float(sim_b["cons_100km"])
    cost_a = ((c_a / 100.0) * route_km) * kwh_price
    cost_b = ((c_b / 100.0) * route_km) * kwh_price
    bat_a, bat_b = var_a["bat_model"], var_b["bat_model"]

    t20_80_a, t_full_a, eff_a = estimate_charge_times(
        float(var_a["battery"]), float(var_a["dc_kw"]),
        int(var_a["charge_20_80_min"]), temp_c
    )
    t20_80_b, t_full_b, eff_b = estimate_charge_times(
        float(var_b["battery"]), float(var_b["dc_kw"]),
        int(var_b["charge_20_80_min"]), temp_c
    )

    if abs(r_a - r_b) < 1.0:
        win_range_title, win_range_sub, win_range_col = "Eşit Menzil", "Fark yok", fg_sub
    elif r_a > r_b:
        win_range_title, win_range_sub, win_range_col = label_a, f"+{r_a - r_b:.0f} km daha fazla menzil", col_primary
    else:
        win_range_title, win_range_sub, win_range_col = label_b, f"+{r_b - r_a:.0f} km daha fazla menzil", col_secondary

    if abs(t_full_a - t_full_b) <= 2:
        win_chg_title, win_chg_sub, win_chg_col = "Benzer %100 Süresi", "Tam dolum süreleri yakın", fg_sub
    elif t_full_a < t_full_b:
        win_chg_title, win_chg_sub, win_chg_col = label_a, f"%100 dolumda {format_mins(t_full_b - t_full_a)} daha hızlı", col_primary
    else:
        win_chg_title, win_chg_sub, win_chg_col = label_b, f"%100 dolumda {format_mins(t_full_a - t_full_b)} daha hızlı", col_secondary

    if abs(cost_a - cost_b) < 1.0:
        win_cost_title, win_cost_sub, win_cost_col = "Eşit Tutar", f"{route_km} km rotada aynı", fg_sub
    elif cost_a < cost_b:
        win_cost_title, win_cost_sub, win_cost_col = label_a, f"{route_km} km'de {cost_b - cost_a:,.0f} TL daha az", col_primary
    else:
        win_cost_title, win_cost_sub, win_cost_col = label_b, f"{route_km} km'de {cost_a - cost_b:,.0f} TL daha az", col_secondary

    st.markdown(f"""
    <div class="win-banner">
        <div class="win-box">
            <div class="win-k">Menzil Karşılaştırması</div>
            <div class="win-v">{win_range_title}</div>
            <div class="win-d" style="color:{win_range_col};">{win_range_sub}</div>
        </div>
        <div class="win-box">
            <div class="win-k">%100 Tam Şarj ({eff_a:g} / {eff_b:g} kW)</div>
            <div class="win-v">{win_chg_title}</div>
            <div class="win-d" style="color:{win_chg_col};">{win_chg_sub}</div>
        </div>
        <div class="win-box">
            <div class="win-k">Rota Maliyeti ({route_km} km)</div>
            <div class="win-v">{win_cost_title}</div>
            <div class="win-d" style="color:{win_cost_col};">{win_cost_sub}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    tug_metrics = [
        ("Tahmini Menzil", r_a, r_b, f"{r_a:.0f} km", f"{r_b:.0f} km"),
        ("Enerji Tüketimi", c_a, c_b, f"{c_a:.1f} kWh/100km", f"{c_b:.1f} kWh/100km"),
        (f"{route_km} km Rota Tutarı", cost_a, cost_b, f"{cost_a:,.0f} TL", f"{cost_b:,.0f} TL"),
        ("Net Batarya Kapasitesi", float(var_a["battery"]), float(var_b["battery"]), f"{float(var_a['battery']):.1f} kWh", f"{float(var_b['battery']):.1f} kWh"),
        ("Maks. DC Şarj Gücü", eff_a, eff_b, f"{eff_a:g} kW", f"{eff_b:g} kW"),
    ]

    for m_title, val_a, val_b, lbl_a, lbl_b in tug_metrics:
        tot_v = max(val_a + val_b, 0.001)
        pct_a = (val_a / tot_v) * 100.0
        pct_b = 100.0 - pct_a
        st.markdown(f"""
        <div class="tug-card">
            <div class="tug-head">
                <span style="color:{col_primary};font-weight:700;">A: {lbl_a}</span>
                <span style="color:{fg_sub};font-weight:600;">{m_title}</span>
                <span style="color:{col_secondary};font-weight:700;">B: {lbl_b}</span>
            </div>
            <div class="tug-bar-wrap">
                <div style="width:{pct_a:.1f}%;background:{col_primary};border-radius:999px;"></div>
                <div style="width:{pct_b:.1f}%;background:{col_secondary};border-radius:999px;"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")

    vs_a, vs_b = st.columns(2, gap="large")

    with vs_a:
        safe_a = r_a * 0.90
        mola_a = "Tek şarjla varır" if route_km <= safe_a else f"~{int(np.ceil((route_km - safe_a) / max(r_a * 0.70, 50.0)))} şarj molası"
        st.markdown(f"""
        <div class="dual-card">
            <div style="font-size:1rem;font-weight:700;color:{fg_main};">Araç A — {label_a}</div>
            <div style="font-size:0.78rem;color:{fg_sub};margin-bottom:0.8rem;">{car_a['segment']} • {bat_a['architecture']} • {bat_a['chemistry']}</div>
            <div class="spec-line"><span class="spec-k">Tahmini Menzil / WLTP</span><span class="spec-v" style="color:{col_primary};">{r_a:.0f} km / {var_a['wltp_km']} km</span></div>
            <div class="spec-line"><span class="spec-k">%100 Tam Şarj ({eff_a:g} kW)</span><span class="spec-v" style="color:{col_primary};">{format_mins(t_full_a)}</span></div>
            <div class="spec-line"><span class="spec-k">Mola Süresi (%20–%80)</span><span class="spec-v">{t20_80_a} dk</span></div>
            <div class="spec-line"><span class="spec-k">Enerji Tüketimi</span><span class="spec-v">{c_a:.1f} kWh / 100 km</span></div>
            <div class="spec-line"><span class="spec-k">{route_km} km Rota Tutarı</span><span class="spec-v">{cost_a:,.0f} TL ({mola_a})</span></div>
            <div class="spec-line"><span class="spec-k">Basınç / C_rr</span><span class="spec-v">{p_a:g} {unit} • {float(sim_a['c_rr']):.4f}</span></div>
            <div class="spec-line"><span class="spec-k">Net Batarya / Kütle</span><span class="spec-v">{float(var_a['battery']):.1f} kWh / {int(var_a['mass'])} kg</span></div>
        </div>
        """, unsafe_allow_html=True)

    with vs_b:
        safe_b = r_b * 0.90
        mola_b = "Tek şarjla varır" if route_km <= safe_b else f"~{int(np.ceil((route_km - safe_b) / max(r_b * 0.70, 50.0)))} şarj molası"
        st.markdown(f"""
        <div class="dual-card">
            <div style="font-size:1rem;font-weight:700;color:{fg_main};">Araç B — {label_b}</div>
            <div style="font-size:0.78rem;color:{fg_sub};margin-bottom:0.8rem;">{car_b['segment']} • {bat_b['architecture']} • {bat_b['chemistry']}</div>
            <div class="spec-line"><span class="spec-k">Tahmini Menzil / WLTP</span><span class="spec-v" style="color:{col_secondary};">{r_b:.0f} km ({r_b - r_a:+.0f} km) / {var_b['wltp_km']} km</span></div>
            <div class="spec-line"><span class="spec-k">%100 Tam Şarj ({eff_b:g} kW)</span><span class="spec-v" style="color:{col_secondary};">{format_mins(t_full_b)}</span></div>
            <div class="spec-line"><span class="spec-k">Mola Süresi (%20–%80)</span><span class="spec-v">{t20_80_b} dk</span></div>
            <div class="spec-line"><span class="spec-k">Enerji Tüketimi</span><span class="spec-v">{c_b:.1f} kWh / 100 km ({c_b - c_a:+.1f})</span></div>
            <div class="spec-line"><span class="spec-k">{route_km} km Rota Tutarı</span><span class="spec-v">{cost_b:,.0f} TL ({cost_b - cost_a:+.0f} TL • {mola_b})</span></div>
            <div class="spec-line"><span class="spec-k">Basınç / C_rr</span><span class="spec-v">{p_b:g} {unit} • {float(sim_b['c_rr']):.4f}</span></div>
            <div class="spec-line"><span class="spec-k">Net Batarya / Kütle</span><span class="spec-v">{float(var_b['battery']):.1f} kWh / {int(var_b['mass'])} kg</span></div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    st.markdown(f"#### Şehir Rotalarında Tutar Karşılaştırması ({label_a} vs. {label_b})")

    for r_name, dist in CITY_ROUTES.items():
        if r_name == "Özel Mesafe Gir (Manuel)":
            continue
        ca_city = ((c_a / 100.0) * dist) * kwh_price
        cb_city = ((c_b / 100.0) * dist) * kwh_price
        diff_city = cb_city - ca_city
        if diff_city > 1:
            cheaper_txt, cheaper_col = f"{label_a}: {abs(diff_city):,.0f} TL daha az", col_primary
        elif diff_city < -1:
            cheaper_txt, cheaper_col = f"{label_b}: {abs(diff_city):,.0f} TL daha az", col_secondary
        else:
            cheaper_txt, cheaper_col = "Eşit tutar", fg_sub

        st.markdown(f"""
        <div class="route-row-card" style="padding:0.68rem 1rem;">
            <div class="route-top" style="margin-bottom:0.2rem;">
                <span class="route-name">{r_name} <span style="color:{fg_sub};font-weight:400;">({dist} km)</span></span>
                <span style="font-size:0.8rem;font-weight:600;color:{cheaper_col};">{cheaper_txt}</span>
            </div>
            <div class="route-meta">
                <span><strong style="color:{col_primary};">A ({label_a}):</strong> {ca_city:,.0f} TL (%100: {format_mins(t_full_a)})</span>
                <span><strong style="color:{col_secondary};">B ({label_b}):</strong> {cb_city:,.0f} TL (%100: {format_mins(t_full_b)})</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

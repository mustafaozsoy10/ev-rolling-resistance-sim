EV_CATALOG = {
    "Togg T10X V2 Uzun Menzil": {
        "brand": "Togg",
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
        "brand": "Opel",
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
        "brand": "Hyundai",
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
        "brand": "Tesla",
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
        "brand": "BYD",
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
        "brand": "Porsche",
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
        "brand": "Kia",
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
        "brand": "Volvo",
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
        "brand": "Renault",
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
        "brand": "Özel",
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


def get_car_names() -> list[str]:
    return list(EV_CATALOG.keys())


def get_catalog_table() -> list[dict]:
    rows = []
    for name, spec in EV_CATALOG.items():
        if name == "Özel Araç (Manuel Ayar)":
            continue
        rows.append({
            "Model": name,
            "Segment": spec["segment"],
            "Net Batarya": f"{spec['battery']:.1f} kWh",
            "Kütle": f"{spec['mass']} kg",
            "Cd": f"{spec['cd']:.3f}",
            "İdeal Basınç": f"{spec['ref_psi']:g} PSI / {spec['ref_bar']} bar",
            "WLTP": f"{spec['wltp_km']} km"
        })
    return rows

import os
import requests
import streamlit as st

st.set_page_config(
    page_title="Seattle Energy Predictor",
    page_icon="🏢",
    layout="centered",
)

API_URL = os.getenv("API_URL", "http://localhost:3000")

st.markdown(
    """
    <style>
    h1, h2, h3 {
        color: #1E3A8A;
        font-weight: 800;
    }
    .green-header-box {
        border: 3px solid #10B981;
        background: linear-gradient(135deg, #F0FDF4 0%, #DCFCE7 100%);
        padding: 25px;
        border-radius: 15px;
        box-shadow: 0 4px 15px rgba(16, 185, 129, 0.15);
        margin-bottom: 25px;
    }
    .stForm {
        background: linear-gradient(135deg, #F8FAFC 0%, #EFF6FF 100%);
        padding: 25px;
        border-radius: 15px;
        border: 2px solid #3B82F6;
        box-shadow: 0 4px 15px rgba(59, 130, 246, 0.1);
    }
    label p {
        font-weight: bold !important;
        color: #1E293B !important;
    }
    .stFormSubmitButton button {
        background: linear-gradient(135deg, #10B981 0%, #059669 100%);
        color: white;
        font-weight: 800;
        font-size: 16px;
        width: 100%;
        border-radius: 8px;
        padding: 12px;
        border: none;
        box-shadow: 0 4px 10px rgba(16, 185, 129, 0.3);
        transition: all 0.3s ease;
    }
    .stFormSubmitButton button:hover {
        background: linear-gradient(135deg, #059669 0%, #047857 100%);
        box-shadow: 0 6px 15px rgba(5, 150, 105, 0.4);
        transform: translateY(-2px);
    }
    .result-box {
        background-color: #ECFDF5;
        border-left: 6px solid #10B981;
        padding: 20px;
        border-radius: 8px;
        margin-top: 20px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="green-header-box">
        <h1 style='text-align: center; color: #1E3A8A; margin-top: 0;'>🏢 Simulateur Intelligent</h1>
        <h3 style='text-align: center; color: #047857;'>Prédiction de Consommation Énergétique - Seattle</h3>
        <p style='text-align: center; font-weight: 600; color: #374151; margin-bottom: 0;'>
            Renseignez les caractéristiques brutes du bâtiment : les variables dérivées et l'encodage sont gérés automatiquement.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.form("energy_form"):
    st.markdown(
        "### 📊 <span style='color: #2563EB;'>Caractéristiques physiques du bâtiment</span>",
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2)

    with col1:
        number_of_buildings = st.number_input(
            "Nombre de bâtiments (NumberofBuildings)",
            min_value=1,
            max_value=200,
            value=1,
        )
        number_of_floors = st.number_input(
            "Nombre d'étages (NumberofFloors)",
            min_value=0,
            max_value=150,
            value=5,
        )
        year_built = st.number_input(
            "Année de construction (YearBuilt)",
            min_value=1850,
            max_value=2026,
            value=1996,
        )
        property_gfa_total = st.number_input(
            "Surface totale brute (PropertyGFATotal, sq ft)",
            min_value=0.0,
            max_value=5000000.0,
            value=50000.0,
        )

    with col2:
        property_gfa_parking = st.number_input(
            "Surface de stationnement (PropertyGFAParking, sq ft)",
            min_value=0.0,
            max_value=2000000.0,
            value=5000.0,
        )
        latitude = st.number_input(
            "Latitude",
            min_value=47.4,
            max_value=47.9,
            value=47.6062,
            format="%.4f",
        )
        longitude = st.number_input(
            "Longitude",
            min_value=-122.6,
            max_value=-122.1,
            value=-122.3321,
            format="%.4f",
        )

    st.markdown("---")
    st.markdown(
        "### 📍 <span style='color: #2563EB;'>Type et Localisation</span>",
        unsafe_allow_html=True,
    )

    col3, col4, col5 = st.columns(3)

    with col3:
        building_type = st.selectbox(
            "Type de construction (BuildingType)",
            [
                "Nonresidential WA",
                "Nonresidential COS",
                "SPS-District K-12",
                "Multifamily LR (1-4)",
                "Multifamily MR (5-9)",
                "Multifamily HR (10+)",
            ],
        )

    with col4:
        primary_property_type = st.selectbox(
            "Type de propriété (PrimaryPropertyType)",
            [
                "Warehouse",
                "Large Office",
                "Small- and Mid-Sized Office",
                "Hotel",
                "Hospital",
                "K-12 School",
                "Retail Store",
                "Supermarket / Grocery Store",
                "Mixed Use Property",
                "Other",
            ],
        )

    with col5:
        neighborhood = st.selectbox(
            "Quartier (Neighborhood)",
            [
                "DOWNTOWN",
                "CENTRAL",
                "BALLARD",
                "DELRIDGE",
                "EAST",
                "LAKE UNION",
                "NORTH",
                "NORTHEAST",
                "NORTHWEST",
                "SOUTHEAST",
                "SOUTHWEST",
                "GREATER DUWAMISH",
                "MAGNOLIA / QUEEN ANNE",
            ],
        )

    st.markdown("")
    submit_button = st.form_submit_button(label="🚀 Lancer la prédiction énergétique")

if submit_button:
    features = {
        "NumberofBuildings": int(number_of_buildings),
        "NumberofFloors": int(number_of_floors),
        "YearBuilt": int(year_built),
        "PropertyGFATotal": float(property_gfa_total),
        "PropertyGFAParking": float(property_gfa_parking),
        "Latitude": float(latitude),
        "Longitude": float(longitude),
        "BuildingType": building_type,
        "PrimaryPropertyType": primary_property_type,
        "Neighborhood": neighborhood,
    }

    with st.spinner("⏳ Communication avec l'API BentoML en cours..."):
        try:
            payload = {"data": features}
            response = requests.post(f"{API_URL}/predict", json=payload, timeout=60)

            if response.status_code >= 400:
                detail = response.text.strip() or f"Code HTTP {response.status_code}"
                st.error(f"🚫 Requête rejetée par l'API : {detail}")
            else:
                result = response.json()
                pred_log = float(result["prediction_log_energy_use"])
                pred_reelle = float(result["prediction_kbtu"])

                st.success("✨ Prédiction réussie !")
                st.markdown(
                    f"""
                    <div class="result-box">
                        <h4 style="color: #065F46; margin-bottom: 5px;">⚡ Résultat de l'Estimation</h4>
                        <p style="font-size: 24px; font-weight: 800; color: #047857; margin: 0;">
                            {pred_reelle:,.0f} <span style="font-size: 16px;">kBTU</span>
                        </p>
                        <p style="font-size: 13px; color: #374151; margin-top: 6px; margin-bottom: 0;">
                            Valeur log prédite : {pred_log:.3f}
                        </p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        except requests.exceptions.RequestException as e:
            st.error(f"⚠️ Erreur de connexion avec l'API ({API_URL}) : {e}")
        except (KeyError, TypeError, ValueError) as e:
            st.error(f"⚠️ Réponse API inattendue : {e}")
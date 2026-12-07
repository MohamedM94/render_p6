import math
import os
import requests
import streamlit as st

# Configuration de la page Streamlit
st.set_page_config(
    page_title="Seattle Energy Predictor", page_icon="🏢", layout="centered"
)

# Récupération de l'URL de l'API depuis les variables d'environnement, avec une valeur par défaut locale
#API_URL = os.getenv("API_URL", "http://localhost:3000")
API_URL = os.getenv("API_URL"," https://api-bentoml-merah.onrender.com")


# --- STYLE CSS PERSONNALISÉ (Couleurs dynamiques, cadres et textes en gras) ---
st.markdown(
    """
    <style>
    /* Global et Titres */
    h1, h2, h3 {
        color: #1E3A8A;
        font-weight: 800;
    }
    
    /* CADRE VERT POUR L'EN-TÊTE */
    .green-header-box {
        border: 3px solid #10B981;
        background: linear-gradient(135deg, #F0FDF4 0%, #DCFCE7 100%);
        padding: 25px;
        border-radius: 15px;
        box-shadow: 0 4px 15px rgba(16, 185, 129, 0.15);
        margin-bottom: 25px;
    }
    
    /* Conteneur principal du formulaire avec effet de carte */
    .stForm {
        background: linear-gradient(135deg, #F8FAFC 0%, #EFF6FF 100%);
        padding: 25px;
        border-radius: 15px;
        border: 2px solid #3B82F6;
        box-shadow: 0 4px 15px rgba(59, 130, 246, 0.1);
    }
    
    /* Style personnalisé pour les labels des champs */
    label p {
        font-weight: bold !important;
        color: #1E293B !important;
    }
    
    /* Bouton de soumission stylisé et percutant */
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
    
    /* Boîte de résultat personnalisée */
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

# --- EN-TÊTE DE L'APPLICATION DANS UN CADRE VERT ---
st.markdown(
    """
    <div class="green-header-box">
        <h1 style='text-align: center; color: #1E3A8A; margin-top: 0;'>🏢 Simulateur Intelligent</h1>
        <h3 style='text-align: center; color: #047857;'>Prédiction de Consommation Énergétique - Seattle</h3>
        <p style='text-align: center; font-weight: 600; color: #374151; margin-bottom: 0;'>
            Estimez la consommation d'énergie de votre bâtiment en temps réel grâce à notre API cloud intelligente.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Formulaire de saisie pour le propriétaire
with st.form("energy_form"):
    st.markdown(
        "### 📊 <span style='color: #2563EB;'>Caractéristiques physiques du bâtiment</span>",
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2)

    with col1:
        number_of_buildings = st.number_input(
            "Nombre de bâtiments", min_value=1, max_value=50, value=1
        )
        number_of_floors = st.number_input(
            "Nombre d'étages", min_value=1, max_value=100, value=5
        )
        building_age = st.number_input(
            "Âge du bâtiment (années)", min_value=0, max_value=150, value=20
        )
        surface_etage = st.number_input(
            "Surface réelle de l'étage (sq ft)",
            min_value=100.0,
            max_value=500000.0,
            value=1000.0,
        )

    with col2:
        parking_ratio = st.number_input(
            "Ratio de parking", min_value=0.0, max_value=1.0, value=0.1
        )
        non_parking_gfa = st.number_input(
            "Surface hors parking (GFA)",
            min_value=0.0,
            max_value=1000000.0,
            value=45000.0,
        )
        latitude = st.number_input(
            "Latitude", min_value=47.5, max_value=47.8, value=47.6062, format="%.4f"
        )
        longitude = st.number_input(
            "Longitude",
            min_value=-122.5,
            max_value=-122.2,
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
            "Type de construction",
            [
                "Nonresidential WA",
                "Nonresidential COS",
                "SPS-District K-12",
                "Autre",
            ],
        )

    with col4:
        primary_property_type = st.selectbox(
            "Type de propriété",
            [
                "Warehouse",
                "Office",
                "Hotel",
                "Hospital",
                "K-12 School",
                "Retail Store",
                "Supermarket / Grocery Store",
                "Autre",
            ],
        )

    with col5:
        neighborhood = st.selectbox(
            "Quartier",
            [
                "DOWNTOWN",
                "CENTRAL",
                "BALLARD",
                "DELRIDGE",
                "EAST",
                "LAKE UNION",
                "NORTH",
                "SOUTHWEST",
                "Autre",
            ],
        )

    st.markdown("")
    # Bouton de soumission
    submit_button = st.form_submit_button(
        label="🚀 Lancer la prédiction énergétique"
    )

# Lorsque l'utilisateur clique sur le bouton
if submit_button:
    # 1. Initialisation de toutes les features pour correspondre au modèle
    features = {
        "NumberofBuildings": number_of_buildings,
        "NumberofFloors": number_of_floors,
        "Latitude": latitude,
        "Longitude": longitude,
        "New_BuildingAge": building_age,
        "Surface_Reelle_etage": surface_etage,
        "New_ParkingRatio": parking_ratio,
        "New_NonParkingGFA": non_parking_gfa,
        # BuildingType
        "BuildingType_Nonresidential COS": (
            1 if building_type == "Nonresidential COS" else 0
        ),
        "BuildingType_Nonresidential WA": (
            1 if building_type == "Nonresidential WA" else 0
        ),
        "BuildingType_SPS-District K-12": (
            1 if building_type == "SPS-District K-12" else 0
        ),
        # PrimaryPropertyType
        "PrimaryPropertyType_Hospital": (
            1 if primary_property_type == "Hospital" else 0
        ),
        "PrimaryPropertyType_Hotel": (1 if primary_property_type == "Hotel" else 0),
        "PrimaryPropertyType_K-12 School": (
            1 if primary_property_type == "K-12 School" else 0
        ),
        "PrimaryPropertyType_Laboratory": 0,
        "PrimaryPropertyType_Large Office": (
            1 if primary_property_type == "Office" else 0
        ),
        "PrimaryPropertyType_Low-Rise Multifamily": 0,
        "PrimaryPropertyType_Medical Office": 0,
        "PrimaryPropertyType_Mixed Use Property": 0,
        "PrimaryPropertyType_Other": (
            1 if primary_property_type == "Autre" else 0
        ),
        "PrimaryPropertyType_Refrigerated Warehouse": 0,
        "PrimaryPropertyType_Residence Hall": 0,
        "PrimaryPropertyType_Restaurant": 0,
        "PrimaryPropertyType_Retail Store": (
            1 if primary_property_type == "Retail Store" else 0
        ),
        "PrimaryPropertyType_Self-Storage Facility": 0,
        "PrimaryPropertyType_Senior Care Community": 0,
        "PrimaryPropertyType_Small- and Mid-Sized Office": 0,
        "PrimaryPropertyType_Supermarket / Grocery Store": (
            1 if primary_property_type == "Supermarket / Grocery Store" else 0
        ),
        "PrimaryPropertyType_University": 0,
        "PrimaryPropertyType_Warehouse": (
            1 if primary_property_type == "Warehouse" else 0
        ),
        "PrimaryPropertyType_Worship Facility": 0,
        # Neighborhood
        "Neighborhood_Ballard": 1 if neighborhood == "BALLARD" else 0,
        "Neighborhood_CENTRAL": 1 if neighborhood == "CENTRAL" else 0,
        "Neighborhood_Central": 0,
        "Neighborhood_DELRIDGE": 1 if neighborhood == "DELRIDGE" else 0,
        "Neighborhood_DELRIDGE NEIGHBORHOODS": 0,
        "Neighborhood_DOWNTOWN": 1 if neighborhood == "DOWNTOWN" else 0,
        "Neighborhood_Delridge": 0,
        "Neighborhood_EAST": 1 if neighborhood == "EAST" else 0,
        "Neighborhood_GREATER DUWAMISH": 0,
        "Neighborhood_LAKE UNION": 1 if neighborhood == "LAKE UNION" else 0,
        "Neighborhood_MAGNOLIA / QUEEN ANNE": 0,
        "Neighborhood_NORTH": 1 if neighborhood == "NORTH" else 0,
        "Neighborhood_NORTHEAST": 0,
        "Neighborhood_NORTHWEST": 0,
        "Neighborhood_North": 0,
        "Neighborhood_Northwest": 0,
        "Neighborhood_SOUTHEAST": 0,
        "Neighborhood_SOUTHWEST": 1 if neighborhood == "SOUTHWEST" else 0,
    }

    with st.spinner("⏳ Communication avec l'API d'IA en cours..."):
        try:
            # Envoi de la requête POST vers l'API BentoML
            payload = {"data": features}
            response = requests.post(f"{API_URL}/predict", json=payload, timeout=60)
            response.raise_for_status()

            # Récupération du résultat JSON renvoyé par l'API
            result = response.json()
            pred_log = result["prediction_log_energy_use"]

            # Conversion de la valeur log en kBTU réel via math.exp()
            pred_reelle = math.exp(pred_log)

            st.success("✨ Prédiction réussie avec succès !")

            # Affichage dans un conteneur stylisé
            st.markdown(
                f"""
                <div class="result-box">
                    <h4 style="color: #065F46; margin-bottom: 5px;">⚡ Résultat de l'Estimation</h4>
                    <p style="font-size: 24px; font-weight: 800; color: #047857; margin: 0;">
                        {pred_reelle:,.0f} <span style="font-size: 16px;">kBTU</span>
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        except requests.exceptions.RequestException as e:
            st.error(f"⚠️ **Erreur de connexion avec l'API** ({API_URL}) : {e}")
        except Exception as e:
            st.error(f"⚠️ **Erreur lors du traitement** : {e}")
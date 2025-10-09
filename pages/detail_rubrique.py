import streamlit as st
import pandas as pd
import plotly.express as px


st.title("🔎 Détail Rubrique")

# ==============================
# 1) Recharger les données
# ==============================
df = pd.read_csv(
    r"C:/Users/victo/Documents/cours_mosef/cours_base_de_donnees_dashboards/bases_de_donnees/etiquette1/elecdom_conso_annuelles_update5.csv",
    sep=";", 
    encoding="utf-8",   
    low_memory=False
)

df["consommation_kWh"] = (
    df["consommation_kWh"]
      .astype(str)
      .str.replace("\xa0", "", regex=False)
      .str.replace(",", ".", regex=False)
)
df["consommation_kWh"] = pd.to_numeric(df["consommation_kWh"], errors="coerce")
df = df[df["lib_annee"] != "Juillet 2023 - Juillet 2024"]

# ==============================
# 2) Définir les rubriques
# ==============================
rubriques = {
    "Chauffage": ["Chauffage électrique", "Chaudières", "Poêles"],
    "Eau chaude": ["Eau chaude sanitaire"],
    "Électroménagers": [
        "Réfrigérateur", "Réfricongélateur", "Congélateur", "Cave à vin", "Chambre froide",
        "Lave linge", "Lave vaisselle", "Sèche linge",
        "Plaques cuisson", "Cuisinières", "Fours", "Mini_Fours", "Four Micro-ondes", "Multicuiseurs",
        "Hottes", "Bouilloires", "Cafetière_filtre", "Cafetière_expresso", "Divers cuisine",
        "Piscines", "Pompes", "Tondeuse", "Nettoyage_sols", "Repassage"
    ],
    "Électronique + multimédia": [
        "Téléviseurs", "Box TV", "Console de jeux", "Periph_multimedia", "Audio_TV",
        "Hifi", "Enceintes", "Box Internet", "Périph_Internet_réseaux",
        "Ordi_portables", "Ordi_fixes", "Imprimantes", "Périph_info_bureautique",
        "Tablettes_smartph"
    ],
    "Éclairage + ventilation": ["Eclairage", "Ventilation", "Clim_fixe", "Clim_mob_rafraich_Déshum"],
    "Mobilité + divers": ["Mobilité_électrique", "Sécurité", "Santé", "Loisirs"]
}

# ==============================
# 3) Récupérer rubrique depuis l’URL (query params)
# ==============================
from urllib.parse import unquote

def get_query_param(name: str, default: str) -> str:
    """
    Lit un paramètre d'URL de façon compatible :
    - préfère st.query_params (nouvelles versions),
    - fallback sur st.experimental_get_query_params (anciennes),
    - gère str vs list[str],
    - décode accents/espaces.
    """
    params = getattr(st, "query_params", None)
    if params is None:  # très anciennes versions
        params = st.experimental_get_query_params()
    # Mapping-like dans tous les cas
    val = params.get(name, default)
    if isinstance(val, (list, tuple)):
        val = val[0] if val else default
    return unquote(str(val)) if val is not None else default

options = list(rubriques.keys())
rubrique_defaut = get_query_param("rubrique", options[0])

try:
    idx_default = options.index(rubrique_defaut)
except ValueError:
    idx_default = 0  # fallback si valeur inconnue

rubrique = st.selectbox("Choisissez une rubrique :", options=options, index=idx_default)


# ==============================
# 4) Construire tableau
# ==============================
appareils = rubriques[rubrique]
df_detail = (
    df[df["appareil"].isin(appareils)]
    .groupby("appareil", as_index=False)["consommation_kWh"].sum()
)
df_detail["%"] = (df_detail["consommation_kWh"] / df_detail["consommation_kWh"].sum() * 100).round(1)

df_detail = df_detail.reset_index(drop=True)

df_affichage = df_detail.reset_index(drop=True)

st.dataframe(
    df_affichage.style.format({
        "consommation_kWh": "{:,.0f}",
        "%": "{:.1f}"
    }),
    use_container_width=True,
    hide_index=True  # 🔑 cache l’index
)

# ==============================
# 5) Bouton revenir
# ==============================
if st.button("⬅️ Revenir à la page principale"):
    st.markdown(
        "<meta http-equiv='refresh' content='0; url=../etiquette1'>",
        unsafe_allow_html=True
    )




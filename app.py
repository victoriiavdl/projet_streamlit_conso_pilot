from pathlib import Path
import streamlit as st
from pages import etiquette1, etiquette2, profil_simulation
import plotly.express as px

# --- Page config ---
st.set_page_config(page_title="Comparateur Énergie", layout="centered")

st.markdown("""
<style>
.stApp { background-color: #0C2340 !important; }

/* Zoom logiciel (Chrome/Edge) */
html { zoom: 1.15; }

/* Élargir la zone de contenu */
.main .block-container { max-width: 1400px; padding-top: 2rem; }

.title {
    font-size: 35px;
    text-align: center;
    color: white;
    font-weight: bold;
}
.highlight { color: #FFB800; }

.custom-box {
    background-color: white;
    padding: 40px 0;
    border-radius: 10px;
    text-align: center;
    cursor: pointer;
    transition: 0.3s;
    border: 3px solid transparent;
    font-size: 20px;      
    line-height: 1.2;
    font-weight: bold;
}
.custom-box:hover { border: 3px solid #FFB800; }

/* 🔹 Supprimer soulignement sur les liens */
a {
    text-decoration: none !important;
    color: inherit !important;
}

.compare-button {
    background-color: #FFB800;
    color: white;
    font-weight: bold;
    padding: 15px;
    border: none;
    border-radius: 30px;
    width: 100%;
    font-size: 18px;
    cursor: pointer;
}
body { background-color: #0C2340; }

.icon {
    font-size: 40px;
    margin-bottom: 10px;
}
</style>
""", unsafe_allow_html=True)

# --- Session ---
if "page" not in st.session_state:
    st.session_state["page"] = "home"


# --- Chargement du logo ---
logo_path = Path("images/logo.jpg")

if logo_path.exists():
    st.image(str(logo_path), width=300)
else:
    st.warning("⚠️ Logo non trouvé — vérifie le dossier 'images/'")

st.markdown(
    '<div class="title">OPTIMISEZ VOS HEURES DE CONSOMMATION<br>'
    '<span class="highlight">RÉDUISEZ VOS FACTURES D’ÉLECTRICITÉ</span></div>',
    unsafe_allow_html=True
)

# --- Progress bar (visuelle) ---
st.markdown("""
<div style="margin: 30px auto; width: 80%; height: 4px; background-color: #ccc;">
    <div style="width: 20%; height: 100%; background-color: #FFB800;"></div>
</div>
""", unsafe_allow_html=True)

# --- Navigation avec HTML ---
col1, col2 = st.columns(2)

with col1:
    st.markdown('''
    <a href="/etiquette1" target="_self">
        <div class="custom-box">
            <div class="custom-text">Comment consomme un foyer<br>en France ?</div>
        </div>
    </a>
    ''', unsafe_allow_html=True)

with col2:
    st.markdown('''
    <a href="/etiquette2" target="_self">
        <div class="custom-box">
            <div class="custom-text">Pourquoi passer au système<br>heures pleines / heures creuses ?</div>
        </div>
    </a>
    ''', unsafe_allow_html=True)


# --- Bouton jaune ---
st.markdown('<br><br><a href="/profil_simulation" target="_self"><button class="compare-button">SIMULATION PERSONNALISÉE ➜</button></a>', unsafe_allow_html=True)

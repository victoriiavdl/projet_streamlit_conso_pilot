import streamlit as st
import plotly.express as px

st.set_page_config(page_title="Simulation HP/HC – ConsoPilot", layout="centered")

# ============================
# 🎛️ Question
# ============================
st.markdown("## 🔍 Simulation personnalisée")
st.write("Avez-vous un contrat **Heures Pleines / Heures Creuses** ?")

choix = st.radio(
    "Sélectionnez une option :",
    ["Oui", "Non"],
    index=None,
    key="contrat_hphc"
)

# ============================
# 📢 Redirection auto selon le choix
# ============================
if choix == "Non":
    cible = "./Cas1_pas_HC"
    st.markdown(f"<meta http-equiv='refresh' content='0; url={cible}'>", unsafe_allow_html=True)

elif choix == "Oui":
    cible = "./Cas2_HC"
    st.markdown(f"<meta http-equiv='refresh' content='0; url={cible}'>", unsafe_allow_html=True)

# ============================
# 🔙 Bouton retour
# ============================
if st.button("⬅️ Revenir à la page précédente"):
    st.markdown("<meta http-equiv='refresh' content='0; url=./'>", unsafe_allow_html=True)

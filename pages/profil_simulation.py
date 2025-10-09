import streamlit as st
import pandas as pd
import plotly.express as px

def main():
    st.set_page_config(page_title="Cas 1 – Pas encore en HC", layout="wide")

    st.markdown("""            
    <style>
                
    .block-container {
        padding-top: 4rem !important;   /* Par défaut ≈ 6rem, on réduit à 1 */
    }   
    </style>
    """, unsafe_allow_html=True)

    # ==============================
    # 🟦 Bandeau d'accueil
    # ==============================
    st.markdown("""
    <div style="padding:15px; border-radius:12px; background-color:#F0F4FF; border:1px solid #F0F4FF;">
        <h4 style="color: #0C2340; font-size:30px;">ℹ️ Bienvenue dans la simulation</h4>
        <p style="color: #0C2340; font-size:20px;">
        Merci de remplir toutes les rubriques ci-dessous. Cela nous permet de mieux comprendre votre profil de consommation.<br>
        ⏱️ Pas d’inquiétude, cela prend moins de <b>2 minutes</b> !
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # ==============================
    # ⚙️ Gestion des états d'ouverture
    # ==============================
    if "expander_open" not in st.session_state:
        st.session_state.expander_open = {
            "contrat": True,
            "profil": False,
            "usages": False
        }

    def fermer_et_ouvrir(fermer, ouvrir=None):
        """Ferme un expander et (optionnellement) en ouvre un autre."""
        for key in st.session_state.expander_open.keys():
            st.session_state.expander_open[key] = False
        if ouvrir:
            st.session_state.expander_open[ouvrir] = True

    # ==============================
    # 🧩 Rubriques alignées
    # ==============================
    col1, col2, col3 = st.columns(3)

    # === 📑 Contrat d’électricité ===
    with col1:
        with st.expander("📑 Contrat d’électricité", expanded=st.session_state.expander_open["contrat"]):
            periode = st.radio(
                "Souhaitez-vous renseigner vos données mensuelles ou annuelles ?",
                ["Mensuelle", "Annuelle"], horizontal=True
            )

            if periode == "Mensuelle":
                budget = st.number_input(" Budget mensuel actuel (€)", min_value=0, value=100, step=10)
            else:
                budget = st.number_input(" Budget annuel actuel (€)", min_value=0, value=1200, step=50)

            contacteur_hphc = st.checkbox(
                "🔌 J’ai un contacteur sur mon tableau électrique (HP/HC)",
                value=False,
                help="Un contacteur déclenche automatiquement le chauffe-eau pendant les heures creuses."
            )

            st.caption(" Ce budget servira à comparer votre facture actuelle avec la simulation HP/HC.")

            st.button("Terminé", key="done_contrat", on_click=lambda: fermer_et_ouvrir("contrat", "profil"))

    # === 👤 Profil du foyer ===
    with col2:
        with st.expander("👤 Profil du foyer", expanded=st.session_state.expander_open["profil"]):
            personnes = st.slider(" Nombre de personnes", 1, 8, 1)
            logement = st.radio(" Type de logement", ["Appartement", "Maison"], index=None)

            if periode == "Mensuelle":
                mois = st.selectbox(
                    " Mois de l’année",
                    ["— Sélectionnez —","Janvier","Février","Mars","Avril","Mai","Juin",
                    "Juillet","Août","Septembre","Octobre","Novembre","Décembre"]
                )
            else:
                mois = None

            teletravail = st.slider(" Télétravail (jours/semaine)", 0, 5, 0)
            we_maison = st.slider(" Week-ends à la maison (par mois)", 0, 4, 0)

            vacances = st.radio(
                " Vacances ce mois-ci ?",
                ["Non", "Oui, hors de chez moi", "Oui, mais je reste chez moi"], index=0
            )

            vacances_duree = 0
            coupe_ce_vac = False
            if vacances != "Non":
                vacances_duree = st.slider("Durée des vacances (jours)", 1, 30, 7)
                if vacances == "Oui, hors de chez moi":
                    coupe_ce_vac = st.checkbox("🔌 Je coupe le chauffe-eau pendant mes vacances", value=True)

            st.button("Terminé", key="done_profil", on_click=lambda: fermer_et_ouvrir("profil", "usages"))

    # === ⚙️ Usages électroménagers ===
    with col3:
        with st.expander("⚙️ Usages électroménagers", expanded=st.session_state.expander_open["usages"]):
            cycles_ll = st.slider("🧺 Lave-linge (cycles / semaine)", 0, 14, 0)
            cycles_lv = st.slider("🍽️ Lave-vaisselle (cycles / semaine)", 0, 14, 0)
            cycles_sl = st.slider("👕 Sèche-linge (cycles / semaine)", 0, 14, 0)

            hc_cycles = st.checkbox(
                " Je fais la majorité de mes cycles (LL / LV / SL) pendant les heures creuses",
                value=False
            )

            chauffe_eau = st.radio(
                " Chauffe-eau", ["Automatique", "Manuel", "Non électrique"], index=None
            )

            ve = st.checkbox(
                "Je possède une voiture électrique (recharge à domicile)",
                value=False
            )
            ve_kwh_annuel = 2600 if ve else 0
            hc_ratio_ve = 0.70 if ve else 0.0

            st.button("Terminé", key="done_usages", on_click=lambda: fermer_et_ouvrir("usages", None))

    # ==============================
    # 🔘 Bouton final centré
    # ==============================
    st.markdown("---")
    st.markdown(
        "<h4 style='text-align:center;'>Prêt à lancer la simulation ?</h4>",
        unsafe_allow_html=True
    )
    st.markdown(
        "<p style='text-align:center;color:#1E2B47;'>Toutes vos informations sont enregistrées localement et serviront uniquement à l’estimation.</p>",
        unsafe_allow_html=True
    )

    # ==============================
    # 🎯 Bouton parfaitement centré et fonctionnel
    # ==============================
    col1, col2, col3 = st.columns([1.6, 0.6, 1.5])
    with col2:
        bouton = st.button("🧮 Faire le calcul maintenant", use_container_width=False)

    # Placeholder pour afficher les erreurs centrées
    error_placeholder = st.empty()

    if bouton:
        # --- Vérification d'un champ manquant ---
        champs_vides = []
        if logement is None:
            champs_vides.append("le type de logement")
        if chauffe_eau is None:
            champs_vides.append("le type de chauffe-eau")
        if cycles_ll is None or cycles_lv is None or cycles_sl is None:
            champs_vides.append("la fréquence d’utilisation des appareils électroménagers")

        if champs_vides:
            message = "⚠️ Merci de renseigner les champs avant de lancer la simulation."
            with error_placeholder.container():
                st.markdown(
                    f"""
                    <div style='display:flex; justify-content:center; margin-top:10px;'>
                        <div style='background-color:#fdecea; color:#611a15; 
                                    border:1px solid #f5c2c0; border-radius:8px; 
                                    padding:10px 20px; font-size:15px; 
                                    box-shadow:0 2px 6px rgba(0,0,0,0.1); 
                                    width:fit-content; text-align:center;'>
                            {message}
                        </div>
                    </div>
                    """, unsafe_allow_html=True
                )

        else:
            # --- Si tout est bien rempli ---
            st.session_state["profil_data"] = {
                "periode": periode,
                "budget": budget,
                "contacteur_hphc": contacteur_hphc,
                "personnes": personnes,
                "logement": logement,
                "mois": mois,
                "teletravail": teletravail,
                "we_maison": we_maison,
                "vacances": vacances,
                "vacances_duree": vacances_duree,
                "coupe_ce_vac": coupe_ce_vac,
                "chauffe_eau": chauffe_eau,
                "hc_cycles": hc_cycles,
                "ve": ve,
                "ve_kwh_annuel": ve_kwh_annuel,
                "cycles_ll": cycles_ll,
                "cycles_lv": cycles_lv,
                "cycles_sl": cycles_sl,
            }
            st.switch_page("pages/resultats_simulation.py")


    # ==============================
    # 💅 Style du bouton
    # ==============================
    st.markdown("""
    <style>
    div.stButton > button {
        background-color:#F0F4FF !important;
        color:#0C2340 !important;
        border:none !important;
        border-radius:10px !important;
        font-size:17px !important;
        padding:12px 28px !important;
        cursor:pointer !important;
        box-shadow:0 4px 10px rgba(0,0,0,0.15) !important;
        display:flex !important;
        justify-content:center !important;
        align-items:center !important;
    }
    div.stButton > button:hover {
        background-color:#FFB800 !important;
        color:#0C2340 !important;
    }
    </style>
    """, unsafe_allow_html=True)

    # ==============================
    # 💅 Style global des petits boutons "Terminé"
    # ==============================
    st.markdown("""
    <style>
    /* 🔹 Style général des boutons Streamlit */
    div.stButton > button {
        background-color: #F0F4FF !important;
        color: #0C2340 !important;
        border: 1px solid #D6E0FF !important;
        border-radius: 6px !important;
        font-size: 15px !important;
        font-weight: 500 !important;
        padding: 3px 10px !important; /* ✅ plus fin et plus court */
        cursor: pointer !important;
        box-shadow: 0 2px 4px rgba(0,0,0,0.08) !important;
        transition: all 0.2s ease-in-out !important;
    }

    /* 🔹 Hover plus léger */
    div.stButton > button:hover {
        background-color: #FFB800 !important;
        color: white !important;
        border: 1px solid #E0C067 !important;
        box-shadow: 0 3px 6px rgba(0,0,0,0.12) !important;
    }

    /* 🔹 Réduction de la marge interne autour des boutons */
    div.stButton {
        margin-top: 8px !important;
        margin-bottom: 2px !important;
    }
    </style>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
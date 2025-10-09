import streamlit as st
import pandas as pd
import plotly.express as px

def main():
    st.set_page_config(page_title="Étiquette 2 – Analyse HP vs HC", layout="wide")

    st.markdown("""
    <style>

    /* =====================================
    🧭 STRUCTURE GLOBALE & MISE EN PAGE
    ===================================== */
    .block-container {
        padding-top: 2rem !important;  /* Réduit l’espace haut de la page */
    }

    .stApp {
        background-color: #FFFFFF !important;  /* Fond global blanc */
        color: #333333 !important;              /* Couleur texte par défaut */
    }

    /* =====================================
    🖋️ TYPOGRAPHIE & COULEURS GLOBALES
    ===================================== */
    h1, h2, h3, h4, h5, h6 {
        color: #0C2340 !important;   /* Titres en bleu marine */
        font-weight: 700 !important;
    }
    p, span, label, div {
        color: #333333 !important;   /* Texte gris foncé */
    }

    /* =====================================
    🎛️ RADIO BUTTONS (Type logement)
    ===================================== */
    div[role="radiogroup"] div[aria-checked="true"] svg {
        fill: #E63946 !important;    /* Point intérieur rouge */
    }
    div[role="radiogroup"] div[aria-checked="true"] path {
        stroke: #E63946 !important;  /* Contour rouge */
    }
    div[data-testid="stRadio"] input:checked + div[data-testid="stMarkdownContainer"] {
        color: #E63946 !important;   /* Texte rouge du choix actif */
        font-weight: 600 !important;
    }

    /* =====================================
    🎚️ SLIDERS (pourcentage HC & nombre)
    ===================================== */
    /* Barre active */
    div[data-testid="stSlider"] .st-emotion-cache-16txtl3 {
        background-color: #E63946 !important;  /* Ligne rouge */
    }
    /* Curseur rond */
    div[data-testid="stSlider"] .st-emotion-cache-10y5sf6 {
        background-color: #E63946 !important;  /* Rond rouge */
        border: 2px solid #E63946 !important;
    }
    /* Barre inactive */
    [data-testid="stSlider"] > div > div > div > div {
        background-color: #EEE !important;
    }

    /* =====================================
    🧩 CARTES / BLOCS STRUCTURÉS
    ===================================== */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background: #F9FAFB !important;
        border: 1px solid #E5E7EB !important;
        border-radius: 16px;
        padding: 24px 28px;
        margin: 10px 0 25px 0;
        box-shadow: 0 6px 18px rgba(0,0,0,0.08);

        /* ✅ Pour aligner les encadrés colorés en bas */
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }

    /* =====================================
    💬 ENCADRÉS INFO / SUCCESS / WARNING
    ===================================== */
    [data-testid="stInfo"],
    [data-testid="stSuccess"],
    [data-testid="stWarning"] {
        margin-top: auto !important;             /* Fixé en bas du bloc */
        border-radius: 10px !important;
        border: 1px solid #E0E0E0 !important;
        box-shadow: 0 2px 6px rgba(0,0,0,0.05);
    }

    /* =====================================
    ⚙️ FILTRES COMPACTÉS
    ===================================== */
    .filters p {
        margin-top: 0.15rem;
        margin-bottom: 0.35rem;
    }
    .filters div[data-testid="stRadio"],
    .filters div[data-testid="stSlider"] {
        margin-top: 0.2rem;
        margin-bottom: 0.6rem;
    }

    </style>
    """, unsafe_allow_html=True)


    # ============================
    # En-tête
    # ============================
    st.markdown("# Pourquoi passer aux heures pleines/heures creuses ? ")
    st.markdown("Découvrez l’impact concret sur la facture et sur l’environnement.")

    with st.expander("🔍 En savoir plus sur les Heures Pleines / Heures Creuses"):

        col1, col2, col3 = st.columns(3)

        with col1:
            with st.expander("Comment fonctionne le système HP/ HC ?"):
                st.markdown("""
    Le système **Heures Pleines / Heures Creuses (HP/HC)** repose sur l’alternance de deux périodes de consommation d’électricité : 

    - **Heures Pleines (HP)** → moments de forte demande, généralement la journée et en début de soirée.
    - **Heures Creuses (HC)** → moments où la demande est plus faible, historiquement situés la nuit.

    Depuis le **1er novembre 2025**, le dispositif évolue :  
    les **8 heures creuses quotidiennes** sont désormais réparties sur **deux périodes distinctes** :
    - 🕐 **La nuit : entre 23h et 7h**, avec **au moins 5 heures consécutives**.  
    - 🌞 **La journée : entre 11h et 17h**, avec **jusqu’à 3 heures creuses**.  

    > Les plages horaires du matin (7h–11h) et du soir (17h–23h), historiquement utilisées, seront progressivement supprimées.

    📅 **Adaptation saisonnière :**  
    - En **été (1er avril – 31 octobre)** → davantage d’heures creuses en journée pour profiter du **pic de production solaire**.  
    - En **hiver (1er novembre – 31 mars)** → heures creuses principalement la **nuit**, lorsque la production solaire est plus faible.  

    ℹ️ **À savoir :** environ **11 millions de foyers** sont concernés par ce changement.  
    Les nouvelles plages horaires seront **progressivement attribuées de novembre 2025 à fin 2027**.  
    > Les horaires exacts restent définis par le contrat et la zone géographique.
    """)

        with col2:
            with st.expander("Quels sont les tarifs moyens et comment sont-ils fixés ?"):
                st.markdown("""
    Les tarifs varient selon le moment de la journée :  

    - **Heures Pleines (HP)** → environ **0,27 €/kWh**  
    - **Heures Creuses (HC)** → environ **0,21 €/kWh**

    Ces valeurs correspondent aux **tarifs réglementés moyens 2025** pour un compteur 6 kVA (option HP/HC).  
    Elles peuvent légèrement varier selon le fournisseur, la puissance souscrite et la région.

    ⚙️ **Pourquoi cette différence de prix ?**  
    Le tarif plus bas des heures creuses incite à **consommer lorsque la demande est faible**, ce qui aide à :
    - **mieux répartir la consommation sur la journée**,  
    - **stabiliser la production électrique**,  
    - et **éviter la surcharge du réseau** pendant les pics d’activité.

    💡 En optimisant ses usages (chauffe-eau, lave-linge, sèche-linge, etc.) pendant ces créneaux, un foyer peut **réduire significativement sa facture annuelle d’électricité**.
    """)
                
        with col3:
                with st.expander("Pourquoi ce dispositif a-t-il été créé et à quoi sert-il ?"):
                    st.markdown("""
    Le dispositif HP/HC a été conçu pour **mieux équilibrer la production et la consommation d’électricité** en France.  
    De nombreuses centrales (nucléaires, hydrauliques, renouvelables) produisent **en continu**, même la nuit.  
    ➡️ Il arrive donc que la production dépasse la demande, ce qui crée un **surplus d’électricité**.

    Les heures creuses encouragent les particuliers à **décaler leur consommation** pendant les périodes où la demande est faible, afin de :
    - **réduire le gaspillage d’électricité produite**,  
    - **soulager le réseau électrique** lors des pics,  
    - **valoriser la production bas-carbone** (notamment solaire en journée),  
    - et **réaliser des économies** sur leur facture d’électricité.

    Ce rééquilibrage devient encore plus pertinent avec la **transition énergétique**, car il s’adapte à la montée des énergies renouvelables, plus variables dans le temps.  

    En résumé, ce dispositif profite à la fois **aux consommateurs, au réseau électrique et à la planète** 🌍.
    """)

                    
    @st.cache_data
    def load_logement():
        """Charge la base de consommation par type de logement."""
        chemin_logement = (
            r"C:/Users/victo/Documents/cours_mosef/cours_base_de_donnees_dashboards/"
            "bases_de_donnees/etiquette1/consommation_logement.csv"
        )
        return pd.read_csv(chemin_logement, sep=";")

    df_logement = load_logement()

    # ============================
    # ⚙️ Tarifs de référence (à placer avant les colonnes)
    # ============================
    prix_hp = 0.27  # €/kWh
    prix_hc = 0.21  # €/kWh

    # ==============================
    # 🎨 STYLE GLOBAL STRUCTURÉ (compatible Streamlit)
    # ==============================
    st.markdown("""
    <style>
    /* --- Fond global blanc --- */
    .stApp { background-color: #FFFFFF !important; }

    /* --- Titres --- */
    h1, h2, h3, h4, h5, h6 { color: #0C2340 !important; }
    p, span, label, div { color: #333333 !important; }

    /* --- Cartes Streamlit (container avec border=True) --- */
    [data-testid="stVerticalBlockBorderWrapper"] {
    background: #F9FAFB !important;
    border: 1px solid #E5E7EB !important;
    border-radius: 16px;
    padding: 24px 28px;
    margin: 10px 0 25px 0;
    box-shadow: 0 6px 18px rgba(0,0,0,0.08);
    }

    /* --- Encadrés info/success --- */
    [data-testid="stInfo"], [data-testid="stSuccess"] {
    border-radius: 10px !important;
    border: 1px solid #E0E0E0 !important;
    box-shadow: 0 2px 6px rgba(0,0,0,0.05);
    }

    /* --- Zone filtres compacte --- */
    .filters p {
    margin-top: 0.15rem;
    margin-bottom: 0.35rem;
    }
    .filters div[data-testid="stRadio"],
    .filters div[data-testid="stSlider"] {
    margin-top: 0.2rem;
    margin-bottom: 0.6rem;
    }
                
                
    </style>
    """, unsafe_allow_html=True)

    # ==============================
    # 🧩 Hauteurs personnalisables par carte
    # ==============================
    HEIGHT_FILTERS = 450        # Colonne 1 – filtres (gauche)
    HEIGHT_FACTURE = 510        # Colonne 2 – comparatif (centre)
    HEIGHT_IMPACT  = 340       # Colonne 3 – impact écologique (droite)

    # ==============================
    # 🌍 Colonnes principales
    # ==============================
    col1, col2, col3 = st.columns([1, 2, 1])

    # === FILTRES ===
    with col1:
        with st.container(border=True, height=HEIGHT_FILTERS):

            st.markdown("**Type de logement**")
            logement = st.radio(
                "", df_logement["Type_logement"].unique(),
                key="logement", label_visibility="collapsed"
            )

            st.markdown("**Nombre de personnes**")
            nb_personnes = st.slider(
                "", 1, 4, 2,
                key="nb_personnes", label_visibility="collapsed"
            )

            st.markdown("**% de consommation en HC**")
            part_hc = st.slider(
                "", 0, 100, 40, step=5,
                key="part_hc", label_visibility="collapsed"
            ) / 100

            st.caption("Pour qu’un contrat HC soit rentable, il faut décaler ≥ 30 % de sa consommation en heures creuses.")

            conso_annuelle = df_logement[
                (df_logement["Type_logement"] == logement) &
                (df_logement["Nb_personnes"] == nb_personnes)
            ]["Conso_kWh"].values[0]

            st.info(f"📊 Conso estimée : **{conso_annuelle:.0f} kWh/an**")


    # === FACTURE ===
    with col2:
        with st.container(border=True, height=HEIGHT_FACTURE):
            st.markdown("""
            **💶 Comparatif des dépenses annuelles : HP seul vs mix HP/HC**  
            <p style="margin-top:-25px; margin-left:25px; font-style:italic; color:#555;">
            (en € / an)
            </p>
            """, unsafe_allow_html=True)

            facture_hp = conso_annuelle * prix_hp
            facture_mix = conso_annuelle * ((1 - part_hc) * prix_hp + part_hc * prix_hc)
            economie = facture_hp - facture_mix

            df_facture = pd.DataFrame({
                "Scénario": ["100 % HP", f"Mix HP/HC ({int((1-part_hc)*100)}/{int(part_hc*100)})"],
                "Facture annuelle (€)": [facture_hp, facture_mix]
            })

            fig = px.bar(
                df_facture,
                x="Scénario",
                y="Facture annuelle (€)",
                text="Facture annuelle (€)",
                color="Scénario",
                color_discrete_sequence=["#0C2340", "#FFB800"],
                height=350
            )

            fig.update_traces(
                texttemplate="€ %{y:.0f}",
                textposition="outside",
                width=0.4
            )
            fig.update_layout(
                yaxis=dict(range=[0, 2500], title="€ / an"),
                showlegend=False,
                margin=dict(t=30, b=30, l=20, r=20)
            )

            st.plotly_chart(fig, use_container_width=True)
            st.success(f"💡 Avec **{int(part_hc*100)} %** en HC, économie ≈ **{economie:.0f} € / an.**")


    # === IMPACT ÉCOLOGIQUE ===
    with col3:
        with st.container(border=True, height=HEIGHT_IMPACT ):
            st.markdown("**🌍 Impact écologique**")

            co2_hp, co2_hc = 60, 30
            emissions_hp = conso_annuelle * co2_hp / 1000
            emissions_mix = ((1 - part_hc) * conso_annuelle * co2_hp + part_hc * conso_annuelle * co2_hc) / 1000
            gain_co2 = emissions_hp - emissions_mix
            equiv_km = gain_co2 / 0.17

            st.metric("HP seul", f"{emissions_hp:.0f} kgCO₂/an")
            st.metric(f"HP/HC ({int(part_hc*100)} %)", f"{emissions_mix:.0f} kgCO₂/an")
            st.warning(
                f"✨ Gain : **{gain_co2:.0f} kgCO₂/an**  \n"
                f"= **{equiv_km:.0f} km** en voiture thermique 🚗"
            )

    # ==============================
    # 🔙 Bouton retour à l'accueil (app.py)
    # ==============================
    col_retour, col_vide = st.columns([0.2, 1])
    with col_retour:
        if st.button("Retour à l'accueil", use_container_width=True):
            st.switch_page("app.py")


if __name__ == "__main__":
    main()
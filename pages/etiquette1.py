import pandas as pd
import streamlit as st
import plotly.express as px
from streamlit_plotly_events import plotly_events
import glob
from urllib.parse import quote


def main():
    st.set_page_config(page_title="Étiquette 1 – Consommation", layout="wide")

    # ==============================
    # 🎨 STYLE cohérent avec l’étiquette 2
    # ==============================

    st.markdown("""            
    <style>
                
    .block-container {
        padding-top: 2rem !important;   /* Par défaut ≈ 6rem, on réduit à 1 */
    }
                
    .stApp { background:#FFFFFF !important; }
    h1,h2,h3,h4,h5,h6 { color:#0C2340 !important; }
    p,span,label,div { color:#333 !important; }
    [data-testid="stVerticalBlockBorderWrapper"] {
    background:#F9FAFB !important;
    border:1px solid #E5E7EB !important;
    border-radius:16px;
    padding:18px 22px;
    margin-bottom:8px;
    box-shadow:0 6px 18px rgba(0,0,0,0.08);
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
    min-height: 370px !important;   /* 🔥 ou 350px si tu veux */
    }
            
    </style>
    """, unsafe_allow_html=True)

    # ==============================
    # 📊 Données
    # ==============================
    @st.cache_data
    def load_data():
        df = pd.read_csv(
            r"C:/Users/victo/Documents/cours_mosef/cours_base_de_donnees_dashboards/bases_de_donnees/etiquette1/elecdom_conso_annuelles_update5.csv",
            sep=";", encoding="utf-8", low_memory=False
        )
        df["consommation_kWh"] = (
            df["consommation_kWh"].astype(str)
            .str.replace("\xa0", "", regex=False)
            .str.replace(",", ".", regex=False)
        )
        df["consommation_kWh"] = pd.to_numeric(df["consommation_kWh"], errors="coerce")
        df = df[df["lib_annee"] != "Juillet 2023 - Juillet 2024"]
        return df

    # --- Chargement depuis le cache ---
    df = load_data()

    rubriques = {
        "Chauffage": ["Chauffage électrique", "Chaudières", "Poêles"],
        "Eau chaude": ["Eau chaude sanitaire"],
        "Électroménagers": [
            "Réfrigérateur","Réfricongélateur","Congélateur","Cave à vin","Chambre froide",
            "Lave linge","Lave vaisselle","Sèche linge","Plaques cuisson","Cuisinières","Fours","Mini_Fours",
            "Four Micro-ondes","Multicuiseurs","Hottes","Bouilloires","Cafetière_filtre","Cafetière_expresso",
            "Divers cuisine","Piscines","Pompes","Tondeuse","Nettoyage_sols","Repassage"
        ],
        "Électronique + multimédia": [
            "Téléviseurs","Box TV","Console de jeux","Periph_multimedia","Audio_TV","Hifi","Enceintes",
            "Box Internet","Périph_Internet_réseaux","Ordi_portables","Ordi_fixes","Imprimantes",
            "Périph_info_bureautique","Tablettes_smartph"
        ],
        "Éclairage + ventilation": ["Eclairage","Ventilation","Clim_fixe","Clim_mob_rafraich_Déshum"],
        "Mobilité + divers": ["Mobilité_électrique","Sécurité","Santé","Loisirs"]
    }

    # ==============================
    # En-tête
    # ==============================
    st.markdown("# Répartition et analyse de la consommation électrique en France")
    st.markdown("Visualisez la répartition, l’évolution saisonnière et la consommation moyenne selon le type de foyer.")

    # ==============================
    # Disposition finale équilibrée sur une page (avec redirection camembert)
    # ==============================
    col_gauche, col_droite = st.columns([1.3, 1.7])

    # ----------- A LA VERTICAL A GAUCHE : Camembert interactif -----------
    with col_gauche:
        # Initialisation de l’état
        if "rubrique_choisie" not in st.session_state:
            st.session_state.rubrique_choisie = None

        # === BLOC 1 : Répartition de la consommation ===
        # Hauteur dynamique : petite au départ, grande après clic
        hauteur_container = 420 if st.session_state.rubrique_choisie is None else 657

        with st.container(border=True, height=hauteur_container):
            st.markdown("""
            **📊 Comment se répartit la consommation électrique d’un foyer ?**  
            <p style="margin-top:-25px; margin-left:25px; font-style:italic; color:#555;">
            (en &#37; de la consommation totale moyenne des foyers)
            </p>
            """, unsafe_allow_html=True)

            # --- Deux colonnes internes ---
            col_filtre, col_camembert = st.columns([0.8, 1.2], gap="small")
            with col_filtre:
                annees = df["lib_annee"].unique().tolist()  # garde l’ordre d’origine
                options = ["Toutes"] + annees

                choix = st.selectbox(
                    "Années :",
                    options,
                    index=1 if len(options) > 1 else 0,   # par défaut la 1ʳᵉ vraie année
                    label_visibility="visible",
                    key="annees_repartition_select"
                )

                # Filtrage
                if choix == "Toutes":
                    df_filtered = df[df["appareil"] != "Général"]
                else:
                    df_filtered = df[(df["lib_annee"] == choix) & (df["appareil"] != "Général")]

                # Agrégations inchangées
                resultats = []
                for rubrique, liste_appareils in rubriques.items():
                    conso = df_filtered[df_filtered["appareil"].isin(liste_appareils)]["consommation_kWh"].sum()
                    if conso > 0:
                        resultats.append((rubrique, conso))

                df_rubriques = pd.DataFrame(resultats, columns=["Rubrique", "Consommation_KWh"])

                # Sécuriser les valeurs
                df_rubriques["Consommation_KWh"] = pd.to_numeric(df_rubriques["Consommation_KWh"], errors="coerce")
                df_rubriques = df_rubriques[df_rubriques["Consommation_KWh"] > 0]

                if df_rubriques.empty:
                    st.info("Pas de données pour cette période.")
                else:
                    total = df_rubriques["Consommation_KWh"].sum()

                    # 1) Calculer le % à partir des kWh
                    df_rubriques["pct"] = (df_rubriques["Consommation_KWh"] / total * 100).round(1)

                    # 2) Normaliser si tu veux piloter le donut EXACTEMENT par tes %
                    df_rubriques["pct_norm"] = df_rubriques["pct"] / df_rubriques["pct"].sum() 

                with col_camembert:
                    fig = px.pie(
                        df_rubriques,
                        values="Consommation_KWh",
                        names="Rubrique",
                        hole=0.35,
                        color_discrete_sequence=[
                            "#FFB800", "#0C2340", "#1f77b4", "#4CAF50", "#9b59b6", "#e74c3c"
                        ]
                    )
                    fig.update_traces(
                        text=df_rubriques["pct"].astype(str) + " %",
                        textinfo="text",
                        textposition="inside",
                        hovertemplate="<b>%{label}</b><br>Part : %{text}"
                    )
                    fig.update_layout(
                        showlegend=False,
                        height=260,
                        margin=dict(t=10, b=0, l=0, r=0),
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)",
                        font=dict(color="#0C2340", size=12)
                    )

                    selected_points = plotly_events(
                        fig,
                        select_event=True,
                        override_height=280,
                        key="pie_events_card_compact"
                    )

            # ✅ 👉 Texte sous le camembert (déplacé ici)
            if st.session_state.rubrique_choisie is None:
                st.markdown(
                    """
                    <p style="
                        color:#555;
                        font-style:italic;
                        font-size:15px;
                    ">
                    👉 Cliquez sur une catégorie pour afficher le détail de la consommation
                    </p>
                    """,
                    unsafe_allow_html=True
                )

            # 🎯 Clic sur le camembert → Mémorisation
            if selected_points:
                idx = selected_points[0]["pointNumber"]
                st.session_state.rubrique_choisie = df_rubriques.iloc[idx]["Rubrique"]

            # --- Contenu dynamique ---
            if st.session_state.rubrique_choisie is not None:
                rubrique = st.session_state.rubrique_choisie
                st.markdown(f"**Détail de la rubrique : {rubrique}**")

                appareils = rubriques.get(rubrique, [])
                
                # --- Appliquer le filtre d’année sélectionnée ---
                if choix == "Toutes":
                    df_filtered_detail = df[df["appareil"].isin(appareils)]
                else:
                    df_filtered_detail = df[
                        (df["lib_annee"] == choix) &
                        (df["appareil"].isin(appareils))
                    ]

                # --- Calcul de la conso moyenne par appareil ---
                df_rubrique_detail = (
                    df_filtered_detail.groupby("appareil", as_index=False)["consommation_kWh"]
                    .mean()  # moyenne par appareil (et non somme)
                    .sort_values("consommation_kWh", ascending=False)
                )

                # Nettoyage
                df_rubrique_detail = df_rubrique_detail[
                    df_rubrique_detail["consommation_kWh"].notna() &
                    (df_rubrique_detail["consommation_kWh"] > 0)
                ]
                df_rubrique_detail = df_rubrique_detail[df_rubrique_detail["appareil"].str.strip() != ""]

                # Renommage et arrondi
                df_rubrique_detail.rename(
                    columns={"appareil": "Appareil", "consommation_kWh": "Consommation moyenne par foyer (kWh/an)"},
                    inplace=True
                )
                df_rubrique_detail["Consommation moyenne par foyer (kWh/an)"] = df_rubrique_detail["Consommation moyenne par foyer (kWh/an)"].round(1)

                # Affichage
                st.dataframe(df_rubrique_detail, use_container_width=True, hide_index=True)




    # ----------- DROITE : deux blocs empilés -----------
    with col_droite:
        with st.container(border=True):
            # === BLOC 1 : Conso saisonnière ===

            st.markdown("""
            **📈 Comment évolue la consommation électrique au cours de l’année ?**
            <p style="margin-top:-25px; margin-left:25px; font-style:italic; color:#555;">(en GWh selon le mois de l'année)</p>
            """, unsafe_allow_html=True)

            @st.cache_data
            def load_rte_data():
                """Charge et fusionne tous les fichiers RTE annuels."""
                path = r"C:/Users/victo/Documents/cours_mosef/cours_base_de_donnees_dashboards/bases_de_donnees/etiquette1/"
                files = glob.glob(path + "eCO2mix_RTE_Annuel-Definitif_20*.csv")

                dfs = []
                for f in files:
                    dft = pd.read_csv(f, sep=";", encoding="utf-8", low_memory=False)
                    dft = dft[["Date", "Heures", "Nucléaire"]].copy()
                    dft["Datetime"] = pd.to_datetime(
                        dft["Date"].astype(str) + " " + dft["Heures"].astype(str),
                        dayfirst=True, errors="coerce"
                    )
                    dft["Nucléaire"] = pd.to_numeric(dft["Nucléaire"], errors="coerce")
                    dft = dft.dropna(subset=["Datetime", "Nucléaire"]).drop(columns=["Date", "Heures"])
                    dfs.append(dft)

                df_all = pd.concat(dfs, ignore_index=True).sort_values("Datetime").set_index("Datetime")
                return df_all
            
            df_all = load_rte_data()

            # 3) Détecter automatiquement la durée du pas (heures) — 0.5 attendu
            pas = df_all.index.to_series().diff().dropna()
            step_hours = pas.mode().iloc[0].total_seconds() / 3600

            # 4) ÉNERGIE MENSUELLE (GWh) = somme(MW * h) / 1000
            monthly_energy = (df_all["Nucléaire"] * step_hours).resample("MS").sum().div(1000).round(1)
            monthly_energy = monthly_energy.to_frame("Nucleaire_GWh").reset_index()

            # 5) Colonnes Annee / Mois pour réutiliser ta logique de graphique
            monthly_energy["Annee"] = monthly_energy["Datetime"].dt.year
            monthly_energy["Mois"]  = monthly_energy["Datetime"].dt.month

            # 👉 DataFrame final pour le graphe
            df_mois = monthly_energy[["Annee", "Mois", "Nucleaire_GWh"]].copy()
            df_mois["Mois"] = df_mois["Mois"].astype(int)

            # --- Mise en page compacte : selectbox + graphique côte à côte ---
            col1, col2 = st.columns([0.5, 3])  # 👈 le filtre est beaucoup plus petit

            with col1:
                annees_dispo = sorted(df_mois["Annee"].unique().tolist())
                choix = st.selectbox(
                    "Années :",
                    ["Toutes"] + [str(a) for a in annees_dispo],
                    label_visibility="visible"
                )

            with col2:
                if choix == "Toutes":
                    df_filtre = df_mois.copy()
                else:
                    annee_sel = int(choix)
                    df_filtre = df_mois[df_mois["Annee"] == annee_sel]

                # 4. Graphique
                fig = px.line(
                    df_filtre,
                    x="Mois",
                    y="Nucleaire_GWh",
                    color="Annee",
                    markers=True,
                    title=" ",
                    category_orders={"Mois": list(range(1, 13))},
                    labels={"Mois": "", "Nucleaire_GWh": "Énergie nucléaire (GWh)"}
                )

                # --- Légende sous le graphique ---
                fig.update_layout(
                    font=dict(color="#0C2340", size=13, family="Arial"),
                    xaxis=dict(
                        tickmode="array",
                        tickvals=list(range(1, 13)),
                        ticktext=["Jan", "Fév", "Mar", "Avr", "Mai", "Juin",
                                "Juil", "Août", "Sep", "Oct", "Nov", "Déc"],
                        title=dict(text="", font=dict(color="#0C2340")),
                        tickfont=dict(color="#0C2340")
                    ),
                    yaxis=dict(
                        title=None,
                        showgrid=True,
                        gridcolor="rgba(0, 0, 0, 0.1)",
                        zeroline=False,
                        tickfont=dict(color="#0C2340", size=12)
                    ),
                    legend=dict(
                        title="",
                        orientation="h",
                        yanchor="top",
                        y=-0.25,
                        xanchor="center",
                        x=0.5,
                        font=dict(color="#0C2340", size=11)
                    ),
                    hovermode="x unified",
                    title=dict(font=dict(color="#0C2340")),
                    height=240,
                    margin=dict(t=20, b=55)
                )

                st.plotly_chart(fig, width="stretch")



        # === BLOC 2 : Conso foyer type ===
        with st.container(border=True):
            st.markdown("""
            **🏠 Combien consomme en moyenne un foyer type en France ?**  
            <p style="margin-top:-25px; margin-left:25px; font-style:italic; color:#555;">
            (en kWh/an selon la taille du foyer, en nombre de personnes)
            </p>
            """, unsafe_allow_html=True)

            @st.cache_data
            def load_logement():
                """Charge la base de consommation par type de logement."""
                return pd.read_csv(
                    r"C:/Users/victo/Documents/cours_mosef/cours_base_de_donnees_dashboards/bases_de_donnees/etiquette1/consommation_logement.csv",
                    sep=";"
            ) 

            df_logement = load_logement()
    
            fig3 = px.bar(
                df_logement,
                x="Nb_personnes",
                y="Conso_kWh",
                color="Type_logement",
                barmode="group",
                labels={
                    "Nb_personnes": "Taille du foyer (personnes)",
                    "Conso_KWh": "Consommation annuelle (kWh)"
                },
                color_discrete_sequence=["#0C2340", "#FFB800"]
            )

            # ✅ Ligne moyenne nationale
            fig3.add_hline(y=4700, line_dash="dash", line_color="red")

            # ✅ Annotation légèrement décalée vers la droite (dans la marge blanche)
            fig3.add_annotation(
                xref="paper",
                yref="y",
                x=1.12,  # ➡️ décalage vers la droite (dans la marge blanche)
                y=4700,
                text="<b><span style='color:red;'>Moyenne nationale<br>(~4700 kWh/an)</span></b>",  # ✅ texte rouge + gras
                showarrow=False,
                font=dict(color="red", size=11),  # ✅ cohérence avec la ligne rouge
                align="left"
            )

            # ✅ On ajoute un peu de marge à droite pour laisser la place au texte
            fig3.update_layout(
            height=250,   # 🔼 plus grand (mais reste compact)
            width=200,    # 🔼 légèrement élargi pour respirer
            margin=dict(t=20, b=50, r=90),  # 🔼 marges ajustées pour l’équilibre visuel
            legend=dict(
                title="",
                orientation="h",
                yanchor="top",
                y=-0.35,  # 🔽 descend un peu la légende pour éviter qu’elle touche le graphe
                xanchor="center",
                x=0.5,
                font=dict(color="#0C2340", size=10)
            ),
            xaxis=dict(
                title=None,
                tickfont=dict(color="#0C2340", size=11)
            ),
            yaxis=dict(
                title=None,
                tickfont=dict(color="#0C2340", size=11),
                showgrid=True,
                gridcolor="rgba(0, 0, 0, 0.1)",
                dtick=2000
            ),
            plot_bgcolor="white",
            paper_bgcolor="white"
            )

            st.plotly_chart(fig3, use_container_width=True)

    # ==============================
    # 🔙 Bouton retour à l'accueil (app.py)
    # ==============================
    col_retour, col_vide = st.columns([0.2, 1])
    with col_retour:
        if st.button("Retour à l'accueil", use_container_width=True):
            st.switch_page("app.py")


if __name__ == "__main__":
    main()
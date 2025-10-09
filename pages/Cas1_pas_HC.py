import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Cas 1 – Pas encore en HC", layout="wide")

st.markdown("""
<div style="padding:15px; border-radius:12px; background-color:#F0F4FF; border:1px solid #D6E0FF;">
    <h4 style="color:#0C2340;">ℹ️ Bienvenue dans la simulation</h4>
    <p style="color:#0C2340; font-size:15px;">
    Merci de remplir toutes les rubriques ci-dessous.<br>
    Cela nous permet de mieux comprendre votre profil de consommation.<br>
    ⏱️ Pas d’inquiétude, cela prend moins de <b>5 minutes</b> !
    </p>
</div>
""", unsafe_allow_html=True)

st.markdown("### ⚡ Passez aux HC : vos factures baissent, la planète respire")
st.markdown("Économisez malin en quittant les heures pleines (HP) pour profiter des heures creuses (HC).")
st.markdown("---")

# --------------------------
# Onglets
# --------------------------
# --------------------------
# 🧩 Rubriques sous forme de 3 encadrés par colonne
# --------------------------

# --------------------------
# 🧩 Rubriques sous forme de 3 expanders alignés
# --------------------------

col1, col2, col3 = st.columns(3)

# === 📑 Contrat d’électricité ===
with col1:
    with st.expander("📑 Contrat d’électricité", expanded=True):
        # Choix de la période
        periode = st.radio(
            "Souhaitez-vous renseigner vos données mensuelles ou annuelles ?",
            ["Mensuelle", "Annuelle"],
            horizontal=True
        )

        # Saisie du budget selon la période choisie
        if periode == "Mensuelle":
            budget = st.number_input(
                "💶 Budget mensuel actuel (€)",
                min_value=0,
                value=100,
                step=10,
                help="Indiquez le montant moyen de votre facture d’électricité par mois."
            )
        else:
            budget = st.number_input(
                "💶 Budget annuel actuel (€)",
                min_value=0,
                value=1200,
                step=50,
                help="Indiquez le montant total de votre facture d’électricité sur une année."
            )

        # ⚙️ Contacteur HP/HC
        contacteur_hphc = st.checkbox(
            "🔌 J’ai un contacteur sur mon tableau électrique (HP/HC)",
            value=False,
            help="Un contacteur déclenche automatiquement le chauffe-eau pendant les heures creuses, pour éviter qu’il chauffe en pleine journée."
        )

        st.caption("💡 Ce budget servira à comparer votre facture actuelle avec la simulation HP/HC.")


# === 👤 Profil du foyer ===
with col2:
    with st.expander("👤 Profil du foyer", expanded=False):
        personnes = st.slider("👨‍👩‍👧‍👦 Nombre de personnes", 1, 8, 1)
        logement = st.radio("🏠 Type de logement", ["Appartement", "Maison"], index=None)

        # Filtre mois uniquement si période = Mensuelle
        if periode == "Mensuelle":
            mois = st.selectbox(
                "📅 Mois de l’année",
                ["— Sélectionnez —","Janvier","Février","Mars","Avril","Mai","Juin",
                 "Juillet","Août","Septembre","Octobre","Novembre","Décembre"]
            )
        else:
            mois = None

        teletravail = st.slider("💻 Télétravail (jours/semaine)", 0, 5, 0)
        we_maison = st.slider("🏡 Week-ends à la maison (par mois)", 0, 4, 0)

        vacances = st.radio(
            "🌴 Vacances ce mois-ci ?",
            ["Non", "Oui, hors de chez moi", "Oui, mais je reste chez moi"],
            index=0
        )

        vacances_duree = 0
        coupe_ce_vac = False
        if vacances != "Non":
            vacances_duree = st.slider("Durée des vacances (jours)", 1, 30, 7)
            if vacances == "Oui, hors de chez moi":
                coupe_ce_vac = st.checkbox("🔌 Je coupe le chauffe-eau pendant mes vacances", value=True)


# === ⚙️ Usages électroménagers ===
with col3:
    with st.expander("⚙️ Usages électroménagers", expanded=False):
        cycles_ll = st.slider("🧺 Lave-linge (cycles / semaine)", 0, 14, 0)
        cycles_lv = st.slider("🍽️ Lave-vaisselle (cycles / semaine)", 0, 14, 0)
        cycles_sl = st.slider("👕 Sèche-linge (cycles / semaine)", 0, 14, 0)

        chauffe_eau = st.radio(
            "🚿 Chauffe-eau", ["Automatique", "Manuel", "Non électrique"], index=None
        )

        ve = st.checkbox("🚗 Je possède une voiture électrique (recharge à domicile)", value=False)

        ve_kwh_annuel = 2600 if ve else 0
        hc_ratio_ve = 0.70 if ve else 0.0

        if ve:
            st.caption(
                "⚡ Consommation estimée : environ **2 600 kWh/an**, "
                "dont **70 % en heures creuses** grâce à la recharge nocturne."
            )

        st.caption("⚠️ Hypothèse : 10 000 km/an environ (soit 2 600 kWh/an).")

# --------------------------
# Bouton final avec test de calcul
# --------------------------
# ==========================
# 💡 CALCUL ADAPTATIF BASÉ SUR LES DONNÉES RÉELLES (camembert)
# ==========================

st.markdown("---")
if st.button("🔵 Faire le calcul maintenant"):

    # Vérification des champs essentiels
    if logement is None or chauffe_eau is None:
        st.error("⚠️ Merci de sélectionner le type de logement et le chauffe-eau avant de lancer la simulation.")
    elif cycles_ll is None or cycles_lv is None or cycles_sl is None:
        st.error("⚠️ Merci d’indiquer votre fréquence d’utilisation pour chaque appareil électroménager.")
    else:
        # ==========================
        # Chargement des bases
        # ==========================
        df_logement = pd.read_csv(
            "C:/Users/victo/Documents/cours_mosef/cours_base_de_donnees_dashboards/bases_de_donnees/etiquette1/consommation_logement.csv",
            sep=";"
        )
        df_app = pd.read_csv(
            "C:/Users/victo/Documents/cours_mosef/cours_base_de_donnees_dashboards/bases_de_donnees/etiquette1/elecdom_conso_annuelles_update5.csv",
            sep=";",
            low_memory=False
        )

        # Nettoyage conso si besoin
        if df_app["consommation_kWh"].dtype == "object":
            df_app["consommation_kWh"] = (
                df_app["consommation_kWh"]
                .astype(str)
                .str.replace("\xa0", "", regex=False)
                .str.replace(",", ".", regex=False)
            )
            df_app["consommation_kWh"] = pd.to_numeric(df_app["consommation_kWh"], errors="coerce")

        # ==========================
        # 1️⃣ Filtres PROFIL : Nombre de personnes / Type de logement
        # ==========================
        mask = (
            (df_logement["Type_logement"].str.strip().str.lower() == logement.lower().strip())
            & (df_logement["Nb_personnes"] == personnes)
        )
        result = df_logement.loc[mask, "Conso_kWh"]

        if not result.empty:
            conso_base = result.values[0]
        else:
            st.warning("⚠️ Valeur non trouvée dans la base logement — estimation moyenne appliquée.")
            conso_base = df_logement["Conso_kWh"].mean()

        # ==========================
        # 2️⃣ Filtres x3 USAGES ELECTROMENAGERS : LL/SL/ML
        # ==========================
        def get_conso_annuelle(nom_appareil):
            """Cherche l'appareil dans la base (tolérant aux tirets et accents)"""
            noms_possibles = {
                "lave-linge": ["lave-linge", "lave linge"],
                "lave-vaisselle": ["lave-vaisselle", "lave vaisselle"],
                "sèche-linge": ["sèche-linge", "seche linge", "sèche linge"]
            }
            patterns = noms_possibles.get(nom_appareil, [nom_appareil])

            mask = df_app["appareil"].str.lower().apply(
                lambda x: any(p in x for p in patterns if isinstance(x, str))
            )
            app = df_app[mask]

            if not app.empty:
                moyenne = app["consommation_kWh"].mean()
                return moyenne
            else:
                st.warning(f"Aucune donnée trouvée pour {nom_appareil}")
                return 0.0

        conso_ll_moy = get_conso_annuelle("lave-linge")
        conso_lv_moy = get_conso_annuelle("lave-vaisselle")
        conso_sl_moy = get_conso_annuelle("sèche-linge")

        # Fréquences moyennes nationales (cycles/semaine)
        freq_moy = {"ll": 4, "lv": 4, "sl": 3}

        # Ajustement selon l’utilisateur
        conso_ll_user = conso_ll_moy * (cycles_ll / freq_moy["ll"])
        conso_lv_user = conso_lv_moy * (cycles_lv / freq_moy["lv"])
        conso_sl_user = conso_sl_moy * (cycles_sl / freq_moy["sl"])

        conso_appareils = conso_ll_user + conso_lv_user + conso_sl_user

        # Debug : vérifier les valeurs calculées
        st.caption(f"📊 Lave-linge : {conso_ll_user:.0f} kWh/an | LV : {conso_lv_user:.0f} | SL : {conso_sl_user:.0f}")

        # ==========================
        # 3️⃣ Filtre x1 USAGES ELECTROMÉNAGERS : Chauffe-eau (corrigé)
        # ==========================
        if logement == "Appartement":
            conso_jour = 1.8 + 0.9 * (personnes - 1)
        else:
            conso_jour = 2.0 + 1.0 * (personnes - 1)
        conso_chauffe_eau = (conso_jour * 365) / 1.3

        # 💧 Hypothèses :
        # - Automatique → chauffe la nuit à 95 % (programmation HC)
        # - Manuel → parfois décalé mais rarement (10 % HC)
        # - Non électrique → pas concerné
        if chauffe_eau == "Automatique":
            if contacteur_hphc:
                hc_ratio_ce = 0.95   # chauffe principalement en heures creuses
            else:
                hc_ratio_ce = 0.05   # pas de contacteur → chauffe à toute heure (HP)

        else:
            conso_chauffe_eau = 0
            hc_chauffe_eau = 0

        # ==========================
        # 3️⃣ bis – Effet saison (mois)
        # ==========================
        # 1. Trouver le mois (1-12) à partir du selectbox 'mois'
        mois_map = {
            "Janvier": 1, "Février": 2, "Mars": 3, "Avril": 4, "Mai": 5, "Juin": 6,
            "Juillet": 7, "Août": 8, "Septembre": 9, "Octobre": 10, "Novembre": 11, "Décembre": 12
        }
        mois_num = mois_map.get(mois, None)

        # 2. Charger un profil mensuel si dispo (Mois, Coef), sinon valeurs par défaut
        #    - 'Mois' peut être 1..12 ou le nom en français
        #    - 'Coef' est un multiplicateur (ex: 1.15 = +15%)
        coef_par_defaut = {
            1: 1.15, 2: 1.08, 3: 1.00, 4: 0.95, 5: 0.92, 6: 0.90,
            7: 0.93, 8: 0.92, 9: 0.96, 10: 1.02, 11: 1.08, 12: 1.15
        }

        coef_mois = 1.0
        try:
            df_profil = pd.read_csv(
                "C:/Users/victo/Documents/cours_mosef/cours_base_de_donnees_dashboards/bases_de_donnees/etiquette1/profil_mensuel_conso.csv",
                sep=";", encoding="utf-8", low_memory=False
            )

            # Normaliser la colonne 'Mois' (accepte int 1..12 ou nom FR)
            if df_profil["Mois"].dtype == "object":
                df_profil["Mois_num"] = df_profil["Mois"].map(mois_map).fillna(pd.to_numeric(df_profil["Mois"], errors="coerce"))
            else:
                df_profil["Mois_num"] = df_profil["Mois"]

            df_profil = df_profil.dropna(subset=["Mois_num", "Coef"])
            df_profil["Mois_num"] = df_profil["Mois_num"].astype(int)

            if mois_num is not None:
                row = df_profil.loc[df_profil["Mois_num"] == mois_num, "Coef"]
                if not row.empty:
                    coef_mois = float(row.iloc[0])
                else:
                    coef_mois = coef_par_defaut.get(mois_num, 1.0)
            else:
                coef_mois = 1.0
        except Exception:
            # Fallback si le fichier n'existe pas ou pose problème
            if mois_num is not None:
                coef_mois = coef_par_defaut.get(mois_num, 1.0)
            else:
                coef_mois = 1.0

        # 3. Appliquer le coefficient au socle 'conso_base'
        conso_base_saison = conso_base * coef_mois

        # (optionnel) léger effet saison sur le chauffe-eau :
        # - +5% hivernal (déc–fév), -3% été (juil–août)
        if mois_num in (12, 1, 2):
            conso_chauffe_eau_saison = conso_chauffe_eau * 1.05
        elif mois_num in (7, 8):
            conso_chauffe_eau_saison = conso_chauffe_eau * 0.97
        else:
            conso_chauffe_eau_saison = conso_chauffe_eau

        # ==========================
        # 3️⃣ ter – Effet Télétravail (saisonnalisé)
        # ==========================
        # Choix d’un coeff par jour de TT selon saison (hiver plus sensible)
        coef_tt_par_jour = 0.02 if mois_num in (4, 5, 6, 7, 8, 9) else 0.03  # 2% hors été/hors hiver, 3% hiver
        max_uplift_base = 0.10  # +10% max sur la base
        max_uplift_ce   = 0.10  # +10% max sur le chauffe-eau

        coef_wfh_base = 1 + coef_tt_par_jour * teletravail
        coef_wfh_base = min(coef_wfh_base, 1 + max_uplift_base)
        conso_base_saison *= coef_wfh_base

        # chauffe-eau moins sensible : on applique 1/3 de l'effet
        coef_wfh_ce = 1 + (coef_tt_par_jour / 3) * teletravail
        coef_wfh_ce = min(coef_wfh_ce, 1 + max_uplift_ce)
        conso_chauffe_eau_saison *= coef_wfh_ce


        st.caption(
            f"🏠 Télétravail : {teletravail} j/sem → "
            f"+{int((coef_wfh_base-1)*100)}% sur la base, "
            f"+{int((coef_wfh_ce-1)*100)}% sur le chauffe-eau."
        )

        # ==========================
        # 3️⃣ quater – Effets week-ends & vacances
        # ==========================

        # --- Effet week-end à la maison ---
        # Chaque week-end complet passé chez soi augmente légèrement la conso (présence, chauffage, etc.)
        if we_maison > 0:
            uplift_we = 0.01 * we_maison   # +1 % par week-end présent
            uplift_we = min(uplift_we, 0.04)  # max +4 %
            conso_base_saison *= (1 + uplift_we)
            conso_chauffe_eau_saison *= (1 + 0.5 * uplift_we)

        # --- Effet vacances ---
        if vacances != "Non" and vacances_duree > 0:
            away_frac = min(1.0, vacances_duree / 30.0)  # part du mois d'absence

            # Moins d'usages électroménagers pendant les vacances
            conso_ll_user *= (1 - away_frac)
            conso_lv_user *= (1 - away_frac)
            conso_sl_user *= (1 - away_frac)

            # Base logement : on garde ~50 % (frigo, veilles, etc.)
            conso_base_saison *= (1 - 0.5 * away_frac)

            # Chauffe-eau
            if chauffe_eau == "Automatique":
                if coupe_ce_vac:
                    daily_ce = conso_chauffe_eau / 365.0
                    conso_chauffe_eau_saison = conso_chauffe_eau_saison * (1 - away_frac) + 0.5 * daily_ce
                else:
                    conso_chauffe_eau_saison *= (1 - 0.3 * away_frac)

        # ==========================
        # 4️⃣ Total conso (avec saison  + télétravail) 
        # ==========================
        conso_total = conso_base_saison + conso_appareils + conso_chauffe_eau_saison
        st.caption(f"⚡ Conso totale (mois + télétravail) = {conso_total:.0f} kWh/an")
        conso_total += ve_kwh_annuel

        # ==========================
        # Conversion annuelle → mensuelle si besoin
        # ==========================
        if periode == "Annuelle":
            conso_mois = conso_total / 12
        else:
            # Profil mensuel pondéré (poids par mois)
            profil_mensuel = {
                1: 0.12, 2: 0.10, 3: 0.09, 4: 0.08, 5: 0.07, 6: 0.06,
                7: 0.06, 8: 0.06, 9: 0.07, 10: 0.08, 11: 0.09, 12: 0.12
            }
            poids_mois = profil_mensuel.get(mois_num, 1/12)
            conso_mois = conso_total * poids_mois

            
        # ==========================
        # 📝 Récapitulatif présence & absences (week-end, vacances)
        # ==========================
        resume_parts = []

        # Télétravail
        if teletravail > 0:
            resume_parts.append(f"{teletravail} j/sem en télétravail")

        # Week-ends
        if we_maison > 0:
            resume_parts.append(f"{we_maison} week-end{'s' if we_maison>1 else ''} à la maison")

        # Vacances
        if vacances != "Non" and vacances_duree and vacances_duree > 0:
            if vacances == "Oui, hors de chez moi":
                vac_phrase = f"{vacances_duree} jours de vacances hors du domicile"
                if coupe_ce_vac:
                    vac_phrase += " (chauffe-eau coupé)"
                else:
                    vac_phrase += " (chauffe-eau laissé en marche)"
            else:
                vac_phrase = f"{vacances_duree} jours de vacances à domicile"
            resume_parts.append(vac_phrase)

        # Construction de la phrase finale
        if resume_parts:
            recap_phrase = "📅 " + " • ".join(resume_parts)
            st.caption(recap_phrase)

        # ==========================
        # 5️⃣ Calculs HP/HC (jour vs nuit, contraintes LL/LV/SL)
        # ==========================



        # --- Paramètres HC depuis 01/11/2025 (constants) ---
        HC_NIGHT_MIN_H = 5   # >= 5h consécutives la nuit (entre 23h et 7h)
        HC_DAY_MAX_H   = 3   # <= 3h le jour (entre 11h et 17h)
        DAY_WINDOW_LEN = (17 - 11)  # 6h de fenêtre possible côté journée

        # --- Saison : hiver = HC surtout la nuit / été = aussi l'après-midi ---
        is_winter = mois_num in (11, 12, 1, 2, 3)

        # ---------- Dispo NUIT (saisonnalisée) ----------
        nights_used_ratio     = (5/7) if is_winter else (4/7)
        program_success_night = 0.80   if is_winter else 0.75
        base_availability_night = HC_NIGHT_MIN_H / 24  # 5/24 ≈ 0.208
        factor_night = base_availability_night * nights_used_ratio * program_success_night
        # ex hiver ≈ 0.12 (12%) / été ≈ 0.09 (9%)

        # ---------- Dispo JOUR (liée au télétravail et à la saison) ----------
        HC_DAY_H = 1 if is_winter else 3
        day_window_fraction = HC_DAY_H / DAY_WINDOW_LEN  # 1/6 (~0.17) hiver / 3/6 (0.5) été
        efficience_decalage = 0.80
        tt_ratio = min(max(teletravail, 0), 5) / 5.0
        factor_day = day_window_fraction * efficience_decalage * tt_ratio
        # ex été + 3j TT → 0.5*0.8*0.6 = 0.24 (24%)

        # ---------- Plafonds réalistes par appareil ----------
        caps_day   = {"LL": 0.90, "LV": 0.70, "SL": 0.80}
        caps_night = {"LL": 0.20, "LV": 0.90, "SL": 0.20}
        eff_day   = {"LL": 0.9, "LV": 1.0, "SL": 0.6}
        eff_night = {"LL": 0.3, "LV": 0.95, "SL": 0.2}

        # ---------- Parts décalées JOUR ----------
        shift_day_ll = min(caps_day["LL"], factor_day * eff_day["LL"])
        shift_day_lv = min(caps_day["LV"], factor_day * eff_day["LV"])
        shift_day_sl = min(caps_day["SL"], factor_day * eff_day["SL"])

        # ---------- Parts décalées NUIT ----------
        shift_night_ll     = min(caps_night["LL"], factor_night * eff_night["LL"])
        shift_night_lv     = min(caps_night["LV"], factor_night * eff_night["LV"])
        shift_night_sl_raw = min(caps_night["SL"], factor_night * eff_night["SL"])

        ll_total_fraction = shift_day_ll + shift_night_ll
        shift_night_sl = min(shift_night_sl_raw, ll_total_fraction)

        # ---------- Énergie appareils décalée en HC ----------
        hc_ll = conso_ll_user * (shift_day_ll + shift_night_ll)
        hc_lv = conso_lv_user * (shift_day_lv + shift_night_lv)
        hc_sl = conso_sl_user * (shift_day_sl + shift_night_sl)
        hc_appareils = hc_ll + hc_lv + hc_sl

        # ---------- Chauffe-eau ----------
        if chauffe_eau == "Automatique":
            ce_hc = st.radio(
                "⚙️ Votre chauffe-eau est-il relié au compteur Heures Pleines / Heures Creuses ?",
                ["Oui, il chauffe automatiquement en heures creuses", "Non, il chauffe à toute heure"],
                index=0,
                help="Si vous n’avez pas de petit contacteur EDF HC/HP dans votre tableau électrique, choisissez 'Non'."
            )

            if ce_hc.startswith("Oui"):
                hc_ratio_ce = 0.95   # chauffe majoritairement en HC
            else:
                hc_ratio_ce = 0.10   # chauffe à toute heure


        elif chauffe_eau == "Manuel":
            hc_ratio_ce = 0.30 + 0.05 * teletravail + 0.01 * we_maison
            hc_ratio_ce = min(hc_ratio_ce, 0.70)

            # 💬 Petit message contextuel pour le chauffe-eau manuel
            if teletravail > 0:
                st.info("💧 Votre chauffe-eau est **manuel** : "
                        "pensez à le déclencher **en journée pendant les HC (11h–17h)** "
                        "lorsque vous êtes en télétravail ⚡")
            else:
                st.info("💧 Votre chauffe-eau est **manuel** : "
                        "pensez à le déclencher **la nuit entre 23h et 7h** "
                        "pour profiter du tarif HC 🌙")

        else:
            hc_ratio_ce = 0.0

        # ---------- Agrégation ----------
        hc_ce_effective = conso_chauffe_eau_saison * hc_ratio_ce
        part_hc_chauffe_eau = hc_ce_effective / conso_total if conso_total > 0 else 0
        part_hc_appareils   = hc_appareils / conso_total if conso_total > 0 else 0
        part_hc_ve = (ve_kwh_annuel * hc_ratio_ve) / conso_total if conso_total > 0 else 0

        # Part totale bornée
        part_hc_finale = min(max(part_hc_chauffe_eau + part_hc_appareils + part_hc_ve, 0.0), 0.95)

        # ---------- Factures ----------
        # ==========================
        # 💶 Factures mensuelles et comparaison budget
        # ==========================
        prix_hp, prix_hc = 0.27, 0.21
        facture_hp_mois  = conso_mois * prix_hp
        facture_mix_mois = conso_mois * ((1 - part_hc_finale) * prix_hp + part_hc_finale * prix_hc)
        economie_mois    = facture_hp_mois - facture_mix_mois

        # 💰 Comparaison avec budget réel déclaré
        delta_vs_budget = budget - facture_mix_mois


        # ---------- Récapitulatif synthétique ----------
        st.caption(
            f"HC ({'Hiver' if is_winter else 'Été'}) — "
            f"Jour(TT): {factor_day*100:.0f}% | Nuit: {factor_night*100:.0f}% | "
            f"LL tot: {(shift_day_ll+shift_night_ll)*100:.0f}% | "
            f"LV tot: {(shift_day_lv+shift_night_lv)*100:.0f}% | "
            f"SL tot: {(shift_day_sl+shift_night_sl)*100:.0f}% | "
            f"Part HC totale ≈ {part_hc_finale*100:.0f}%."
        )

        # Facture estimée avec le contrat actuel (HP seul)
        facture_hp_mois  = conso_mois * prix_hp

        # Facture estimée avec HP/HC
        facture_mix_mois = conso_mois * ((1 - part_hc_finale) * prix_hp + part_hc_finale * prix_hc)

        # Économie
        economie_mois = facture_hp_mois - facture_mix_mois

        # 💰 Comparaison avec budget réel déclaré
        delta_vs_budget = budget - facture_mix_mois

        # ==========================
        # 6️⃣ CO₂
        # ==========================
        co2_hp, co2_hc = 60, 30
        emissions_hp = conso_total * co2_hp / 1000
        emissions_mix = conso_total * ((1 - part_hc_finale) * co2_hp + part_hc_finale * co2_hc) / 1000
        gain_co2 = emissions_hp - emissions_mix
        equiv_km = gain_co2 / 0.17

        # ==========================
        # 7️⃣ Résultats
        # ==========================
        st.markdown("---")
        st.subheader("📊 Résultats de la simulation")

        col1, col2 = st.columns(2)
        with col1:

            # Conversion éventuelle selon la période
            if periode == "Annuelle":
                facture_hp_user = conso_total * prix_hp
                facture_mix_user = conso_total * ((1 - part_hc_finale) * prix_hp + part_hc_finale * prix_hc)
                economie_user = facture_hp_user - facture_mix_user
                unite = "€ / an"
            else:
                # Calcul mensuel à partir d’un profil moyen (~1/12 de l’année)
                profil_mensuel = {
                    1: 0.12, 2: 0.10, 3: 0.09, 4: 0.08, 5: 0.07, 6: 0.06,
                    7: 0.06, 8: 0.06, 9: 0.07, 10: 0.08, 11: 0.09, 12: 0.12
                }
                poids_mois = profil_mensuel.get(mois_num, 1/12)
                conso_mois = conso_total * poids_mois

                facture_hp_user = conso_mois * prix_hp
                facture_mix_user = conso_mois * ((1 - part_hc_finale) * prix_hp + part_hc_finale * prix_hc)
                economie_user = facture_hp_user - facture_mix_user
                unite = "€ / mois"

            st.metric(f"Facture (HP seul)", f"{facture_hp_user:.0f} {unite}")
            st.metric(f"Facture (HP/HC)", f"{facture_mix_user:.0f} {unite}")
            st.success(f"💡 Économie estimée : **{economie_user:.0f} {unite}**")

            # Comparaison avec le budget
            delta_vs_budget = budget - facture_mix_user


        with col2:
            st.metric("Émissions CO₂ (HP seul)", f"{emissions_hp:.0f} kg")
            st.metric("Émissions CO₂ (HP/HC)", f"{emissions_mix:.0f} kg")
            st.info(f"✨ Gain : **{gain_co2:.0f} kgCO₂/an**  \n= **{equiv_km:.0f} km** en voiture thermique 🚗")

        # ==========================
        # 8️⃣ Conseils personnalisés
        # ==========================
        st.markdown("---")
        st.subheader("💡 Conseils personnalisés")

        #On affiche ça tout le temps 
        st.info("💡 Astuce : des appareils récents (classe A ou B) peuvent réduire la consommation électroménager de 10 à 30 % selon l’usage.")

        # Chauffe-eau manuel → recommandation de déclenchement
        if chauffe_eau == "Manuel":
            if teletravail > 0:
                st.info(
                    "💧 Votre chauffe-eau est **manuel** : "
                    "pensez à le déclencher **en journée pendant les heures creuses (11h–17h)** "
                    "lorsque vous êtes en télétravail, pour profiter du tarif avantageux ⚡"
                )
            else:
                st.info(
                    "💧 Votre chauffe-eau est **manuel** : "
                    "pensez à le déclencher **la nuit entre 23h et 7h** pendant les heures creuses "
                    "pour réduire votre facture 🌙"
                )


        if chauffe_eau == "Automatique":
            hc_ratio_ce = 0.95
            # Si l'utilisateur est parti en vacances et n'a PAS coupé le ballon
            if vacances == "Oui, hors de chez moi" and not coupe_ce_vac and vacances_duree > 0:
                st.info("💧 Vous avez laissé votre chauffe-eau en marche pendant vos vacances : "
                        "pensez à le couper la prochaine fois pour économiser davantage 💸")
            elif chauffe_eau == "Manuel":
                hc_ratio_ce = 0.30 + 0.05 * teletravail + 0.01 * we_maison
                hc_ratio_ce = min(hc_ratio_ce, 0.70)




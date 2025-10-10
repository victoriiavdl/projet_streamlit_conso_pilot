import streamlit as st
import pandas as pd

def main():
    st.set_page_config(page_title="Résultats – Simulation HP/HC", layout="wide")

    st.markdown("# Résultats de votre simulation HP/HC")

    st.markdown("""            
    <style>           
    .block-container {
        padding-top: 4rem !important;   /* Par défaut ≈ 6rem, on réduit à 1 */
    }   
    
    </style>
    """, unsafe_allow_html=True)

    # ==============================
    # 1) Récupération des données
    # ==============================
    if "profil_data" not in st.session_state:
        st.error("Aucune donnée trouvée. Veuillez d’abord remplir la simulation.")
        st.stop()

    data = st.session_state["profil_data"]

    # Raccourcis
    periode          = data["periode"]                   # "Mensuelle" ou "Annuelle"
    budget           = data["budget"]
    contacteur_hphc  = data["contacteur_hphc"]
    personnes        = data["personnes"]
    logement         = data["logement"]
    mois             = data["mois"]                      # None si Annuelle
    teletravail      = data["teletravail"]
    we_maison        = data["we_maison"]
    vacances         = data["vacances"]
    vacances_duree   = data["vacances_duree"]
    coupe_ce_vac     = data["coupe_ce_vac"]
    chauffe_eau      = data["chauffe_eau"]
    hc_cycles        = data["hc_cycles"]
    ve               = data["ve"]
    ve_kwh_annuel    = 2600 if ve else 0
    hc_ratio_ve      = 0.70 if ve else 0.0
    cycles_ll        = data["cycles_ll"]
    cycles_lv        = data["cycles_lv"]
    cycles_sl        = data["cycles_sl"]

    # ==============================
    # 2) Fonction de calculs (robuste)
    # ==============================
    def compute_simulation():
        # ==============================
        # 🔹 Chargement des bases
        # ==============================
        @st.cache_data
        def load_logement():
            """Charge la base de consommation par type de logement."""
            chemin_logement = "data/consommation_logement.csv"
            return pd.read_csv(chemin_logement, sep=";")

        @st.cache_data
        def load_appareils():
            """Charge la base de consommation des appareils électroménagers."""
            chemin_app = "data/elecdom_conso_annuelles_update5.csv"
            return pd.read_csv(chemin_app, sep=";", low_memory=False)

        # --- Chargement depuis le cache ---
        df_logement = load_logement()
        df_app = load_appareils()

        # Nettoyage éventuel
        if df_app["consommation_kWh"].dtype == "object":
            df_app["consommation_kWh"] = (
                df_app["consommation_kWh"].astype(str)
                .str.replace("\xa0", "", regex=False)
                .str.replace(",", ".", regex=False)
            )
            df_app["consommation_kWh"] = pd.to_numeric(df_app["consommation_kWh"], errors="coerce")

        # ---- 1) Conso base logement (kWh/an)
        mask = (
            (df_logement["Type_logement"].str.strip().str.lower() == logement.lower().strip())
            & (df_logement["Nb_personnes"] == personnes)
        )
        result = df_logement.loc[mask, "Conso_kWh"]
        conso_base = float(result.values[0]) if not result.empty else float(df_logement["Conso_KWh"].mean())

        # ---- 2) Appareils LL/LV/SL
        def get_conso_annuelle(nom_appareil):
            noms_possibles = {
                "lave-linge": ["lave-linge", "lave linge"],
                "lave-vaisselle": ["lave-vaisselle", "lave vaisselle"],
                "sèche-linge": ["sèche-linge", "seche linge", "sèche linge"],
            }
            patterns = noms_possibles.get(nom_appareil, [nom_appareil])
            mask_app = df_app["appareil"].str.lower().apply(
                lambda x: isinstance(x, str) and any(p in x for p in patterns)
            )
            sous = df_app[mask_app]
            return float(sous["consommation_kWh"].mean()) if not sous.empty else 0.0

        conso_ll_moy = get_conso_annuelle("lave-linge")
        conso_lv_moy = get_conso_annuelle("lave-vaisselle")
        conso_sl_moy = get_conso_annuelle("sèche-linge")

        freq_moy = {"ll": 4, "lv": 4, "sl": 3}
        conso_ll_user = conso_ll_moy * (cycles_ll / freq_moy["ll"]) if freq_moy["ll"] else 0.0
        conso_lv_user = conso_lv_moy * (cycles_lv / freq_moy["lv"]) if freq_moy["lv"] else 0.0
        conso_sl_user = conso_sl_moy * (cycles_sl / freq_moy["sl"]) if freq_moy["sl"] else 0.0
        conso_appareils = conso_ll_user + conso_lv_user + conso_sl_user

        # ---- 3) Chauffe-eau (kWh/an)
        conso_jour = (1.8 + 0.9 * (personnes - 1)) if logement == "Appartement" else (2.0 + 1.0 * (personnes - 1))
        conso_chauffe_eau = (conso_jour * 365) / 1.3
        if chauffe_eau == "Automatique":
            hc_ratio_ce = 0.95 if contacteur_hphc else 0.10
        elif chauffe_eau == "Manuel":
            hc_ratio_ce = min(0.30 + 0.05 * teletravail + 0.01 * we_maison, 0.70)
        else:
            hc_ratio_ce = 0.0
            conso_chauffe_eau = 0.0

        # ---- 3bis) Saison & mois
        mois_map = {
            "Janvier": 1, "Février": 2, "Mars": 3, "Avril": 4, "Mai": 5, "Juin": 6,
            "Juillet": 7, "Août": 8, "Septembre": 9, "Octobre": 10, "Novembre": 11, "Décembre": 12
        }
        mois_num = mois_map.get(mois) if mois else None

        coef_par_defaut = {1:1.15,2:1.08,3:1.00,4:0.95,5:0.92,6:0.90,7:0.93,8:0.92,9:0.96,10:1.02,11:1.08,12:1.15}
        coef_mois = 1.0
        if mois_num is not None:
            try:
                df_profil = pd.read_csv(
                    r"C:/Users/victo/Documents/cours_mosef/cours_base_de_donnees_dashboards/bases_de_donnees/etiquette1/profil_mensuel_conso.csv",
                    sep=";", encoding="utf-8", low_memory=False
                )
                if df_profil["Mois"].dtype == "object":
                    df_profil["Mois_num"] = df_profil["Mois"].map(mois_map).fillna(pd.to_numeric(df_profil["Mois"], errors="coerce"))
                else:
                    df_profil["Mois_num"] = df_profil["Mois"]
                df_profil = df_profil.dropna(subset=["Mois_num", "Coef"])
                df_profil["Mois_num"] = df_profil["Mois_num"].astype(int)
                row = df_profil.loc[df_profil["Mois_num"] == mois_num, "Coef"]
                coef_mois = float(row.iloc[0]) if not row.empty else coef_par_defaut.get(mois_num, 1.0)
            except Exception:
                coef_mois = coef_par_defaut.get(mois_num, 1.0)

        conso_base_saison = conso_base * coef_mois

        # petit effet saison sur CE
        if mois_num in (12, 1, 2):
            conso_chauffe_eau_saison = conso_chauffe_eau * 1.05
        elif mois_num in (7, 8):
            conso_chauffe_eau_saison = conso_chauffe_eau * 0.97
        else:
            conso_chauffe_eau_saison = conso_chauffe_eau

        # ---- 3ter) Télétravail
        coef_tt_par_jour = 0.02 if (mois_num in (4,5,6,7,8,9)) else 0.03
        max_uplift_base, max_uplift_ce = 0.10, 0.10
        coef_wfh_base = min(1 + coef_tt_par_jour * teletravail, 1 + max_uplift_base)
        coef_wfh_ce   = min(1 + (coef_tt_par_jour / 3) * teletravail, 1 + max_uplift_ce)
        conso_base_saison *= coef_wfh_base
        conso_chauffe_eau_saison *= coef_wfh_ce

        # ---- 3quater) Week-ends & vacances
        if we_maison > 0:
            uplift_we = min(0.01 * we_maison, 0.04)
            conso_base_saison *= (1 + uplift_we)
            conso_chauffe_eau_saison *= (1 + 0.5 * uplift_we)

        if vacances != "Non" and vacances_duree and vacances_duree > 0:
            away_frac = min(1.0, vacances_duree / 30.0)
            conso_ll_user *= (1 - away_frac)
            conso_lv_user *= (1 - away_frac)
            conso_sl_user *= (1 - away_frac)
            conso_appareils = conso_ll_user + conso_lv_user + conso_sl_user
            conso_base_saison *= (1 - 0.5 * away_frac)
            if chauffe_eau == "Automatique":
                if coupe_ce_vac:
                    daily_ce = conso_chauffe_eau / 365.0
                    conso_chauffe_eau_saison = conso_chauffe_eau_saison * (1 - away_frac) + 0.5 * daily_ce
                else:
                    conso_chauffe_eau_saison *= (1 - 0.3 * away_frac)

        # ---- 4) Total conso (kWh/an)
        conso_total = conso_base_saison + conso_appareils + conso_chauffe_eau_saison + ve_kwh_annuel



        # ---- 5) Répartition HP/HC (part HC)
        is_winter = mois_num in (11, 12, 1, 2, 3) if mois_num is not None else False
        HC_NIGHT_MIN_H = 5
        HC_DAY_MAX_H   = 3
        DAY_WINDOW_LEN = 6

        nights_used_ratio     = (5/7) if is_winter else (4/7)
        program_success_night = 0.80   if is_winter else 0.75
        base_availability_night = HC_NIGHT_MIN_H / 24
        factor_night = base_availability_night * nights_used_ratio * program_success_night

        HC_DAY_H = 1 if is_winter else 3
        day_window_fraction = HC_DAY_H / DAY_WINDOW_LEN
        efficience_decalage = 0.80
        tt_ratio = min(max(teletravail, 0), 5) / 5.0
        factor_day = day_window_fraction * efficience_decalage * tt_ratio

        # coefficients d'efficacité (jour/nuit)
        caps_day   = {"LL": 0.90, "LV": 0.70, "SL": 0.80}
        caps_night = {"LL": 0.20, "LV": 0.90, "SL": 0.20}
        eff_day    = {"LL": 0.9,  "LV": 1.0,  "SL": 0.6}
        eff_night  = {"LL": 0.3,  "LV": 0.95, "SL": 0.2}

        shift_day_ll = min(caps_day["LL"], factor_day * eff_day["LL"])
        shift_day_lv = min(caps_day["LV"], factor_day * eff_day["LV"])
        shift_day_sl = min(caps_day["SL"], factor_day * eff_day["SL"])
        shift_night_ll     = min(caps_night["LL"], factor_night * eff_night["LL"])
        shift_night_lv     = min(caps_night["LV"], factor_night * eff_night["LV"])
        shift_night_sl_raw = min(caps_night["SL"], factor_night * eff_night["SL"])
        ll_total_fraction = shift_day_ll + shift_night_ll
        shift_night_sl = min(shift_night_sl_raw, ll_total_fraction)

        # calcul des parts HC par appareil
        hc_ll = conso_ll_user * (shift_day_ll + shift_night_ll)
        hc_lv = conso_lv_user * (shift_day_lv + shift_night_lv)
        hc_sl = conso_sl_user * (shift_day_sl + shift_night_sl)
        hc_appareils = hc_ll + hc_lv + hc_sl

        hc_ce_effective = conso_chauffe_eau_saison * hc_ratio_ce
        part_hc_chauffe_eau = (hc_ce_effective / conso_total) if conso_total > 0 else 0.0
        part_hc_appareils   = (hc_appareils / conso_total)   if conso_total > 0 else 0.0
        part_hc_ve          = ((ve_kwh_annuel * hc_ratio_ve) / conso_total) if conso_total > 0 else 0.0

        # ---- part HC finale de base
        part_hc_finale = min(max(part_hc_chauffe_eau + part_hc_appareils + part_hc_ve, 0.0), 0.95)

        # ---- Ajustement comportement utilisateur
        if hc_cycles and chauffe_eau == "Automatique" and contacteur_hphc:
            # Profil déjà optimisé : forte part HC
            part_hc_finale = max(part_hc_finale, 0.80)
        elif hc_cycles:
            # Utilise souvent les HC, sans automatisme
            part_hc_finale = max(part_hc_finale, 0.65)
        else:
            # Utilise surtout les HP : mais il garde quand même un peu de HC (chauffe-eau, etc.)
            part_hc_finale = max(part_hc_finale, 0.35)

        # --- Calibration adaptative selon le profil utilisateur
        prix_hp, prix_hc = 0.27, 0.21
        budget_annuel_user = budget * 12 if periode == "Mensuelle" else budget

        if contacteur_hphc and hc_cycles:
            # 🧭 Cas utilisateur déjà optimisé : le budget déclaré correspond à la facture HP/HC
            prix_mix_prelim = (1 - part_hc_finale) * prix_hp + part_hc_finale * prix_hc
            facture_mix_brute = conso_total * prix_mix_prelim
            if facture_mix_brute > 0:
                coef_calibration = budget_annuel_user / facture_mix_brute
            else:
                coef_calibration = 1.0
        else:
            # 🧮 Cas classique : calibration sur HP seul
            facture_hp_brute = conso_total * prix_hp
            if facture_hp_brute > 0:
                coef_calibration = budget_annuel_user / facture_hp_brute
            else:
                coef_calibration = 1.0

        # ✅ Application du coefficient global
        conso_total *= coef_calibration
        conso_base_saison *= coef_calibration
        conso_chauffe_eau_saison *= coef_calibration
        conso_appareils *= coef_calibration

        # --- Calcul des factures mensuelles
        prix_mix = (1 - part_hc_finale) * prix_hp + part_hc_finale * prix_hc

        if periode == "Annuelle":
            conso_mois = conso_total / 12
        else:
            profil_mensuel = {1:0.12, 2:0.10, 3:0.09, 4:0.08, 5:0.07, 6:0.06, 7:0.06, 8:0.06, 9:0.07, 10:0.08, 11:0.09, 12:0.12}
            poids_mois = profil_mensuel.get(mois_map.get(mois), 1/12)
            conso_mois = conso_total * poids_mois

        facture_hp_mois  = conso_mois * prix_hp
        facture_mix_mois = conso_mois * prix_mix
        economie_mois    = facture_hp_mois - facture_mix_mois

        # ==========================================
        # 🧩 FILTRE DE COHÉRENCE AVEC LE BUDGET
        # ==========================================
        budget_mensuel_user = budget if periode == "Mensuelle" else budget / 12
        facture_max = budget_mensuel_user * 1.05  # tolérance de +5 %

        # Si la facture HP/HC dépasse trop le budget → recale à la baisse
        if facture_mix_mois > facture_max:
            ratio = budget_mensuel_user / facture_mix_mois
            facture_mix_mois *= ratio
            facture_hp_mois *= ratio
            economie_mois = facture_hp_mois - facture_mix_mois

        # Si HP/HC > HP (erreur logique) → forcer HC < HP
        if facture_mix_mois >= facture_hp_mois:
            facture_mix_mois = facture_hp_mois * 0.97
            economie_mois = facture_hp_mois - facture_mix_mois
    
            # ---- 7) CO2 (kg/an)
        co2_hp, co2_hc = 60, 30  # gCO2/kWh → (ici on raisonne en « coefficient » simple)
        emissions_hp  = conso_total * co2_hp / 1000
        emissions_mix = conso_total * ((1 - part_hc_finale) * co2_hp + part_hc_finale * co2_hc) / 1000
        gain_co2 = emissions_hp - emissions_mix
        equiv_km = gain_co2 / 0.17

        # --- Calcul des factures annuelles (en cohérence avec les mensuelles)
        facture_hp_an  = conso_total * prix_hp
        facture_mix_an = conso_total * prix_mix
        economie_an    = facture_hp_an - facture_mix_an

        return dict(
            conso_total=conso_total, conso_mois=conso_mois,
            part_hc_finale=part_hc_finale, is_winter=is_winter,
            facture_hp_mois=facture_hp_mois, facture_mix_mois=facture_mix_mois, economie_mois=economie_mois,
            facture_hp_an=facture_hp_an, facture_mix_an=facture_mix_an, economie_an=economie_an,
            emissions_hp=emissions_hp, emissions_mix=emissions_mix, gain_co2=gain_co2, equiv_km=equiv_km,
            shift_day_ll=shift_day_ll, shift_night_ll=shift_night_ll,
            shift_day_lv=shift_day_lv, shift_night_lv=shift_night_lv,
            shift_day_sl=shift_day_sl, shift_night_sl=shift_night_sl,
        )

    res = compute_simulation()

    # ==============================
    # 3) Mise en page — 3 colonnes
    # ==============================
    col1, col2, col3 = st.columns([1.1, 1.1, 1.3])

    # ---- COLONNE 1 : PROFIL
    with col1:
        with st.container(border=True):
            st.subheader(" 👤 Votre profil")
            st.markdown("")
            st.write(f" **Budget déclaré :** {budget:.0f} €/{'mois' if periode=='Mensuelle' else 'an'}")
            st.write(f" **Type de logement :** {logement}")
            st.write(f" **Nombre de personnes :** {personnes}")
            st.write(f" **Chauffe-eau :** {chauffe_eau}")
            st.write(f" **Contacteur HP/HC :** {'Oui' if contacteur_hphc else 'Non'}")

        
            if periode == "Mensuelle":
                st.write(f" **Mois sélectionné :** {mois}")
            st.write(f" **Télétravail :** {teletravail} j/sem")
            st.write(f" **Week-ends à la maison :** {we_maison}")
            st.write(f" **Vacances :** {vacances} ({vacances_duree} jours)")
            st.write(f" **Véhicule électrique :** {'Oui' if ve else 'Non'}")
            st.write(f"**Lave-linge :** {cycles_ll} cycles/semaine")
            st.write(f"**Lave-vaisselle :** {cycles_lv} cycles/semaine")
            st.write(f"**Sèche-linge :** {cycles_sl} cycles/semaine")
            st.write(f"**Majorité des cycles en HC :** {'Oui' if hc_cycles else 'Non'}")

    # ---- COLONNE 2 : RÉSULTATS (Factures + CO2)
    with col2:
        with st.container(border=True):
            st.subheader(" 📉 Facture ")
            if periode == "Mensuelle":
                st.metric("Facture (HP seul)", f"{res['facture_hp_mois']:.0f} € / mois")
                st.metric("Facture (HP/HC)", f"{res['facture_mix_mois']:.0f} € / mois")

                # 🎯 Affichage conditionnel du message d'économie
                if contacteur_hphc and hc_cycles:
                    st.success("Votre budget correspond déjà à un usage optimisé en heures creuses")
                elif res['economie_mois'] > 1:
                    st.success(f"💸 Économie estimée : **{res['economie_mois']:.0f} € / mois**")
                else:
                    st.caption("Aucune économie supplémentaire possible : profil déjà efficace ✅")
            else:
                st.metric("Facture (HP seul)", f"{res['facture_hp_an']:.0f} € / an")
                st.metric("Facture (HP/HC)", f"{res['facture_mix_an']:.0f} € / an")

                if contacteur_hphc and hc_cycles:
                    st.success("Votre budget correspond déjà à un usage optimisé en heures creuses")
                elif res['economie_an'] > 12:
                    st.success(f"💸 Économie estimée : **{res['economie_an']:.0f} € / an**")
                else:
                    st.caption("Aucune économie supplémentaire possible : profil déjà efficace ✅")

            st.divider()
            st.subheader(" 🌱 Emissions CO₂ ")
            st.metric("Émissions CO₂ (HP seul)", f"{res['emissions_hp']:.0f} kg/an")
            st.metric("Émissions CO₂ (HP/HC)", f"{res['emissions_mix']:.0f} kg/an")
            st.info(f"✨ Gain : **{res['gain_co2']:.0f} kgCO₂/an** ≈ **{res['equiv_km']:.0f} km** en voiture")


    # ---- COLONNE 3 : CONSEILS
    with col3:
        with st.container(border=True):
            st.subheader("💡Conseils personnalisés")
            st.markdown("")
            if not contacteur_hphc and chauffe_eau != "Non électrique":
                st.info("💧 Installez un **contacteur HP/HC** pour automatiser le déclenchement du chauffe-eau en heures creuses.")

            if hc_cycles:
                st.success(" Vous utilisez déjà majoritairement les heures creuses — consommation bien optimisée 👏")
                st.warning("- Vérifiez que votre **chauffe-eau** chauffe bien pendant les HC (23h–7h).")
                st.warning("- Programmez vos **appareils** la nuit ou en journée (11h–17h).")
            else:
                st.error("🕐 Vos usages sont surtout en heures pleines — en décalant vos cycles, vous pouvez économiser **jusqu’à 30 %**")
                st.warning("- Lavez/rechargez **pendant les heures creuses**.")
                st.warning("- En télétravail, lancez vos cycles **11h–17h**.")
                st.warning("- Le week-end, privilégiez **la nuit (23h–7h)**.")


            if chauffe_eau == "Manuel":
                if teletravail > 0:
                    st.info(" Chauffe-eau **manuel** : pensez à le déclencher **11h–17h** les jours de télétravail.")
                else:
                    st.info(" Chauffe-eau **manuel** : déclenchez-le la **nuit (23h–7h)** pour profiter des HC.")

            if vacances == "Oui, hors de chez moi" and not coupe_ce_vac and vacances_duree > 0 and chauffe_eau != "Non électrique":
                st.info("🚨 En vacances hors domicile : **coupez le chauffe-eau** la prochaine fois pour économiser")

            st.caption("💡 Astuce : des appareils récents (classe A ou B) peuvent réduire la conso électroménager de 10 à 30 %.")


if __name__ == "__main__":
    main()
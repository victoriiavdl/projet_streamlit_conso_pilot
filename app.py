import pandas as pd

# 1) Chargement du CSV
df = pd.read_csv(
    r"C:/Users/victo/Documents/cours_mosef/cours_base_de_donnees_dashboards/bases_de_donnees/etiquette1/elecdom_conso_annuelles_update5.csv",
    sep=";", 
    encoding="utf-8",   # si souci d'accents, essaie: encoding="latin-1"
    low_memory=False
)

# 2) Conversion de la colonne en float (gestion virgules éventuelles)
df["consommation_kWh"] = (
    df["consommation_kWh"]
      .astype(str)
      .str.replace("\xa0", "", regex=False)   # espace insécable éventuel
      .str.replace(",", ".", regex=False)     # virgule -> point
)

df["consommation_kWh"] = pd.to_numeric(df["consommation_kWh"], errors="coerce")

# 3) Vérifications
#print(df.dtypes)
#print(df["consommation_kWh"].head())

# 1️⃣ Agrégation par année + type d'appareil
conso_par_type = df.groupby(["lib_annee", "appareil"], as_index=False)["consommation_kWh"].sum()

# 2️⃣ Calcul du total par année
totaux = conso_par_type.groupby("lib_annee")["consommation_kWh"].transform("sum")

# 3️⃣ Pourcentage
conso_par_type["%"] = (conso_par_type["consommation_kWh"] / totaux * 100).round(1)

# 4️⃣ Optionnel : trier par année et conso décroissante
conso_par_type = conso_par_type.sort_values(["lib_annee", "consommation_kWh"], ascending=[True, False])

#print(conso_par_type.head(20))
print(df["lib_annee"].unique())

# Définir les rubriques et les appareils qui les composent
rubriques = {
    "Chauffage": [
        "Chauffage électrique", "Chaudières", "Poêles", "Poëles"
    ],
    "Eau chaude": [
        "Eau chaude sanitaire"
    ],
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
    "Éclairage + ventilation": [
        "Eclairage", "Ventilation", "Clim_fixe", "Clim_mob_rafraich_Déshum"
    ],
    "Mobilité + divers": [
        "Mobilité_électrique", "Sécurité", "Santé", "Loisirs"
    ]
}

# Filtrer l’année (à adapter si tu mets un selectbox après)
annee = "Juillet 2023 - Juillet 2024"
df_latest = df[df["lib_annee"].str.strip() == annee]

# Retirer la ligne "Général"
df_latest = df_latest[df_latest["appareil"] != "Général"]

# Agréger par rubrique
resultats = []
for rubrique, liste_appareils in rubriques.items():
    conso = df_latest[df_latest["appareil"].isin(liste_appareils)]["consommation_kWh"].sum()
    resultats.append((rubrique, conso))

df_rubriques = pd.DataFrame(resultats, columns=["Rubrique", "Consommation_kWh"])

# Calcul des pourcentages
total = df_rubriques["Consommation_kWh"].sum()
df_rubriques["%"] = (df_rubriques["Consommation_kWh"] / total * 100).round(1)

print(df_rubriques)

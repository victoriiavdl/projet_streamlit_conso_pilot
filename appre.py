import pandas as pd
import glob
import os

# --- 1️⃣ Dossier contenant les fichiers
base_path = os.path.join(os.getcwd(), "bases_de_donnees", "etiquette1")

# --- 2️⃣ Trouver tous les fichiers correspondants
files = glob.glob(os.path.join(base_path, "eCO2mix_RTE_Annuel-Definitif_20*.csv"))

if not files:
    print("⚠️ Aucun fichier trouvé.")
else:
    print(f"✅ {len(files)} fichiers détectés :")
    for f in files:
        print("-", f)

# --- 3️⃣ Charger et concaténer tous les fichiers
dfs = []
for f in files:
    try:
        temp = pd.read_csv(f, sep=";", encoding="utf-8", low_memory=False)
        temp["Source_fichier"] = f  # ✅ garde le chemin complet
        dfs.append(temp)
    except Exception as e:
        print(f"Erreur avec {f} → {e}")

# --- 4️⃣ Fusionner tous les DataFrames
if dfs:
    df = pd.concat(dfs, ignore_index=True)
    print("\n✅ Fusion terminée :", len(df), "lignes au total")
    print("🔹 Colonnes disponibles :", list(df.columns))

    # --- 5️⃣ Nettoyage et préparation
    df = df[["Date", "Heures", "Nucléaire", "Source_fichier"]]
    df["Datetime"] = pd.to_datetime(
        df["Date"].astype(str) + " " + df["Heures"].astype(str),
        dayfirst=True,
        errors="coerce"
    )
    df = df.drop(columns=["Date", "Heures"])
    df = df.dropna(subset=["Nucléaire"]).reset_index(drop=True)

    # --- 6️⃣ Ajouter l’année du fichier (extraction depuis le nom)
    df["Annee_fichier"] = df["Source_fichier"].str.extract(r"(\d{4})").astype(int)

    print("\n🔹 Aperçu du DataFrame fusionné :")
    print(df.head(10))

    # --- 7️⃣ Index temporel
    df = df.sort_values("Datetime").set_index("Datetime")

    # --- 8️⃣ Pas temporel détecté
    pas = df.index.to_series().diff().dropna()
    step_hours = pas.mode().iloc[0].total_seconds() / 3600
    print("\n⏱️ Pas temporel détecté (heures) :", step_hours)

    # --- 9️⃣ Moyenne mensuelle (MW)
    moyenne_mensuelle_MW = df["Nucléaire"].resample("MS").mean().round(1)

    # --- 🔟 Énergie mensuelle (GWh)
    energie_mensuelle_GWh = (
        (df["Nucléaire"] * step_hours)
        .resample("MS")
        .sum()
        .div(1000)
        .round(1)
    )

    print("\n📊 Moyenne mensuelle (MW) :")
    print(moyenne_mensuelle_MW)

    print("\n⚡ Énergie mensuelle (GWh) :")
    print(energie_mensuelle_GWh)

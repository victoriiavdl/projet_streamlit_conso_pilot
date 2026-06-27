# ConsoPilot - Optimisez votre consommation électrique

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://consopilot.streamlit.app)

> **Accéder à l'application :** [https://consopilot.streamlit.app](https://projetappconsopilot-mop8sdy2mr8wqfk4ezyyln.streamlit.app/)

## Présentation

**ConsoPilot** est un dashboard interactif conçu pour aider les foyers français à comprendre et optimiser leur consommation électrique, notamment en exploitant le dispositif **Heures Pleines / Heures Creuses (HP/HC)**.

L'application permet de :
- **Visualiser** la répartition de la consommation électrique d'un foyer type en France (chauffage, électroménager, multimédia, etc.)
- **Analyser** l'évolution saisonnière de la production électrique nationale (données RTE)
- **Comparer** l'impact financier et écologique d'un passage au système HP/HC
- **Simuler** une estimation personnalisée selon son propre profil (type de logement, nombre de personnes, habitudes, équipements)

## Données utilisées

Le projet s'appuie sur des **données ouvertes** issues de sources officielles :

| Source | Description |
|--------|-------------|
| **RTE (eCO2mix)** | Production électrique nationale par filière (2019–2023) |
| **Données résidentielles** | Consommation énergétique du parc résidentiel français (1990–2023) |
| **ADEME / Open Data Énergie** | Consommation moyenne par appareil et par type de foyer |

## Structure du projet

```
consopilot/
├── app.py                     # Page d'accueil
├── pages/
│   ├── etiquette1.py          # Analyse de la consommation par catégorie
│   ├── etiquette2.py          # Comparatif HP/HC (facture + impact CO2)
│   ├── profil_simulation.py   # Formulaire de simulation personnalisée
│   └── resultats_simulation.py # Résultats et conseils personnalisés
├── data/                      # Jeux de données (CSV)
├── images/                    # Assets visuels (logo)
├── requirements.txt           # Dépendances Python
├── pyproject.toml             # Configuration du projet
└── .devcontainer/             # Configuration GitHub Codespaces
```

## Stack technique

- **Python 3.12+**
- **Streamlit** — framework web pour le dashboard
- **Pandas** — manipulation et analyse des données
- **Plotly** — visualisations interactives (graphiques, camemberts)

## Installation locale

```bash
git clone https://github.com/victoriiavdl/projet_streamlit_conso_pilot.git
cd projet_streamlit_conso_pilot

# Avec uv (recommandé)
uv sync
uv run streamlit run app.py

# Ou avec pip
pip install -r requirements.txt
streamlit run app.py
```

## Contexte

Ce projet a été réalisé dans le cadre d'un cours de **Bases de Données et Dashboards Interactifs** (Master MOSEF). L'objectif était de concevoir un outil de data visualisation à partir de données ouvertes, en mettant l'accent sur l'interactivité et l'aide à la décision pour les utilisateurs finaux.

## Auteure

**Victoria Viddal** — [GitHub](https://github.com/victoriiavdl)

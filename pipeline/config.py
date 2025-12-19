# =========================
# Dossiers
# =========================

DATA_DIR = "data"
RAW_DIR = "data/raw"
PROCESSED_DIR = "data/processed"


# =========================
# Sources Open Data
# =========================

# 1) SSMSI — Crimes et délits (parquet, niveau communal)
CRIMES_URL = (
    "https://www.data.gouv.fr/api/1/datasets/r/"
    "98fd2271-4d76-4015-a80c-bcec329f6ad0"
)

# 2) Contours administratifs — Départements (GeoJSON simplifié, stable)
# Version 1000m = plus léger, parfait pour Streamlit
DEPS_GEOJSON_URL = (
    "https://etalab-datasets.geo.data.gouv.fr/"
    "contours-administratifs/2025/geojson/"
    "departements-1000m.geojson"
)

# 3) INSEE — Population par département (1 feuille = 1 année)
POP_XLS_URL = (
    "https://www.insee.fr/fr/statistiques/fichier/1893198/"
    "estim-pop-dep-sexe-gca-1975-2023.xls"
)


# =========================
# Colonnes normalisées
# =========================

COL_DEP = "dep"
COL_YEAR = "year"
COL_INDICATOR = "indicator"
COL_COUNT = "count"


# =========================
# Fichiers cache locaux
# =========================

CRIMES_LOCAL = f"{RAW_DIR}/ssmsi_departement.parquet"
DEPS_LOCAL_GEOJSON = f"{RAW_DIR}/departements-1000m.geojson"
POP_LOCAL_XLS = f"{RAW_DIR}/insee_pop_dep_1975_2023.xls"

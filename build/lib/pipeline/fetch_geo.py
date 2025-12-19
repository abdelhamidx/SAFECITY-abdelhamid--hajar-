import geopandas as gpd
from pipeline.config import DEPS_GEOJSON_URL, DEPS_LOCAL_GEOJSON
from utils.io import download_if_missing

def fetch_geo() -> gpd.GeoDataFrame:
    path = download_if_missing(DEPS_GEOJSON_URL, DEPS_LOCAL_GEOJSON)
    gdf = gpd.read_file(path)

    # Dans ces fichiers, la colonne code département est généralement "code"
    if "code" in gdf.columns:
        gdf["code_insee"] = gdf["code"].astype(str)
    elif "code_insee" in gdf.columns:
        gdf["code_insee"] = gdf["code_insee"].astype(str)
    else:
        raise ValueError(f"Colonnes dispo: {list(gdf.columns)}. Impossible de trouver le code département.")

    gdf["code_insee"] = gdf["code_insee"].str.strip().str.upper()
    gdf.loc[gdf["code_insee"].str.fullmatch(r"\d"), "code_insee"] = gdf["code_insee"].str.zfill(2)

    return gdf[["code_insee", "geometry"]]

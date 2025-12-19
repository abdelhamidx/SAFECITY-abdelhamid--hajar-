import json
import numpy as np
import pandas as pd
import geopandas as gpd
import plotly.express as px


def _clip_series(s: pd.Series, low_q: float = 0.02, high_q: float = 0.98) -> pd.Series:
    """Clip pour éviter qu’un ou deux outliers écrasent toute la carte."""
    s = pd.to_numeric(s, errors="coerce")
    if s.dropna().empty:
        return s
    lo = s.quantile(low_q)
    hi = s.quantile(high_q)
    if hi <= lo:
        return s
    return s.clip(lo, hi)


def make_map_dataset(df_year: pd.DataFrame) -> pd.DataFrame:
    """
    Agrège les données d'une année (déjà filtrée sur indicator + year) au niveau département.
    Sortie: dep, count, rate_per_1000, yoy
    """
    d = df_year.copy()
    d["dep"] = d["dep"].astype(str).str.strip().str.upper()

    out = (
        d.groupby("dep", as_index=False)
         .agg(
            count=("count", "sum"),
            rate_per_1000=("rate_per_1000", "mean"),
            yoy=("count_yoy_pct", "mean"),
         )
    )
    return out


def fig_map_choropleth(
    gdf: gpd.GeoDataFrame,
    df_year: pd.DataFrame,
    metric: str = "rate_per_1000",
):
    """
    Carte choroplèthe “pro”:
    - metric = "rate_per_1000" (recommandé) ou "count"
    - hover riche: taux, faits, YoY
    - clipping des valeurs pour une échelle lisible
    """
    if gdf.empty:
        raise ValueError("GeoDataFrame vide.")

    g = gdf[["code_insee", "geometry"]].copy()
    g["code_insee"] = g["code_insee"].astype(str).str.strip().str.upper()

    # CRS WGS84 pour Plotly (souvent déjà OK)
    try:
        if g.crs is not None and "4326" not in str(g.crs):
            g = g.to_crs(epsg=4326)
    except Exception:
        pass

    map_df = make_map_dataset(df_year)

    # Valeur affichée
    if metric not in ("rate_per_1000", "count"):
        metric = "rate_per_1000"

    # Valeurs clippées pour une meilleure lisibilité
    map_df[f"{metric}_clipped"] = _clip_series(map_df[metric])

    # GeoJSON FeatureCollection
    geojson_dict = json.loads(g.to_json())

    # Color scale lisible (Viridis)
    color_title = "Taux / 1000 hab." if metric == "rate_per_1000" else "Faits (total)"

    fig = px.choropleth(
        map_df,
        geojson=geojson_dict,
        locations="dep",
        featureidkey="properties.code_insee",
        color=f"{metric}_clipped",
        hover_name="dep",
        hover_data={
            "count": ":,.0f",
            "rate_per_1000": ":.3f",
            "yoy": ":.1f",
            f"{metric}_clipped": False,  # on cache la valeur clippée
        },
        labels={f"{metric}_clipped": color_title},
    )
    fig.update_geos(fitbounds="locations", visible=False)
    fig.update_layout(
        coloraxis_colorbar=dict(title=color_title),
        margin=dict(l=10, r=10, t=10, b=10),
    )
    return fig


def fig_line_rate_over_time(df: pd.DataFrame):
    """
    Courbe: taux/1000 par année et par département.
    """
    if df.empty:
        return px.line(title="Aucune donnée (filtre trop restrictif).")

    by_year = (
        df.groupby(["year", "dep"], as_index=False)
          .agg(rate_per_1000=("rate_per_1000", "mean"), count=("count", "sum"))
          .sort_values(["year", "dep"])
    )
    fig = px.line(by_year, x="year", y="rate_per_1000", color="dep", markers=True,
                  hover_data={"count": ":,.0f"})
    fig.update_layout(
        xaxis_title="Année",
        yaxis_title="Taux pour 1000 habitants",
        legend_title="Département",
        margin=dict(l=10, r=10, t=10, b=10),
    )
    return fig


def fig_bar_top_departements(df_year: pd.DataFrame, metric: str = "rate_per_1000", top_n: int = 15):
    """
    Bar: Top N départements pour une année.
    metric: rate_per_1000 ou count
    """
    if df_year.empty:
        return px.bar(title="Aucune donnée (année/indicateur).")

    d = make_map_dataset(df_year)

    if metric not in ("rate_per_1000", "count"):
        metric = "rate_per_1000"

    d = d.sort_values(metric, ascending=False).head(top_n)
    ylab = "Taux / 1000" if metric == "rate_per_1000" else "Faits (total)"

    fig = px.bar(d, x="dep", y=metric, hover_data={"count": ":,.0f", "rate_per_1000": ":.3f", "yoy": ":.1f"})
    fig.update_layout(
        xaxis_title="Département",
        yaxis_title=ylab,
        margin=dict(l=10, r=10, t=10, b=10),
    )
    return fig


def fig_bar_yoy(df_year: pd.DataFrame, top_n: int = 10):
    """
    Bar divergente: Top hausses / baisses YoY sur l’année.
    """
    if df_year.empty:
        return px.bar(title="Aucune donnée (année/indicateur).")

    d = make_map_dataset(df_year)
    d["yoy"] = pd.to_numeric(d["yoy"], errors="coerce")

    # garder valeurs finies
    d = d.replace([np.inf, -np.inf], np.nan).dropna(subset=["yoy"])
    if d.empty:
        return px.bar(title="YoY indisponible (pas assez d'années).")

    up = d.sort_values("yoy", ascending=False).head(top_n)
    down = d.sort_values("yoy", ascending=True).head(top_n)
    both = pd.concat([down, up], ignore_index=True)

    fig = px.bar(
        both,
        x="dep",
        y="yoy",
        hover_data={"count": ":,.0f", "rate_per_1000": ":.3f"},
        labels={"yoy": "Variation YoY (%)"},
    )
    fig.update_layout(
        xaxis_title="Département",
        yaxis_title="Variation YoY (%)",
        margin=dict(l=10, r=10, t=10, b=10),
    )
    return fig

import json
import pandas as pd
import geopandas as gpd
import plotly.express as px


def _clip(s: pd.Series, q_low=0.02, q_high=0.98) -> pd.Series:
    s = pd.to_numeric(s, errors="coerce")
    if s.dropna().empty:
        return s
    lo, hi = s.quantile(q_low), s.quantile(q_high)
    if hi <= lo:
        return s
    return s.clip(lo, hi)


def dep_table(df_year: pd.DataFrame) -> pd.DataFrame:
    """
    Table agrégée par département pour une année donnée (df_year déjà filtré sur année+indicateur).
    """
    agg = df_year.groupby("dep", as_index=False).agg(
        faits=("count", "sum"),
        taux=("rate_per_1000", "mean"),
    )
    # YoY peut exister mais on ne l'affiche plus dans l'UI (on le garde juste si hover carte)
    if "rate_yoy_diff" in df_year.columns:
        yoy = df_year.groupby("dep", as_index=False)["rate_yoy_diff"].mean().rename(columns={"rate_yoy_diff": "delta_taux"})
    else:
        yoy = df_year.groupby("dep", as_index=False)["count_yoy_pct"].mean().rename(columns={"count_yoy_pct": "delta_taux"})
    return agg.merge(yoy, on="dep", how="left")


def fig_map_taux(gdf: gpd.GeoDataFrame, df_year: pd.DataFrame):
    """
    Carte choroplèthe (couleur = taux/1000).
    """
    geo = gdf.copy()
    geo["code_insee"] = geo["code_insee"].astype(str).str.strip().str.upper()

    d = dep_table(df_year)
    d["dep"] = d["dep"].astype(str).str.strip().str.upper()

    if "nom_dep" in geo.columns:
        d = d.merge(geo[["code_insee", "nom_dep"]], left_on="dep", right_on="code_insee", how="left")
    else:
        d["nom_dep"] = d["dep"]

    d["taux_clip"] = _clip(d["taux"])
    geojson = json.loads(geo.to_json())

    fig = px.choropleth(
        d,
        geojson=geojson,
        locations="dep",
        featureidkey="properties.code_insee",
        color="taux_clip",
        hover_name="nom_dep",
        hover_data={
            "dep": True,
            "faits": ":,.0f",
            "taux": ":.3f",
            "delta_taux": ":+.3f",
            "taux_clip": False,
            "code_insee": False,
        },
        labels={
            "dep": "Code",
            "faits": "Faits (total)",
            "taux": "Taux/1000",
            "delta_taux": "YoY (Δ taux/1000)",
            "taux_clip": "Taux pour 1 000 habitants",
        },
    )
    fig.update_geos(fitbounds="locations", visible=False)
    fig.update_layout(coloraxis_colorbar=dict(title="Taux/1000"), margin=dict(l=10, r=10, t=10, b=10))
    return fig


def fig_line_faits_over_time(df: pd.DataFrame, name_map: dict[str, str]):
    """
    Courbe: évolution des FAITS (count) par année pour les départements sélectionnés.
    """
    if df.empty:
        return px.line(title="Aucune donnée pour ces filtres.")

    by = (
        df.groupby(["year", "dep"], as_index=False)
        .agg(faits=("count", "sum"), taux=("rate_per_1000", "mean"))
        .sort_values(["year", "dep"])
    )
    by["departement"] = by["dep"].map(lambda x: f"{name_map.get(x, x)} ({x})")

    fig = px.line(
        by,
        x="year",
        y="faits",
        color="departement",
        markers=True,
        hover_data={"taux": ":.3f"},
        labels={"year": "Année", "faits": "Faits (total)", "departement": "Département"},
    )
    fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), legend_title="Département")
    return fig


def fig_france_faits_over_time(df_indicator: pd.DataFrame):
    """
    Courbe France entière: somme des faits par année (tous départements).
    df_indicator est filtré uniquement sur l'indicateur (pas sur dep, pas sur year).
    """
    if df_indicator.empty:
        return px.line(title="Aucune donnée France entière pour cet indicateur.")

    fr = (
        df_indicator.groupby("year", as_index=False)
        .agg(faits=("count", "sum"))
        .sort_values("year")
    )
    fig = px.line(
        fr,
        x="year",
        y="faits",
        markers=True,
        labels={"year": "Année", "faits": "Faits (France entière)"},
    )
    fig.update_layout(margin=dict(l=10, r=10, t=10, b=10))
    return fig


def fig_bar_top_taux(df_year: pd.DataFrame, name_map: dict[str, str], top_n: int = 15):
    d = dep_table(df_year).sort_values("taux", ascending=False).head(top_n)
    d["departement"] = d["dep"].map(lambda x: f"{name_map.get(x, x)} ({x})")
    fig = px.bar(
        d,
        x="departement",
        y="taux",
        hover_data={"faits": ":,.0f", "delta_taux": ":+.3f"},
        labels={"departement": "Département", "taux": "Taux pour 1 000 habitants"},
    )
    fig.update_xaxes(tickangle=-35)
    fig.update_layout(margin=dict(l=10, r=10, t=10, b=10))
    return fig


def fig_bar_top_faits(df_year: pd.DataFrame, name_map: dict[str, str], top_n: int = 15):
    d = dep_table(df_year).sort_values("faits", ascending=False).head(top_n)
    d["departement"] = d["dep"].map(lambda x: f"{name_map.get(x, x)} ({x})")
    fig = px.bar(
        d,
        x="departement",
        y="faits",
        hover_data={"taux": ":.3f", "delta_taux": ":+.3f"},
        labels={"departement": "Département", "faits": "Faits (total)"},
    )
    fig.update_xaxes(tickangle=-35)
    fig.update_layout(margin=dict(l=10, r=10, t=10, b=10))
    return fig

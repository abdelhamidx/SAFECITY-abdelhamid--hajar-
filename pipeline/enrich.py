import numpy as np
import pandas as pd
from pipeline.config import COL_DEP, COL_YEAR, COL_INDICATOR, COL_COUNT

def enrich(crimes: pd.DataFrame, pop: pd.DataFrame) -> pd.DataFrame:
    """
    Enrichit crimes avec:
    - population
    - rate_per_1000
    - YoY robuste:
        * count_yoy_pct_safe : variation % avec garde-fou (pas d'inf)
        * rate_yoy_diff      : variation en points sur le taux (recommandée)
    """
    df = crimes.merge(pop, on=[COL_DEP, COL_YEAR], how="left")
    df = df.dropna(subset=["population"])

    # taux / 1000
    df["rate_per_1000"] = (df[COL_COUNT] / df["population"]) * 1000

    # tri pour calculs temporels
    df = df.sort_values([COL_DEP, COL_INDICATOR, COL_YEAR])

    # valeurs précédentes
    g = df.groupby([COL_DEP, COL_INDICATOR], observed=False)
    df["count_prev"] = g[COL_COUNT].shift(1)
    df["rate_prev"] = g["rate_per_1000"].shift(1)

    # 1) Variation en points (jamais inf)
    df["rate_yoy_diff"] = df["rate_per_1000"] - df["rate_prev"]

    # 2) Variation % robuste (évite division par 0)
    denom = df["count_prev"].clip(lower=1)  # au minimum 1
    df["count_yoy_pct_safe"] = ((df[COL_COUNT] - df["count_prev"]) / denom) * 100

    # nettoyer inf / valeurs absurdes
    df["count_yoy_pct_safe"] = df["count_yoy_pct_safe"].replace([np.inf, -np.inf], np.nan)
    df["count_yoy_pct_safe"] = df["count_yoy_pct_safe"].clip(lower=-500, upper=500)

    # (optionnel) garder l'ancien champ si tu l'utilises ailleurs
    df["count_yoy_pct"] = df["count_yoy_pct_safe"]

    # cleanup colonnes temporaires
    df = df.drop(columns=["count_prev", "rate_prev"])

    return df

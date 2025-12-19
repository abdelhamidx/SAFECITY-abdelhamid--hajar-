import pandas as pd
from pipeline.config import (
    COL_DEP,
    COL_YEAR,
    COL_INDICATOR,
    COL_COUNT,
)

def enrich(crimes: pd.DataFrame, pop: pd.DataFrame) -> pd.DataFrame:
    """
    Enrichit les données de criminalité avec :
    - population
    - taux pour 1000 habitants
    - variation annuelle (%)
    """
    # Merge crimes ↔ population
    df = crimes.merge(
        pop,
        on=[COL_DEP, COL_YEAR],
        how="left"
    )

    # Supprimer lignes sans population
    df = df.dropna(subset=["population"])

    # Taux pour 1000 habitants
    df["rate_per_1000"] = (df[COL_COUNT] / df["population"]) * 1000

    # Trier avant calcul YoY
    df = df.sort_values([COL_DEP, COL_INDICATOR, COL_YEAR])

    # Variation annuelle (%), sans warning pandas
    df["count_yoy_pct"] = (
        df.groupby(
            [COL_DEP, COL_INDICATOR],
            observed=False
        )[COL_COUNT]
        .pct_change() * 100
    )

    return df

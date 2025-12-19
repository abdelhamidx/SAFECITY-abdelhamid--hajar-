import re
import pandas as pd
from pipeline.config import COL_DEP, COL_YEAR, COL_INDICATOR, COL_COUNT

def _pick_col(df: pd.DataFrame, patterns: list[str]) -> str:
    for p in patterns:
        for c in df.columns:
            if re.search(p, str(c), re.I):
                return c
    raise KeyError(f"Colonne non trouvée pour patterns={patterns}. Colonnes={list(df.columns)}")

def _dep_from_codgeo(code: str) -> str | None:
    """
    Extrait le code département depuis un code géo (souvent commune INSEE):
    - Métropole: 5 chiffres -> dep = 2 premiers (ex: 75056 -> 75)
    - Corse: 2Axxx / 2Bxxx
    - DOM: 971xx -> 971, etc.
    """
    if code is None:
        return None
    s = str(code).strip().upper()

    # Corse
    if s.startswith("2A"):
        return "2A"
    if s.startswith("2B"):
        return "2B"

    # DOM (3 chiffres)
    if re.match(r"^(97|98)\d", s):
        return s[:3]

    # Métropole (code numérique)
    m = re.match(r"^\d{5}$", s)
    if m:
        return s[:2]

    # fallback: si déjà un dep
    if re.match(r"^\d{2}$", s):
        return s
    if re.match(r"^\d{3}$", s):
        return s

    return None

def transform_crimes(df: pd.DataFrame) -> pd.DataFrame:
    # colonnes réelles vues chez toi :
    # CODGEO_2025, annee, indicateur, nombre, taux_pour_mille, ...
    geo_c = _pick_col(df, [r"codgeo", r"codgeo", r"codegeo", r"geo"])
    year_c = _pick_col(df, [r"annee", r"année", r"year"])
    ind_c  = _pick_col(df, [r"indicateur"])
    cnt_c  = _pick_col(df, [r"nombre", r"\bcount\b", r"nb"])

    out = df[[geo_c, year_c, ind_c, cnt_c]].copy()
    out.columns = ["_geo", COL_YEAR, COL_INDICATOR, COL_COUNT]

    out[COL_DEP] = out["_geo"].map(_dep_from_codgeo)
    out = out.drop(columns=["_geo"])

    out = out.dropna(subset=[COL_DEP, COL_YEAR, COL_INDICATOR, COL_COUNT])

    out[COL_YEAR] = pd.to_numeric(out[COL_YEAR], errors="coerce").astype("Int64")
    out[COL_COUNT] = pd.to_numeric(out[COL_COUNT], errors="coerce")

    out = out.dropna(subset=[COL_YEAR, COL_COUNT])
    out[COL_YEAR] = out[COL_YEAR].astype(int)

    # normaliser dep numérique sur 2 chiffres (laisser 2A/2B et 3 chiffres DOM)
    mask2 = out[COL_DEP].str.fullmatch(r"\d{1}")
    out.loc[mask2, COL_DEP] = out.loc[mask2, COL_DEP].str.zfill(2)

    return out

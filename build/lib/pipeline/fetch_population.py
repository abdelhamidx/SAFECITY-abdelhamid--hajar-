import re
import pandas as pd
from pipeline.config import POP_XLS_URL, POP_LOCAL_XLS
from utils.io import download_if_missing

DEP_RE = re.compile(r"^(?:\d{1,2}|2A|2B)$")

def fetch_population() -> pd.DataFrame:
    path = download_if_missing(POP_XLS_URL, POP_LOCAL_XLS)

    xls = pd.ExcelFile(path)
    rows = []

    for sheet in xls.sheet_names:
        # feuilles années uniquement
        if not re.fullmatch(r"\d{4}", str(sheet)):
            continue
        year = int(sheet)

        # lecture brute (sans header)
        raw = pd.read_excel(xls, sheet_name=sheet, header=None)

        # trouver la 1ère ligne de données (celle où la colonne 0 ressemble à un code département)
        start_idx = None
        for i in range(len(raw)):
            v = str(raw.iat[i, 0]).strip().upper()
            if DEP_RE.match(v):
                start_idx = i
                break

        if start_idx is None:
            continue

        # Sélection colonnes: 0 = dep_code, 7 = Total "Ensemble"
        # (structure visible dans ton debug : Total ensemble est le premier "Total")
        if raw.shape[1] <= 7:
            continue

        df = raw.iloc[start_idx:, [0, 7]].copy()
        df.columns = ["dep", "population"]
        df["year"] = year

        df["dep"] = df["dep"].astype(str).str.strip().str.upper()
        df = df[df["dep"].apply(lambda x: bool(DEP_RE.match(x)))]
        df.loc[df["dep"].str.fullmatch(r"\d"), "dep"] = df["dep"].str.zfill(2)

        df["population"] = pd.to_numeric(df["population"], errors="coerce")
        df = df.dropna(subset=["population"])

        rows.append(df)

    if not rows:
        raise RuntimeError("Aucune population INSEE n'a pu être extraite (structure inattendue).")

    out = pd.concat(rows, ignore_index=True)
    return out

import glob
import pandas as pd
from fastapi import FastAPI, Query

app = FastAPI(title="SafeCity API", version="1.0")

def load_latest_enriched():
    files = sorted(glob.glob("data/processed/safecity_enriched_*.parquet"))
    if not files:
        raise RuntimeError("No processed data found. Run pipeline first.")
    return pd.read_parquet(files[-1])

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/indicators")
def indicators():
    df = load_latest_enriched()
    return {"indicators": sorted(df["indicator"].astype(str).unique().tolist())}

@app.get("/stats")
def stats(
    indicator: str = Query(...),
    year: int = Query(...),
):
    df = load_latest_enriched()
    d = df[(df["indicator"].astype(str) == indicator) & (df["year"] == year)].copy()

    by_dep = (
        d.groupby("dep", as_index=False)
         .agg(count=("count", "sum"), rate_per_1000=("rate_per_1000", "mean"))
         .sort_values("rate_per_1000", ascending=False)
    )
    return {"rows": by_dep.to_dict(orient="records")}

import pandas as pd
from pipeline.config import CRIMES_URL, CRIMES_LOCAL
from utils.io import download_if_missing

def fetch_crimes() -> pd.DataFrame:
    path = download_if_missing(CRIMES_URL, CRIMES_LOCAL)
    df = pd.read_parquet(path)
    return df

import os
from datetime import datetime
from pipeline.config import PROCESSED_DIR

def store_parquet(df, prefix: str) -> str:
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    name = f"{prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.parquet"
    path = os.path.join(PROCESSED_DIR, name)
    df.to_parquet(path, index=False)
    return path

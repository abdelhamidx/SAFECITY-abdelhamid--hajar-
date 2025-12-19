from pipeline.fetch_crimes import fetch_crimes
from pipeline.fetch_population import fetch_population
from pipeline.fetch_geo import fetch_geo
from pipeline.transform import transform_crimes
from pipeline.enrich import enrich
from pipeline.store import store_parquet

def run():
    print("1) Fetch crimes...")
    crimes_raw = fetch_crimes()

    print("2) Fetch population...")
    pop = fetch_population()

    print("3) Fetch geo...")
    geo = fetch_geo()

    print("4) Transform crimes...")
    crimes = transform_crimes(crimes_raw)

    print("5) Enrich (rates, yoy)...")
    enriched = enrich(crimes, pop)

    print("6) Store...")
    p1 = store_parquet(enriched, "safecity_enriched")
    p2 = store_parquet(geo, "safecity_departements_geo")
    print("Saved:", p1, p2)

if __name__ == "__main__":
    run()

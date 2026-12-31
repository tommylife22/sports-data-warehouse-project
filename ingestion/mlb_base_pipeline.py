from pathlib import Path
import dlt
from dlt.sources.helpers import requests

BASE_URL = "https://statsapi.mlb.com/api/v1"
DB_PATH = Path(__file__).resolve().parents[1] / "data" / "sports-analytics.duckdb"

@dlt.resource(name="teams", write_disposition="merge", primary_key=["id", "season"])
def teams(seasons: list[int]):
    for season in seasons:
        response = requests.get(
            f"{BASE_URL}/teams", params={"sportId": 1, "season": season}
        )
        response.raise_for_status()
        yield response.json()["teams"]
        
if __name__ == "__main__":
    
    pipeline = dlt.pipeline(
        pipeline_name="mlb_base",
        destination=dlt.destinations.duckdb(str(DB_PATH)),
        dataset_name="raw_mlb",
    )
    load_info = pipeline.run(teams(seasons=[2025,2026]))
    print(load_info)
    print(pipeline.last_trace.last_normalize_info)
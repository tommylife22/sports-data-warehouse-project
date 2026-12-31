from pathlib import Path
import dlt
from dlt.sources.helpers import requests

BASE_URL = "https://statsapi.mlb.com/api/v1"
DB_PATH = Path(__file__).resolve().parents[1] / "data" / "sports-analytics.duckdb"

@dlt.resource(
    name="teams",
    write_disposition="merge",
    primary_key=["id", "season"]
)
def teams(seasons: list[int], sport_ids: list[int]):
    for season in seasons:
        response = requests.get(
            f"{BASE_URL}/teams",
            params={"sportIds": ",".join(map(str, sport_ids)), "season": season},
        )
        response.raise_for_status()
        yield response.json()["teams"]
        

@dlt.resource(
    name="schedule",
    write_disposition="merge",
    primary_key=["gamePk", "schedule_date"],
)
def schedule(start_date: str, end_date: str):
    response = requests.get(
        f"{BASE_URL}/schedule",
        params={"sportId": 1, "startDate": start_date, "endDate": end_date},
    )
    response.raise_for_status()

    for day in response.json()["dates"]:
        for game in day["games"]:
            game["schedule_date"] = day["date"]
            yield game
            
@dlt.source
def mlb_stats_api(
    seasons: list[int], sport_ids: list[int], start_date: str, end_date: str
):
    return [
        teams(seasons=seasons, sport_ids=sport_ids),
        schedule(start_date=start_date, end_date=end_date),
    ]
        
if __name__ == "__main__":
    pipeline = dlt.pipeline(
        pipeline_name="mlb_base",
        destination=dlt.destinations.duckdb(str(DB_PATH)),
        dataset_name="raw_mlb",
    )

    source = mlb_stats_api(
        seasons=[2020, 2021, 2022, 2023, 2024, 2025, 2026],
        start_date="2020-01-01",
        end_date="2026-12-31",
        sport_ids=[1, 11, 12, 13, 14, 16, 17, 21, 23, 61, 32, 31, 51, 509, 510, 6005, 52, 22, 586, 576]
    )

    load_info = pipeline.run(source)
    print(load_info)
    print(pipeline.last_trace.last_normalize_info)
from pathlib import Path
import dlt
from dlt.sources.helpers import requests

BASE_URL = "https://statsapi.mlb.com/api/v1"
DB_PATH = Path(__file__).resolve().parents[1] / "data" / "sports-analytics.duckdb"

def get_game_pks(
    pipeline, start_date: str, end_date: str, skip_loaded: bool = False
) -> list[int]:
    skip_filter = (
        "and game_pk not in (select game_pk from team_boxscores)"
        if skip_loaded
        else ""
    )
    with pipeline.sql_client() as client:
        rows = client.execute_sql(
            f"""
            select distinct game_pk
            from schedule
            where official_date between %s and %s
              and game_type in ('R', 'F', 'D', 'L', 'W')
              and status__abstract_game_state = 'Final'
              and status__detailed_state not in ('Postponed', 'Cancelled')
              {skip_filter}
            order by game_pk
            """,
            start_date,
            end_date,
        )
    return [row[0] for row in rows]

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
def schedule(sport_ids: list[int], start_date: str, end_date: str):
    start_year = int(start_date[:4])
    end_year = int(end_date[:4])

    for sport_id in sport_ids:
        for year in range(start_year, end_year + 1):
            response = requests.get(
                f"{BASE_URL}/schedule",
                params={
                    "sportId": sport_id,
                    "startDate": max(start_date, f"{year}-01-01"),
                    "endDate": min(end_date, f"{year}-12-31"),
                },
            )
            response.raise_for_status()

            for day in response.json()["dates"]:
                for game in day["games"]:
                    game["schedule_date"] = day["date"]
                    game["sport_id"] = sport_id
                    yield game
            
@dlt.source
def mlb_stats_api(
    seasons: list[int], sport_ids: list[int], start_date: str, end_date: str
):
    return [
        teams(seasons=seasons, sport_ids=sport_ids),
        schedule(sport_ids=sport_ids, start_date=start_date, end_date=end_date),
    ]
    
@dlt.resource(
    name="game_pks",
    selected=False
)
def game_pks(pks: list[int]):
    yield from pks
    
@dlt.transformer(
    name="boxscores",
    selected=False,
    parallelized=True
)
def boxscores(game_pk: int):
    response = requests.get(f"{BASE_URL}/game/{game_pk}/boxscore")
    response.raise_for_status()
    return {"gamePk": game_pk, "teams": response.json()["teams"]}

@dlt.transformer(
    name="player_boxscores",
    write_disposition="merge",
    primary_key=["gamePk", "player_id"]
)
def player_boxscores(boxscore: dict):
    for side in ["home", "away"]:
        team = boxscore["teams"][side]
        for player in team["players"].values():
            row = {k: v for k, v in player.items() if k != "seasonStats"}
            row["gamePk"] = boxscore["gamePk"]
            row["player_id"] = player["person"]["id"]
            row["team_id"] = team["team"]["id"]
            row["side"] = side
            yield row
            
@dlt.transformer(
    name="team_boxscores",
    write_disposition="merge",
    primary_key=["gamePk", "team_id"],
)
def team_boxscores(boxscore: dict):
    for side in ["home", "away"]:
        team = boxscore["teams"][side]
        yield {
            "gamePk": boxscore["gamePk"],
            "team_id": team["team"]["id"],
            "side": side,
            "stats": team["teamStats"],
        }
        
@dlt.source
def mlb_boxscores(pks: list[int]):
    raw = game_pks(pks) | boxscores
    return [
        raw | player_boxscores,
        raw | team_boxscores,
    ]
        
def load_base(pipeline):
    source = mlb_stats_api(
        seasons=[2020, 2021, 2022, 2023, 2024, 2025, 2026],
        start_date="2020-01-01",
        end_date="2026-12-31",
        sport_ids=[1, 11, 12, 13, 14, 16],
    )
    return pipeline.run(source)


def load_boxscores(pipeline, start_date: str, end_date: str):
    pks = get_game_pks(pipeline, start_date, end_date)
    print(f"Requesting {len(pks)} boxscores")
    return pipeline.run(mlb_boxscores(pks))


if __name__ == "__main__":
    pipeline = dlt.pipeline(
        pipeline_name="mlb_base",
        destination=dlt.destinations.duckdb(str(DB_PATH)),
        dataset_name="raw_mlb",
    )

    # load_info = load_base(pipeline)
    load_info = load_boxscores(pipeline, "2026-01-01", "2026-12-31")

    print(load_info)
    print(pipeline.last_trace.last_normalize_info)
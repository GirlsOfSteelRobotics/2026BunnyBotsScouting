import pathlib
import pandas as pd

EVENT_KEY = "mock_data"
SCRIPT_DIRECTORY = pathlib.Path(__file__).resolve().parent
ROBOT_STATIONS = ("R1", "R2", "R3", "B1", "B2", "B3")


def load_scouted_data():
    """Load the QRScout export and compute the columns consumed by the app."""
    event_directory = SCRIPT_DIRECTORY / f"data/{EVENT_KEY}"
    scouted_data = pd.read_csv(
        event_directory / "scouted_data.tsv",
        sep="\t",
        dtype={"Team Number": str, "Match Number": "Int64", "No Show": "boolean"},
    )

    scouted_data = scouted_data.rename(
        columns={
            "Scout Initials": "Scouter Initials",
            "Team Number": "Team and Robot",
            "Auto Carrots in Pantry": "autoCarrot",
            "Auto Carrots in Oven": "autoCarrotO",
            "L1 Carrots": "matchCarrotL1",
            "L2 Carrots": "matchCarrotL2",
            "L3 Carrots": "matchCarrotL3",
            "Carrots In Oven": "matchCarrotO",
            "Carrots Hauled": "Harvest Haul Carrots",
            "L1 Cakes": "matchCarrotCakeL1",
            "L2 Cakes": "matchCarrotCakeL2",
            "L3 Cakes": "matchCarrotCakeL3",
            "Cakes In Oven": "matchCarrotCakeO",
            "Cakes Hauled": "Harvest Haul Carrot Cakes",
            "Defensive Strategy": "Defense Strategy",
            "Defensive Rating": "Defense Skill",
        }
    )
    scouted_data = _add_qualification_results(
        scouted_data, event_directory / "quals.csv"
    )

    # These breakdowns are unavailable in the new data.
    for column in (
        "autoCarrotL1",
        "autoCarrotL2",
        "autoCarrotL3",
        "autoCarrotCakeL1",
        "autoCarrotCakeL2",
        "autoCarrotCakeL3",
        "autoCarrotCake",
        "autoCarrotCakeO",
        "telCarrotL1",
        "telCarrotL2",
        "telCarrotL3",
        "telCarrotO",
        "telCarrotCakeL1",
        "telCarrotCakeL2",
        "telCarrotCakeL3",
        "telCarrotCakeO",
    ):
        scouted_data[column] = float("nan")

    scouted_data["telCarrot"] = float("nan")
    scouted_data["telCarrotCake"] = float("nan")

    scouted_data["matchCarrot"] = (
        scouted_data["matchCarrotL1"]
        + scouted_data["matchCarrotL2"]
        + scouted_data["matchCarrotL3"]
    )
    scouted_data["matchCarrotCake"] = (
        scouted_data["matchCarrotCakeL1"]
        + scouted_data["matchCarrotCakeL2"]
        + scouted_data["matchCarrotCakeL3"]
    )

    scouted_data["parkPoints"] = scouted_data["Park"].astype(float) * 2

    scouted_data["Endgame Points"] = (
        scouted_data["parkPoints"]
        + scouted_data["Harvest Haul Carrot Points"]
        + scouted_data["Harvest Haul Carrot Cake Points"]
    )

    scouted_data["totalAutoOven"] = scouted_data["autoCarrotO"]
    scouted_data["totalTelOven"] = float("nan")

    scouted_data["Oven Scoring"] = (
        scouted_data["matchCarrotO"] + scouted_data["matchCarrotCakeO"]
    )

    scouted_data["Auto Pantry"] = (
        scouted_data["autoCarrot"] + scouted_data["autoCarrotCake"]
    )
    scouted_data["Teleop Pantry"] = (
        float("nan")
    )

    scouted_data["Pantry Scoring"] = (
        scouted_data["matchCarrot"] + scouted_data["matchCarrotCake"]
    )

    scouted_data["Carrots"] = (
        scouted_data["matchCarrot"]
        + scouted_data["matchCarrotO"]
        + scouted_data["Harvest Haul Carrots"]
    )

    scouted_data["Carrot Cakes"] = (
        scouted_data["matchCarrotCake"]
        + scouted_data["matchCarrotCakeO"]
        + scouted_data["Harvest Haul Carrot Cakes"]
    )

    # Exact auto points need pantry levels and recorded cake scores.
    scouted_data["Auto Points"] = float("nan")

    scouted_data["Teleop Points"] = float("nan")

    scouted_data["Match Scoring Points"] = (
        scouted_data["matchCarrotO"] * 2
        + scouted_data["matchCarrotCakeO"]
        + scouted_data["matchCarrotL1"] * 3
        + scouted_data["matchCarrotL2"] * 4
        + scouted_data["matchCarrotL3"] * 5
        + scouted_data["matchCarrotCakeL1"] * 8
        + scouted_data["matchCarrotCakeL2"] * 10
        + scouted_data["matchCarrotCakeL3"] * 12
    )

    scouted_data["Auto and Endgame Points"] = (
        scouted_data["Auto Points"] + scouted_data["Endgame Points"]
    )

    scouted_data["Total Points"] = (
        scouted_data["Match Scoring Points"]
        + scouted_data["Endgame Points"]
    )

    return scouted_data


def _add_qualification_results(scouted_data, path):
    """Attach qualification results to the same match and robot station."""
    qualification_fields = {
        "Park": "park",
        "Auto Cross Kitchen Line": "taxi",
        "Harvest Haul Carrot Points": "carrot_haul",
        "Harvest Haul Carrot Cake Points": "cake_haul",
    }
    if not path.is_file():
        return scouted_data.assign(**dict.fromkeys(qualification_fields, float("nan")))

    new_df = pd.read_csv(path, dtype={"match_number": "Int64"})
    if not new_df["match_number"].is_unique:
        raise ValueError("quals.csv must contain one row per match number.")

    def first_or_missing(values):
        return float("nan") if values.empty else values.iloc[0]

    og_df = scouted_data.copy()
    valid_stations = set(ROBOT_STATIONS)
    for column, field in qualification_fields.items():
        og_df[column] = og_df.apply(
            lambda row: (
                first_or_missing(
                    new_df.loc[
                        new_df["match_number"] == row["Match Number"],
                        field + "_" + row["Robot"],
                    ]
                )
                if row["Robot"] in valid_stations
                else float("nan")
            ),
            axis=1,
        )

    for column in ("Park", "Auto Cross Kitchen Line"):
        og_df[column] = og_df[column].astype("boolean")
    og_df["Harvest Haul Carrot Points"] = og_df["Harvest Haul Carrot Points"].astype(
        float
    )
    og_df["Harvest Haul Carrot Cake Points"] = (
        og_df["Harvest Haul Carrot Cake Points"].astype(float) * 3
    )
    return og_df


def load_match_sched():
    return pd.read_csv(
        SCRIPT_DIRECTORY / f"data/{EVENT_KEY}/match_schedule.csv", dtype=str
    )


def team_number_sort_key(team_number: str) -> tuple[int, str]:
    """Sort by team number, with a team's b robot after its primary robot."""
    return int(team_number.removesuffix("b")), team_number


match_sched = load_match_sched()

# variables that i dont want to make again
match_numbers = sorted(match_sched["Match Number"], key=int)
team_numbers = sorted(
    match_sched[list(ROBOT_STATIONS)].to_numpy().ravel(),
    key=team_number_sort_key,
)
scouted_data = load_scouted_data()

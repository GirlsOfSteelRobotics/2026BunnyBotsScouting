import pathlib
import pandas as pd

EVENT_KEY = "bunnybots"
SCRIPT_DIRECTORY = pathlib.Path(__file__).resolve().parent
ROBOT_STATIONS = ("R1", "R2", "R3", "B1", "B2", "B3")

QRSCOUT_CODE_TO_COLUMN = {
    "scout": "Scout Initials",
    "match": "Match Number",
    "robot": "Robot",
    "team": "Team Number",
    "no_show": "No Show",
    "start_pos": "Starting Position",
    "auto_pantry": "Auto Carrots in Pantry",
    "auto_oven": "Auto Carrots in Oven",
    "auto_cakes": "Auto Cakes Collected",
    "kitchen_intake": "Kitchen Intake",
    "neutral_intake": "Neutral Zone Intake",
    "source_intake": "Depot Intake",
    "tele_carrots_l1": "L1 Carrots",
    "tele_carrots_l2": "L2 Carrots",
    "tele_carrots_l3": "L3 Carrots",
    "tele_carrots_oven": "Carrots In Oven",
    "parked_carrots": "Carrots Hauled",
    "tele_cakes_l1": "L1 Cakes",
    "tele_cakes_l2": "L2 Cakes",
    "tele_cakes_l3": "L3 Cakes",
    "tele_cakes_oven": "Cakes In Oven",
    "parked_cakes": "Cakes Hauled",
    "defensive_strategy": "Defensive Strategy",
    "defensive_rating": "Defensive Rating",
    "scoring_effectiveness": "Scoring Effectiveness",
    "driver_rating": "Driver Rating",
    "problems": "Problems?",
    "comments": "Comments",
}


def load_scouted_data():
    """Load the QRScout export and compute the columns consumed by the app."""
    event_directory = SCRIPT_DIRECTORY / f"data/{EVENT_KEY}"
    scouted_data = pd.read_csv(event_directory / "scouted_data.tsv", sep="\t")

    # The live QRScout export uses short snake_case codes; map them to the
    # column names used by the mock data so both formats load the same way.
    scouted_data = scouted_data.rename(columns=QRSCOUT_CODE_TO_COLUMN)
    scouted_data = scouted_data.astype(
        {"Team Number": str, "Match Number": "Int64", "No Show": "boolean"}
    )
    scouted_data["Robot"] = scouted_data["Robot"].str.strip().str.upper()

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
    scouted_data["Teleop Pantry"] = float("nan")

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

    # Auto pantry levels aren't scouted, so every auto pantry carrot is
    # counted at 4 points (the middle level), as the original formula did.
    scouted_data["Auto Points"] = (
        scouted_data["autoCarrotO"] * 2
        + scouted_data["autoCarrot"] * 4
        + scouted_data["Auto Cross Kitchen Line"].fillna(False).astype(float) * 2
    )

    # The level/oven counts are recorded for teleop only.
    scouted_data["Teleop Points"] = (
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
        scouted_data["Auto Points"]
        + scouted_data["Teleop Points"]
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

    # Scouts sometimes pick the wrong station, so prefer the station the
    # scouted team actually played in that match; fall back to the scouted one.
    team_columns = dict(
        zip(("red1", "red2", "red3", "blue1", "blue2", "blue3"), ROBOT_STATIONS)
    )
    station_by_team = {
        (match, str(team)): station
        for column, station in team_columns.items()
        for match, team in zip(new_df["match_number"], new_df[column])
    }

    og_df = scouted_data.copy()
    stations = og_df.apply(
        lambda row: station_by_team.get(
            (row["Match Number"], row["Team and Robot"]), row["Robot"]
        ),
        axis=1,
    )
    valid_stations = set(ROBOT_STATIONS)
    for column, field in qualification_fields.items():
        og_df[column] = [
            (
                first_or_missing(
                    new_df.loc[new_df["match_number"] == match, field + "_" + station]
                )
                if station in valid_stations
                else float("nan")
            )
            for match, station in zip(og_df["Match Number"], stations)
        ]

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

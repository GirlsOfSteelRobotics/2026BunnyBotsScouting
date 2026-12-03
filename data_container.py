import pathlib
import pandas as pd

EVENT_KEY = "mock_data"

SCOUTED_COLUMNS = [
    "Scouter Initials",
    "Match Number",
    "Team and Robot",
    "Starting Position",
    "No Show",
    "autoCarrotO",
    "autoCarrotPantry",
    "autoCakesCollected",
    "Kitchen Intake",
    "Neutral Zone Intake",
    "Depot Intake",
    "telCarrotO",
    "telCarrotCakeO",
    "telCarrotL1",
    "telCarrotL2",
    "telCarrotL3",
    "telCarrotCakeL1",
    "telCarrotCakeL2",
    "telCarrotCakeL3",
    "Harvest Haul Carrots",
    "Harvest Haul Carrot Cakes",
    "Defense Strategy",
    "Scoring Effectiveness",
    "Defense Skill",
    "Driver Rating",
    "Died",
    "Comments",
]

SCRIPT_DIRECTORY = pathlib.Path(__file__).resolve().parent


def load_scouted_data():
    scouted_data = pd.read_csv(
        SCRIPT_DIRECTORY / f"data/{EVENT_KEY}/scouted_data.tsv", sep="\t"
    )

    scouted_data = scouted_data.rename(
        columns={
            "scout": "Scouter Initials",
            "number": "Match Number",
            "teamNumber": "Team and Robot",
            "noShow": "No Show",
            "startPos": "Starting Position",
            "autoCarrotPantry": "Auto Pantry",
            "autoCarrotO": "Auto Oven",
            "autoCakesCollected": "Auto Cakes",
            "L1C": "telCarrotL1",
            "L2C": "telCarrotL2",
            "L3C": "telCarrotL3",
            "CO": "telCarrotOven",
            "L1CC": "telCarrotCakeL1",
            "L2CC": "telCarrotCakeL2",
            "L3CC": "telCarrotCakeL3",
            "CCO": "telCarrotCakeCake",
            "CH": "Harvest Caul Carrots",
            "CCH": "Harvest Caul Carrot Cakes",
            "IK": "Kitchen Intake",
            "INZ": "Neutral Zone Intake",
            "ID": "Depot Intake",
            "defenseStrat": "Defense Strategy",
            "driverRating": "Driver Rating",
            "scoringEff": "Scoring Effectiveness",
            "defenseEff": "Defense Skill",
            "died": "Died",
        }
    )
    scouted_data["Team and Robot"] = scouted_data["Team and Robot"].astype(str)

    scouted_data["telCarrot"] = (
        scouted_data["telCarrotL1"]
        + scouted_data["telCarrotL2"]
        + scouted_data["telCarrotL3"]
    )
    scouted_data["telCarrotCake"] = (
        scouted_data["telCarrotCakeL1"]
        + scouted_data["telCarrotCakeL2"]
        + scouted_data["telCarrotCakeL3"]
    )

    scouted_data["parkPoints"] = scouted_data["Park"] * 2
    scouted_data["Harvest Haul Carrot Points"] = scouted_data["Harvest Haul Carrots"]
    scouted_data["Harvest Haul Carrot Cake Points"] = (
        scouted_data["Harvest Haul Carrot Cakes"] * 3
    )

    scouted_data["Endgame Points"] = (
        scouted_data["parkPoints"]
        + scouted_data["Harvest Haul Carrot Points"]
        + scouted_data["Harvest Haul Carrot Cake Points"]
    )

    scouted_data["telOven"] = (
        scouted_data["telCarrotO"] + scouted_data["telCarrotCakeO"]
    )

    scouted_data["Oven Scoring"] = scouted_data["autoOven"] + scouted_data["telOven"]

    scouted_data["teleopPantry"] = (
        scouted_data["telCarrot"] + scouted_data["telCarrotCake"]
    )

    scouted_data["Pantry Scoring"] = (
        scouted_data["autoCarrotPantry"] + scouted_data["teleopPantry"]
    )

    scouted_data["Carrots Scored"] = (
        scouted_data["autoCarrotPantry"]
        + scouted_data["autoCarrotO"]
        + scouted_data["telCarrot"]
        + scouted_data["telCarrotO"]
        + scouted_data["telCarrotCakeO"]
        + scouted_data["Harvest Haul Carrots"]
    )

    scouted_data["Carrot Cakes Scored"] = (
        +scouted_data["telCarrotCake"]
        + scouted_data["telCarrotCakeO"]
        + scouted_data["Harvest Haul Carrot Cakes"]
    )

    scouted_data["Auto Points"] = (
        scouted_data["autoCarrotO"] * 2
        + scouted_data["autoCarrotPantry"] * 4
        + scouted_data["Auto Taxi"]
        * 2  # need to figure out how to take this and endgame park in through tba
    )

    scouted_data["Teleop Points"] = (
        scouted_data["telCarrotO"] * 2
        + scouted_data["telCarrotCakeO"] * 1
        + scouted_data["telCarrotL1"] * 3
        + scouted_data["telCarrotL2"] * 4
        + scouted_data["telCarrotL3"] * 5
        + scouted_data["telCarrotCakeL1"] * 8
        + scouted_data["telCarrotCakeL2"] * 10
        + scouted_data["telCarrotCakeL3"] * 12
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


def load_match_sched():
    match_sched = pd.read_csv(SCRIPT_DIRECTORY / f"data/mock_data/match_schedule.csv")
    match_sched["Match Number"] = match_sched["Match Number"].astype(str)
    match_sched["R1"] = match_sched["R1"].astype(str)
    match_sched["R2"] = match_sched["R2"].astype(str)
    match_sched["R3"] = match_sched["R3"].astype(str)
    match_sched["B1"] = match_sched["B1"].astype(str)
    match_sched["B2"] = match_sched["B2"].astype(str)
    match_sched["B3"] = match_sched["B3"].astype(str)
    return match_sched


match_sched = load_match_sched()

# variables that i dont want to make again
match_numbers = sorted(list(load_match_sched()["Match Number"]), key=int)
team_numbers = sorted(
    match_sched["R1"].tolist()
    + match_sched["R2"].tolist()
    + match_sched["R3"].tolist()
    + match_sched["B1"].tolist()
    + match_sched["B2"].tolist()
    + match_sched["B3"].tolist(),
    key=int,
)
scouted_data = load_scouted_data()

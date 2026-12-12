from tools.mock_data_utils import IntValue, BooleanValue, EnumValue
from typing import Optional
import random
import pandas as pd

SCOUTED_COLUMNS = [
    "Scout Initials",
    "Match Number",
    "Robot",
    "Team Number",
    "No Show",
    "Starting Position",
    "Auto Carrots in Pantry",
    "Auto Carrots in Oven",
    "Auto Cakes Collected",
    "Kitchen Intake",
    "Neutral Zone Intake",
    "Depot Intake",
    "L1 Carrots",
    "L2 Carrots",
    "L3 Carrots",
    "Carrots In Oven",
    "Carrots Hauled",
    "L1 Cakes",
    "L2 Cakes",
    "L3 Cakes",
    "Cakes In Oven",
    "Cakes Hauled",
    "Defensive Strategy",
    "Defensive Rating",
    "Scoring Effectiveness",
    "Driver Rating",
    "Problems?",
    "Comments",
]


class TeamConfig:
    # This list should be in the same order and column count as SCOUTED_COLUMNS
    def __init__(
        self,
        startPos: Optional[EnumValue] = None,
        noShow: Optional[BooleanValue] = None,
        autoPantry: Optional[IntValue] = None,
        autoOven: Optional[IntValue] = None,
        autoCakes: Optional[IntValue] = None,
        IK: Optional[IntValue] = None,
        INZ: Optional[IntValue] = None,
        ID: Optional[IntValue] = None,
        L1C: Optional[IntValue] = None,
        L2C: Optional[IntValue] = None,
        L3C: Optional[IntValue] = None,
        CO: Optional[IntValue] = None,
        CH: Optional[IntValue] = None,
        L1CC: Optional[IntValue] = None,
        L2CC: Optional[IntValue] = None,
        L3CC: Optional[IntValue] = None,
        CCO: Optional[IntValue] = None,
        CCH: Optional[IntValue] = None,
        defenseStrat: Optional[EnumValue] = None,
        defenseEff: Optional[IntValue] = None,
        scoringEff: Optional[IntValue] = None,
        driverRating: Optional[IntValue] = None,
        died: Optional[EnumValue] = None,
        comments: Optional[EnumValue] = None,
    ):
        self.fields = [
            noShow or BooleanValue(0.95),
            startPos
            or EnumValue(
                [
                    "Alliance Pantry",
                    "Alliance Oven/Ramp",
                    "Middle Driver Station",
                    "Other",
                ],
                [30, 30, 30, 10],
            ),
            autoPantry or IntValue(0, 5),
            autoOven or IntValue(0, 3),
            autoCakes or IntValue(0, 10),
            IK or IntValue(0, 15),
            INZ or IntValue(0, 10),
            ID or IntValue(0, 20),
            L1C or IntValue(0, 5),
            L2C or IntValue(0, 5),
            L3C or IntValue(0, 5),
            CO or IntValue(0, 10),
            CH or IntValue(0, 3),
            L1CC or IntValue(0, 2),
            L2CC or IntValue(0, 2),
            L3CC or IntValue(0, 2),
            CCO or IntValue(0, 20),
            CCH or IntValue(0, 3),
            defenseStrat
            or EnumValue(
                [
                    "Thievery",
                    "Depot Defense",
                    "Neutral Zone Defense",
                    "Ramp Defense",
                    "Robot-Robot Defense",
                    "",
                ],
                [15, 15, 15, 15, 15, 25],
            ),
            defenseEff or IntValue(1, 5),
            scoringEff or IntValue(1, 5),
            driverRating or IntValue(1, 5),
            died or BooleanValue(0.95),
            comments or EnumValue([""], [100]),
        ]

    def generate_data(self):
        data = []

        for field in self.fields:
            data.append(field.get_value())

        return data


def populate_from_previous_event():
    teams = set()
    matches = []

    match_schedule = pd.read_csv("data/mock_data/match_schedule.csv")

    for _, row in match_schedule.iterrows():
        match_number = int(row["Match Number"])
        red_teams = [int(row["R1"]), int(row["R2"]), int(row["R3"])]
        blue_teams = [int(row["B1"]), int(row["B2"]), int(row["B3"])]
        teams.update(red_teams + blue_teams)

        matches.append([match_number] + red_teams + blue_teams)

    teams = sorted(teams)

    team_configs = {}

    for team in teams:
        team_configs[team] = TeamConfig()

    return team_configs, teams, matches


def main():
    random.seed(3504)

    team_configs, team_numbers, matches = populate_from_previous_event()

    scouted_data = []
    scouted_data.append(SCOUTED_COLUMNS)

    match_schedule = []
    match_schedule.append(["Match Number", "R1", "R2", "R3", "B1", "B2", "B3"])
    positions = ["R1", "R2", "R3", "B1", "B2", "B3"]

    num_scouted_matches = 28
    for i, match_data in enumerate(matches):
        match_number = match_data[0]
        teams = match_data[1:]

        match_schedule.append(match_data)

        if i < num_scouted_matches:
            for idx, team in enumerate(teams):
                scouted_data.append(
                    [
                        "abc",
                        match_number,
                        positions[idx],
                        team,
                        *team_configs[team].generate_data(),
                    ]
                )

    with open("data/mock_data/scouted_data.tsv", "w") as f:
        for row in scouted_data:
            f.write("\t".join(str(x) for x in row))
            f.write("\n")

    with open("data/mock_data/match_schedule.csv", "w") as f:
        for row in match_schedule:
            f.write(",".join(str(x) for x in row))
            f.write("\n")


if __name__ == "__main__":
    # python3 -m tools.generate_mock_data
    main()

import os
from shinywidgets import output_widget, render_widget
from shiny import App, ui
from shiny import reactive, render, module
from data_container import scouted_data, team_number_sort_key
import pandas as pd
import plotly.express as px
import numpy as np

pd.set_option("display.max_columns", None)


team_averages = (
    scouted_data[~scouted_data["No Show"]]
    .groupby("Team and Robot")
    .mean(numeric_only=True)
    .reset_index()
)


@module.ui
def overview_tab_ui():
    return ui.page_fluid(
        ui.input_select(
            "y_axis_select",
            "Y Axis:",
            choices=[
                "Auto Points",
                "Teleop Points",
                "Endgame Points",
                "Total Points",
                "Carrots",
                "Carrot Cakes",
                "Pantry Scoring",
                "Oven Scoring",
            ],
            selected="Total Points",
        ),
        ui.input_radio_buttons(
            "selection_mode",
            "Sort By:",
            choices=["Team Number", "Stat"],
            selected="Team Number",
        ),
        ui.card(output_widget("robot_stat")),
        ui.card(output_widget("teleop_v_autoend_all")),
    )


@module.server
def overview_tab_server(input, output, session):
    @render_widget()
    def robot_stat():
        new_averages = team_averages.copy()

        y_axis = str(input.y_axis_select())
        if new_averages[y_axis].isna().all():
            return px.bar(title=f"No recorded {y_axis} to compare")

        if input.selection_mode() == "Team Number":
            sorted_df = new_averages.sort_values(
                by="Team and Robot", key=lambda teams: teams.map(team_number_sort_key)
            )
        else:
            sorted_df = new_averages.sort_values(by=y_axis, ascending=False)

        fig = px.bar(
            sorted_df,
            x=sorted_df["Team and Robot"],
            y=y_axis,
            title=f"{y_axis} (Averages) by Team",
            color_discrete_sequence=["#F87828"],
        )
        fig.update_traces(
            hovertemplate=(
                "<b>Team %{x}</b><br>" f"{y_axis}: %{{y:.1f}}<br>" "<extra></extra>"
            ),
        )

        fig.update_layout(
            xaxis_title="Team Number",
            yaxis_title=y_axis,
            hovermode="closest",
            showlegend=False,
        )
        return fig

    @render_widget
    def teleop_v_autoend_all():
        comparable_teams = team_averages.dropna(
            subset=["Teleop Points", "Auto and Endgame Points", "Total Points"]
        )
        if comparable_teams.empty:
            return px.scatter(
                title="No complete scores for the Auto + Endgame comparison"
            )

        fig = px.scatter(
            comparable_teams,
            x="Teleop Points",
            y="Auto and Endgame Points",
            color="Total Points",
            color_continuous_scale="ylorrd_r",
            title="Teleop v. Auto + Endgame Points",
            text="Team and Robot",
            hover_name="Team and Robot",
            hover_data={
                "Teleop Points": ":.1f",
                "Auto and Endgame Points": ":.1f",
                "Total Points": ":.1f",
                "Team and Robot": False,
            },
            labels={
                "Teleop Points": "Teleop Points",
                "Auto and Endgame Points": "Auto + Endgame Points",
                "Team and Robot": "Team",
                "Total Points": "Total Points",
            },
        )

        fig.update_traces(marker=dict(size=8), textposition="middle left")
        fig.update_layout(
            coloraxis_colorbar=dict(title="Total Points"),
        )

        return fig


# AI-assisted (ChatGPT), checked by me.
"""Interactive Thenkoodu Kaapi outlet dashboard."""

import sys
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

import viz_utils
from charts import load_sales, load_bills


BASE_DIR = Path(__file__).resolve().parent


def outlet_options(sales):
    """Return All outlets followed by outlet names in alphabetical order."""
    outlets = sorted(sales["outlet"].dropna().unique().tolist())
    return ["All outlets"] + outlets


def panel_data(sales, bills, outlet="All outlets"):
    """Prepare monthly revenue, category revenue and bill-count heatmap."""
    if outlet != "All outlets":
        sales = sales[sales["outlet"] == outlet].copy()
        bills = bills[bills["outlet"] == outlet].copy()

    # Monthly revenue
    sales = sales.copy()
    sales["month"] = sales["date"].dt.strftime("%Y-%m")

    monthly = (
        sales.groupby("month")["revenue"]
        .sum()
        .astype(int)
        .sort_index()
    )

    # Revenue by category, smallest first
    cats = (
        sales.groupby("category")["revenue"]
        .sum()
        .astype(int)
        .sort_values(ascending=True)
    )

    # Bills by weekday and hour
    bills = bills.copy()
    bills["day"] = bills["date"].dt.dayofweek
    bills["day"] = bills["day"].map({
        0: "Mon",
        1: "Tue",
        2: "Wed",
        3: "Thu",
        4: "Fri",
        5: "Sat",
        6: "Sun",
    })

    heat = (
        bills.groupby(["day", "hour"])
        .size()
        .unstack(fill_value=0)
    )

    day_order = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    hour_order = list(range(6, 23))

    heat = heat.reindex(
        index=day_order,
        columns=hour_order,
        fill_value=0,
    ).fillna(0).astype(int)

    return monthly, cats, heat


def build_dashboard(sales, bills):
    """Build the interactive dashboard with 27 traces and 9 options."""
    options = outlet_options(sales)

    fig = make_subplots(
        rows=2,
        cols=2,
        specs=[
            [{"colspan": 2}, None],
            [{}, {}],
        ],
        subplot_titles=(
            "Monthly Revenue",
            "Revenue by Category",
            "Customer Visits by Day and Hour",
        ),
        vertical_spacing=0.15,
        horizontal_spacing=0.12,
    )

    # Add 3 traces for each outlet in the required order.
    for option in options:
        monthly, cats, heat = panel_data(sales, bills, option)

        # Trace 1: Monthly revenue line
        fig.add_trace(
            go.Scatter(
                x=monthly.index.tolist(),
                y=monthly.values.tolist(),
                mode="lines+markers",
                name=option,
                customdata=[
                    viz_utils.format_inr(value)
                    for value in monthly.values
                ],
                hovertemplate=(
                    "Month: %{x}<br>"
                    "Revenue: %{customdata}"
                    "<extra></extra>"
                ),
                line=dict(
                    color=viz_utils.PALETTE["blue"],
                    width=2,
                ),
                marker=dict(size=7),
                visible=(option == "All outlets"),
            ),
            row=1,
            col=1,
        )

        # Trace 2: Category revenue horizontal bars
        fig.add_trace(
            go.Bar(
                x=cats.values.tolist(),
                y=cats.index.tolist(),
                orientation="h",
                name=option,
                marker=dict(
                    color=[
                        viz_utils.CATEGORY_COLOURS.get(
                            category,
                            viz_utils.PALETTE["blue"],
                        )
                        for category in cats.index
                    ]
                ),
                customdata=[
                    viz_utils.format_inr(value)
                    for value in cats.values
                ],
                hovertemplate=(
                    "Category: %{y}<br>"
                    "Revenue: %{customdata}"
                    "<extra></extra>"
                ),
                visible=(option == "All outlets"),
            ),
            row=2,
            col=1,
        )

        # Trace 3: Bills heatmap
        fig.add_trace(
            go.Heatmap(
                x=heat.columns.tolist(),
                y=heat.index.tolist(),
                z=heat.values.tolist(),
                name=option,
                colorscale=[
                    [0, "#FFFFFF"],
                    [1, "#0072B2"],
                ],
                hovertemplate=(
                    "Day: %{y}<br>"
                    "Hour: %{x}:00<br>"
                    "Bills: %{z}"
                    "<extra></extra>"
                ),
                colorbar=dict(title="Bills"),
                visible=(option == "All outlets"),
            ),
            row=2,
            col=2,
        )

    # Create one dropdown button for each outlet option.
    buttons = []

    for option_index, option in enumerate(options):
        visible_mask = [
            index // 3 == option_index
            for index in range(len(options) * 3)
        ]

        buttons.append(
            dict(
                label=option,
                method="update",
                args=[
                    {"visible": visible_mask},
                    {
                        "title.text": (
                            f"Thenkoodu Kaapi Dashboard - {option}"
                        )
                    },
                ],
            )
        )

    fig.update_layout(
        title=dict(
            text="Thenkoodu Kaapi Dashboard - All outlets",
            x=0.5,
        ),
        updatemenus=[
            dict(
                buttons=buttons,
                direction="down",
                showactive=True,
                x=0.01,
                y=1.18,
                xanchor="left",
                yanchor="top",
            )
        ],
        height=750,
        template="plotly_white",
        showlegend=False,
        margin=dict(t=150, b=60, l=70, r=60),
    )

    fig.update_xaxes(
        title_text="Month",
        row=1,
        col=1,
    )
    fig.update_yaxes(
        title_text="Revenue (Rs)",
        rangemode="tozero",
        row=1,
        col=1,
    )

    fig.update_xaxes(
        title_text="Revenue (Rs)",
        rangemode="tozero",
        row=2,
        col=1,
    )

    fig.update_yaxes(
        title_text="Category",
        row=2,
        col=1,
    )

    fig.update_xaxes(
        title_text="Hour of day",
        row=2,
        col=2,
    )

    fig.update_yaxes(
        title_text="Day of week",
        row=2,
        col=2,
    )

    return fig


def write_dashboard(fig, path="docs/index.html"):
    """Save the dashboard as a standalone HTML page."""
    output_path = BASE_DIR / path
    output_path.parent.mkdir(parents=True, exist_ok=True)

    fig.write_html(
        str(output_path),
        include_plotlyjs="cdn",
        full_html=True,
    )

    return output_path


def main(argv=None):
    """Load data, create the dashboard and save the HTML file."""
    sales = load_sales()
    bills = load_bills()

    fig = build_dashboard(sales, bills)

    options = outlet_options(sales)
    output_path = write_dashboard(fig)

    size_kb = output_path.stat().st_size / 1024

    print(f"Dashboard: {len(fig.data)} traces, {len(options)} outlet options")
    print(f"Saved docs/index.html ({size_kb:.1f} KB)")

    return 0


if __name__ == "__main__":
    sys.exit(main())


# AI-assisted (ChatGPT), checked by me.
"""Honest and accessible redesigns for Thenkoodu Kaapi charts."""

import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

import viz_utils
from charts import load_sales, SOURCE


BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "out"

DEUTAN = [
    [0.367322, 0.860646, -0.227968],
    [0.280085, 0.672501, 0.047413],
    [-0.011820, 0.042940, 0.968881],
]


def add_source(fig):
    """Add the required source note to a figure."""
    fig.text(0.01, 0.01, SOURCE, fontsize=8)


def weekday_weekend(sales):
    """Return average outlet-day revenue for weekdays and weekends."""
    daily = (
        sales.groupby(["outlet", "date"])["revenue"]
        .sum()
        .reset_index()
    )

    daily["day_type"] = daily["date"].dt.dayofweek.map(
        lambda day: "Weekend" if day >= 5 else "Weekday"
    )

    averages = daily.groupby("day_type")["revenue"].mean()

    return {
        "Weekday": int(round(averages["Weekday"])),
        "Weekend": int(round(averages["Weekend"])),
    }


def lie_factor(v1, v2, axis_min=0):
    """Calculate the lie factor of a bar chart."""
    data_change = (v2 - v1) / v1
    shown_change = (
        ((v2 - axis_min) - (v1 - axis_min))
        / (v1 - axis_min)
    )

    if data_change == 0:
        return 1.0

    return round(shown_change / data_change, 2)


def monthly_items(sales):
    """Return monthly cups sold for Filter Coffee and Cold Coffee."""
    data = sales.copy()
    data["month"] = data["date"].dt.strftime("%Y-%m")

    result = (
        data[data["category"].isin(["Filter Coffee", "Cold Coffee"])]
        .pivot_table(
            index="month",
            columns="category",
            values="items",
            aggfunc="sum",
            fill_value=0,
        )
        .reindex(columns=["Filter Coffee", "Cold Coffee"], fill_value=0)
        .astype(int)
    )

    result.index.name = None
    return result


def city_share(sales):
    """Return each city's percentage share of total revenue."""
    revenue = sales.groupby("city")["revenue"].sum()
    percentages = revenue / revenue.sum() * 100

    return percentages.round(1).sort_values(ascending=False)


def hex_to_rgb(colour):
    """Convert a hex colour into an RGB tuple."""
    colour = colour.lstrip("#")

    if len(colour) != 6:
        raise ValueError("Colour must be a six-digit hex value.")

    return tuple(int(colour[i:i + 2], 16) for i in (0, 2, 4))


def relative_luminance(colour):
    """Calculate WCAG 2 relative luminance."""
    rgb = hex_to_rgb(colour)
    linear = []

    for value in rgb:
        channel = value / 255
        if channel <= 0.04045:
            linear.append(channel / 12.92)
        else:
            linear.append(((channel + 0.055) / 1.055) ** 2.4)

    luminance = (
        0.2126 * linear[0]
        + 0.7152 * linear[1]
        + 0.0722 * linear[2]
    )

    return round(luminance, 4)


def contrast_ratio(c1, c2):
    """Calculate the WCAG contrast ratio between two colours."""
    l1 = relative_luminance(c1)
    l2 = relative_luminance(c2)

    lighter = max(l1, l2)
    darker = min(l1, l2)

    return round((lighter + 0.05) / (darker + 0.05), 2)


def simulate_deuteranopia(colour):
    """Simulate a colour as seen with deuteranopia."""
    rgb = hex_to_rgb(colour)
    linear = []

    for value in rgb:
        channel = value / 255
        if channel <= 0.04045:
            linear.append(channel / 12.92)
        else:
            linear.append(((channel + 0.055) / 1.055) ** 2.4)

    transformed = [
        sum(DEUTAN[row][col] * linear[col] for col in range(3))
        for row in range(3)
    ]

    transformed = [min(1, max(0, value)) for value in transformed]

    converted = []
    for value in transformed:
        if value <= 0.0031308:
            converted.append(12.92 * value)
        else:
            converted.append(1.055 * (value ** (1 / 2.4)) - 0.055)

    rgb_result = [
        round(min(255, max(0, value * 255)))
        for value in converted
    ]

    return "#{:02X}{:02X}{:02X}".format(*rgb_result)


def colour_distance(c1, c2):
    """Calculate straight-line distance between two RGB colours."""
    rgb1 = hex_to_rgb(c1)
    rgb2 = hex_to_rgb(c2)

    return round(math.dist(rgb1, rgb2), 1)


def fix_chart1(ww):
    """Create an honest weekday versus weekend bar chart."""
    labels = ["Weekday", "Weekend"]
    values = [ww["Weekday"], ww["Weekend"]]

    difference = (
        (ww["Weekend"] - ww["Weekday"])
        / ww["Weekday"] * 100
    )

    fig, ax = plt.subplots(figsize=(8, 5))

    bars = ax.bar(
        labels,
        values,
        color=[viz_utils.PALETTE["blue"], viz_utils.PALETTE["orange"]],
    )

    ax.set_title(
        f"Weekend revenue per outlet-day is {difference:.1f}% higher"
    )
    ax.set_xlabel("Day type")
    ax.set_ylabel("Average revenue per outlet-day (Rs)")
    ax.set_ylim(0, max(values) * 1.15)

    for bar, value in zip(bars, values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            value,
            f"Rs {value:,.0f}",
            ha="center",
            va="bottom",
            color=viz_utils.PALETTE["black"],
        )

    add_source(fig)
    fig.tight_layout(rect=[0, 0.04, 1, 1])

    return fig


def fix_chart2(items):
    """Create a two-line monthly coffee sales chart."""
    fig, ax = plt.subplots(figsize=(8, 5))

    x = list(range(len(items)))
    months = [str(month)[5:] for month in items.index]

    filter_values = items["Filter Coffee"].tolist()
    cold_values = items["Cold Coffee"].tolist()

    ax.plot(
        x,
        filter_values,
        color=viz_utils.CATEGORY_COLOURS["Filter Coffee"],
        linewidth=2.5,
    )
    ax.plot(
        x,
        cold_values,
        color=viz_utils.CATEGORY_COLOURS["Cold Coffee"],
        linewidth=2.5,
    )

    ax.set_title("Monthly Filter Coffee and Cold Coffee sales")
    ax.set_xlabel("Month (2025)")
    ax.set_ylabel("Cups sold (cups)")
    ax.set_xticks(x)
    ax.set_xticklabels(months)
    ax.set_ylim(0, max(max(filter_values), max(cold_values)) * 1.15)
    ax.set_xlim(-0.3, len(x) + 1)

    ax.text(
        len(x) - 0.5,
        filter_values[-1],
        "Filter Coffee",
        color=viz_utils.CATEGORY_COLOURS["Filter Coffee"],
        va="center",
        fontweight="bold",
    )
    ax.text(
        len(x) - 0.5,
        cold_values[-1],
        "Cold Coffee",
        color=viz_utils.CATEGORY_COLOURS["Cold Coffee"],
        va="center",
        fontweight="bold",
    )

    add_source(fig)
    fig.tight_layout(rect=[0, 0.04, 1, 1])

    return fig


def fix_chart3(share):
    """Create a horizontal bar chart of city revenue shares."""
    share = share.sort_values(ascending=False)

    fig, ax = plt.subplots(figsize=(8, 5))

    bars = ax.barh(
        share.index,
        share.values,
        color=viz_utils.PALETTE["blue"],
    )

    ax.set_title("Share of total revenue by city")
    ax.set_xlabel("Share of total revenue (%)")
    ax.set_ylabel("City")
    ax.set_xlim(0, max(share.values) * 1.18)
    ax.invert_yaxis()

    for bar, value in zip(bars, share.values):
        ax.text(
            value,
            bar.get_y() + bar.get_height() / 2,
            f"{value:.1f}%",
            va="center",
            ha="left",
            color=viz_utils.PALETTE["black"],
        )

    add_source(fig)
    fig.tight_layout(rect=[0, 0.04, 1, 1])

    return fig


def main(argv=None):
    """Run Task 2 calculations and save the three redesigned charts."""
    sales = load_sales()

    ww = weekday_weekend(sales)
    lie_bad = lie_factor(ww["Weekday"], ww["Weekend"], 38000)
    lie_good = lie_factor(ww["Weekday"], ww["Weekend"], 0)

    items = monthly_items(sales)
    may = items.loc["2025-05"]
    may_ratio = may["Filter Coffee"] / may["Cold Coffee"]

    share = city_share(sales)

    print(
        f"Weekday Rs {ww['Weekday']}, weekend Rs {ww['Weekend']}: "
        f"lie factor {lie_bad:.2f} (axis from 38000), {lie_good:.1f} (axis from 0)"
    )
    print(
        f"May 2025: Filter Coffee {may['Filter Coffee']} cups, "
        f"Cold Coffee {may['Cold Coffee']} cups (ratio {may_ratio:.2f})"
    )
    city_text = ", ".join(
        f"{city} {value:.1f}%" for city, value in share.items()
    )
    print(f"City share: {city_text}")

    print(
        f"Contrast on white: yellow #F0E442 "
        f"{contrast_ratio('#F0E442', '#FFFFFF'):.2f}, "
        f"navy #1F3864 {contrast_ratio('#1F3864', '#FFFFFF'):.2f}"
    )

    red = "#D62728"
    green = "#2CA02C"
    blue = "#0072B2"
    orange = "#E69F00"

    red_sim = simulate_deuteranopia(red)
    green_sim = simulate_deuteranopia(green)
    blue_sim = simulate_deuteranopia(blue)
    orange_sim = simulate_deuteranopia(orange)

    print(
        f"Deuteranopia: red -> {red_sim}, green -> {green_sim}, "
        f"distance {colour_distance(red, green):.1f} -> "
        f"{colour_distance(red_sim, green_sim):.1f}"
    )
    print(
        f"Deuteranopia: blue -> {blue_sim}, orange -> {orange_sim}, "
        f"distance {colour_distance(blue, orange):.1f} -> "
        f"{colour_distance(blue_sim, orange_sim):.1f}"
    )

    OUTPUT_DIR.mkdir(exist_ok=True)

    figures = [
        fix_chart1(ww),
        fix_chart2(items),
        fix_chart3(share),
    ]

    for number, fig in enumerate(figures, start=1):
        fig.savefig(OUTPUT_DIR / f"fixed{number}.png", dpi=150)
        plt.close(fig)

    return 0


if __name__ == "__main__":
    sys.exit(main())

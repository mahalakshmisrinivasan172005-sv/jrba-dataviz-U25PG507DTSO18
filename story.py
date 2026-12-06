
# AI-assisted (ChatGPT), checked by me.
# Task 3: Monthly category mix data story

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
from pathlib import Path

import charts
import viz_utils


def monthly_mix(sales):
    """Calculate each category's percentage of monthly revenue."""
    data = sales.copy()

    data["month"] = data["date"].dt.to_period("M").astype(str)

    monthly = (
        data.groupby(["month", "category"])["revenue"]
        .sum()
        .unstack(fill_value=0)
    )

    monthly = monthly.reindex(
        columns=viz_utils.CATEGORIES,
        fill_value=0
    )

    percentages = monthly.div(monthly.sum(axis=1), axis=0) * 100

    return percentages.round(1)


def story_chart(mix):
    """Create a monthly category-mix story chart."""
    fig, ax = plt.subplots(figsize=(11, 6))

    months = mix.index.tolist()

    # Plot all five categories.
    for category in viz_utils.CATEGORIES:
        values = mix[category]

        if category == "Cold Coffee":
            ax.plot(
                months,
                values,
                color=viz_utils.PALETTE["orange"],
                linewidth=3,
                marker="o",
                label=category
            )
        else:
            ax.plot(
                months,
                values,
                color=viz_utils.GREY,
                linewidth=1.5,
                marker="o",
                alpha=0.8,
                label=category
            )

    # Label categories at the final month.
    for category in viz_utils.CATEGORIES:
        last_value = mix[category].iloc[-1]

        ax.annotate(
            category,
            (len(months) - 1, last_value),
            xytext=(8, 0),
            textcoords="offset points",
            fontsize=8,
            va="center"
        )

    # Find Cold Coffee's peak and lowest months.
    cold = mix["Cold Coffee"]

    peak_month = cold.idxmax()
    low_month = cold.idxmin()

    peak_value = cold.loc[peak_month]
    low_value = cold.loc[low_month]

    peak_position = months.index(peak_month)
    low_position = months.index(low_month)

    # Annotation 1: Peak month.
    ax.annotate(
        f"Peak: {peak_value:.1f}% ({peak_month})",
        xy=(peak_position, peak_value),
        xytext=(10, 25),
        textcoords="offset points",
        arrowprops={"arrowstyle": "->"},
        fontsize=9
    )

    # Annotation 2: Lowest month.
    ax.annotate(
        f"Lowest: {low_value:.1f}% ({low_month})",
        xy=(low_position, low_value),
        xytext=(-80, -30),
        textcoords="offset points",
        arrowprops={"arrowstyle": "->"},
        fontsize=9
    )

    # Headline with a numerical insight.
    headline = (
        f"Cold Coffee's monthly revenue share peaked "
        f"at {peak_value:.1f}% in {peak_month}."
    )

    ax.set_title(
        headline,
        fontsize=13,
        fontweight="bold",
        pad=20
    )

    ax.set_xlabel("Month (2025)")
    ax.set_ylabel("Share of monthly revenue (%)")

    ax.set_xticks(range(len(months)))
    ax.set_xticklabels(months, rotation=45, ha="right")

    ax.set_ylim(bottom=0)
    ax.grid(axis="y", alpha=0.25)

    ax.legend(title="Category", loc="upper left")

    fig.text(
        0.01,
        0.01,
        charts.SOURCE,
        fontsize=8
    )

    fig.tight_layout(rect=[0, 0.04, 1, 1])

    return fig


def main():
    sales = charts.load_sales()

    mix = monthly_mix(sales)

    fig = story_chart(mix)

    Path("out").mkdir(exist_ok=True)

    output_path = Path("out/story.png")

    fig.savefig(
        output_path,
        dpi=150,
        bbox_inches="tight"
    )

    plt.close(fig)

    cold = mix["Cold Coffee"]

    peak_month = cold.idxmax()
    low_month = cold.idxmin()

    print(
        f"Cold Coffee share Jan 2025: "
        f"{cold.loc['2025-01']:.1f}%"
    )

    print(
        f"Peak: {peak_month} "
        f"({cold.loc[peak_month]:.1f}%)"
    )

    print(
        f"Low: {low_month} "
        f"({cold.loc[low_month]:.1f}%)"
    )

    print(f"Saved: {output_path}")


if __name__ == "__main__":
    main()

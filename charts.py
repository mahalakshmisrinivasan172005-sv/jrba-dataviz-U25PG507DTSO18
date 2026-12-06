
# AI-assisted (ChatGPT), checked by me.

import sys
from pathlib import Path

import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import viz_utils


SOURCE = "Source: Thenkoodu Kaapi sales data, 2025"
BASE_DIR = Path(__file__).resolve().parent


def get_path(path):
    path = Path(path)

    if not path.is_absolute():
        path = BASE_DIR / path

    return path


def add_source(fig):
    fig.text(0.01, 0.01, SOURCE, fontsize=8)


# DATA LOADING FUNCTIONS

def load_sales(path="data/daily_sales.csv"):
    sales = pd.read_csv(get_path(path))
    sales["date"] = pd.to_datetime(
        sales["date"], format="%d-%m-%Y"
    )
    return sales


def load_bills(path="data/bills.csv"):
    bills = pd.read_csv(get_path(path))
    bills["date"] = pd.to_datetime(
        bills["date"], format="%d-%m-%Y"
    )
    return bills


def load_weather(path="data/weather.csv"):
    weather = pd.read_csv(get_path(path))
    weather["date"] = pd.to_datetime(
        weather["date"], format="%d-%m-%Y"
    )
    return weather


# DATA ANALYSIS FUNCTIONS

def monthly_revenue(sales):
    monthly = sales.groupby(
        sales["date"].dt.to_period("M")
    )["revenue"].sum()

    monthly.index = monthly.index.astype(str)

    return monthly.astype(int)


def outlet_revenue(sales):
    outlet = sales.groupby("outlet")["revenue"].sum()

    return outlet.sort_values(
        ascending=False
    ).astype(int)


def category_mix(sales):
    categories = viz_utils.CATEGORIES

    revenue = sales.pivot_table(
        index="outlet",
        columns="category",
        values="revenue",
        aggfunc="sum",
        fill_value=0
    )

    revenue = revenue.reindex(
        columns=categories,
        fill_value=0
    )

    revenue = revenue.loc[
        outlet_revenue(sales).index
    ]

    return revenue.div(
        revenue.sum(axis=1), axis=0
    ).mul(100).round(1)


def bill_stats(bills):
    amounts = bills["amount"]

    return {
        "bills": int(amounts.count()),
        "median": int(amounts.median()),
        "q1": int(amounts.quantile(0.25)),
        "q3": int(amounts.quantile(0.75)),
        "mean": round(amounts.mean(), 2),
        "pct_over_1000": round(
            (amounts > 1000).mean() * 100, 1
        )
    }


def temp_vs_cold_coffee(sales, weather):
    cold = sales[
        sales["category"] == "Cold Coffee"
    ]

    merged = cold.merge(
        weather,
        on=["date", "city"],
        how="inner"
    )

    result = merged[
        [
            "date",
            "outlet",
            "city",
            "max_temp_c",
            "items"
        ]
    ].rename(
        columns={"items": "cold_coffee_items"}
    )

    correlation = round(
        result["max_temp_c"].corr(
            result["cold_coffee_items"]
        ), 2
    )

    return result, correlation


# CHART FUNCTIONS

def chart_q1(monthly):
    fig, ax = plt.subplots(figsize=(8, 5))

    ax.plot(
        monthly.index,
        monthly.values,
        marker="o",
        color=viz_utils.PALETTE["blue"]
    )

    ax.set_title("Monthly Revenue Trend in 2025")
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue (Rs)")
    ax.tick_params(axis="x", rotation=45)

    add_source(fig)
    fig.tight_layout(rect=[0, 0.04, 1, 1])

    return fig


def chart_q2(outlets):
    fig, ax = plt.subplots(figsize=(8, 5))

    outlets = outlets.sort_values(
        ascending=True
    )

    ax.barh(
        outlets.index,
        outlets.values,
        color=viz_utils.PALETTE["green"]
    )

    ax.set_title("T Nagar Earns the Most Revenue")
    ax.set_xlabel("Revenue (Rs)")
    ax.set_ylabel("Outlet")
    ax.set_xlim(left=0)

    add_source(fig)
    fig.tight_layout(rect=[0, 0.04, 1, 1])

    return fig


def chart_q3(mix):
    fig, ax = plt.subplots(figsize=(8, 5))

    colors = [
        viz_utils.CATEGORY_COLOURS[c]
        for c in mix.columns
    ]

    mix.plot(
        kind="bar",
        stacked=True,
        ax=ax,
        color=colors
    )

    ax.set_title(
        "Revenue Share by Category Across Outlets"
    )
    ax.set_xlabel("Outlet")
    ax.set_ylabel("Revenue Share (%)")
    ax.set_ylim(0, 100)

    ax.legend(
        title="Category",
        bbox_to_anchor=(1.02, 1)
    )

    add_source(fig)
    fig.tight_layout(rect=[0, 0.04, 0.85, 1])

    return fig


def chart_q4(bills, stats):
    fig, ax = plt.subplots(figsize=(8, 5))

    amounts = bills["amount"]
    visible_amounts = amounts[amounts <= 1000]

    ax.hist(
        visible_amounts,
        bins=range(0, 1051, 50),
        color=viz_utils.PALETTE["sky"],
        edgecolor=viz_utils.GREY
    )

    ax.axvline(
        stats["median"],
        color=viz_utils.PALETTE["orange"],
        linestyle="--",
        label="Median"
    )

    ax.axvline(
        stats["mean"],
        color=viz_utils.PALETTE["vermillion"],
        linestyle="-.",
        label="Average"
    )

    ax.set_title("Typical Customer Bill Spend")
    ax.set_xlabel("Bill Amount (Rs)")
    ax.set_ylabel("Number of Bills")
    ax.set_xlim(0, 1000)
    ax.set_ylim(bottom=0)
    ax.legend()

    add_source(fig)
    fig.tight_layout(rect=[0, 0.04, 1, 1])

    return fig


def chart_q5(df, r):
    fig, ax = plt.subplots(figsize=(8, 5))

    ax.scatter(
        df["max_temp_c"],
        df["cold_coffee_items"],
        color=viz_utils.PALETTE["purple"],
        alpha=0.6
    )

    ax.set_title(
        f"Hotter Days Sell More Cold Coffee (r = {r:.2f})"
    )
    ax.set_xlabel("Maximum Temperature (°C)")
    ax.set_ylabel("Cold Coffee Items Sold")

    add_source(fig)
    fig.tight_layout(rect=[0, 0.04, 1, 1])

    return fig


# MAIN FUNCTION

def main(argv=None):
    sales = load_sales()
    bills = load_bills()
    weather = load_weather()

    monthly = monthly_revenue(sales)
    outlets = outlet_revenue(sales)
    mix = category_mix(sales)
    stats = bill_stats(bills)

    df, r = temp_vs_cold_coffee(sales, weather)

    best_month = monthly.idxmax()
    lowest_month = monthly.idxmin()
    top_outlet = outlets.idxmax()

    print(
        f"Rows: {len(sales)} "
        f"(outlets {sales['outlet'].nunique()}, "
        f"days {sales['date'].nunique()})"
    )

    print(
        f"Total revenue: Rs {int(sales['revenue'].sum())}"
    )

    print(
        f"Best month: {best_month} "
        f"(Rs {monthly.max()}), "
        f"lowest: {lowest_month} "
        f"(Rs {monthly.min()})"
    )

    print(
        f"Top outlet: {top_outlet} "
        f"(Rs {outlets.max()})"
    )

    print(
        f"Bills: median Rs {stats['median']}, "
        f"average Rs {stats['mean']:.2f}, "
        f"over Rs 1000: {stats['pct_over_1000']}%"
    )

    print(
        f"Temperature vs cold coffee: r = {r:.2f}"
    )

    output_dir = BASE_DIR / "out"
    output_dir.mkdir(exist_ok=True)

    charts = [
        chart_q1(monthly),
        chart_q2(outlets),
        chart_q3(mix),
        chart_q4(bills, stats),
        chart_q5(df, r)
    ]

    for i, fig in enumerate(charts, start=1):
        fig.savefig(
            output_dir / f"q{i}.png",
            dpi=150,
            bbox_inches="tight"
        )
        plt.close(fig)

    return 0


if __name__ == "__main__":
    sys.exit(main())

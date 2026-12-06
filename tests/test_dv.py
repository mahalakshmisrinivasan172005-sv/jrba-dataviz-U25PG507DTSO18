
import matplotlib
matplotlib.use("Agg")

import pandas as pd
import pytest

import charts
import dashboard
import redesign
import story
import viz_utils


@pytest.fixture(scope="module")
def sales():
    return charts.load_sales()


def test_total_revenue(sales):
    assert int(sales["revenue"].sum()) == 124582860


def test_format_inr_indian_grouping():
    assert viz_utils.format_inr(1234567) == "₹12,34,567"


def test_lie_factor_axis_from_zero_is_one():
    assert redesign.lie_factor(100, 150, 0) == 1.0


def test_dashboard_has_one_option_per_outlet(sales):
    outlets = sorted(sales["outlet"].unique())
    assert dashboard.outlet_options(sales) == ["All outlets"] + outlets


# ---- My own tests below ----

# Bug 1: hex_to_rgb should accept colours with and without #.

def test_hex_to_rgb_with_hash():
    assert viz_utils.hex_to_rgb("#E69F00") == (230, 159, 0)


def test_hex_to_rgb_without_hash():
    assert viz_utils.hex_to_rgb("E69F00") == (230, 159, 0)


def test_hex_to_rgb_three_digit():
    assert viz_utils.hex_to_rgb("#fff") == (255, 255, 255)

def test_nice_ceiling_exact_value():
    assert viz_utils.nice_ceiling(250) == 250


def test_nice_ceiling_rounds_up():
    assert viz_utils.nice_ceiling(87) == 100


def test_nice_ceiling_large_number():
    assert viz_utils.nice_ceiling(1234567) == 2000000
    
def test_pct_share_uses_total():
    assert viz_utils.pct_share([1, 1, 2]) == [25.0, 25.0, 50.0]


def test_pct_share_equal_values():
    assert viz_utils.pct_share([10, 10]) == [50.0, 50.0]    
    
def test_moving_average_window_three():
    assert viz_utils.moving_average([1, 2, 3, 4, 5], 3) == [
        None, None, 2.0, 3.0, 4.0
    ]


def test_moving_average_default_window():
    result = viz_utils.moving_average([1, 2, 3, 4, 5, 6, 7], 7)
    assert result == [None, None, None, None, None, None, 4.0]    
    
def test_scale_colour_with_nonzero_minimum():
    assert viz_utils.scale_colour(50, 0, 100) == "#80B8D8"


def test_scale_colour_midpoint_of_nonzero_range():
    assert viz_utils.scale_colour(150, 100, 200) == "#80B8D8"
    
def test_pct_share_zero_total_raises_error():
    with pytest.raises(ValueError):
        viz_utils.pct_share([0, 0, 0])        
        
def test_charts_main_prints_total_revenue(capsys):
    result = charts.main()

    captured = capsys.readouterr()

    assert result == 0
    assert "Total revenue: Rs 124582860" in captured.out        
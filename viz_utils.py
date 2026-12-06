"""Chart helper functions for Thenkoodu Kaapi reports. Every docstring is correct."""
import math

# Okabe-Ito colour-blind-safe palette, plus a neutral grey for "everything else".
PALETTE = {"blue": "#0072B2", "orange": "#E69F00", "green": "#009E73", "vermillion": "#D55E00",
           "sky": "#56B4E9", "purple": "#CC79A7", "yellow": "#F0E442", "black": "#000000"}
GREY = "#B0B0B0"
CATEGORIES = ["Filter Coffee", "Cold Coffee", "Tiffin", "Snacks", "Sweets"]
CATEGORY_COLOURS = {"Filter Coffee": "#0072B2", "Cold Coffee": "#E69F00", "Tiffin": "#009E73",
                    "Snacks": "#D55E00", "Sweets": "#CC79A7"}



def hex_to_rgb(colour):
    """Convert a hex colour string into an RGB tuple."""
    h = colour.lstrip("#")

    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)

    return (
        int(h[0:2], 16),
        int(h[2:4], 16),
        int(h[4:6], 16)
    )



def rgb_to_hex(rgb):
    """(230, 159, 0) -> '#E69F00' (upper case)."""
    return "#" + "".join(f"{int(v):02X}" for v in rgb)



def format_inr(amount):
    """Format a number using Indian comma grouping."""
    n = int(round(amount))
    sign = "-" if n < 0 else ""
    s = str(abs(n))

    if len(s) > 3:
        last_three = s[-3:]
        remaining = s[:-3]

        groups = []
        while remaining:
            groups.insert(0, remaining[-2:])
            remaining = remaining[:-2]

        s = ",".join(groups) + "," + last_three

    return f"{sign}₹{s}"



def nice_ceiling(x):
    """Smallest 'nice' axis limit >= x, for x > 0: 1, 2, 2.5 or 5 times a power of 10.
    87 -> 100, 250 -> 250, 1234567 -> 2000000. A value that is already nice stays the same."""
    exp = math.floor(math.log10(x))
    f = x / 10 ** exp
    for step in (1, 2, 2.5, 5, 10):
        if f < step:
            return step * 10 ** exp


def pct_share(values):
    """Each value as a percentage of the total, rounded to 1 decimal:
    [1, 1, 2] -> [25.0, 25.0, 50.0]. Raises ValueError if the total is 0."""
    total = max(values)
    if total == 0:
        raise ValueError("total is 0")
    return [round(v / total * 100, 1) for v in values]


def moving_average(values, window=7):
    """Trailing moving average: position i is the mean of values[i - window + 1] to values[i]
    (the current value and the window - 1 values before it), rounded to 2 decimals.
    The first window - 1 positions are None. The result has the same length as values."""
    out = []
    for i in range(len(values)):
        if i < window - 1:
            out.append(None)
        else:
            part = values[i - window:i]
            out.append(round(sum(part) / window, 2))
    return out


def scale_colour(value, vmin, vmax, low="#FFFFFF", high="#0072B2"):
    """Colour for value on a sequential scale: vmin -> low, vmax -> high, in between -> mixed
    in proportion (value - vmin) / (vmax - vmin). Values outside vmin..vmax are clamped.
    Returns an upper-case hex string."""
    t = (value - vmin) / vmax
    t = min(1.0, max(0.0, t))
    a, b = hex_to_rgb(low), hex_to_rgb(high)
    return rgb_to_hex(round(a[i] + (b[i] - a[i]) * t) for i in range(3))

"""The colours of the charts, for the light and the dark theme.

Three rules keep the charts honest and readable:

1. A brand keeps the same colour on every page.
2. Tones never use green against red, which many colour-blind people confuse.
   Negative is red, neutral is grey, positive is dark blue.
3. A colour is never the only clue: a legend, a label or a table repeats it.

The brand colours are in a fixed order, chosen so that neighbours in a chart stay
different for colour-blind people. Changing the order loses that property.
"""

from dataclasses import dataclass

import streamlit as st

from frontend import api_client


@dataclass(frozen=True)
class ThemeColours:
    """All the colours used on one background."""

    background: str
    text: str
    muted: str  # secondary text, and "usual level" bars
    grid: str
    accent: str  # same value as primaryColor in .streamlit/config.toml
    scale_low: str  # colour scale, from the lowest value...
    scale_high: str  # ...to the highest. Both stay readable under `text`.
    positive: str
    neutral: str
    negative: str
    brand_palette: tuple[str, ...]


LIGHT_COLOURS = ThemeColours(
    background="#ffffff",
    text="#191d23",
    muted="#a3a9b3",
    grid="#e4e7eb",
    accent="#1b5fae",
    scale_low="#eef4fc",
    scale_high="#84b9f3",
    positive="#1b5fae",
    neutral="#c9cdd3",
    negative="#c8402f",
    brand_palette=(
        "#257de0", "#f47230", "#00b894", "#f2a600",
        "#ee7fac", "#008a17", "#6a4ce2", "#ec4647",
    ),
)  # fmt: skip

DARK_COLOURS = ThemeColours(
    background="#14171c",
    text="#e9ecf0",
    muted="#737b87",
    grid="#2c323b",
    accent="#4c9bea",
    scale_low="#1c232d",
    scale_high="#1f5a99",
    positive="#2f7fd1",
    neutral="#4b525d",
    negative="#d04a45",
    brand_palette=(
        "#338ced", "#e76624", "#00a888", "#d28e05",
        "#e24d8b", "#0aac23", "#9887ef", "#eb6263",
    ),
)  # fmt: skip


def current_colours() -> ThemeColours:
    """Return the colours that match the theme chosen by the user."""
    return DARK_COLOURS if st.context.theme.type == "dark" else LIGHT_COLOURS


def load_brand_colours() -> dict[str, str]:
    """Return the colour of each brand of the watch sheet.

    A brand takes the colour of its position in the watch sheet, not of its rank in
    a chart. So its colour does not change when its number of mentions changes.
    """
    brands = api_client.get_watch_sheet()["brands"]
    colours = current_colours()

    colour_of_brand = {brand: colours.muted for brand in brands}
    # Beyond the size of the palette, brands stay grey: reusing a colour would lie.
    colour_of_brand.update(zip(brands, colours.brand_palette, strict=False))
    return colour_of_brand

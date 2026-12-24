"""Charts about mentions: volume over time, part de voix, tone and types de veille.

Course: *e-réputation* and the electronic form of *diffuser l'information*. Every
function receives the answer of the API and returns a Plotly figure.
"""

from datetime import datetime

import plotly.graph_objects as go

from frontend.api_client import JsonObject
from frontend.components.chart_block import apply_common_style, height_for_rows
from frontend.components.colours import current_colours
from frontend.components.formatting import (
    format_number,
    format_percent,
    share_in_percent,
)
from frontend.components.labels import label_of_tone, label_of_watch_type
from frontend.components.language import say

TIMELINE_HEIGHT = 380
MILLISECONDS_PER_MINUTE = 60_000
MINUTES_PER_DAY = 1440
# A bar covers 85 % of its slice of time: the rest is the space between bars.
BAR_SHARE_OF_SLICE = 0.85
# A narrower segment has no room for its percentage. The table still gives it.
MINIMUM_PERCENT_FOR_LABEL = 13
BAR_WIDTH = 0.6
# Readable on the red and the blue of the tones, in both themes.
WHITE = "#ffffff"


def mentions_over_time_chart(
    moments_by_brand: dict[str, list[tuple[datetime, int]]],
    brand_colours: dict[str, str],
    slice_minutes: int,
    time_range: tuple[datetime, datetime],
) -> go.Figure:
    """Stack the mentions of each brand, one bar per slice of time.

    `moments_by_brand` gives, for each brand, pairs (start of the slice, mentions).
    `time_range` is the whole period, so that hours without data stay visible.
    """
    colours = current_colours()
    figure = go.Figure()
    # Follow the order of the watch sheet, so that the stack never changes order.
    for brand in brand_colours:
        points = moments_by_brand.get(brand, [])
        figure.add_bar(
            name=brand,
            x=[_without_timezone(moment) for moment, _ in points],
            y=[mention_count for _, mention_count in points],
            width=slice_minutes * MILLISECONDS_PER_MINUTE * BAR_SHARE_OF_SLICE,
            marker={"color": brand_colours[brand], "line": _gap_between_segments()},
            hovertemplate="%{y}",
        )

    figure.update_layout(barmode="stack", hovermode="x unified")
    apply_common_style(figure, TIMELINE_HEIGHT)
    first_moment, last_moment = time_range
    # The time of day means nothing when one bar is a whole day.
    is_daily = slice_minutes >= MINUTES_PER_DAY
    daily_title = say("Jour", "Day")
    hourly_title = say("Date et heure (Alger)", "Date and time (Algiers)")
    figure.update_xaxes(
        title_text=daily_title if is_daily else hourly_title,
        range=[_without_timezone(first_moment), _without_timezone(last_moment)],
        showgrid=False,
        showline=True,
        linecolor=colours.muted,
        tickformat="%d/%m" if is_daily else "%d/%m<br>%H:%M",
        hoverformat="%d/%m/%Y" if is_daily else "%d/%m/%Y %H:%M",
    )
    figure.update_yaxes(
        title_text=say("Nombre de mentions", "Number of mentions"),
        rangemode="tozero",
        tickformat=",",
    )
    return figure


def share_of_voice_chart(shares: list[JsonObject], brand_colours: dict[str, str]) -> go.Figure:
    """Draw one horizontal bar per brand, largest at the top (`ShareOfVoiceView`)."""
    brands = [share["brand"] for share in shares]
    percents = [share["share_percent"] for share in shares]
    default_colour = current_colours().muted

    figure = go.Figure()
    figure.add_bar(
        orientation="h",
        x=percents,
        y=brands,
        width=BAR_WIDTH,
        marker={"color": [brand_colours.get(brand, default_colour) for brand in brands]},
        text=[format_percent(percent) for percent in percents],
        textposition="outside",
        cliponaxis=False,
        customdata=[format_number(share["mention_count"]) for share in shares],
        hovertemplate=say("%{y} : %{text}", "%{y}: %{text}")
        + " (%{customdata} mentions)<extra></extra>",
    )
    _finish_horizontal_bars(
        figure,
        row_count=len(brands),
        axis_title=say("Part des mentions (%)", "Share of mentions (%)"),
    )
    # Leave room on the right for the label of the longest bar.
    figure.update_xaxes(range=[0, max(percents, default=0) * 1.2])
    return figure


def tone_chart(brand_tones: list[JsonObject]) -> go.Figure:
    """Show the share of negative, neutral and positive items (`BrandToneView`).

    Shares, not counts: a small brand can then be compared with a large one. The
    number of analysed items is written next to the brand, because 50 % of 4 items
    does not mean much.
    """
    colours = current_colours()
    figure = go.Figure()
    # From left to right. The grey segment is pale, so its label is dark.
    _add_tone_segments(figure, brand_tones, "negative", colours.negative, label_colour=WHITE)
    _add_tone_segments(figure, brand_tones, "neutral", colours.neutral, label_colour=colours.text)
    _add_tone_segments(figure, brand_tones, "positive", colours.positive, label_colour=WHITE)

    figure.update_layout(barmode="stack")
    _finish_horizontal_bars(
        figure,
        row_count=len(brand_tones),
        axis_title=say("Part des publications analysées (%)", "Share of analysed publications (%)"),
    )
    figure.update_xaxes(range=[0, 100])
    return figure


def _add_tone_segments(
    figure: go.Figure, brand_tones: list[JsonObject], tone: str, colour: str, label_colour: str
) -> None:
    """Add the segments of one tone: one per brand."""
    rows = []
    percents = []
    hover_texts = []
    for brand_tone in brand_tones:
        count = brand_tone[f"{tone}_count"]
        total = _count_analysed(brand_tone)
        percent = share_in_percent(count, total)
        rows.append(f"{brand_tone['brand']} ({format_number(total)})")
        percents.append(percent)
        shown_count = format_number(count)
        hover_texts.append(
            f"{format_percent(percent)}, "
            + say(f"soit {shown_count} publications", f"or {shown_count} publications")
        )

    figure.add_bar(
        name=label_of_tone(tone),
        orientation="h",
        x=percents,
        y=rows,
        width=BAR_WIDTH,
        marker={"color": colour, "line": _gap_between_segments()},
        text=[_label_if_wide_enough(percent) for percent in percents],
        textposition="inside",
        insidetextanchor="middle",
        textangle=0,
        insidetextfont={"color": label_colour},
        customdata=hover_texts,
        hovertemplate=say("%{y} : %{customdata}", "%{y}: %{customdata}"),
    )


def watch_types_chart(watch_types: list[JsonObject]) -> go.Figure:
    """Draw one bar per *type de veille* (`WatchTypeCountView`), largest at the top."""
    largest_first = sorted(watch_types, key=lambda row: row["item_count"], reverse=True)
    counts = [row["item_count"] for row in largest_first]

    figure = go.Figure()
    figure.add_bar(
        orientation="h",
        x=counts,
        y=[label_of_watch_type(row["watch_type"]) for row in largest_first],
        width=BAR_WIDTH,
        marker={"color": current_colours().accent},
        text=[format_number(count) for count in counts],
        textposition="outside",
        cliponaxis=False,
        hovertemplate=say("%{y} : %{text} publications", "%{y}: %{text} publications")
        + "<extra></extra>",
    )
    _finish_horizontal_bars(
        figure,
        row_count=len(counts),
        axis_title=say("Nombre de publications", "Number of publications"),
    )
    figure.update_xaxes(range=[0, max(counts, default=0) * 1.2])
    return figure


def _finish_horizontal_bars(figure: go.Figure, row_count: int, axis_title: str) -> None:
    apply_common_style(figure, height_for_rows(row_count))
    figure.update_xaxes(title_text=axis_title, tickformat=",")
    # Plotly puts the first row at the bottom. People read from the top.
    figure.update_yaxes(autorange="reversed", showgrid=False, ticksuffix="  ")


def _gap_between_segments() -> dict[str, str | int]:
    """A thin line in the background colour separates two touching segments."""
    return {"color": current_colours().background, "width": 1}


def _label_if_wide_enough(percent: float) -> str:
    return format_percent(percent) if percent >= MINIMUM_PERCENT_FOR_LABEL else ""


def _count_analysed(brand_tone: JsonObject) -> int:
    return brand_tone["positive_count"] + brand_tone["neutral_count"] + brand_tone["negative_count"]


def _without_timezone(moment: datetime) -> datetime:
    """Keep the local clock time only: the browser would convert it a second time."""
    return moment.replace(tzinfo=None)

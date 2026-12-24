"""Count the mentions: key figures, share of voice, tone and types of veille.

Pipeline: step 5, *diffuser l'information* (Chapter 2, §3.1.5). The dashboard
and the printed brief both use these functions, so their numbers always agree.

**How an item with two brands is counted.** "ChatGPT or Claude?" is one item, but
it mentions two brands. It counts:
- once in the overview and in the types of veille, which count *items*;
- once for each brand in the share of voice and in the tone, which count
  *mentions*. So the mentions can add up to more than the number of items.

These functions only read. They never change the database.
"""

from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.models import Alert, Item, ItemBrand
from backend.pipelines.step1_define_needs import WatchSheet
from backend.schemas.mentions import (
    BrandToneView,
    OverviewView,
    ShareOfVoiceView,
    WatchTypeCountView,
)


def measure_overview(session: Session, since: datetime) -> OverviewView:
    """Return the key figures of the items published since a date.

    The pending alerts are the exception: all of them are counted, whatever their
    date, because an old alert still waits for a human.
    """
    figures = session.execute(
        select(
            func.count().label("item_count"),
            func.count().filter(Item.source_type == "formal").label("formal_count"),
            func.count().filter(Item.source_type == "informal").label("informal_count"),
            func.count().filter(Item.tone == "positive").label("positive_count"),
            func.count().filter(Item.tone == "neutral").label("neutral_count"),
            func.count().filter(Item.tone == "negative").label("negative_count"),
            # An item without a tone is "not analysed" from the reader's point of view.
            func.count().filter(Item.tone.is_(None)).label("not_analysed_count"),
            func.avg(Item.credibility).label("average_credibility"),
            func.max(Item.published_at).label("last_item_published_at"),
        ).where(Item.published_at >= since)
    ).one()

    average = figures.average_credibility
    return OverviewView(
        item_count=figures.item_count,
        formal_count=figures.formal_count,
        informal_count=figures.informal_count,
        positive_count=figures.positive_count,
        neutral_count=figures.neutral_count,
        negative_count=figures.negative_count,
        not_analysed_count=figures.not_analysed_count,
        average_credibility=None if average is None else round(float(average), 1),
        pending_alert_count=_count_pending_alerts(session),
        last_item_published_at=figures.last_item_published_at,
    )


def measure_share_of_voice(
    session: Session, since: datetime, sheet: WatchSheet
) -> list[ShareOfVoiceView]:
    """Return the *part de voix* of each brand, largest first.

    Every brand of the watch sheet appears, even with 0 mention: for a
    decision-maker, "nobody talks about it" is an information too. The
    percentages are parts of all the mentions, so they add up to 100.
    """
    rows = session.execute(
        select(ItemBrand.brand, func.count())
        .join(ItemBrand.item)
        .where(Item.published_at >= since)
        .group_by(ItemBrand.brand)
    )

    # Start every brand at 0, then write the real numbers over the zeros.
    mentions_by_brand = {brand.name: 0 for brand in sheet.brands}
    for brand_name, mention_count in rows:
        mentions_by_brand[brand_name] = mention_count

    total = sum(mentions_by_brand.values())
    shares = [
        ShareOfVoiceView(
            brand=brand_name,
            mention_count=mention_count,
            share_percent=_percent(mention_count, total),
        )
        for brand_name, mention_count in mentions_by_brand.items()
    ]
    return sorted(shares, key=lambda share: share.mention_count, reverse=True)


def measure_brand_tone(session: Session, since: datetime, sheet: WatchSheet) -> list[BrandToneView]:
    """Return the number of positive, neutral and negative items of each brand.

    Every brand of the watch sheet appears, in the order of the sheet, so that
    the chart does not jump around at each refresh. Items whose tone is not known
    yet are not counted.
    """
    rows = session.execute(
        select(ItemBrand.brand, Item.tone, func.count())
        .join(ItemBrand.item)
        .where(Item.published_at >= since, Item.tone.is_not(None))
        .group_by(ItemBrand.brand, Item.tone)
    )

    tones_by_brand = {brand.name: _empty_brand_tone(brand.name) for brand in sheet.brands}
    for brand_name, tone, item_count in rows:
        # A brand removed from the sheet can still have old items: show them too.
        brand_tone = tones_by_brand.setdefault(brand_name, _empty_brand_tone(brand_name))
        if tone == "positive":
            brand_tone.positive_count = item_count
        elif tone == "neutral":
            brand_tone.neutral_count = item_count
        elif tone == "negative":
            brand_tone.negative_count = item_count
    return list(tones_by_brand.values())


def count_watch_types(
    session: Session, since: datetime, sheet: WatchSheet
) -> list[WatchTypeCountView]:
    """Return the number of items of each *type de veille*, largest first.

    Every type of the watch sheet appears, even with 0 item.
    """
    rows = session.execute(
        select(Item.watch_type, func.count())
        .where(Item.published_at >= since)
        .group_by(Item.watch_type)
    )

    items_by_type = dict.fromkeys(sheet.watch_types, 0)
    for watch_type, item_count in rows:
        items_by_type[watch_type] = item_count

    counts = [
        WatchTypeCountView(watch_type=watch_type, item_count=item_count)
        for watch_type, item_count in items_by_type.items()
    ]
    return sorted(counts, key=lambda count: count.item_count, reverse=True)


def _count_pending_alerts(session: Session) -> int:
    return session.scalar(select(func.count()).select_from(Alert).where(Alert.status == "pending"))


def _empty_brand_tone(brand_name: str) -> BrandToneView:
    return BrandToneView(brand=brand_name, positive_count=0, neutral_count=0, negative_count=0)


def _percent(part: int, total: int) -> float:
    """Return `part` as a percentage of `total`, or 0 when there is nothing at all."""
    if total == 0:
        return 0.0
    return round(100 * part / total, 1)

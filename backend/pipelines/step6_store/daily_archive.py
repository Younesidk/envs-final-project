"""Write the totals of each day into the `daily_indicators` table.

Pipeline: step 6, *stockage de l'information* (Chapter 2, §3.1.6). These numbers
contain nothing personal, so they can stay when the texts are gone, and let us
compare one month with another.

There are two situations, with a different rule for each:

- a KEPT day still has all its items. The archive must say exactly what the items
  say, even if that is less than before (some authors deleted their post).
- an EXPIRING day is about to lose its items, or lost them already. Its total can
  only grow. If one late item arrives for a day archived with 100 mentions, we must
  not write "1 mention".
"""

from datetime import date, timedelta

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from backend.models import DailyIndicator, Item, ItemBrand
from backend.pipelines.step6_store.utc_days import start_of_day

ONE_DAY = timedelta(days=1)


def archive_kept_days(session: Session, first_kept_day: date, today: date) -> None:
    """Recompute the totals of every day whose items are all still here."""
    # A day before our oldest item may have expired under a shorter limit, before
    # somebody raised `keep_items_days`. Its archive is all that is left: we do not
    # touch it.
    oldest_date = session.scalar(
        select(func.min(Item.published_at)).where(Item.published_at >= start_of_day(first_kept_day))
    )
    if oldest_date is None:
        return

    day = oldest_date.date()
    while day <= today:
        # Delete, then write again: a brand that lost all its items must disappear.
        session.execute(delete(DailyIndicator).where(DailyIndicator.day == day))
        session.add_all(compute_indicators(session, day))
        day += ONE_DAY


def archive_expiring_days(session: Session, first_kept_day: date) -> None:
    """Write the last totals of the days that are about to be deleted.

    Usually yesterday's pass has archived them already. This matters when the
    application was off for some days.
    """
    for day in _find_days_with_items_before(session, first_kept_day):
        for indicator in compute_indicators(session, day):
            key = (indicator.day, indicator.brand, indicator.source_type)
            archived = session.get(DailyIndicator, key)
            if archived is None or indicator.mention_count >= archived.mention_count:
                # `merge` updates the row if it exists, and creates it otherwise.
                session.merge(indicator)


def compute_indicators(session: Session, day: date) -> list[DailyIndicator]:
    """Count the items of one day, per brand and type of source.

    An item that mentions two brands counts once for each. An item that step 4 has
    not analysed yet is a mention, but it has no tone. So the three tones together
    can be less than `mention_count`.
    """
    # The database does the counting: a day can have tens of thousands of items.
    counts = session.execute(
        select(ItemBrand.brand, Item.source_type, Item.tone, func.count())
        .join(Item, Item.id == ItemBrand.item_id)
        .where(Item.published_at >= start_of_day(day))
        .where(Item.published_at < start_of_day(day + ONE_DAY))
        .group_by(ItemBrand.brand, Item.source_type, Item.tone)
    )

    # Each result has one tone: gather the tones of a brand in the same indicator.
    indicators: dict[tuple[str, str], DailyIndicator] = {}
    for brand, source_type, tone, count in counts:
        key = (brand, source_type)
        if key not in indicators:
            indicators[key] = _create_empty_indicator(day, brand, source_type)
        _add_count(indicators[key], tone, count)
    return list(indicators.values())


def _create_empty_indicator(day: date, brand: str, source_type: str) -> DailyIndicator:
    """Return an indicator with all its totals at zero."""
    return DailyIndicator(
        day=day,
        brand=brand,
        source_type=source_type,
        mention_count=0,
        positive_count=0,
        neutral_count=0,
        negative_count=0,
    )


def _add_count(indicator: DailyIndicator, tone: str | None, count: int) -> None:
    """Add a number of items that all have the same tone."""
    indicator.mention_count += count
    if tone == "positive":
        indicator.positive_count += count
    elif tone == "neutral":
        indicator.neutral_count += count
    elif tone == "negative":
        indicator.negative_count += count


def _find_days_with_items_before(session: Session, first_kept_day: date) -> list[date]:
    """Return the days that still have items although they should be gone."""
    days = []
    search_from = select(func.min(Item.published_at)).where(
        Item.published_at < start_of_day(first_kept_day)
    )
    oldest_date = session.scalar(search_from)

    # Jump from one day with items to the next one. Trying every day would be
    # endless if a single item had a wrong date, such as the year 1970.
    while oldest_date is not None:
        day = oldest_date.date()
        days.append(day)
        oldest_date = session.scalar(
            search_from.where(Item.published_at >= start_of_day(day + ONE_DAY))
        )
    return days

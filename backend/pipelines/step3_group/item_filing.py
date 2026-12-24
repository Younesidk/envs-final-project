"""Decide what to do with one collected item: drop it, or file it.

Pipeline: step 3, *regrouper*. This file only puts the rules in order. Each rule
has its own file.

Course concept: once it has a subject, a type and a date we can trust, a raw
*donnée* becomes an *information* (Chapter 3, §1.1).
"""

from datetime import datetime, timedelta

from backend.core.messages import RawItem
from backend.models import Item, ItemBrand
from backend.pipelines.step1_define_needs import WatchSheet
from backend.pipelines.step3_group.author_codes import AuthorCoder
from backend.pipelines.step3_group.brand_matching import BrandMatcher
from backend.pipelines.step3_group.fingerprint import compute_fingerprint
from backend.pipelines.step3_group.noise_filter import is_noise
from backend.pipelines.step3_group.text_cleaning import prepare_for_search
from backend.pipelines.step3_group.watch_type import WatchTypeClassifier


class ItemFiler:
    """Applies the rules of the watch sheet to the collected items."""

    def __init__(self, sheet: WatchSheet, author_code_secret: str) -> None:
        """Prepare every rule once, because they are applied to millions of posts."""
        self._noise_rules = sheet.noise
        self._time_we_keep_items = timedelta(days=sheet.storage.keep_items_days)
        self._brand_matcher = BrandMatcher(sheet)
        self._watch_type_classifier = WatchTypeClassifier(sheet)
        self._author_coder = AuthorCoder(author_code_secret)

    def file_all(self, raw_items: list[RawItem], now: datetime) -> list[Item]:
        """Return the relevant items, ready to be stored. The others are left out."""
        items = []
        for raw_item in raw_items:
            item = self.file(raw_item, now)
            if item is not None:
                items.append(item)
        return items

    def file(self, raw_item: RawItem, now: datetime) -> Item | None:
        """Return the filed item, or None if we do not want it.

        `now` is the time of collection.
        """
        # The brand comes first: it is the rule that drops almost everything.
        brands = self._brand_matcher.find_brands(raw_item.title, raw_item.text)
        if not brands:
            return None
        if is_noise(raw_item, self._noise_rules):
            return None
        # Press feeds list old articles too. Step 6 would delete them, then the
        # feed would bring them back, and so on forever.
        if raw_item.published_at < now - self._time_we_keep_items:
            return None

        return self._build_item(raw_item, brands, now)

    def _build_item(self, raw_item: RawItem, brands: list[str], now: datetime) -> Item:
        """Create the database row of an item that we keep."""
        searchable_text = prepare_for_search(raw_item.title, raw_item.text)
        return Item(
            external_id=raw_item.external_id,
            source_type=raw_item.source_type,
            source_name=raw_item.source_name,
            url=raw_item.url,
            title=raw_item.title,
            text=raw_item.text,
            language=raw_item.language,
            # A wrong clock can announce a date in the future. Such an item would
            # stay "the newest" for days, so we limit the date to now.
            published_at=min(raw_item.published_at, now),
            collected_at=now,
            watch_type=self._watch_type_classifier.classify(searchable_text),
            text_fingerprint=compute_fingerprint(raw_item.title, raw_item.text),
            # From here on, the real identifiers are gone.
            author_code=self._author_coder.code_for(raw_item.author_id),
            reply_to_author_code=self._author_coder.code_for(raw_item.reply_to_author_id),
            brands=[ItemBrand(brand=brand) for brand in brands],
        )

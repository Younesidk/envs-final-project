"""Count how many press sources report the same thing as an item.

Pipeline: step 4, *analyser les informations*. Course concept: crossing sources
to judge the *exactitude* of an information (Chapter 3, §1.2).

A press source confirms an item when one of its articles:
1. mentions one of the same brands;
2. was published within one day of the item, before or after;
3. shares at least three meaningful words with the item.

This is an estimate, not a proof. Two texts can share three words and disagree,
and a true fact may not be in the press yet. An item is judged once, when it is
analysed: an article published later does not change its mark.
"""

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models import Item, ItemBrand
from backend.pipelines.step4_analyse.words import find_words, join_title_and_text

SAME_TIME = timedelta(days=1)
# One or two common words are often chance: "update", "users". Three are rarer.
MINIMUM_SHARED_WORDS = 3
# We compare only the title and the beginning, where the news is. Otherwise a
# long article would share three words with nearly everything.
COMPARED_CHARACTERS = 400


@dataclass(frozen=True)
class PressArticle:
    """The little we need to know about a press article to compare it."""

    source_name: str
    published_at: datetime
    words: set[str]


class PressIndex:
    """The press articles filed by brand.

    An item is compared only with the articles about its own brands, which is
    much faster than comparing it with the whole press.
    """

    def __init__(self, words_to_skip: frozenset[str]) -> None:
        """Start empty. `load_press_index` fills it."""
        self._words_to_skip = words_to_skip
        self._articles_by_brand: dict[str, list[PressArticle]] = defaultdict(list)

    def add_article(self, brand: str, article: PressArticle) -> None:
        """File one article under one of its brands."""
        self._articles_by_brand[brand].append(article)

    def count_confirming_sources(self, item: Item) -> int:
        """Return how many *different* press sources confirm this item.

        A newspaper cannot confirm itself, so the source of the item is excluded.
        """
        item_words = find_compared_words(item.title, item.text, self._words_to_skip)
        confirming_sources = set()
        for item_brand in item.brands:
            for article in self._articles_by_brand[item_brand.brand]:
                if article.source_name == item.source_name:
                    continue
                if abs(article.published_at - item.published_at) > SAME_TIME:
                    continue
                if len(article.words & item_words) >= MINIMUM_SHARED_WORDS:
                    confirming_sources.add(article.source_name)
        return len(confirming_sources)


def load_press_index(
    session: Session, items: list[Item], words_to_skip: frozenset[str]
) -> PressIndex:
    """Read the press articles published around the same time as these items."""
    index = PressIndex(words_to_skip)
    dates = [item.published_at for item in items]
    query = (
        select(Item.source_name, Item.published_at, Item.title, Item.text, ItemBrand.brand)
        .join(ItemBrand, ItemBrand.item_id == Item.id)
        .where(
            Item.source_type == "formal",
            Item.published_at >= min(dates) - SAME_TIME,
            Item.published_at <= max(dates) + SAME_TIME,
        )
    )
    # An article about two brands comes back twice, once per brand: that is what
    # we want, since it is filed under both.
    for source_name, published_at, title, text, brand in session.execute(query):
        words = find_compared_words(title, text, words_to_skip)
        index.add_article(brand, PressArticle(source_name, published_at, words))
    return index


def find_compared_words(title: str | None, text: str, words_to_skip: frozenset[str]) -> set[str]:
    """Return the meaningful words of the title and of the beginning of the text."""
    beginning = join_title_and_text(title, text)[:COMPARED_CHARACTERS]
    return find_words(beginning, words_to_skip)

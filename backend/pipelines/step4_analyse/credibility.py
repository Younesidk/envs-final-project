"""Estimate how much we can trust an item, with five simple marks.

Pipeline: step 4, *analyser les informations*. Course concept: the five
*critères de l'information* (Chapter 3, §1.2). Each one is marked from 1 (weak)
to 5 (strong) by a function below:

| Criterion | Function | Where the mark comes from |
|---|---|---|
| fiabilité de la source | `mark_reliability` | starting mark in the watch sheet |
| réputation de l'auteur | `mark_reputation` | starting mark in the watch sheet |
| objectivité | `mark_objectivity` | the way the text is written |
| exactitude | `mark_accuracy` | number of press sources that confirm it |
| actualité | `mark_freshness` | age of the item when we collected it |

IMPORTANT: these marks are ESTIMATES made by simple rules. They help an analyst
to decide what to read first. They never prove that an item is true or false.
"""

import re
from dataclasses import dataclass
from datetime import datetime, timedelta

from backend.models import Item
from backend.pipelines.step1_define_needs import WatchSheet
from backend.pipelines.step4_analyse.tone_model import Tone
from backend.pipelines.step4_analyse.words import join_title_and_text

LOWEST_MARK = 1
HIGHEST_MARK = 5
# For a source that was removed from the watch sheet while its items are still in
# the database: we no longer have an opinion on it, neither good nor bad.
UNKNOWN_SOURCE_MARK = 3

# ── Objectivité: signs that the author is expressing an emotion ─────────────
STRONG_TONE_CONFIDENCE = 0.8
MANY_EXCLAMATION_MARKS = 2
# Four letters or more, because "AI", "LLM" and "GPT" are normal in capitals.
SHOUTED_WORD_PATTERN = re.compile(r"\b[^\W\d_]{4,}\b")
MANY_SHOUTED_WORDS = 3

# ── Exactitude: mark for 0, 1, then 2 or more confirming press sources ──────
# Not 1 when nobody confirms: "not confirmed" does not mean "false".
ACCURACY_MARKS = [2, 4, 5]

# ── Actualité: the oldest age allowed for each mark ─────────────────────────
FRESHNESS_LIMITS = [
    (timedelta(hours=1), 5),
    (timedelta(hours=6), 4),
    (timedelta(days=1), 3),
    (timedelta(days=7), 2),
]


@dataclass(frozen=True)
class CredibilityMarks:
    """The five marks of one item. The names are those of the `Item` columns."""

    reliability: int
    reputation: int
    objectivity: int
    accuracy: int
    freshness: int


def mark_item(
    item: Item, sheet: WatchSheet, tone: Tone, confirming_sources: int
) -> CredibilityMarks:
    """Give the five marks to one item."""
    return CredibilityMarks(
        reliability=mark_reliability(item.source_name, sheet),
        reputation=mark_reputation(item.source_name, sheet),
        objectivity=mark_objectivity(join_title_and_text(item.title, item.text), tone),
        accuracy=mark_accuracy(confirming_sources),
        freshness=mark_freshness(item.published_at, item.collected_at),
    )


def calculate_credibility(marks: CredibilityMarks) -> int:
    """Turn the average of the five marks into a number from 0 to 100.

    The scale is stretched so that an average of 1 gives 0 and 5 gives 100:

        credibility = (average - 1) / 4 * 100

    Example: marks 2, 2, 5, 2, 5 have an average of 3.2, so a credibility of 55.
    The five criteria have the same weight, because the course does not rank them.
    """
    total = (
        marks.reliability + marks.reputation + marks.objectivity + marks.accuracy + marks.freshness
    )
    average = total / 5
    return round((average - LOWEST_MARK) / (HIGHEST_MARK - LOWEST_MARK) * 100)


def mark_reliability(source_name: str, sheet: WatchSheet) -> int:
    """*Fiabilité*: the starting mark the team gave to this source."""
    for source in [sheet.social_source, *sheet.press_feeds]:
        if source.name == source_name:
            return source.reliability
    return UNKNOWN_SOURCE_MARK


def mark_reputation(source_name: str, sheet: WatchSheet) -> int:
    """*Réputation*: also a starting mark of the watch sheet.

    We mark the source and not each author: judging private people one by one
    would be unfair, and we do not keep their identity anyway.
    """
    for source in [sheet.social_source, *sheet.press_feeds]:
        if source.name == source_name:
            return source.reputation
    return UNKNOWN_SOURCE_MARK


def mark_objectivity(content: str, tone: Tone) -> int:
    """*Objectivité*: start from 5 and remove points for each sign of emotion.

    - strong tone, positive or negative: 2 points, the clearest sign of opinion;
    - several exclamation marks: 1 point;
    - several words in capitals: 1 point.

    A calm lie gets a good mark: this rule looks at the style, not at the facts.
    """
    mark = HIGHEST_MARK
    if tone.label != "neutral" and tone.confidence >= STRONG_TONE_CONFIDENCE:
        mark -= 2
    if content.count("!") >= MANY_EXCLAMATION_MARKS:
        mark -= 1
    shouted_words = [word for word in SHOUTED_WORD_PATTERN.findall(content) if word.isupper()]
    if len(shouted_words) >= MANY_SHOUTED_WORDS:
        mark -= 1
    return mark


def mark_accuracy(confirming_sources: int) -> int:
    """*Exactitude*: the more press sources report the same thing, the better.

    `corroboration.py` explains how the confirming sources are counted.
    """
    last_position = len(ACCURACY_MARKS) - 1
    return ACCURACY_MARKS[min(confirming_sources, last_position)]


def mark_freshness(published_at: datetime, collected_at: datetime) -> int:
    """*Actualité*: how old the item already was when we collected it.

    A date slightly in the future (a wrong clock on a phone) counts as fresh.
    """
    age = collected_at - published_at
    for oldest_age, mark in FRESHNESS_LIMITS:
        if age <= oldest_age:
            return mark
    return LOWEST_MARK

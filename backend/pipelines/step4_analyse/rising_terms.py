"""Find the words and expressions that people suddenly use more than usual.

Pipeline: step 4, *analyser les informations*, second part of the pass. Course
concept: *signaux faibles* (Chapter 2, §1.1, definition 4). A rising term is only
a CANDIDATE: the machine sees a number go up, a human decides whether it matters.

The calculation, with the durations of the watch sheet:

    <------------- usual window (24 h) ------------><- recent (1 h) ->
    | 1 h | 1 h | 1 h | 1 h | ...            | 1 h |                  now

1. Cut the usual window into slices as long as the recent window.
2. In each slice, count the different *voices* that use the term.
3. usual_count  = average per slice. That is what we expect in one hour.
4. rising_ratio = recent_count / usual_count.

A *voice* is one author, or one press article. Counting voices instead of posts
stops one person who repeats the same message from creating a false trend.
"""

from collections import Counter, defaultdict
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import datetime, timedelta

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from backend.models import IgnoredTerm, Item, TermTrend
from backend.pipelines.step1_define_needs import WatchSheet
from backend.pipelines.step4_analyse.words import (
    find_terms,
    join_title_and_text,
    list_words_to_skip,
)

MAXIMUM_TRENDS = 50
# A term used by only one or two people is not a trend yet.
MINIMUM_RECENT_VOICES = 3

# The app does not run all day: the computer may have been off last night. A slice
# without posts then means "we were not listening", not "nobody spoke". We leave
# these slices out of the average. A few posts are required because one post with
# a wrong date must not make us believe that we were listening.
MINIMUM_POSTS_PER_SLICE = 5
# With fewer slices than this, we do not know what is "usual". Everything would
# look new, so we prefer to announce nothing.
MINIMUM_OBSERVED_SLICES = 3

# A term never seen before has a usual count of 0, and dividing by 0 is
# impossible. We divide by 1 at least. So 6 mentions of a new term give a ratio
# of 6, and tiny numbers cannot produce spectacular ratios.
LOWEST_DIVISOR = 1.0

ITEMS_READ_TOGETHER = 1000


@dataclass(frozen=True)
class RisingTerm:
    """One rising term, with the recent items that contain it."""

    term: str
    recent_count: int
    usual_count: float
    rising_ratio: float
    # One item per voice, oldest first. They become the evidence of an alert.
    item_ids: list[int]


@dataclass(frozen=True)
class TermUse:
    """One item, reduced to what the calculation needs."""

    item_id: int
    is_post: bool
    voice: str
    published_at: datetime
    terms: set[str]


def refresh_rising_terms(session: Session, sheet: WatchSheet, now: datetime) -> list[RisingTerm]:
    """Calculate the rising terms and replace the content of the trends table.

    The caller commits. The result is sorted, strongest rise first.
    """
    rising_terms = find_rising_terms(session, sheet, now)
    session.execute(delete(TermTrend))
    session.add_all(
        TermTrend(
            term=rising.term,
            recent_count=rising.recent_count,
            usual_count=rising.usual_count,
            rising_ratio=rising.rising_ratio,
            calculated_at=now,
        )
        for rising in rising_terms
    )
    return rising_terms


def find_rising_terms(session: Session, sheet: WatchSheet, now: datetime) -> list[RisingTerm]:
    """Return the terms used more than usual, strongest rise first.

    The list is empty when the history is too short to know what is usual.
    """
    recent_duration = timedelta(minutes=sheet.alerts.recent_minutes)
    recent_start = now - recent_duration
    words_to_skip = list_words_to_skip(sheet)

    # Recent window: only terms used by several voices are worth comparing.
    recent_uses = _read_term_uses(session, recent_start, now, words_to_skip)
    items_by_term = _group_recent_items(recent_uses)
    candidates = _keep_candidates(items_by_term, _read_ignored_terms(session))
    if not candidates:
        return []

    # Usual window: how often are these same terms used in normal times?
    slice_count = sheet.alerts.usual_minutes // sheet.alerts.recent_minutes
    usual_start = recent_start - slice_count * recent_duration
    past_uses = _read_term_uses(session, usual_start, recent_start, words_to_skip)
    usual_counts = _calculate_usual_counts(past_uses, candidates, usual_start, recent_duration)
    if usual_counts is None:
        return []

    # Comparison of the two.
    rising_terms = _compare(candidates, usual_counts)
    rising_terms = _remove_words_seen_only_in_an_expression(rising_terms)
    rising_terms.sort(key=lambda rising: (-rising.rising_ratio, -rising.recent_count, rising.term))
    return rising_terms[:MAXIMUM_TRENDS]


def _read_term_uses(
    session: Session, start: datetime, end: datetime, words_to_skip: frozenset[str]
) -> Iterator[TermUse]:
    """Read the items published after `start` and until `end`, oldest first.

    They are given one by one, so that the memory never holds all the texts.
    """
    query = (
        select(
            Item.id, Item.source_type, Item.author_code, Item.published_at, Item.title, Item.text
        )
        .where(Item.published_at > start, Item.published_at <= end)
        .order_by(Item.published_at)
        .execution_options(yield_per=ITEMS_READ_TOGETHER)
    )
    for item_id, source_type, author_code, published_at, title, text in session.execute(query):
        is_post = source_type == "informal"
        # Each article is its own voice, and so is a post whose author is unknown.
        voice = author_code if is_post and author_code else f"item {item_id}"
        terms = find_terms(join_title_and_text(title, text), words_to_skip)
        yield TermUse(item_id, is_post, voice, published_at, terms)


def _group_recent_items(uses: Iterator[TermUse]) -> dict[str, dict[str, int]]:
    """Return, for each term, one item id per voice: {term: {voice: item id}}."""
    items_by_term: dict[str, dict[str, int]] = defaultdict(dict)
    for use in uses:
        for term in use.terms:
            items_by_term[term].setdefault(use.voice, use.item_id)
    return items_by_term


def _keep_candidates(
    items_by_term: dict[str, dict[str, int]], ignored_terms: set[str]
) -> dict[str, list[int]]:
    """Keep the terms with enough voices that no analyst has rejected.

    Return the item ids of each one: {term: [item id, item id...]}.
    """
    candidates = {}
    for term, item_by_voice in items_by_term.items():
        if len(item_by_voice) < MINIMUM_RECENT_VOICES:
            continue
        if _is_ignored(term, ignored_terms):
            continue
        candidates[term] = list(item_by_voice.values())
    return candidates


def _read_ignored_terms(session: Session) -> set[str]:
    """Return the terms rejected by the analysts (feedback loop of step 6)."""
    return {term.lower() for term in session.scalars(select(IgnoredTerm.term))}


def _is_ignored(term: str, ignored_terms: set[str]) -> bool:
    """Say whether a term was rejected, alone or as a part of an expression.

    When "noël" is rejected, "joyeux noël" would only repeat the same false alarm.
    """
    return term in ignored_terms or any(word in ignored_terms for word in term.split())


def _calculate_usual_counts(
    uses: Iterator[TermUse],
    candidates: dict[str, list[int]],
    usual_start: datetime,
    slice_duration: timedelta,
) -> dict[str, float] | None:
    """Return the average number of voices per slice, for each candidate.

    Only the slices during which we were really listening are used. Return None
    when there are too few of them.
    """
    posts_per_slice: Counter[int] = Counter()
    # For each term, the different (slice, voice) pairs. Someone who repeats a term
    # inside one slice counts once, exactly as in the recent window.
    voices_by_term: dict[str, set[tuple[int, str]]] = defaultdict(set)
    for use in uses:
        slice_number = (use.published_at - usual_start) // slice_duration
        # Only posts prove that we were listening. Press feeds also deliver, later,
        # the articles published while the app was off.
        if use.is_post:
            posts_per_slice[slice_number] += 1
        for term in use.terms & candidates.keys():
            voices_by_term[term].add((slice_number, use.voice))

    observed_slices = {
        number for number, posts in posts_per_slice.items() if posts >= MINIMUM_POSTS_PER_SLICE
    }
    if len(observed_slices) < MINIMUM_OBSERVED_SLICES:
        return None

    usual_counts = {}
    for term in candidates:
        voices = [pair for pair in voices_by_term[term] if pair[0] in observed_slices]
        usual_counts[term] = len(voices) / len(observed_slices)
    return usual_counts


def _compare(candidates: dict[str, list[int]], usual_counts: dict[str, float]) -> list[RisingTerm]:
    """Compare now with the usual level, and keep only what is rising."""
    rising_terms = []
    for term, item_ids in candidates.items():
        recent_count = len(item_ids)
        usual_count = usual_counts[term]
        ratio = recent_count / max(usual_count, LOWEST_DIVISOR)
        if ratio > 1:
            rising_terms.append(
                RisingTerm(term, recent_count, round(usual_count, 2), round(ratio, 2), item_ids)
            )
    return rising_terms


def _remove_words_seen_only_in_an_expression(rising_terms: list[RisingTerm]) -> list[RisingTerm]:
    """Drop "mondiale" when it is used only inside "panne mondiale".

    The expression says more, and showing both would fill the list with repeats.
    """
    count_by_term = {rising.term: rising.recent_count for rising in rising_terms}
    redundant_words = set()
    for term, count in count_by_term.items():
        words = term.split()
        if len(words) == 1:
            continue
        for word in words:
            if count_by_term.get(word) == count:
                redundant_words.add(word)
    return [rising for rising in rising_terms if rising.term not in redundant_words]

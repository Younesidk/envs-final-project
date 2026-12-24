"""Download one press feed and turn it into a list of articles.

Pipeline: step 2, *collecter*. Used by the live collector and by the recording.

A feed (RSS or Atom) is a public file in which a newspaper lists its latest
articles for robots like ours. We keep the summary it gives, and never open the
article pages: the summary is enough for the analysis and respects the publisher.
"""

from datetime import UTC, datetime
from time import struct_time

import feedparser
import httpx

from backend.core.clock import now_utc
from backend.core.messages import RawItem
from backend.pipelines.step1_define_needs import PressFeed
from backend.pipelines.step2_collect.html_cleaning import remove_html
from backend.pipelines.step2_collect.language_code import shorten_language_code

USER_AGENT = "VeilleBot/1.0"
SECONDS_TO_ANSWER = 15

# Some sites end every summary with a sentence such as "The post <title> appeared
# first on <site>." Repeated in each article, it would look like a popular subject
# to the later steps. Each line gives the start and the middle of that sentence.
SIGNATURES = [
    ("The post ", " appeared first on "),
    ("L’article ", " est apparu en premier sur "),
]


def read_feed(feed: PressFeed) -> list[RawItem]:
    """Download a feed and return the articles it lists.

    Raises `httpx.HTTPError` if the site does not answer correctly, and
    `ValueError` if the answer is not a feed.
    """
    response = httpx.get(
        feed.url,
        headers={"User-Agent": USER_AGENT},
        timeout=SECONDS_TO_ANSWER,
        follow_redirects=True,
    )
    response.raise_for_status()
    return parse_feed(response.content, feed.name, collected_at=now_utc())


def parse_feed(content: bytes, source_name: str, collected_at: datetime) -> list[RawItem]:
    """Return the articles found in the content of a feed."""
    document = feedparser.parse(content)

    # `bozo` is feedparser's word for "badly written". Many feeds have a small
    # mistake and can still be read, so it is a failure only if nothing was found.
    if document.bozo and not document.entries:
        raise ValueError("the answer is not a readable feed")

    language = shorten_language_code(document.feed.get("language"))
    return [
        _build_article(entry, source_name, language, collected_at)
        for entry in document.entries
        # The link identifies the article and lets us cite it: we need it.
        if entry.get("link")
    ]


def _build_article(
    entry: feedparser.FeedParserDict,
    source_name: str,
    language: str | None,
    collected_at: datetime,
) -> RawItem:
    """Translate one entry of the feed into a message for the queue."""
    return RawItem(
        external_id=entry.link,
        source_type="formal",
        source_name=source_name,
        url=entry.link,
        title=remove_html(entry.get("title", "")) or None,
        text=remove_signature(remove_html(entry.get("summary", ""))),
        language=language,
        published_at=_find_publication_date(entry, collected_at),
    )


def remove_signature(summary: str) -> str:
    """Return the summary without the automatic sentence that ends it, if any."""
    for start, middle in SIGNATURES:
        if start in summary and middle in summary:
            # The signature comes last, so we cut at the last `start`.
            return summary[: summary.rfind(start)].rstrip()
    return summary


def _find_publication_date(entry: feedparser.FeedParserDict, collected_at: datetime) -> datetime:
    """Return the date of the article, or the collection time if it has none."""
    # feedparser gives dates in UTC, as a list: year, month, day, hour...
    date_parts: struct_time | None = entry.get("published_parsed") or entry.get("updated_parsed")
    if date_parts is None:
        return collected_at

    year, month, day, hour, minute, second = date_parts[:6]
    published_at = datetime(year, month, day, hour, minute, second, tzinfo=UTC)
    # Some sites announce a date in the future. We cannot have read it before it
    # was published, so the collection time is closer to the truth.
    return min(published_at, collected_at)

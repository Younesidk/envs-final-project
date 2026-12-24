"""Turn a stored item into the short version shown on screen.

Pipeline: step 5, *diffuser l'information* (Chapter 2, §3.1.5). We show an
extract and a link, never the full text: a veille cites its sources, it does not
copy them.
"""

from backend.models import Item
from backend.schemas.items import ItemView

MAXIMUM_EXCERPT_CHARACTERS = 240
ELLIPSIS = "…"


def show_item(item: Item) -> ItemView:
    """Return what the screens need to know about one item."""
    return ItemView(
        id=item.id,
        source_type=item.source_type,
        source_name=item.source_name,
        url=item.url,
        title=item.title,
        excerpt=make_excerpt(item.text),
        language=item.language,
        published_at=item.published_at,
        brands=sorted(mention.brand for mention in item.brands),
        watch_type=item.watch_type,
        tone=item.tone,
        credibility=item.credibility,
    )


def make_excerpt(text: str) -> str:
    """Return the beginning of a text, on one line, cut between two words."""
    one_line = " ".join(text.split())
    if len(one_line) <= MAXIMUM_EXCERPT_CHARACTERS:
        return one_line

    beginning = one_line[: MAXIMUM_EXCERPT_CHARACTERS - len(ELLIPSIS)]
    last_space = beginning.rfind(" ")
    # Japanese and Chinese have no spaces between words. There, cutting at the
    # last space could throw away nearly everything, so we cut anywhere instead.
    if last_space > MAXIMUM_EXCERPT_CHARACTERS // 2:
        beginning = beginning[:last_space]
    return beginning + ELLIPSIS

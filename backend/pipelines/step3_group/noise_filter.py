"""Recognise the posts that carry no information.

Pipeline: step 3, *regrouper*. Course concept: reducing the *surcharge
d'informations* (Chapter 3, §1.3). Copies are another kind of noise: they need
the database, so they are handled in `copy_removal.py`.
"""

import re

from backend.core.messages import RawItem
from backend.pipelines.step1_define_needs.watch_sheet import NoiseRules
from backend.pipelines.step3_group.text_cleaning import (
    SEPARATOR,
    remove_links_and_handles,
    simplify,
)

HASHTAG = re.compile(r"(?<!\w)#\w+")


def is_noise(raw_item: RawItem, rules: NoiseRules) -> bool:
    """Say if a post is too short, or full of hashtags like an advertisement.

    An item with a title is never noise. It is a press article: a journalist
    wrote it, and its title is enough even when the feed gives a tiny summary.
    """
    if raw_item.title:
        return False

    # A long link does not make a post longer to read, so it does not count.
    # The "#" of a link is not a hashtag either.
    own_words = remove_links_and_handles(simplify(raw_item.text)).replace(SEPARATOR, " ").strip()
    is_too_short = len(own_words) < rules.minimum_characters
    has_too_many_hashtags = len(HASHTAG.findall(own_words)) > rules.maximum_hashtags
    return is_too_short or has_too_many_hashtags

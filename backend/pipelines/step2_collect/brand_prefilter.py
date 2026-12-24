"""A first, deliberately broad selection of what could be on topic.

Used only by the recording of step 2, so that the file does not contain the
millions of posts of a whole day.

The precise rule belongs to step 3, which also checks the context of ambiguous
words ("Claude" is also a first name). Here we keep every text that contains a
keyword, ambiguous or not. Keeping too much is harmless, because step 3 sorts it
out when the file is replayed. Keeping too little could never be repaired.

That is why spaces, hyphens and accents are ignored: "GPT 4", "gpt-4" and "#GPT4"
all contain the keyword "gpt-4".
"""

import re
import unicodedata

from backend.core.messages import RawItem
from backend.pipelines.step1_define_needs import WatchSheet


class BrandPrefilter:
    """Recognises the items that could mention one of our brands."""

    def __init__(self, sheet: WatchSheet) -> None:
        """Gather the keywords of all the brands."""
        self._words: set[str] = set()
        for brand in sheet.brands:
            for keyword in brand.keywords + brand.ambiguous_keywords:
                self._words.add(keep_letters_and_digits(keyword))

    def may_be_on_topic(self, item: RawItem) -> bool:
        """Say if the title or the text contains a keyword, however it is written."""
        content = keep_letters_and_digits(f"{item.title or ''} {item.text}")
        return any(word in content for word in self._words)


def keep_letters_and_digits(text: str) -> str:
    """Remove everything else: "Le Chat-Mistral, là !" gives "lechatmistralla"."""
    # NFKD separates a letter from its accent, which is then removed like a hyphen.
    # It also turns the decorative letters of social networks into normal ones.
    separated = unicodedata.normalize("NFKD", text).lower()
    return re.sub(r"\W+", "", separated)

"""Build a fast search for a list of words of the watch sheet.

Pipeline: step 3, used by the brand matching and by the watch types.

A *pattern* (regular expression) is prepared once, then applied to every post.
This is much faster than looking for each word in turn.
"""

import re

from backend.pipelines.step3_group.text_cleaning import simplify

# (?<!\w) means "no letter just before", (?!\w) means "no letter just after".
# Together they accept only whole words: "ia" is not found in "social".
START_OF_WORD = r"(?<!\w)"
END_OF_WORD = r"(?!\w)"

# What may stand between two parts of an expression: spaces, hyphens or nothing.
# So "gpt-4" finds "GPT 4", and "claude ai" finds "#ClaudeAI", because a hashtag
# cannot contain a space.
BETWEEN_PARTS = r"[\s\-]*"

MATCHES_NOTHING = re.compile(r"(?!)")


def compile_words(words: list[str]) -> re.Pattern[str]:
    """Return a pattern that finds any of these words or expressions.

    Use it only on a text that went through `simplify` or `prepare_for_search`.
    """
    # An empty list would otherwise give a pattern that matches everywhere.
    if not words:
        return MATCHES_NOTHING

    any_word = "|".join(_write_pattern(word) for word in words)
    return re.compile(f"{START_OF_WORD}(?:{any_word}){END_OF_WORD}")


def _write_pattern(word: str) -> str:
    """Return the pattern of one word: "open source" gives "open[\\s\\-]*source"."""
    parts = re.split(r"[\s\-]+", simplify(word).strip())
    # `escape` protects characters with a special meaning, such as the dot.
    return BETWEEN_PARTS.join(re.escape(part) for part in parts)

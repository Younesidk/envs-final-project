"""Cut a text into the words and expressions that carry its meaning.

Pipeline: step 4, *analyser les informations*. The rising terms and the
*exactitude* criterion both compare texts by their words. They share these
functions, so that "a word" means the same thing everywhere in the step.

Example, with the words of the watch sheet skipped:

    "Panne mondiale chez ChatGPT ! https://t.co/x"
        words: {"panne", "mondiale"}
        terms: {"panne", "mondiale", "panne mondiale"}
"""

import re
import unicodedata

from backend.pipelines.step1_define_needs import WatchSheet
from backend.pipelines.step4_analyse.stop_words import STOP_WORDS

# Words of one or two letters are nearly always grammar ("de", "is", "un").
MINIMUM_WORD_LENGTH = 3
# Longer than this, it is a glued hashtag or a line of Japanese or Chinese, which
# has no spaces. The limit also keeps an expression under the 100 characters that
# the database accepts.
MAXIMUM_WORD_LENGTH = 40

# "https://site.com/page", but also "site.com/page": Bluesky shortens links.
LINK_PATTERN = re.compile(r"(?:https?://|www\.)\S+|\b[\w-]+(?:\.[\w-]+)*\.[a-z]{2,}\b(?:/\S*)?")
HANDLE_PATTERN = re.compile(r"@[\w.-]+")
# Either a word ("open-source" and "gpt-5.5" stay in one piece), or a punctuation
# mark. We keep the marks to know where a sentence stops.
WORD_OR_MARK_PATTERN = re.compile(r"[^\W_]+(?:[-.][^\W_]+)*|[.,;:!?()\n]")
# Any letter, of any alphabet: a character that is not a sign, a digit or "_".
LETTER_PATTERN = re.compile(r"[^\W\d_]")


def find_words(text: str, words_to_skip: frozenset[str]) -> set[str]:
    """Return the different meaningful words of a text."""
    return {piece for piece in _split(text) if _is_meaningful(piece, words_to_skip)}


def find_terms(text: str, words_to_skip: frozenset[str]) -> set[str]:
    """Return the meaningful words, plus the expressions of two words.

    An expression is made of two meaningful words that are side by side. A
    punctuation mark or a skipped word between them breaks the expression.
    """
    terms = set()
    previous_word = None
    for piece in _split(text):
        if not _is_meaningful(piece, words_to_skip):
            previous_word = None
            continue
        terms.add(piece)
        if previous_word is not None and previous_word != piece:
            terms.add(f"{previous_word} {piece}")
        previous_word = piece
    return terms


def list_words_to_skip(sheet: WatchSheet) -> frozenset[str]:
    """Return the words that cannot be a discovery: stop words and our own keywords.

    Every item was selected *because* it contains a brand or a context word. These
    words are therefore frequent by construction and teach us nothing.
    """
    expressions = list(sheet.context_words)
    for brand in sheet.brands:
        expressions += [brand.name, *brand.keywords, *brand.ambiguous_keywords]

    words = set()
    for expression in expressions:
        for word in expression.lower().split():
            # "gpt-4" also gives "gpt", but "gpt-6" stays free to become a trend.
            words.update([word, *word.split("-")])

    # A simple plural is enough here: "models", "agents", "modèles".
    plurals = {word + "s" for word in words}
    return STOP_WORDS | words | plurals


def join_title_and_text(title: str | None, text: str) -> str:
    """Return the whole content of an item. Only press articles have a title."""
    if not title:
        return text
    # The line break stops the title and the text from forming an expression.
    return f"{title}\n{text}"


def _split(text: str) -> list[str]:
    """Return the words and punctuation marks in order, without links or @names."""
    # NFKC gives each character a single form: some phones write "é" as "e" + "´".
    normal_text = unicodedata.normalize("NFKC", text).lower()
    # Handles first: "@name.bsky.social" also looks like a link.
    without_handles = HANDLE_PATTERN.sub(" . ", normal_text)
    without_links = LINK_PATTERN.sub(" . ", without_handles)
    return WORD_OR_MARK_PATTERN.findall(without_links)


def _is_meaningful(piece: str, words_to_skip: frozenset[str]) -> bool:
    """Say whether a piece of text is a word worth counting."""
    if not MINIMUM_WORD_LENGTH <= len(piece) <= MAXIMUM_WORD_LENGTH:
        return False
    if piece in words_to_skip:
        return False
    # Refuses numbers and dates such as "2026" or "24-12".
    return LETTER_PATTERN.search(piece) is not None

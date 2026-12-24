"""Find which brands of the watch sheet an item talks about.

Pipeline: step 3, *regrouper*. An item without any brand is off topic, so it is
dropped. This is the main protection against the *surcharge d'informations*
(Chapter 3, §1.3).

The difficulty: "Claude" is also a first name and "Mistral" a wind. These
*ambiguous* words count only if the text also contains a *context word* such as
"chatbot".
"""

import re

from backend.pipelines.step1_define_needs import Brand, WatchSheet
from backend.pipelines.step3_group.text_cleaning import (
    join_title_and_text,
    remove_misleading_parts,
    simplify,
)
from backend.pipelines.step3_group.word_search import compile_words

# "Jean-Claude" is a person, even in a text about AI. This refuses an ambiguous
# word that follows a letter and a hyphen.
NOT_THE_END_OF_A_COMPOUND_NAME = r"(?<!\w-)"


class BrandMatcher:
    """Recognises the brands of the watch sheet in a text."""

    def __init__(self, sheet: WatchSheet) -> None:
        """Prepare the word searches once for all."""
        self._brand_rules = [BrandRule(brand, sheet.context_words) for brand in sheet.brands]

        all_brand_words = []
        for brand in sheet.brands:
            all_brand_words += brand.keywords + brand.ambiguous_keywords
        self._any_brand_word = compile_words(all_brand_words)

    def find_brands(self, title: str | None, text: str) -> list[str]:
        """Return the names of the brands mentioned, in the order of the sheet."""
        simplified_text = simplify(join_title_and_text(title, text))
        # Most posts contain no brand word at all: one search is enough for them.
        if not self._any_brand_word.search(simplified_text):
            return []

        searchable_text = remove_misleading_parts(simplified_text)
        return [rule.brand_name for rule in self._brand_rules if rule.matches(searchable_text)]


class BrandRule:
    """Says if a text mentions one given brand."""

    def __init__(self, brand: Brand, context_words: list[str]) -> None:
        """Prepare the word searches of this brand."""
        self.brand_name = brand.name
        self._keywords = compile_words(brand.keywords)
        self._ambiguous_words = re.compile(
            NOT_THE_END_OF_A_COMPOUND_NAME + compile_words(brand.ambiguous_keywords).pattern
        )

        # A word cannot be its own context: "Claude and Claude" proves nothing.
        words_without_proof = {simplify(word) for word in brand.ambiguous_keywords}
        # One search per word. A single search for all of them would report only
        # one of two overlapping words, and could hide a valid one.
        self._context_words = [
            compile_words([word])
            for word in context_words
            if simplify(word) not in words_without_proof
        ]

    def matches(self, searchable_text: str) -> bool:
        """Say if a text, cleaned as in `BrandMatcher.find_brands`, mentions the brand."""
        if self._keywords.search(searchable_text):
            return True
        return any(
            self._has_context(searchable_text, ambiguous_word)
            for ambiguous_word in self._ambiguous_words.finditer(searchable_text)
        )

    def _has_context(self, searchable_text: str, ambiguous_word: re.Match[str]) -> bool:
        """Say if a context word stands somewhere else than on the ambiguous word."""
        for context_word in self._context_words:
            for found in context_word.finditer(searchable_text):
                is_before = found.end() <= ambiguous_word.start()
                is_after = found.start() >= ambiguous_word.end()
                if is_before or is_after:
                    return True
        return False

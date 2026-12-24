"""Choose the *type de veille* of an item: technologique, commerciale...

Pipeline: step 3, *regrouper*. Course concept: the types of veille (Chapter 2,
§1.4). The words that reveal each type are in the watch sheet.

This is a simple count of words, so the result is an estimate.
"""

from backend.pipelines.step1_define_needs import WatchSheet
from backend.pipelines.step3_group.word_search import compile_words


class WatchTypeClassifier:
    """Finds the type whose words appear most often in a text."""

    def __init__(self, sheet: WatchSheet) -> None:
        """Prepare one word search per type."""
        self._default_type = sheet.default_watch_type
        self._searches = {
            watch_type: compile_words(words) for watch_type, words in sheet.watch_types.items()
        }

    def classify(self, searchable_text: str) -> str:
        """Return the type of a text given by `prepare_for_search`."""
        best_type = self._default_type
        best_count = 0

        for watch_type, search in self._searches.items():
            count = len(search.findall(searchable_text))
            # "More than", not "at least": on a tie, the first type of the sheet
            # wins, so the same text always gets the same type.
            if count > best_count:
                best_type = watch_type
                best_count = count
        return best_type

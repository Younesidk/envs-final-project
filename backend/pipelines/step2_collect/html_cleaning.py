"""Turn a piece of HTML into plain text.

Used by step 2: press feeds give their summaries as small pieces of web page,
with paragraphs, links and pictures. We only want the words.
"""

from html.parser import HTMLParser

# These tags start a new line on a web page, so the words on each side must stay
# apart. Other tags, such as <b>, can be in the middle of a word.
SEPARATING_TAGS = {"p", "br", "div", "li", "ul", "ol", "h1", "h2", "h3", "h4", "tr", "td"}

# What is between these tags is computer code, not text for the reader.
HIDDEN_TAGS = {"script", "style"}


def remove_html(html: str) -> str:
    """Return the readable text of `html`, on one line.

    Example: "<p>L&#39;IA<br>avance</p>" gives "L'IA avance".
    """
    extractor = _TextExtractor()
    extractor.feed(html)
    extractor.close()

    # split() without argument also removes double spaces and line breaks.
    words = "".join(extractor.pieces).split()
    return " ".join(words)


class _TextExtractor(HTMLParser):
    """Reads HTML from start to end and keeps only the visible text."""

    def __init__(self) -> None:
        # convert_charrefs turns codes such as "&eacute;" into real letters.
        super().__init__(convert_charrefs=True)
        self.pieces: list[str] = []
        self._is_hidden = False

    # The three method names below are imposed by HTMLParser, which calls them.

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in HIDDEN_TAGS:
            self._is_hidden = True
        if tag in SEPARATING_TAGS:
            self.pieces.append(" ")

    def handle_endtag(self, tag: str) -> None:
        if tag in HIDDEN_TAGS:
            self._is_hidden = False
        if tag in SEPARATING_TAGS:
            self.pieces.append(" ")

    def handle_data(self, data: str) -> None:
        if not self._is_hidden:
            self.pieces.append(data)

"""Print a brief on an A4 page, as a PDF file.

Pipeline: step 5, *diffuser l'information*, the *forme papier* (Chapter 2,
§3.1.5). The text comes from the saved brief: this file only lays it out.

**Which characters can be printed?** The fonts built into every PDF reader know
only Western European letters. We embed DejaVu Sans instead, a free font (see
`fonts/LICENSE_DEJAVU`) that also has œ, …, Greek, Cyrillic and many symbols. It
has no Japanese and few emoji. A font with everything would weigh more than
10 MB, so we print □ in place of a missing character: the reader sees that
something was there. The screen always shows the original.
"""

from pathlib import Path

from fpdf import FPDF
from fpdf.enums import XPos, YPos

from backend.models import Brief
from backend.pipelines.step5_diffuse.french_text import (
    format_moment,
    keep_punctuation_with_its_word,
)

FONTS_FOLDER = Path(__file__).parent / "fonts"
FONT_NAME = "DejaVu"
MISSING_CHARACTER = "□"

# Colours, as amounts of red, green and blue from 0 to 255. They stay readable on
# a black-and-white printer.
DARK_BLUE = (28, 63, 99)
BLACK = (30, 30, 30)
GREY = (105, 105, 105)

# Sizes in points for the letters, in millimetres for everything else. They are
# chosen so that a busy day still fits on one page.
TITLE_SIZE = 13  # the whole title fits on one line
HEADING_SIZE = 11
TEXT_SIZE = 9
FOOTER_SIZE = 8
PAGE_MARGIN = 18
BOTTOM_MARGIN = 15
TITLE_HEIGHT = 8
HEADING_HEIGHT = 5.5
LINE_HEIGHT = 4.3
SPACE_BETWEEN_LINES = 0.4
SPACE_BETWEEN_SECTIONS = 2.8
BULLET_WIDTH = 5


def render_brief_as_pdf(brief: Brief) -> bytes:
    """Return the content of a PDF file that shows the brief."""
    page = BriefPage(footer_text=f"Note créée le {format_moment(brief.created_at)}")
    page.add_page()
    page.write_title(brief.title)
    for section in brief.sections:
        page.write_section(section["heading"], section["lines"])
    return bytes(page.output())


class BriefPage(FPDF):
    """An A4 page with our fonts, our margins and our footer."""

    def __init__(self, footer_text: str) -> None:
        """Prepare an empty document."""
        super().__init__(format="A4")
        self._footer_text = footer_text
        self.set_margins(PAGE_MARGIN, PAGE_MARGIN, PAGE_MARGIN)
        # fpdf2 leaves a small space around every text. Without it, the title, its
        # rule and the bullets start exactly on the same vertical line.
        self.c_margin = 0
        # A long brief simply continues on a second page.
        self.set_auto_page_break(True, margin=BOTTOM_MARGIN)
        self.add_font(FONT_NAME, style="", fname=FONTS_FOLDER / "DejaVuSans.ttf")
        self.add_font(FONT_NAME, style="B", fname=FONTS_FOLDER / "DejaVuSans-Bold.ttf")

    def footer(self) -> None:
        """Write the bottom line. The fpdf2 library calls this for every page."""
        self.set_y(-BOTTOM_MARGIN + LINE_HEIGHT)
        self.set_font(FONT_NAME, size=FOOTER_SIZE)
        self.set_text_color(*GREY)
        # fpdf2 replaces {nb} by the number of pages once it is known.
        self.cell(0, LINE_HEIGHT, f"{self._footer_text}   |   Page {self.page_no()}/{{nb}}")

    def write_title(self, title: str) -> None:
        """Write the title of the brief, underlined by a thin rule."""
        self.set_font(FONT_NAME, style="B", size=TITLE_SIZE)
        self.set_text_color(*DARK_BLUE)
        self._write_paragraph(title, line_height=TITLE_HEIGHT)

        self.ln(2)
        self.set_draw_color(*DARK_BLUE)
        self.line(self.l_margin, self.y, self.w - self.r_margin, self.y)

    def write_section(self, heading: str, lines: list[str]) -> None:
        """Write a heading and one bullet for each line."""
        self.ln(SPACE_BETWEEN_SECTIONS)
        self._keep_heading_with_its_text()
        self.set_font(FONT_NAME, style="B", size=HEADING_SIZE)
        self.set_text_color(*DARK_BLUE)
        self._write_paragraph(heading, line_height=HEADING_HEIGHT)
        self.ln(SPACE_BETWEEN_LINES)

        self.set_font(FONT_NAME, size=TEXT_SIZE)
        self.set_text_color(*BLACK)
        for line in lines:
            self.cell(BULLET_WIDTH, LINE_HEIGHT, "•")
            self._write_paragraph(line, line_height=LINE_HEIGHT)
            self.ln(SPACE_BETWEEN_LINES)

    def _write_paragraph(self, text: str, line_height: float) -> None:
        """Write a text over as many lines as needed, then go back to the left margin."""
        printable_text = self._replace_missing_characters(keep_punctuation_with_its_word(text))
        self.multi_cell(
            0, line_height, printable_text, align="L", new_x=XPos.LMARGIN, new_y=YPos.NEXT
        )

    def _keep_heading_with_its_text(self) -> None:
        """Start a new page if the heading would be alone at the bottom of this one."""
        height_of_heading_and_two_lines = HEADING_HEIGHT + 2 * LINE_HEIGHT
        if self.will_page_break(height_of_heading_and_two_lines):
            self.add_page()

    def _replace_missing_characters(self, text: str) -> str:
        """Put □ in place of every character that our font cannot draw."""
        # `cmap` is the font's own list of the characters it contains.
        known_characters = self.current_font.cmap
        return "".join(
            character if ord(character) in known_characters else MISSING_CHARACTER
            for character in text
        )

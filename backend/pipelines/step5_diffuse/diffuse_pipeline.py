"""Build a one-page brief about the last hours and save it.

Pipeline: step 5, *diffuser l'information* (Chapter 2, §3.1.5). It reads what
step 4 (analyser) found and what the analysts decided, and writes the brief for
the decision-maker. The screen shows the saved brief (*forme électronique*) and
`brief_pdf.py` prints the same one (*forme papier*).
"""

import logging
from datetime import timedelta

from backend.core.clock import now_utc
from backend.core.database import SessionFactory
from backend.models import Brief
from backend.pipelines.step1_define_needs import WatchSheet
from backend.pipelines.step5_diffuse.brief_facts import gather_brief_facts
from backend.pipelines.step5_diffuse.brief_sections import write_brief_sections
from backend.pipelines.step5_diffuse.french_text import format_day

logger = logging.getLogger(__name__)


class DiffusePipeline:
    """Writes briefs, on request."""

    def __init__(self, sessions: SessionFactory, sheet: WatchSheet) -> None:
        """Receive the database and the watch sheet, which holds the question asked."""
        self._sessions = sessions
        self._sheet = sheet

    def run(self, hours: int) -> Brief:
        """Write a brief about the last `hours` hours, save it and return it."""
        period_end = now_utc()
        period_start = period_end - timedelta(hours=hours)

        with self._sessions() as session:
            facts = gather_brief_facts(session, self._sheet, period_start, period_end)
            sections = write_brief_sections(facts, self._sheet)
            brief = Brief(
                title=f"{self._sheet.title} : note de synthèse du {format_day(period_end)}",
                period_start=period_start,
                period_end=period_end,
                created_at=period_end,
                sections=[section.model_dump() for section in sections],
            )
            session.add(brief)
            session.commit()

        logger.info("Brief %d saved: %d items read.", brief.id, facts.overview.item_count)
        return brief

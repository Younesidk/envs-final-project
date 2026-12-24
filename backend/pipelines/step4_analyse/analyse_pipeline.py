"""Step 4, *analyser les informations*: one complete pass, from start to end.

Pipeline: step 4 (Chapter 2, §3.1.4). It reads the items that step 3 stored in the
database, and writes its results in the same database for steps 5 and 6.

Read `run` below: it is the summary of the whole step.
"""

import logging
from datetime import datetime

from backend.core.clock import now_utc
from backend.core.database import SessionFactory
from backend.pipelines.step1_define_needs import WatchSheet
from backend.pipelines.step4_analyse.item_analysis import analyse_new_items
from backend.pipelines.step4_analyse.negative_tone_alerts import raise_negative_tone_alerts
from backend.pipelines.step4_analyse.rising_term_alerts import raise_rising_term_alerts
from backend.pipelines.step4_analyse.rising_terms import RisingTerm, refresh_rising_terms
from backend.pipelines.step4_analyse.tone_model import ToneModel

logger = logging.getLogger(__name__)

# After a long stop or a replay, thousands of items wait. The model needs minutes
# to read them all, so we look for trends and alerts between two groups of items.
MAXIMUM_ITEMS_PER_PASS = 500


class AnalysePipeline:
    """Runs step 4. Call `run` regularly, for example every minute."""

    def __init__(self, sessions: SessionFactory, sheet: WatchSheet, tone_model: ToneModel) -> None:
        """Receive the tools. The caller creates the model, which is slow to load."""
        self._sessions = sessions
        self._sheet = sheet
        self._tone_model = tone_model

    def run(self) -> bool:
        """Make one pass. It is quick when no new item has arrived.

        Return True if items are probably still waiting: call `run` again at once.
        """
        # 1. Tone and credibility of the new items, the most recent first.
        analysed_count = analyse_new_items(
            self._sessions, self._sheet, self._tone_model, MAXIMUM_ITEMS_PER_PASS
        )

        # The clock is read after part 1, which can last a minute. Parts 2 and 3 share
        # the same "now", so that they talk about the same items.
        now = now_utc()

        # 2. Terms that are used more than usual. It is done even without new items,
        # because time passes: an old rise must leave the table.
        rising_terms = self._refresh_rising_terms(now)

        # 3. Alerts for the analyst.
        alert_count = self._raise_alerts(rising_terms, now)

        logger.info(
            "Analysis done: %d new items, %d rising terms, %d new alerts",
            analysed_count,
            len(rising_terms),
            alert_count,
        )
        return analysed_count == MAXIMUM_ITEMS_PER_PASS

    def _refresh_rising_terms(self, now: datetime) -> list[RisingTerm]:
        """Replace the table of rising terms, and return its new content."""
        with self._sessions() as session:
            rising_terms = refresh_rising_terms(session, self._sheet, now)
            session.commit()
        return rising_terms

    def _raise_alerts(self, rising_terms: list[RisingTerm], now: datetime) -> int:
        """Save the new alerts of both kinds. Return how many there are."""
        with self._sessions() as session:
            rising_count = raise_rising_term_alerts(session, self._sheet, rising_terms, now)
            negative_count = raise_negative_tone_alerts(session, self._sheet, now)
            session.commit()
        return rising_count + negative_count

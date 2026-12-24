"""Give a tone and a credibility to the items that have none yet.

Pipeline: step 4, *analyser les informations*, first part of the pass. Course
concepts: *e-réputation* (Chapter 3, §2) and *critères de l'information*
(Chapter 3, §1.2).

The work is done in small batches, each saved at once. If the program stops in
the middle, only one batch is lost and the next pass continues from there.
"""

from dataclasses import asdict

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from backend.core.clock import now_utc
from backend.core.database import SessionFactory
from backend.models import Item
from backend.pipelines.step1_define_needs import WatchSheet
from backend.pipelines.step4_analyse.corroboration import load_press_index
from backend.pipelines.step4_analyse.credibility import calculate_credibility, mark_item
from backend.pipelines.step4_analyse.tone_model import Tone, ToneModel
from backend.pipelines.step4_analyse.words import join_title_and_text, list_words_to_skip

BATCH_SIZE = 64


def analyse_new_items(
    sessions: SessionFactory, sheet: WatchSheet, tone_model: ToneModel, maximum: int
) -> int:
    """Analyse the items whose `analysed_at` is empty, up to `maximum`.

    Return how many were analysed. Fewer than `maximum` means that none is left.
    """
    words_to_skip = list_words_to_skip(sheet)
    analysed_count = 0
    while analysed_count < maximum:
        # Read a batch and the press articles needed to judge it.
        with sessions() as session:
            items = _read_new_items(session, min(BATCH_SIZE, maximum - analysed_count))
            if not items:
                break
            press_index = load_press_index(session, items, words_to_skip)

        # The slow part. No session is open: the database is not kept waiting.
        contents = [join_title_and_text(item.title, item.text) for item in items]
        tones = tone_model.measure(contents)

        with sessions() as session:
            for item, tone in zip(items, tones, strict=True):
                confirming_sources = press_index.count_confirming_sources(item)
                _save_analysis(session, item, sheet, tone, confirming_sources)
            session.commit()
        analysed_count += len(items)
    return analysed_count


def _read_new_items(session: Session, batch_size: int) -> list[Item]:
    """Return the next batch, newest first.

    Newest first, because after a long stop the analyst wants to know what is
    happening now. The older items are analysed just after.
    """
    query = (
        select(Item).where(Item.analysed_at.is_(None)).order_by(Item.id.desc()).limit(batch_size)
    )
    return list(session.scalars(query))


def _save_analysis(
    session: Session, item: Item, sheet: WatchSheet, tone: Tone, confirming_sources: int
) -> None:
    """Write the tone, the five marks and the credibility of one item."""
    marks = mark_item(item, sheet, tone, confirming_sources)
    # Why an UPDATE instead of changing the object? The author may have deleted the
    # post while the model was reading it. Step 3 then removed the row: an UPDATE
    # simply changes nothing, while saving the object would raise an error.
    session.execute(
        update(Item)
        .where(Item.id == item.id)
        .values(
            analysed_at=now_utc(),
            tone=tone.label,
            tone_confidence=tone.confidence,
            credibility=calculate_credibility(marks),
            **asdict(marks),
        )
        .execution_options(synchronize_session=False)
    )

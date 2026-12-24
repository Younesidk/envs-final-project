"""Test of step 4 from start to end: three parts, one after the other."""

import subprocess
import sys
from datetime import timedelta

from sqlalchemy import select

from backend.core.clock import now_utc
from backend.models import Alert, Item, ItemBrand, TermTrend
from backend.pipelines.step4_analyse import AnalysePipeline, Tone, analyse_pipeline


class AlwaysNegativeModel:
    """A fake model that dislikes everything."""

    def measure(self, texts):
        return [Tone("negative", 0.9) for _ in texts]


def create_post(number, text, minutes_ago):
    published_at = now_utc() - timedelta(minutes=minutes_ago)
    return Item(
        external_id=f"item-{number}",
        source_type="informal",
        source_name="Bluesky",
        url="https://example.com",
        text=text,
        published_at=published_at,
        collected_at=published_at,
        watch_type="commerciale",
        text_fingerprint=str(number),
        author_code=f"author-{number}",
        brands=[ItemBrand(brand="ChatGPT")],
    )


def test_a_breakdown_is_noticed_once_even_after_two_passes(sessions, sheet):
    ordinary_day = [create_post(n, "ChatGPT et les devoirs", 61 + 10 * n) for n in range(100)]
    breakdown = [create_post(1000 + n, "ChatGPT en panne mondiale", 5) for n in range(10)]
    with sessions() as session:
        session.add_all(ordinary_day + breakdown)
        session.commit()

    pipeline = AnalysePipeline(sessions, sheet, AlwaysNegativeModel())
    pipeline.run()
    pipeline.run()

    with sessions() as session:
        alerts = session.execute(select(Alert.kind, Alert.subject).order_by(Alert.id)).all()
        terms = session.scalars(select(TermTrend.term)).all()
    assert alerts == [("rising_term", "panne mondiale"), ("negative_tone", "ChatGPT")]
    assert terms == ["panne mondiale"]


def test_importing_the_step_does_not_load_torch():
    # A new Python, because another test may already have loaded the library.
    code = "import sys, backend.pipelines.step4_analyse; sys.exit('torch' in sys.modules)"
    assert subprocess.run([sys.executable, "-c", code], check=False).returncode == 0


def test_a_large_backlog_is_analysed_in_several_passes(sessions, sheet, monkeypatch):
    monkeypatch.setattr(analyse_pipeline, "MAXIMUM_ITEMS_PER_PASS", 3)
    with sessions() as session:
        session.add_all(create_post(n, f"ChatGPT numéro {n}", n) for n in range(5))
        session.commit()

    pipeline = AnalysePipeline(sessions, sheet, AlwaysNegativeModel())
    assert pipeline.run() is True, "two items are still waiting"
    assert pipeline.run() is False, "everything is analysed"

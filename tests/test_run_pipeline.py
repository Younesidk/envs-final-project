"""Tests of the command line: starting, waiting and stopping the steps."""

import signal
import time
from threading import Event, Timer

import pytest
from sqlalchemy.exc import OperationalError

from backend import run_pipeline
from backend.core.database import get_engine


@pytest.fixture
def usual_control_c():
    """Give Ctrl+C its usual effect back after the test."""
    yield
    signal.signal(signal.SIGINT, signal.default_int_handler)


def test_a_step_stops_quickly_even_during_its_long_pause():
    stop = Event()
    Timer(0.2, stop.set).start()
    started_at = time.monotonic()
    run_pipeline.repeat(lambda: None, pause_seconds=3600, stop=stop)
    assert time.monotonic() - started_at < 3


def test_a_long_pause_is_cut_into_short_waits():
    # On Windows, Ctrl+C is not noticed during a wait. One wait of an hour would make
    # the step impossible to stop.
    waits = []

    class ObservedEvent(Event):
        def wait(self, timeout=None):
            waits.append(timeout)
            self.set()

    run_pipeline.wait_or_stop(3600, ObservedEvent())
    assert waits == [run_pipeline.SECONDS_BETWEEN_STOP_CHECKS]


def test_the_first_control_c_asks_politely_and_the_second_one_insists(usual_control_c):
    stop = run_pipeline.stop_on_control_c()
    signal.raise_signal(signal.SIGINT)
    assert stop.is_set()
    with pytest.raises(KeyboardInterrupt):
        signal.raise_signal(signal.SIGINT)


def test_a_step_waits_for_a_database_that_is_still_starting(monkeypatch, caplog):
    answers = [OperationalError("connect", None, Exception("starting up")), None]

    def create_tables():
        answer = answers.pop(0)
        if answer is not None:
            raise answer

    monkeypatch.setattr(run_pipeline, "create_tables", create_tables)
    monkeypatch.setattr(run_pipeline, "SECONDS_BETWEEN_DATABASE_TRIES", 0)
    run_pipeline.prepare_database(Event())
    assert answers == []
    assert "starting up" in caplog.text


def test_database_errors_do_not_quote_the_stored_texts():
    # Rule 3 of AGENTS.md: the full text of a post is never written in the log.
    assert get_engine().hide_parameters

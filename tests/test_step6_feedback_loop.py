"""Tests of step 6: what we learn from the verdicts of the analysts."""

from sqlalchemy import select

from backend.core.clock import now_utc
from backend.models import Alert, IgnoredTerm
from backend.pipelines.step6_store import learn_from_verdict, suggest_refinements


def make_alert(subject, status, kind="rising_term", note=None):
    return Alert(
        kind=kind,
        subject=subject,
        message="Test",
        created_at=now_utc(),
        evidence_item_ids=[],
        status=status,
        analyst_note=note,
    )


def read_ignored_terms(session):
    return list(session.scalars(select(IgnoredTerm.term)))


def test_a_rejected_term_is_ignored_with_the_reason_of_the_analyst(sessions):
    with sessions() as session:
        learn_from_verdict(session, make_alert("promo", "rejected", note="Publicité"))
        ignored_term = session.scalars(select(IgnoredTerm)).one()
    assert ignored_term.term == "promo"
    assert ignored_term.reason == "Publicité"


def test_rejecting_twice_is_harmless(sessions):
    with sessions() as session:
        learn_from_verdict(session, make_alert("promo", "rejected"))
        learn_from_verdict(session, make_alert("promo", "rejected"))
        session.commit()
        learn_from_verdict(session, make_alert("promo", "rejected"))
        assert read_ignored_terms(session) == ["promo"]


def test_a_term_confirmed_later_is_not_ignored_any_more(sessions):
    with sessions() as session:
        learn_from_verdict(session, make_alert("promo", "rejected"))
        learn_from_verdict(session, make_alert("promo", "confirmed"))
        learn_from_verdict(session, make_alert("promo", "confirmed"))
        assert read_ignored_terms(session) == []


def test_a_pending_alert_teaches_nothing(sessions):
    with sessions() as session:
        learn_from_verdict(session, make_alert("promo", "pending"))
        assert read_ignored_terms(session) == []


def test_rejecting_a_tone_alert_does_not_ignore_the_brand(sessions):
    with sessions() as session:
        learn_from_verdict(session, make_alert("Claude", "rejected", kind="negative_tone"))
        assert read_ignored_terms(session) == []


def test_the_caller_decides_when_to_save(sessions):
    with sessions() as session:
        learn_from_verdict(session, make_alert("promo", "rejected"))
        session.rollback()
    with sessions() as session:
        assert read_ignored_terms(session) == []


def test_confirmed_terms_are_suggested_once_and_ignored_terms_are_listed(sessions):
    with sessions() as session:
        session.add_all(
            [
                make_alert("agents", "confirmed"),
                make_alert("agents", "confirmed"),
                make_alert("waiting", "pending"),
                make_alert("Claude", "confirmed", kind="negative_tone"),
            ]
        )
        learn_from_verdict(session, make_alert("promo", "rejected", note="Publicité"))
        refinements = suggest_refinements(session)

    assert [(view.action, view.term) for view in refinements] == [
        ("add_keyword", "agents"),
        ("ignore_term", "promo"),
    ]
    assert "confirmé" in refinements[0].reason
    assert "Publicité" in refinements[1].reason


def test_the_last_verdict_wins_when_a_term_was_confirmed_then_rejected(sessions):
    with sessions() as session:
        session.add(make_alert("promo", "confirmed"))
        learn_from_verdict(session, make_alert("promo", "rejected"))
        refinements = suggest_refinements(session)
    assert [view.action for view in refinements] == ["ignore_term"]


def test_there_is_nothing_to_suggest_without_a_verdict(sessions):
    with sessions() as session:
        assert suggest_refinements(session) == []

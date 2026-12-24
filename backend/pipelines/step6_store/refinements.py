"""Suggest improvements to the watch sheet, from the verdicts of the analysts.

Pipeline: step 6, *stockage*, the loop back to step 1 (*définir les besoins*).

Course concept: the process of veille is *itératif* (Chapter 2, §3.1.6). These are
only suggestions: a human decides whether to edit the sheet.

The frontend recognises the sentence written here to show it in English. When you change it,
change it too in `frontend/src/language/backendText/alertSentences.ts`.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models import Alert, IgnoredTerm
from backend.schemas.alerts import RefinementView


def suggest_refinements(session: Session) -> list[RefinementView]:
    """Return the terms to add to the sheet, then the terms to leave out."""
    ignored_terms = session.scalars(select(IgnoredTerm).order_by(IgnoredTerm.term)).all()
    # A term may have been confirmed once, then rejected later. The last verdict
    # wins, otherwise we would suggest both adding it and ignoring it.
    ignored_names = {ignored_term.term for ignored_term in ignored_terms}
    new_keywords = [term for term in _find_confirmed_terms(session) if term not in ignored_names]

    additions = [_suggest_keyword(term) for term in new_keywords]
    removals = [_suggest_ignoring(ignored_term) for ignored_term in ignored_terms]
    return additions + removals


def _find_confirmed_terms(session: Session) -> list[str]:
    """Return each rising term that an analyst confirmed, once, in ABC order."""
    return list(
        session.scalars(
            select(Alert.subject)
            .where(Alert.kind == "rising_term", Alert.status == "confirmed")
            .distinct()
            .order_by(Alert.subject)
        )
    )


def _suggest_keyword(term: str) -> RefinementView:
    """Suggest adding a term to the watch sheet."""
    return RefinementView(
        action="add_keyword",
        term=term,
        reason=(
            "Signal confirmé par un analyste : ce terme mérite d'être suivi "
            "dans la fiche de veille."
        ),
    )


def _suggest_ignoring(ignored_term: IgnoredTerm) -> RefinementView:
    """Suggest leaving a term out, with the analyst's own reason when there is one."""
    reason = "Alerte rejetée par un analyste : ce terme ne déclenche plus d'alerte."
    if ignored_term.reason:
        reason += f" Motif : {ignored_term.reason}"
    return RefinementView(action="ignore_term", term=ignored_term.term, reason=reason)

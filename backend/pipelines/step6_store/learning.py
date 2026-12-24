"""Remember what the analysts decide, so that the next alerts are better.

Pipeline: step 6, *stockage*, the loop back to step 4. When an analyst rejects a
rising term, step 4 stops raising alerts about it.

Course concept: the process of veille is *itératif* (Chapter 2, §3.1.6). The
results of one veille improve the next one.
"""

from sqlalchemy.orm import Session

from backend.core.clock import now_utc
from backend.models import Alert, IgnoredTerm


def learn_from_verdict(session: Session, alert: Alert) -> None:
    """Update the list of ignored terms after an alert was judged.

    Rejected: the term is ignored from now on. Confirmed: it is not ignored any
    more, in case the analyst changed their mind. Calling it twice is harmless.

    This function does NOT commit. The caller does, so that the verdict and its
    consequence are saved together, or not at all.
    """
    # The other kind of alert is about the tone of a brand. Rejecting it once must
    # not make us blind to this brand.
    if alert.kind != "rising_term":
        return

    ignored_term = session.get(IgnoredTerm, alert.subject)
    if alert.status == "rejected" and ignored_term is None:
        session.add(
            IgnoredTerm(term=alert.subject, reason=alert.analyst_note, created_at=now_utc())
        )
    elif alert.status == "confirmed" and ignored_term is not None:
        session.delete(ignored_term)
    # Send the change now, so that a second call in the same session sees it.
    session.flush()

"""Words shown on screen for the codes sent by the API, in French and in English.

The API sends "formal"; the user reads "Formelle (presse)" or "Formal (press)".
French course terms are the ones of Pr Nacer: *sources formelles / informelles*,
*types de veille*. In each pair, French comes first.
"""

from frontend.components.language import say

SOURCE_TYPE_LABELS = {
    "formal": ("Formelle (presse)", "Formal (press)"),
    "informal": ("Informelle (réseau social)", "Informal (social network)"),
}

TONE_LABELS = {
    "positive": ("Positive", "Positive"),
    "neutral": ("Neutre", "Neutral"),
    "negative": ("Négative", "Negative"),
}

ALERT_KIND_LABELS = {
    "rising_term": ("Terme en hausse", "Rising term"),
    "negative_tone": ("Tonalité négative", "Negative tone"),
}

ALERT_STATUS_LABELS = {
    "pending": ("À vérifier", "To check"),
    "confirmed": ("Confirmée", "Confirmed"),
    "rejected": ("Rejetée", "Rejected"),
}

# The five criteria of "vérifier les sources", in the order of the course.
CREDIBILITY_CRITERIA_LABELS = {
    "reliability": ("Fiabilité", "Reliability"),
    "reputation": ("Réputation", "Reputation"),
    "objectivity": ("Objectivité", "Objectivity"),
    "accuracy": ("Exactitude", "Accuracy"),
    "freshness": ("Actualité", "Freshness"),
}

# The four types of the course. The keys are the names used in the watch sheet.
WATCH_TYPE_ENGLISH_LABELS = {
    "technologique": "Technological",
    "concurrentielle": "Competitive",
    "commerciale": "Commercial",
    "sociétale": "Societal",
}


def label_of_source_type(source_type: str) -> str:
    """Return the words for "formal" or "informal"."""
    return say(*SOURCE_TYPE_LABELS[source_type])


def label_of_tone(tone: str) -> str:
    """Return the word for "positive", "neutral" or "negative"."""
    return say(*TONE_LABELS[tone])


def label_of_alert_kind(kind: str) -> str:
    """Return the words for "rising_term" or "negative_tone"."""
    return say(*ALERT_KIND_LABELS[kind])


def label_of_alert_status(status: str) -> str:
    """Return the words for "pending", "confirmed" or "rejected"."""
    return say(*ALERT_STATUS_LABELS[status])


def label_of_criterion(criterion: str) -> str:
    """Return the word for one of the five credibility criteria."""
    return say(*CREDIBILITY_CRITERIA_LABELS[criterion])


def label_of_watch_type(watch_type: str) -> str:
    """Return a *type de veille* with a capital: "sociétale" gives "Sociétale".

    The types are written in the watch sheet, so a team may add one that has no
    English name here. It is then shown as it was written.
    """
    french_label = watch_type.capitalize()
    return say(french_label, WATCH_TYPE_ENGLISH_LABELS.get(watch_type, french_label))

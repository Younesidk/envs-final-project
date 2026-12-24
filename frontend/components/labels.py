"""French words shown on screen for the codes sent by the API.

The API sends "formal"; the user reads "Formelle (presse)". Course terms are the
ones of Pr Nacer: *sources formelles / informelles*, *types de veille*.
"""

SOURCE_TYPE_LABELS = {
    "formal": "Formelle (presse)",
    "informal": "Informelle (réseau social)",
}

TONE_LABELS = {
    "positive": "Positive",
    "neutral": "Neutre",
    "negative": "Négative",
}

ALERT_KIND_LABELS = {
    "rising_term": "Terme en hausse",
    "negative_tone": "Tonalité négative",
}

ALERT_STATUS_LABELS = {
    "pending": "À vérifier",
    "confirmed": "Confirmée",
    "rejected": "Rejetée",
}

# The five criteria of "vérifier les sources", in the order of the course.
CREDIBILITY_CRITERIA_LABELS = {
    "reliability": "Fiabilité",
    "reputation": "Réputation",
    "objectivity": "Objectivité",
    "accuracy": "Exactitude",
    "freshness": "Actualité",
}


def label_of_watch_type(watch_type: str) -> str:
    """Return a *type de veille* with a capital: "sociétale" gives "Sociétale".

    There is no fixed list, because the types are written in the watch sheet.
    """
    return watch_type.capitalize()

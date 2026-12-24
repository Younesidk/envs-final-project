"""The six steps of the *processus de veille*, and how the app applies each one.

Course: Chapter 2, §3. This is the content of the first table of the page "Le cours
dans l'application", in French and in English. In English, the French name of a
course term follows it, so that the reader can find it in the course of Pr Nacer.
"""

from dataclasses import dataclass

from frontend.components.language import is_english


@dataclass(frozen=True)
class CourseStep:
    """One step of the process: what the course says, and what the app does."""

    name: str
    result: str  # what the content has become after this step
    concepts: str
    application: str


FRENCH_COURSE_STEPS = [
    CourseStep(
        name="1. Définir les besoins",
        result="Une question",
        concepts="Plan de recherche, types de veille, niveau « proactif » de Jain (1984)",
        application="Une fiche de veille : décideur, question, marques, mots-clés, seuils. "
        "Elle pilote toutes les autres étapes.",
    ),
    CourseStep(
        name="2. Collecter les informations",
        result="Des données",
        concepts="Sources externes, formelles et informelles, information blanche",
        application="Le flux public de Bluesky et des fils RSS de presse, reçus en continu.",
    ),
    CourseStep(
        name="3. Regrouper les informations",
        result="Des informations",
        concepts="Curation, lutte contre la surcharge d'informations",
        application="Suppression du hors-sujet, des doublons et du spam, puis classement par "
        "marque, type de veille et type de source.",
    ),
    CourseStep(
        name="4. Analyser les informations",
        result="Des connaissances",
        concepts="Vérifier les sources, e-réputation, signaux faibles, graphe orienté",
        application="Notes de crédibilité, part de voix, tonalité, termes en hausse et réseau "
        "des réponses.",
    ),
    CourseStep(
        name="5. Diffuser l'information",
        result="Des résultats",
        concepts="Formes électronique et papier, visualisation, distillation, chronologie",
        application="Ces pages, les alertes à vérifier et une note de synthèse en PDF.",
    ),
    CourseStep(
        name="6. Stocker l'information",
        result="Une mémoire",
        concepts="Résultats utiles à une veille future, étapes itératives",
        application="Indicateurs quotidiens archivés, décisions gardées, textes supprimés "
        "après expiration.",
    ),
]

ENGLISH_COURSE_STEPS = [
    CourseStep(
        name="1. Define the needs",
        result="A question",
        concepts="Research plan (*plan de recherche*), types of watch (*types de veille*), "
        "“proactive” level of Jain (1984)",
        application="A watch sheet: decision-maker, question, brands, keywords, thresholds. "
        "It drives all the other steps.",
    ),
    CourseStep(
        name="2. Collect the information",
        result="Data",
        concepts="External sources, formal and informal, white information (*information blanche*)",
        application="The public stream of Bluesky and press RSS feeds, received continuously.",
    ),
    CourseStep(
        name="3. Group the information",
        result="Information",
        concepts="Curation, fight against information overload (*surcharge d'informations*)",
        application="Off-topic texts, duplicates and spam are removed, then the rest is sorted "
        "by brand, type of watch and type of source.",
    ),
    CourseStep(
        name="4. Analyse the information",
        result="Knowledge",
        concepts="Checking the sources, e-reputation, weak signals (*signaux faibles*), "
        "directed graph (*graphe orienté*)",
        application="Credibility marks, share of voice, tone, rising terms and reply network.",
    ),
    CourseStep(
        name="5. Share the information",
        result="Results",
        concepts="Electronic and paper forms, visualisation, distillation, chronology",
        application="These pages, the alerts to check and a summary brief as a PDF.",
    ),
    CourseStep(
        name="6. Store the information",
        result="A memory",
        concepts="Results useful for a future watch, iterative steps",
        application="Daily indicators archived, decisions kept, texts deleted when they expire.",
    ),
]


def list_course_steps() -> list[CourseStep]:
    """Return the six steps in the language of the user."""
    return ENGLISH_COURSE_STEPS if is_english() else FRENCH_COURSE_STEPS

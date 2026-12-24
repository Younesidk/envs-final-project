"""Page "Le cours dans l'application": where each course concept is applied.

This page needs no data, so it also works when the API is stopped.
Course: Chapter 1 §7 (law and ethics), Chapter 2 §3 (the six steps), Chapter 3
§1.1 (from *donnée* to *connaissance*) and the *trèfle fonctionnel* of the tools.
"""

from dataclasses import dataclass

import streamlit as st

from frontend.components.chart_block import PLOTLY_OPTIONS
from frontend.components.tool_clover_chart import tool_clover_chart


@dataclass(frozen=True)
class CourseStep:
    """One step of the process: what the course says, and what the app does."""

    name: str
    result: str  # what the content has become after this step
    concepts: str
    application: str


COURSE_STEPS = [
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


def show() -> None:
    """Draw the page."""
    st.title("Le cours dans l'application")
    _show_steps()
    _show_clover()
    _show_ethics()


def _show_steps() -> None:
    st.header("Les six étapes du processus de veille")
    st.table(
        {
            "Étape": [f"**{step.name}**" for step in COURSE_STEPS],
            "On obtient": [step.result for step in COURSE_STEPS],
            "Notions du cours": [step.concepts for step in COURSE_STEPS],
            "Dans l'application": [step.application for step in COURSE_STEPS],
        },
        hide_index=True,
    )
    st.write(
        "**Puis retour à l'étape 1.** Les alertes confirmées suggèrent de nouveaux mots-clés, "
        "les alertes rejetées font ignorer un terme. Le processus est un cycle, "
        "comme dans le modèle de Thiétart (1984), et non une ligne."
    )


def _show_clover() -> None:
    st.header("Le trèfle fonctionnel des outils de veille")
    st.write(
        "Chaque cercle est une fonction : collecte, analyse ou diffusion. Un outil placé dans "
        "une intersection remplit plusieurs fonctions. Cette application remplit les trois : "
        "c'est un **progiciel de veille**."
    )
    st.plotly_chart(
        tool_clover_chart(),
        config=PLOTLY_OPTIONS,
        alt="Trois cercles qui se recoupent : collecte, analyse et diffusion. "
        "Cette application est au centre.",
    )
    st.caption("D'après Duale (2010).")


def _show_ethics() -> None:
    st.header("Une veille légale et respectueuse")
    st.markdown(
        "- Uniquement des données publiques : c'est de l'information blanche, pas de "
        "l'espionnage.\n"
        "- Aucun profil de personne : chaque auteur est remplacé par un code (loi algérienne "
        "18-07 sur les données personnelles).\n"
        "- Des extraits courts, toujours avec un lien vers l'original.\n"
        "- Une publication supprimée par son auteur est aussi supprimée ici, si l'application "
        "fonctionne à ce moment-là. Sinon, elle disparaît à son expiration."
    )

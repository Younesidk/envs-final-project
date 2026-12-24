"""Page "Le cours dans l'application": where each course concept is applied.

This page needs no data, so it also works when the API is stopped.
Course: Chapter 1 §7 (law and ethics), Chapter 2 §3 (the six steps), Chapter 3
§1.1 (from *donnée* to *connaissance*) and the *trèfle fonctionnel* of the tools.
"""

import streamlit as st

from frontend.components.chart_block import PLOTLY_OPTIONS
from frontend.components.course_steps import list_course_steps
from frontend.components.language import say
from frontend.components.tool_clover_chart import tool_clover_chart


def show() -> None:
    """Draw the page."""
    st.title(say("Le cours dans l'application", "The course in the app"))
    _show_steps()
    _show_clover()
    _show_ethics()


def _show_steps() -> None:
    steps = list_course_steps()
    st.header(say("Les six étapes du processus de veille", "The six steps of the watch process"))
    st.table(
        {
            say("Étape", "Step"): [f"**{step.name}**" for step in steps],
            say("On obtient", "We get"): [step.result for step in steps],
            say("Notions du cours", "Course concepts"): [step.concepts for step in steps],
            say("Dans l'application", "In the app"): [step.application for step in steps],
        },
        hide_index=True,
    )
    st.write(
        say(
            "**Puis retour à l'étape 1.** Les alertes confirmées suggèrent de nouveaux "
            "mots-clés, les alertes rejetées font ignorer un terme. Le processus est un cycle, "
            "comme dans le modèle de Thiétart (1984), et non une ligne.",
            "**Then back to step 1.** Confirmed alerts suggest new keywords, rejected alerts "
            "make the app ignore a term. The process is a cycle, as in the model of Thiétart "
            "(1984), and not a line.",
        )
    )


def _show_clover() -> None:
    st.header(
        say(
            "Le trèfle fonctionnel des outils de veille",
            "The functional clover of watch tools",
        )
    )
    st.write(
        say(
            "Chaque cercle est une fonction : collecte, analyse ou diffusion. Un outil placé "
            "dans une intersection remplit plusieurs fonctions. Cette application remplit les "
            "trois : c'est un **progiciel de veille**.",
            "This is the *trèfle fonctionnel* of the course. Each circle is a function: "
            "collection, analysis or sharing. A tool placed in an overlap has several "
            "functions. This app has all three: it is a **full watch software** "
            "(*progiciel de veille*).",
        )
    )
    st.plotly_chart(
        tool_clover_chart(),
        config=PLOTLY_OPTIONS,
        alt=say(
            "Trois cercles qui se recoupent : collecte, analyse et diffusion. "
            "Cette application est au centre.",
            "Three overlapping circles: collection, analysis and sharing. "
            "This app is at the centre.",
        ),
    )
    st.caption(say("D'après Duale (2010).", "After Duale (2010)."))


def _show_ethics() -> None:
    st.header(say("Une veille légale et respectueuse", "A legal and respectful watch"))
    st.markdown(
        say(
            "- Uniquement des données publiques : c'est de l'information blanche, pas de "
            "l'espionnage.\n"
            "- Aucun profil de personne : chaque auteur est remplacé par un code (loi "
            "algérienne 18-07 sur les données personnelles).\n"
            "- Des extraits courts, toujours avec un lien vers l'original.\n"
            "- Une publication supprimée par son auteur est aussi supprimée ici, si "
            "l'application fonctionne à ce moment-là. Sinon, elle disparaît à son expiration.",
            "- Public data only: this is white information (*information blanche*), not "
            "spying.\n"
            "- No profile of any person: each author is replaced by a code (Algerian law "
            "18-07 on personal data).\n"
            "- Short extracts, always with a link to the original.\n"
            "- A publication deleted by its author is also deleted here, if the app is running "
            "at that moment. Otherwise, it disappears when it expires.",
        )
    )

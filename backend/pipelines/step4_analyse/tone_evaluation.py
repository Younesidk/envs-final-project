"""Measure how often the tone model is right, with posts labelled by the team.

Pipeline: a side tool of step 4, used by hand and never by the application.
Course concept: "respecter le sens de l'information" (Chapter 2, §3.1.4). We must
not trust a machine without checking it.

How to use it:

1. `python -m backend.pipelines.step4_analyse.tone_evaluation export`
   writes about 100 posts to `data/tone_sample.csv`.
2. A human opens the file in Excel and fills the column `human_tone` with
   positif, neutre or négatif. Saving as CSV is enough.
3. `python -m backend.pipelines.step4_analyse.tone_evaluation score`
   compares these labels with the answers of the model.

Labels are never invented: a post without a human label is not counted.
"""

import argparse
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.core.database import get_session_factory
from backend.core.settings import PROJECT_FOLDER
from backend.models import Item
from backend.pipelines.step4_analyse.tone_model import TONE_LABELS
from backend.pipelines.step4_analyse.tone_sample import export_sample, read_labelled_sample

SAMPLE_PATH = PROJECT_FOLDER / "data" / "tone_sample.csv"

# What a human may type, in French or in English, with or without the accent.
LABEL_BY_HUMAN_WORD = {
    "positif": "positive",
    "positive": "positive",
    "neutre": "neutral",
    "neutral": "neutral",
    "négatif": "negative",
    "negatif": "negative",
    "negative": "negative",
}
FRENCH_NAMES = {"positive": "positif", "neutral": "neutre", "negative": "négatif"}


@dataclass
class Score:
    """The comparison between the human labels and the model."""

    # {(human label, model label): number of posts}
    pairs: Counter[tuple[str, str]] = field(default_factory=Counter)
    row_count: int = 0
    unlabelled_count: int = 0
    # Labels we could not understand, shown so that a typo can be corrected.
    unknown_labels: list[str] = field(default_factory=list)
    # Posts deleted from the database since the export.
    missing_count: int = 0

    @property
    def compared_count(self) -> int:
        """Number of posts that have both a human label and a model answer."""
        return self.pairs.total()

    @property
    def right_count(self) -> int:
        """Number of posts on which the human and the model agree."""
        return sum(self.pairs[label, label] for label in TONE_LABELS)


def score_sample(session: Session, path: Path) -> Score:
    """Compare the labels written in the file with the tones in the database."""
    rows = read_labelled_sample(path)
    item_ids = [int(row["id"]) for row in rows]
    query = select(Item.id, Item.tone).where(Item.id.in_(item_ids), Item.tone.is_not(None))
    model_tones = {item_id: tone for item_id, tone in session.execute(query)}

    score = Score(row_count=len(rows))
    for row in rows:
        human_word = (row["human_tone"] or "").strip().lower()
        if not human_word:
            score.unlabelled_count += 1
            continue
        if human_word not in LABEL_BY_HUMAN_WORD:
            score.unknown_labels.append(human_word)
            continue
        model_tone = model_tones.get(int(row["id"]))
        if model_tone is None:
            score.missing_count += 1
            continue
        score.pairs[LABEL_BY_HUMAN_WORD[human_word], model_tone] += 1
    return score


def write_report(score: Score) -> str:
    """Return the result as a short text in French, for the terminal."""
    labelled_count = score.row_count - score.unlabelled_count
    lines = [f"Publications étiquetées à la main : {labelled_count} sur {score.row_count}"]
    if score.unknown_labels:
        lines.append(f"Étiquettes non comprises, ignorées : {', '.join(score.unknown_labels)}")
    if score.missing_count:
        lines.append(f"Publications absentes de la base, ignorées : {score.missing_count}")
    if score.compared_count == 0:
        lines.append("Aucune comparaison possible : remplissez la colonne human_tone.")
        return "\n".join(lines)

    percent = 100 * score.right_count / score.compared_count
    lines += [
        f"Accord entre l'humain et le modèle : {score.right_count} sur "
        f"{score.compared_count}, soit {percent:.0f} %",
        "",
        "Lignes : avis humain. Colonnes : réponse du modèle.",
        *_write_confusion_table(score),
        "",
        "Attention : l'échantillon contient autant de chaque ton que possible. Ce",
        "pourcentage n'est donc pas exactement celui de toutes les publications.",
    ]
    return "\n".join(lines)


def _write_confusion_table(score: Score) -> list[str]:
    """Return the lines of a table that shows which tones are confused."""
    names = [FRENCH_NAMES[label] for label in TONE_LABELS]
    lines = [" " * 10 + "".join(f"{name:>10}" for name in names)]
    for human_label in TONE_LABELS:
        numbers = [score.pairs[human_label, model_label] for model_label in TONE_LABELS]
        cells = "".join(f"{number:>10}" for number in numbers)
        lines.append(f"{FRENCH_NAMES[human_label]:<10}{cells}")
    return lines


def main() -> None:
    """Run the command typed in the terminal: `export` or `score`."""
    parser = argparse.ArgumentParser(description="Compare le modèle de ton avec un avis humain.")
    parser.add_argument("command", choices=["export", "score"])
    command = parser.parse_args().command

    with get_session_factory()() as session:
        try:
            answer = _export(session) if command == "export" else _score(session)
        except (FileExistsError, FileNotFoundError, ValueError) as error:
            # A mistake of the user deserves a sentence, not a technical error.
            raise SystemExit(f"Impossible : {error}") from error
    print(answer)


def _export(session: Session) -> str:
    """Write the sample file, and say what to do next."""
    count = export_sample(session, SAMPLE_PATH)
    if count == 0:
        return "Aucune publication analysée pour le moment : lancez d'abord l'étape 4."
    return (
        f"{count} publications écrites dans {SAMPLE_PATH}\n"
        "Remplissez la colonne human_tone : positif, neutre ou négatif."
    )


def _score(session: Session) -> str:
    """Read the labelled file, and return the report."""
    return write_report(score_sample(session, SAMPLE_PATH))


if __name__ == "__main__":
    main()

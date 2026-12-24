"""Write and read the file of posts that the team labels by hand.

Pipeline: a side tool of step 4, used by `tone_evaluation.py`, which explains the
whole procedure.

The file does NOT contain the model's answers. Someone who sees "négatif" next
to a text tends to agree with it, and the result would look better than it is.

The file contains real posts: keep it on your computer, never publish it.
"""

import csv
import random
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models import Item
from backend.pipelines.step4_analyse.tone_model import TONE_LABELS
from backend.pipelines.step4_analyse.words import join_title_and_text

SAMPLE_SIZE = 100
COLUMNS = ["id", "text", "human_tone"]

# Excel in French expects semicolons, because the comma is its decimal mark.
SEPARATOR = ";"


def export_sample(session: Session, path: Path) -> int:
    """Write the posts to label by hand. Return how many were written.

    An existing file is never replaced: it may hold an hour of human work. Nothing
    is written when no item has been analysed yet.
    """
    if path.exists():
        raise FileExistsError(f"{path} existe déjà. Renommez-le ou supprimez-le d'abord.")

    item_ids = _choose_balanced_sample(session)
    if not item_ids:
        return 0

    query = select(Item.id, Item.title, Item.text).where(Item.id.in_(item_ids))
    rows = list(session.execute(query))
    # Mixed order, so that nothing reveals which tone the model gave.
    random.shuffle(rows)

    path.parent.mkdir(parents=True, exist_ok=True)
    # "utf-8-sig" adds an invisible mark that tells Excel how to read the accents.
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file, delimiter=SEPARATOR)
        writer.writerow(COLUMNS)
        for item_id, title, text in rows:
            writer.writerow([item_id, make_safe_for_excel(join_title_and_text(title, text)), ""])
    return len(rows)


def _choose_balanced_sample(session: Session) -> list[int]:
    """Choose item ids at random, with as many of each tone as possible.

    Without this balance, a rare tone would have two or three examples, too few to
    say whether the model recognises it. When a tone is too rare, the free places
    are given to the other tones.
    """
    ids_by_tone: dict[str, list[int]] = {label: [] for label in TONE_LABELS}
    for item_id, tone in session.execute(select(Item.id, Item.tone).where(Item.tone.is_not(None))):
        ids_by_tone[tone].append(item_id)

    chosen_ids: list[int] = []
    # Rarest tone first: we then know how many places are left for the others.
    groups = sorted(ids_by_tone.values(), key=len)
    for position, item_ids in enumerate(groups):
        groups_left = len(groups) - position
        places = (SAMPLE_SIZE - len(chosen_ids)) // groups_left
        chosen_ids += random.sample(item_ids, min(places, len(item_ids)))
    return chosen_ids


def make_safe_for_excel(text: str) -> str:
    """Return the text on one line, and stop Excel from reading it as a formula.

    Excel believes that a cell starting with "=", "+", "-" or "@" is a formula. A
    post often starts with "@name", so we put an apostrophe before it.
    """
    one_line = " ".join(text.split())
    if one_line.startswith(("=", "+", "-", "@")):
        return f"'{one_line}"
    return one_line


def read_labelled_sample(path: Path) -> list[dict[str, str]]:
    """Read the file, even after Excel has saved it in its own way."""
    content = path.read_bytes()
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        # Excel's plain "CSV" choice uses the old Windows encoding.
        text = content.decode("cp1252")

    lines = text.splitlines()
    # Excel in English writes commas. The first line shows which mark was used.
    separator = SEPARATOR if lines and SEPARATOR in lines[0] else ","
    rows = list(csv.DictReader(lines, delimiter=separator))
    if rows and not set(COLUMNS) <= rows[0].keys():
        raise ValueError(f"{path} doit contenir les colonnes : {', '.join(COLUMNS)}.")
    return rows

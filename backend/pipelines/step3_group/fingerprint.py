"""Give a text a short fingerprint, to recognise its copies.

Pipeline: step 3, *regrouper*. Comparing 64 characters is much faster than
comparing whole texts, and the database can index them.
"""

import hashlib

from backend.pipelines.step3_group.text_cleaning import join_title_and_text, simplify


def compute_fingerprint(title: str | None, text: str) -> str:
    """Return the 64-character fingerprint (SHA-256) of a title and a text.

    Capital letters, accents and extra spaces are ignored: "Bonjour  à tous" and
    "bonjour a tous" have the same fingerprint. Any other difference changes it.
    """
    words = simplify(join_title_and_text(title, text)).split()
    normalised_text = " ".join(words)
    return hashlib.sha256(normalised_text.encode("utf-8")).hexdigest()

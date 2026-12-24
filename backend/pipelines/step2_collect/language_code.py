"""Bring the language codes of all sources to the same two-letter form.

Used by step 2, for posts and for articles. One source writes "fr", another one
"fr-FR": later steps must not count them as two languages.
"""

CODE_LENGTH = 2


def shorten_language_code(code: str | None) -> str | None:
    """Return the two-letter language, or None when there is none.

    Examples: "fr-FR" gives "fr", "EN" gives "en". "fil" (Filipino) gives None:
    cutting it to "fi" would wrongly turn it into Finnish.
    """
    if not code:
        return None

    language = code.strip().replace("_", "-").split("-")[0].lower()
    return language if len(language) == CODE_LENGTH else None

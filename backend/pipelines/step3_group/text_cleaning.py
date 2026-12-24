"""Prepare a text so that words can be searched in it safely.

Pipeline: step 3, used by the brand matching, the watch types, the noise filter
and the fingerprint.

Two problems are solved here:
1. The same word is written in many ways: "Modèle", "MODELE", "modèle".
2. Some letters look like a word but are not one: the "claude" of the address
   `example.com/claude`, or the "ai" of the French "j'ai" (I have).
"""

import re
import unicodedata

# Put in the place of what we remove. The comma prevents the words on each side
# from forming an expression that the author never wrote.
SEPARATOR = " , "

# Written for simplified text, so without capital letters.
LINK_OR_HANDLE = re.compile(
    r"""
      https?://\S+                                   # https://example.com/claude
    | (?<!\w)www\.\S+                                # www.example.com
    | (?<![\w.+-])[\w.+-]*(?:@[\w.-]+)+              # @claude.bsky.social, claude@example.com
    | (?<![\w.-])[\w-]+(?:\.[\w-]+)*\.[a-z]{2,}/\S*  # example.com/claude (shortened link)
    """,
    re.VERBOSE,
)

# In French, "ai" is the verb "avoir" with "je". It has nothing to do with
# artificial intelligence, and it is in almost every personal post.
# Small words can stand in between: "je ne l'ai pas", "j'en ai", "je les ai".
FRENCH_VERB_AI = re.compile(
    r"""
      (?<!\w) j (?: e\s+ | \s*'\s* | \s+ )                          # je, j' or j
        (?: (?:ne|me|te|le|la|les|lui|leur|nous|vous|en|y) \s+      # small words
          | [nmtl] \s* ' \s* )*                                     # n', m', t', l'
        ai (?!\w)
    | (?<!\w) [nt] \s* ' \s* ai (?!\w)                              # n'ai, t'ai
    | (?<!\w) ai-je (?!\w)                                          # ai-je
    """,
    re.VERBOSE,
)

# Phones write a curly apostrophe, keyboards a straight one.
STRAIGHT_APOSTROPHES = str.maketrans({"’": "'", "‘": "'", "ʼ": "'", "`": "'", "´": "'"})


def prepare_for_search(title: str | None, text: str) -> str:
    """Return the title and the text in one string, ready for a word search.

    Example: "J'ai lu https://a.fr/claude sur le Modèle" gives
    " , lu , sur le modele".
    """
    return remove_misleading_parts(simplify(join_title_and_text(title, text)))


def join_title_and_text(title: str | None, text: str) -> str:
    """Put the title in front of the text, when there is a title."""
    if not title:
        return text
    return title + SEPARATOR + text


def simplify(text: str) -> str:
    """Remove the capital letters and the accents: "Modèle" gives "modele"."""
    # Shortcut: a text with only basic characters has no accent to remove.
    if text.isascii():
        return text.lower().translate(STRAIGHT_APOSTROPHES)

    # Replaced first, because the next line would split some of them.
    text = text.translate(STRAIGHT_APOSTROPHES)
    # NFKD separates a letter from its accent: "è" becomes "e" + "`". It also
    # turns the decorative letters of social networks into normal ones.
    separated = unicodedata.normalize("NFKD", text)
    without_accents = "".join(
        character for character in separated if not unicodedata.combining(character)
    )
    return without_accents.casefold()


def remove_misleading_parts(simplified_text: str) -> str:
    """Remove links, e-mail addresses, @handles and the French verb "ai"."""
    without_links = remove_links_and_handles(simplified_text)
    return FRENCH_VERB_AI.sub(SEPARATOR, without_links)


def remove_links_and_handles(simplified_text: str) -> str:
    """Remove addresses: their words were chosen by a site, not by the author."""
    return LINK_OR_HANDLE.sub(SEPARATOR, simplified_text)

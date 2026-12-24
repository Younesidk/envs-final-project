"""Replace the authors by codes before a recording is saved.

Used only by the recording of step 2. The live collection does not need it: the
queue forgets its messages after a while, and step 3 does the replacement before
anything is stored. A recording is a file that stays, so it must be done here.

How it works: a *keyed hash* mixes the identifier with a secret and gives a code.
- The same author always gets the same code, so we can still see who answers whom.
- Nobody can go back from the code to the author without the secret. The secret is
  random, new for every recording, and never saved.

Limit, to be honest: the link to the original post (`url` and `external_id`) is
kept, because a veille must cite its sources, and a Bluesky link contains the
author's public identifier. So the file no longer *lists* people, but someone who
follows a link still finds the author. This is pseudonymisation, not anonymity.
"""

import hashlib
import hmac
import secrets

from backend.core.messages import RawItem

SECRET_LENGTH_IN_BYTES = 32


class AuthorCoder:
    """Gives a code to each author. Every `AuthorCoder` has its own secret."""

    def __init__(self) -> None:
        """Draw a random secret. It lives in memory and disappears with this object."""
        self._secret = secrets.token_bytes(SECRET_LENGTH_IN_BYTES)

    def hide_authors(self, item: RawItem) -> RawItem:
        """Return a copy of the item in which the authors are codes."""
        return item.model_copy(
            update={
                "author_id": self._compute_code(item.author_id),
                "reply_to_author_id": self._compute_code(item.reply_to_author_id),
            }
        )

    def _compute_code(self, author_id: str | None) -> str | None:
        """Return the code of an author, or None if there is no author."""
        if author_id is None:
            return None
        return hmac.new(self._secret, author_id.encode("utf-8"), hashlib.sha256).hexdigest()

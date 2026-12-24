"""Replace the authors by codes, before anything is stored.

Pipeline: step 3, *regrouper*. See "Privacy choices" in docs/ARCHITECTURE.md.

A *keyed hash* (HMAC) mixes the identifier with a secret:
- the same author always gets the same code, so step 4 can still draw who answers
  whom;
- without the secret, nobody can test a list of known authors to find who is
  behind a code. A simple hash would not prevent that.
"""

import hashlib
import hmac

# 16 of the 64 characters are enough to make two equal codes very unlikely.
CODE_LENGTH = 16


class AuthorCoder:
    """Gives a stable code to each author."""

    def __init__(self, secret: str) -> None:
        """Keep the secret. Changing it later gives new codes to everyone."""
        self._secret = secret.encode("utf-8")

    def code_for(self, author_id: str | None) -> str | None:
        """Return the code of an author, or None when the author is unknown."""
        if not author_id:
            return None
        full_code = hmac.new(self._secret, author_id.encode("utf-8"), hashlib.sha256).hexdigest()
        return full_code[:CODE_LENGTH]

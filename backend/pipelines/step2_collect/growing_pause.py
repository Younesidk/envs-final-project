"""Decide how long to wait before trying a failing source again.

Used by step 2. A short network cut is over in a second, so the first pause is
short. If the source is really down, asking every second would be useless and
impolite, so each new pause is twice as long as the one before, up to a limit.
"""


class GrowingPause:
    """Gives pauses such as 1, 2, 4, 8... seconds, up to a maximum."""

    def __init__(self, first_seconds: int = 1, maximum_seconds: int = 60) -> None:
        """Choose the first pause and the longest one."""
        self._first_seconds = first_seconds
        self._maximum_seconds = maximum_seconds
        self._upcoming_seconds = first_seconds

    def next_seconds(self) -> int:
        """Return how long to wait now. The following answer will be longer."""
        seconds = self._upcoming_seconds
        self._upcoming_seconds = min(seconds * 2, self._maximum_seconds)
        return seconds

    def reset(self) -> None:
        """Go back to the first short pause. Call it when the source works again."""
        self._upcoming_seconds = self._first_seconds

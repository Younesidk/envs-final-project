"""What we expect from any tone model, whatever its technology.

Pipeline: step 4, *analyser les informations*. Course concept: *e-réputation*
(Chapter 3, §2), knowing whether people speak well or badly of a brand.

The rest of the step depends on this small contract, not on a real model. That is
why the tests can use a fake model and run without downloading anything.
"""

from dataclasses import dataclass
from typing import Literal, Protocol, get_args

ToneLabel = Literal["positive", "neutral", "negative"]
# The same three labels as a list, to loop over them.
TONE_LABELS: tuple[ToneLabel, ...] = get_args(ToneLabel)


@dataclass(frozen=True)
class Tone:
    """The tone of one text, as estimated by a model."""

    label: ToneLabel
    # From 0 to 1: how sure the model is of its own answer. It is NOT the chance
    # that the answer is right. `tone_evaluation.py` measures that.
    confidence: float


class ToneModel(Protocol):
    """What every tone model can do."""

    def measure(self, texts: list[str]) -> list[Tone]:
        """Return one tone per text, in the same order."""
        ...

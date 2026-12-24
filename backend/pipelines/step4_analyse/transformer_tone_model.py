"""The real tone model: a neural network that reads many languages.

Pipeline: step 4, *analyser les informations*. Course concept: *e-réputation*
(Chapter 3, §2).

We use `cardiffnlp/twitter-xlm-roberta-base-sentiment`, trained on tweets in eight
languages, French, English and Arabic among them. Short informal posts are
exactly what we collect. It runs on a normal processor: no graphics card, no
paid service, and no text leaves the computer.

Its limits: irony is often misread, and a factual article about bad news may be
marked "negative" although its author gives no opinion.

The two heavy libraries (torch and transformers) are optional. They are loaded
only when the model is created, so the rest of the app works without them.
"""

import os
import re

from backend.pipelines.step4_analyse.tone_model import Tone

MODEL_NAME = "cardiffnlp/twitter-xlm-roberta-base-sentiment"

# The network reads pieces of words called tokens. A post of 300 characters has
# about 100 of them. For an article, the title and first paragraphs are enough.
MAXIMUM_TOKENS = 256

# How many texts the network reads together. We tried 8, 16, 32 and 64: on a normal
# processor the speed hardly changes, and small groups use less memory.
TEXTS_READ_TOGETHER = 16

MISSING_LIBRARIES_MESSAGE = (
    "The tone model needs torch and transformers, which are not installed. "
    "Install them with: uv sync --extra tone"
)


class TransformerToneModel:
    """Measures the tone with the Hugging Face model named above.

    Creating it takes a few seconds, so create it once and keep it. The very
    first time, about 1.1 GB is downloaded, then kept on the computer.
    """

    def __init__(self) -> None:
        """Load the model. Stop with a clear message if a library is missing."""
        # This model exists only in an older file format. Without this line, the
        # library asks the Hugging Face website to convert it at each start.
        os.environ.setdefault("DISABLE_SAFETENSORS_CONVERSION", "true")
        try:
            import torch
            from transformers import AutoModelForSequenceClassification, AutoTokenizer
        except ImportError as error:
            raise RuntimeError(MISSING_LIBRARIES_MESSAGE) from error

        self._torch = torch
        self._tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
        self._network = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME)
        # We only use the network, we do not train it.
        self._network.eval()

    def measure(self, texts: list[str]) -> list[Tone]:
        """Return one tone per text, in the same order."""
        # Texts read together are padded to the length of the longest one. Reading
        # texts of similar length together avoids wasting time on that padding.
        positions = sorted(range(len(texts)), key=lambda position: len(texts[position]))

        tone_by_position: dict[int, Tone] = {}
        for start in range(0, len(positions), TEXTS_READ_TOGETHER):
            group = positions[start : start + TEXTS_READ_TOGETHER]
            tones = self._read_together([texts[position] for position in group])
            tone_by_position.update(zip(group, tones, strict=True))
        return [tone_by_position[position] for position in range(len(texts))]

    def _read_together(self, texts: list[str]) -> list[Tone]:
        """Give one small group of texts to the network."""
        tokens = self._tokenizer(
            [prepare_text(text) for text in texts],
            padding=True,
            truncation=True,
            max_length=MAXIMUM_TOKENS,
            return_tensors="pt",
        )
        # inference_mode: do not remember the calculations, which only training needs.
        with self._torch.inference_mode():
            scores = self._network(**tokens).logits
        # Softmax turns the raw scores into three shares whose sum is 1.
        shares = self._torch.softmax(scores, dim=-1)
        best_shares, best_numbers = shares.max(dim=-1)

        # The model's own settings say which label each number stands for.
        label_names = self._network.config.id2label
        return [
            Tone(label=label_names[number].lower(), confidence=share)
            for number, share in zip(best_numbers.tolist(), best_shares.tolist(), strict=True)
        ]


def prepare_text(text: str) -> str:
    """Replace names and links as the authors of the model did for its training.

    Example: "@paul.bsky.social regarde https://t.co/x" becomes "@user regarde http".
    """
    without_names = re.sub(r"(?<!\S)@\S+", "@user", text)
    return re.sub(r"(?<!\S)http\S+", "http", without_names)

"""Read the watch sheet (`config/watch_sheet.yaml`) and check that it is valid.

Pipeline: step 1, *définir les besoins* (Chapter 2, §3.1.1). Every later step
receives the `WatchSheet` object built here.

If someone makes a mistake in the YAML file, the program stops at once with a
message that names the wrong entry. That is better than a silent error later.
"""

from pathlib import Path
from typing import Self

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

from backend.models import Item, ItemBrand


class SheetSection(BaseModel):
    """Common parent of all sections. It refuses unknown names, to catch typos."""

    model_config = ConfigDict(extra="forbid")


class Constraints(SheetSection):
    """The limits of the research plan."""

    budget: str
    scope: str


class EnglishTexts(SheetSection):
    """The texts of the research plan, for a reader who chose English in the app."""

    title: str
    decision_maker: str
    question: str
    budget: str
    scope: str


class Brand(SheetSection):
    """One brand to follow, and the words that reveal it."""

    name: str
    keywords: list[str]
    # Words with another meaning. They count only next to a context word.
    ambiguous_keywords: list[str] = []


class SocialSource(SheetSection):
    """The social network we listen to: an *informal* source."""

    name: str
    url: str
    reliability: int = Field(ge=1, le=5)
    reputation: int = Field(ge=1, le=5)


class PressFeed(SocialSource):
    """One press feed (RSS): a *formal* source. Same fields as a social source."""


class NoiseRules(SheetSection):
    """What step 3 considers to be noise."""

    minimum_characters: int
    maximum_hashtags: int


class AlertRules(SheetSection):
    """When step 4 raises an alert."""

    recent_minutes: int = Field(gt=0)
    usual_minutes: int = Field(gt=0)
    minimum_mentions: int = Field(gt=0)
    rising_ratio: float = Field(gt=1)
    negative_share_percent: int = Field(ge=1, le=100)


class StorageRules(SheetSection):
    """How long step 6 keeps the raw texts."""

    keep_items_days: int = Field(gt=0)


class WatchSheet(SheetSection):
    """The whole research plan, ready to be used by the other steps."""

    title: str
    decision_maker: str
    question: str
    constraints: Constraints
    # Optional: without it, an English reader sees the French texts.
    english: EnglishTexts | None = None
    brands: list[Brand] = Field(min_length=1)
    context_words: list[str]
    watch_types: dict[str, list[str]]
    default_watch_type: str
    social_source: SocialSource
    press_feeds: list[PressFeed]
    noise: NoiseRules
    alerts: AlertRules
    storage: StorageRules

    @model_validator(mode="after")
    def check_default_watch_type(self) -> Self:
        """Make sure that the default type is one of the declared types."""
        if self.default_watch_type not in self.watch_types:
            raise ValueError(
                f"default_watch_type '{self.default_watch_type}' is not listed in watch_types."
            )
        return self

    @model_validator(mode="after")
    def check_names_fit_in_the_database(self) -> Self:
        """Refuse a name that is longer than its column.

        PostgreSQL would refuse every item that carries it, and step 3 would stop.
        """
        source_names = [source.name for source in [self.social_source, *self.press_feeds]]
        # The limits come from the tables themselves, so the two can never disagree.
        _refuse_long_names([brand.name for brand in self.brands], ItemBrand.brand.type.length)
        _refuse_long_names(list(self.watch_types), Item.watch_type.type.length)
        _refuse_long_names(source_names, Item.source_name.type.length)
        return self


def load_watch_sheet(path: Path) -> WatchSheet:
    """Read the YAML file and return the checked watch sheet."""
    content = yaml.safe_load(path.read_text(encoding="utf-8"))
    return WatchSheet.model_validate(content)


def _refuse_long_names(names: list[str], maximum_length: int) -> None:
    for name in names:
        if len(name) > maximum_length:
            raise ValueError(f"The name '{name}' is longer than {maximum_length} characters.")

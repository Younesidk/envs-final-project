"""JSON shapes for step 1, *définir les besoins*."""

from pydantic import BaseModel


class SourceView(BaseModel):
    """One source of the watch sheet."""

    name: str
    source_type: str  # "formal" or "informal"
    reliability: int
    reputation: int


class WatchSheetView(BaseModel):
    """What the user needs to see of the research plan."""

    title: str
    decision_maker: str
    question: str
    budget: str
    scope: str
    brands: list[str]
    watch_types: list[str]
    sources: list[SourceView]

"""`GET /watch-sheet`: the research plan of step 1, as shown on screen."""

from fastapi import APIRouter

from backend.controllers.dependencies import CurrentWatchSheet
from backend.pipelines.step1_define_needs import WatchSheet
from backend.schemas.watch_sheet import EnglishTextsView, SourceView, WatchSheetView

router = APIRouter(tags=["Étape 1 : définir les besoins"])


@router.get("/watch-sheet")
def read_watch_sheet(sheet: CurrentWatchSheet) -> WatchSheetView:
    """Return who asks, what they ask, and where we look."""
    return WatchSheetView(
        title=sheet.title,
        decision_maker=sheet.decision_maker,
        question=sheet.question,
        budget=sheet.constraints.budget,
        scope=sheet.constraints.scope,
        english=_read_english_texts(sheet),
        brands=[brand.name for brand in sheet.brands],
        watch_types=list(sheet.watch_types),
        sources=_list_sources(sheet),
    )


def _read_english_texts(sheet: WatchSheet) -> EnglishTextsView | None:
    if sheet.english is None:
        return None
    return EnglishTextsView(**sheet.english.model_dump())


def _list_sources(sheet: WatchSheet) -> list[SourceView]:
    """Return the social network (informal) followed by the press feeds (formal)."""
    social_network = SourceView(
        name=sheet.social_source.name,
        source_type="informal",
        reliability=sheet.social_source.reliability,
        reputation=sheet.social_source.reputation,
    )
    press = [
        SourceView(
            name=feed.name,
            source_type="formal",
            reliability=feed.reliability,
            reputation=feed.reputation,
        )
        for feed in sheet.press_feeds
    ]
    return [social_network, *press]

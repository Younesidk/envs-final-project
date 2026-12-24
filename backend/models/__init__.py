"""Models (the M of MVC): one class per database table."""

from backend.models.alert import Alert
from backend.models.base import Base
from backend.models.brief import Brief
from backend.models.daily_indicator import DailyIndicator
from backend.models.ignored_term import IgnoredTerm
from backend.models.item import Item, ItemBrand
from backend.models.term_trend import TermTrend

__all__ = [
    "Alert",
    "Base",
    "Brief",
    "DailyIndicator",
    "IgnoredTerm",
    "Item",
    "ItemBrand",
    "TermTrend",
]

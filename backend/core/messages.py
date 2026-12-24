"""The messages that travel through the queue, from step 2 to step 3.

Step 2 (collecter) creates them and step 3 (regrouper) reads them. This file is
the agreement between the two steps, which never import each other.

Course concept: at this point the content is still a *donnée*, raw and without
context (Chapter 3, §1.1).
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel

# Names of the two waiting lines in Kafka.
RAW_ITEMS_TOPIC = "raw-items"
DELETED_ITEMS_TOPIC = "deleted-items"

# Course: "informations formelles / informelles" (Chapter 3, §1.4).
SourceType = Literal["formal", "informal"]


class RawItem(BaseModel):
    """One post or one press article, exactly as it was collected."""

    # Unique name given by the source: an `at://` address, or an article link.
    external_id: str
    source_type: SourceType
    source_name: str
    url: str
    # Articles have a title. Social posts do not.
    title: str | None = None
    text: str
    # Two letters such as "fr". None when the source does not say.
    language: str | None = None
    published_at: datetime
    # Real identifiers. Step 3 replaces them with codes before anything is stored.
    author_id: str | None = None
    reply_to_author_id: str | None = None


class DeletedItem(BaseModel):
    """Says that an author deleted a post, so we must delete our copy too."""

    external_id: str

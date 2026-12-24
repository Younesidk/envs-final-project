"""Turn the JSON texts of the queue into Python objects, and refuse the bad ones.

Pipeline: step 3, first thing done with a batch.

One bad message must never block the others. If the database refused it, its whole
batch would be tried again forever. So we check here, before touching the database,
everything that it could refuse.
"""

import logging

from pydantic import BaseModel, ValidationError

from backend.core.message_queue import QueuedMessage
from backend.core.messages import DELETED_ITEMS_TOPIC, RAW_ITEMS_TOPIC, DeletedItem, RawItem
from backend.models import Item

logger = logging.getLogger(__name__)

# PostgreSQL cannot store this invisible character, which some robots send.
NULL_CHARACTER = "\x00"


def read_messages(messages: list[QueuedMessage]) -> tuple[list[RawItem], list[str]]:
    """Return the collected items, and the `external_id` of the deleted ones.

    Malformed messages are logged and skipped.
    """
    raw_items: list[RawItem] = []
    deleted_ids: list[str] = []

    for message in messages:
        try:
            if message.topic == RAW_ITEMS_TOPIC:
                raw_items.append(_read_raw_item(message.json_text))
            elif message.topic == DELETED_ITEMS_TOPIC:
                deleted_ids.append(_read_deleted_id(message.json_text))
            else:
                logger.warning("Message skipped: unknown topic %s.", message.topic)
        except ValidationError as error:
            # The error text would quote the post, so we only name the bad fields.
            bad_fields = [str(detail["loc"]) for detail in error.errors()]
            logger.warning("Malformed message skipped. Bad fields: %s", ", ".join(bad_fields))
        except UnstorableMessageError as error:
            logger.warning("Message skipped: %s.", error)

    return raw_items, deleted_ids


class UnstorableMessageError(Exception):
    """The message is readable, but the database would refuse it."""


def _read_raw_item(json_text: str) -> RawItem:
    """Read one item and check that it fits in the `items` table."""
    raw_item = RawItem.model_validate_json(json_text)
    _refuse_null_characters(raw_item)

    if raw_item.published_at.utcoffset() is None:
        raise UnstorableMessageError("published_at has no time zone")

    # The limits come from the table itself, so the two can never disagree.
    _refuse_if_too_long("external_id", raw_item.external_id, Item.external_id.type.length)
    _refuse_if_too_long("url", raw_item.url, Item.url.type.length)
    _refuse_if_too_long("source_name", raw_item.source_name, Item.source_name.type.length)
    _refuse_if_too_long("language", raw_item.language, Item.language.type.length)
    return raw_item


def _read_deleted_id(json_text: str) -> str:
    """Read one deletion and return the identifier of the deleted item."""
    deleted_item = DeletedItem.model_validate_json(json_text)
    _refuse_null_characters(deleted_item)
    return deleted_item.external_id


def _refuse_null_characters(message: BaseModel) -> None:
    """Raise an error if one of the texts contains the null character."""
    for field_name, value in message:
        if isinstance(value, str) and NULL_CHARACTER in value:
            raise UnstorableMessageError(f"{field_name} contains a null character")


def _refuse_if_too_long(field_name: str, value: str | None, maximum_length: int) -> None:
    """Raise an error if a text is longer than its database column."""
    if value is not None and len(value) > maximum_length:
        raise UnstorableMessageError(f"{field_name} is longer than {maximum_length} characters")

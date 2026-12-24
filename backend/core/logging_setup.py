"""One log format for the whole backend, so that every step reads the same way."""

import logging


def set_up_logging() -> None:
    """Print log lines such as `14:05:10 INFO  backend.pipelines...: message`."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)-7s %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )
    # These libraries describe every small thing they do (web requests, letters put
    # in a PDF), which would hide our own messages.
    for talkative_library in ["httpx", "fontTools"]:
        logging.getLogger(talkative_library).setLevel(logging.WARNING)

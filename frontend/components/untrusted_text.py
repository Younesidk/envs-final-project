"""Shows text written by strangers, without letting it act on the page.

A post can contain Markdown or HTML: a fake link, an image that tracks the reader,
a huge title. Here every character is displayed as it was typed.
"""

from html import escape

import streamlit as st

SAFE_LINK_STARTS = ("https://", "http://")


def show_untrusted_title(title: str) -> None:
    """Show the title of a publication in bold."""
    st.html(f"<strong>{escape(title)}</strong>")


def show_untrusted_list(lines: list[str]) -> None:
    """Show lines of text as a bullet list."""
    bullets = "".join(f"<li>{escape(line)}</li>" for line in lines)
    st.html(f"<ul>{bullets}</ul>")


def is_safe_link(url: str) -> bool:
    """Accept web addresses only. A `javascript:` link could run code when clicked."""
    return url.lower().startswith(SAFE_LINK_STARTS)

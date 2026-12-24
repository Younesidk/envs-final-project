"""Tests of step 2 for the press: reading a feed, cleaning HTML, visiting feeds."""

from datetime import UTC, datetime
from threading import Event

import pytest

from backend.core.message_queue import InMemoryQueue
from backend.pipelines.step2_collect import press_collector
from backend.pipelines.step2_collect.html_cleaning import remove_html
from backend.pipelines.step2_collect.press_collector import PressCollector
from backend.pipelines.step2_collect.press_feed_reader import parse_feed, remove_signature

COLLECTED_AT = datetime(2026, 12, 24, 18, tzinfo=UTC)

FEED = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel>
  <title>Journal</title>
  <language>fr-FR</language>
  <item>
    <title>L'IA &amp; nous</title>
    <link>https://journal.example/ia</link>
    <description><![CDATA[<p>Un <b>résumé</b>.</p><p>Et la suite.</p>]]></description>
    <pubDate>Thu, 24 Dec 2026 11:30:00 +0100</pubDate>
  </item>
  <item>
    <title>Sans date</title>
    <link>https://journal.example/sans-date</link>
  </item>
  <item>
    <title>Daté de demain</title>
    <link>https://journal.example/demain</link>
    <pubDate>Fri, 25 Dec 2026 11:30:00 +0100</pubDate>
  </item>
  <item><title>Sans lien</title></item>
</channel></rss>""".encode()


def read_example_feed():
    return parse_feed(FEED, "Journal", COLLECTED_AT)


def test_an_article_becomes_a_formal_raw_item():
    article = read_example_feed()[0]
    assert article.external_id == article.url == "https://journal.example/ia"
    assert (article.source_type, article.source_name) == ("formal", "Journal")
    assert article.title == "L'IA & nous"
    assert article.text == "Un résumé. Et la suite."
    assert article.language == "fr"
    assert article.published_at == datetime(2026, 12, 24, 10, 30, tzinfo=UTC)
    assert article.author_id is None


def test_an_article_without_date_gets_the_collection_time():
    assert read_example_feed()[1].published_at == COLLECTED_AT


def test_an_article_dated_in_the_future_gets_the_collection_time():
    assert read_example_feed()[2].published_at == COLLECTED_AT


def test_an_article_without_link_is_skipped():
    titles = [article.title for article in read_example_feed()]
    assert "Sans lien" not in titles


def test_an_answer_that_is_not_a_feed_is_refused():
    with pytest.raises(ValueError, match="not a readable feed"):
        parse_feed(b"Sorry, <b>we are closed", "Journal", COLLECTED_AT)


def test_html_becomes_readable_text():
    html = "<p>L&#39;<em>IA</em> avance&nbsp;vite,<br>dit-on.</p>\n<img src='x.png'><p>Fin</p>"
    assert remove_html(html) == "L'IA avance vite, dit-on. Fin"


def test_a_tag_inside_a_word_does_not_cut_it():
    assert remove_html("<b>Chat</b>GPT") == "ChatGPT"


def test_computer_code_is_not_kept_as_text():
    assert remove_html("Avant<script>alert('x')</script> après") == "Avant après"


def test_the_automatic_signature_of_a_summary_is_removed():
    assert remove_signature("Un résumé. The post Titre appeared first on Site.") == "Un résumé."
    assert remove_signature("The post office uses AI.") == "The post office uses AI."


def test_an_article_already_sent_is_not_sent_again():
    queue = InMemoryQueue()
    collector = PressCollector(queue, feeds=[])
    assert collector.publish_new_articles(read_example_feed()) == 3
    assert collector.publish_new_articles(read_example_feed()) == 0
    assert len(queue.messages) == 3


def test_a_feed_that_fails_does_not_stop_the_next_ones(sheet, monkeypatch):
    queue = InMemoryQueue()
    stop = Event()
    broken_feed, working_feed = sheet.press_feeds[:2]

    def read_feed_without_internet(feed):
        if feed == broken_feed:
            raise ValueError("this site is down")
        return read_example_feed()

    def publish_then_stop(topic, message):
        InMemoryQueue.publish(queue, topic, message)
        stop.set()

    monkeypatch.setattr(press_collector, "read_feed", read_feed_without_internet)
    monkeypatch.setattr(queue, "publish", publish_then_stop)
    PressCollector(queue, [broken_feed, working_feed]).run(stop)
    assert len(queue.messages) == 3

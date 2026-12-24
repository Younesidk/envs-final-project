"""Tests of step 4: the tone model's helpers and its comparison with humans."""

import csv
import sys

import pytest

from backend.core.clock import now_utc
from backend.models import Item
from backend.pipelines.step4_analyse.tone_evaluation import score_sample, write_report
from backend.pipelines.step4_analyse.tone_sample import SAMPLE_SIZE, export_sample
from backend.pipelines.step4_analyse.transformer_tone_model import (
    TransformerToneModel,
    prepare_text,
)


def test_names_and_links_are_hidden_as_the_model_expects():
    text = "@paul.bsky.social regarde https://t.co/x et écris à moi@exemple.fr"
    assert prepare_text(text) == "@user regarde http et écris à moi@exemple.fr"


def test_a_missing_library_gives_a_helpful_message(monkeypatch):
    # None in sys.modules makes Python behave as if torch were not installed.
    monkeypatch.setitem(sys.modules, "torch", None)
    with pytest.raises(RuntimeError, match="uv sync --extra tone"):
        TransformerToneModel()


def add_items(sessions, tones, text="Texte"):
    """Save one analysed item per tone, and return their ids."""
    now = now_utc()
    items = [
        Item(
            external_id=f"{text}-{number}",
            source_type="informal",
            source_name="Bluesky",
            url="https://example.com",
            text=text,
            published_at=now,
            collected_at=now,
            watch_type="sociétale",
            text_fingerprint=str(number),
            tone=tone,
        )
        for number, tone in enumerate(tones)
    ]
    with sessions() as session:
        session.add_all(items)
        session.commit()
    return [item.id for item in items]


def read_exported_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file, delimiter=";"))


def test_the_export_is_balanced_and_hides_the_answer_of_the_model(sessions, tmp_path):
    path = tmp_path / "data" / "sample.csv"
    add_items(sessions, ["negative"] * 10, text="mauvais")
    add_items(sessions, ["neutral"] * 500, text="moyen")
    add_items(sessions, ["positive"] * 200, text="bon")
    with sessions() as session:
        assert export_sample(session, path) == SAMPLE_SIZE

    rows = read_exported_rows(path)
    assert set(rows[0]) == {"id", "text", "human_tone"}
    assert {row["human_tone"] for row in rows} == {""}
    texts = [row["text"] for row in rows]
    assert [texts.count(text) for text in ["mauvais", "moyen", "bon"]] == [10, 45, 45]


def test_the_file_opens_properly_in_excel(sessions, tmp_path):
    path = tmp_path / "sample.csv"
    add_items(sessions, ["neutral"], text="@paul : déçu ;\n=1+1")
    with sessions() as session:
        export_sample(session, path)
    assert path.read_bytes().startswith(b"\xef\xbb\xbf")
    # One line, and an apostrophe so that "@" does not start a formula.
    assert read_exported_rows(path)[0]["text"] == "'@paul : déçu ; =1+1"


def test_the_work_of_a_human_is_never_overwritten(sessions, tmp_path):
    path = tmp_path / "sample.csv"
    path.write_text("travail humain", encoding="utf-8")
    add_items(sessions, ["neutral"])
    with sessions() as session, pytest.raises(FileExistsError):
        export_sample(session, path)
    assert path.read_text(encoding="utf-8") == "travail humain"


def test_nothing_is_written_when_nothing_is_analysed(sessions, tmp_path):
    path = tmp_path / "sample.csv"
    with sessions() as session:
        assert export_sample(session, path) == 0
    assert not path.exists()


@pytest.mark.parametrize(("encoding", "separator"), [("utf-8-sig", ";"), ("cp1252", ",")])
def test_the_score_counts_only_the_labels_of_the_human(sessions, tmp_path, encoding, separator):
    ids = add_items(sessions, ["negative", "neutral", "positive", "positive", "neutral"])
    unknown_id = 999
    human_words = ["Négatif", "négatif", "positive", "", "bof", "neutre"]
    lines = [["id", "text", "human_tone"]]
    for item_id, word in zip([*ids, unknown_id], human_words, strict=True):
        lines.append([str(item_id), "texte", word])
    path = tmp_path / "sample.csv"
    path.write_text("\n".join(separator.join(line) for line in lines), encoding=encoding)

    with sessions() as session:
        score = score_sample(session, path)
    assert (score.right_count, score.compared_count) == (2, 3)
    assert score.pairs["negative", "neutral"] == 1
    assert (score.unlabelled_count, score.unknown_labels, score.missing_count) == (1, ["bof"], 1)
    report = write_report(score)
    assert "5 sur 6" in report
    assert "2 sur 3, soit 67 %" in report


def test_the_report_says_when_nothing_is_labelled(sessions, tmp_path):
    path = tmp_path / "sample.csv"
    add_items(sessions, ["neutral"])
    with sessions() as session:
        export_sample(session, path)
        report = write_report(score_sample(session, path))
    assert "0 sur 1" in report
    assert "Aucune comparaison possible" in report

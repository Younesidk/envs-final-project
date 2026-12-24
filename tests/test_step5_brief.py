"""Tests of the brief: its French sentences, its honesty and its PDF (step 5)."""

import re
from datetime import timedelta

import pytest

from backend.core.clock import now_utc
from backend.models import Brief, IgnoredTerm
from backend.pipelines.step5_diffuse import DiffusePipeline, render_brief_as_pdf
from backend.pipelines.step5_diffuse.brief_pdf import BriefPage
from backend.pipelines.step5_diffuse.french_text import (
    count_with_noun,
    format_number,
    join_with_and,
    keep_punctuation_with_its_word,
)
from tests.test_step5_examples import make_alert, make_article, make_item, make_trend, save


def write_brief(sessions, sheet, hours=24) -> dict[str, str]:
    """Create a brief and return the text of each section under its heading."""
    brief = DiffusePipeline(sessions, sheet).run(hours)
    return {section["heading"]: "\n".join(section["lines"]) for section in brief.sections}


def count_pages(pdf: bytes) -> int:
    return len(re.findall(rb"/Type /Page\b", pdf))


def test_the_brief_is_saved_with_its_period(sessions, sheet):
    brief = DiffusePipeline(sessions, sheet).run(hours=48)
    with sessions() as session:
        saved_brief = session.get(Brief, brief.id)
    assert saved_brief.period_end - saved_brief.period_start == timedelta(hours=48)
    assert saved_brief.sections == brief.sections


def test_a_brief_without_data_says_so(sessions, sheet):
    sections = write_brief(sessions, sheet)
    assert "ne permet donc aucune conclusion" in sections["L'essentiel"]
    assert "Aucune marque n'a été mentionnée" in sections["Part de voix"]
    assert "n'est connue pour aucune marque" in sections["Tonalité"]
    assert "Aucun terme en hausse" in sections["Signaux faibles à surveiller"]
    assert "Aucune alerte n'a été confirmée" in sections["Alertes confirmées"]
    assert "les humains décident" in sections["Sources et limites"]


def test_the_brief_answers_the_question_of_the_watch_sheet(sessions, sheet):
    save(sessions, make_article(["Claude"]), make_item(["Claude", "Grok"], tone="negative"))
    sections = write_brief(sessions, sheet)
    assert sheet.question in sections["La question posée"]
    assert "Marque la plus citée : Claude, avec 66,7 % des mentions." in sections["L'essentiel"]
    assert "Claude : 66,7 % (2 mentions)" in sections["Part de voix"]
    assert "Grok : 33,3 % (1 mention)" in sections["Part de voix"]
    assert "Aucune mention : ChatGPT, Gemini, Mistral et Copilot." in sections["Part de voix"]
    assert "50 % positive, 0 % neutre, 50 % négative" in sections["Tonalité"]
    assert "Sources formelles : 1 article de presse." in sections["Sources et limites"]


def test_a_brand_removed_from_the_sheet_does_not_break_the_brief(sessions, sheet):
    save(sessions, make_item(["Ancienne marque"], tone=None))
    sections = write_brief(sessions, sheet)
    assert "Ancienne marque : 100,0 % (1 mention)" in sections["Part de voix"]
    assert "n'est connue pour aucune marque" in sections["Tonalité"]


def test_brands_with_the_same_score_share_the_first_place(sessions, sheet):
    save(sessions, make_item(["Claude"]), make_item(["Grok"]))
    essential = write_brief(sessions, sheet)["L'essentiel"]
    assert "à égalité : Claude et Grok, avec 50,0 % des mentions chacune" in essential


@pytest.mark.parametrize(("item_count", "is_warned"), [(9, True), (10, False)])
def test_the_brief_warns_when_there_are_too_few_items(sessions, sheet, item_count, is_warned):
    save(sessions, *[make_item() for _ in range(item_count)])
    tone = write_brief(sessions, sheet)["Tonalité"]
    assert ("trop peu pour conclure" in tone) == is_warned


def test_only_confirmed_alerts_are_told(sessions, sheet):
    now = now_utc()
    save(
        sessions,
        make_alert(
            message="Alerte vraie.",
            status="confirmed",
            analyst_note="Vu chez trois sources",
            reviewed_at=now,
            # Raised before the period, but confirmed during it.
            created_at=now - timedelta(hours=30),
        ),
        make_alert(message="Alerte fausse.", status="rejected", reviewed_at=now),
        make_alert(message="Alerte en attente."),
    )
    sections = write_brief(sessions, sheet)
    alerts = sections["Alertes confirmées"]
    assert "Alerte vraie. Note de l'analyste : « Vu chez trois sources »" in alerts
    assert "1 alerte non vérifiée attend" in alerts
    whole_brief = "\n".join(sections.values())
    assert "Alerte fausse" not in whole_brief
    assert "Alerte en attente" not in whole_brief


def test_alerts_that_do_not_fit_are_counted(sessions, sheet):
    confirmed = [make_alert(status="confirmed", reviewed_at=now_utc()) for _ in range(7)]
    save(sessions, *confirmed, make_alert(), make_alert())
    alerts = write_brief(sessions, sheet)["Alertes confirmées"]
    assert "4 autres alertes confirmées" in alerts
    assert "2 alertes non vérifiées attendent" in alerts


def test_weak_signals_leave_out_rejected_and_outdated_terms(sessions, sheet):
    two_days_ago = now_utc() - timedelta(days=2)
    save(
        sessions,
        make_trend("mode agent"),
        make_trend("nouveauté", usual_count=0.2, rising_ratio=12.0),
        make_trend("terme rejeté"),
        IgnoredTerm(term="terme rejeté", created_at=now_utc()),
        make_trend("terme ancien", calculated_at=two_days_ago),
        make_trend("terme en baisse", rising_ratio=0.5),
    )
    signals = write_brief(sessions, sheet)["Signaux faibles à surveiller"]
    assert "« mode agent » : 12 auteurs ou articles, contre 4,0 d'habitude (× 3,0)" in signals
    assert "« nouveauté » : 12 auteurs ou articles, contre moins de 1 d'habitude" in signals
    for absent_term in ["terme rejeté", "terme ancien", "terme en baisse"]:
        assert absent_term not in signals


def test_french_plurals_start_at_two():
    assert count_with_noun(0, "alerte", "alertes") == "0 alerte"
    assert count_with_noun(1, "alerte", "alertes") == "1 alerte"
    assert count_with_noun(2, "alerte", "alertes") == "2 alertes"


def test_numbers_and_lists_are_written_the_french_way():
    assert format_number(12345) == "12\u202f345"
    assert join_with_and(["Claude"]) == "Claude"
    assert join_with_and(["ChatGPT", "Claude", "Grok"]) == "ChatGPT, Claude et Grok"
    assert keep_punctuation_with_its_word("« oui » : 5 %") == "«\u00a0oui\u00a0»\u00a0: 5\u00a0%"


def test_a_normal_brief_fits_on_one_page(sessions, sheet):
    brands = [brand.name for brand in sheet.brands]
    note = "Vérifié auprès de la presse spécialisée. " * 5
    save(
        sessions,
        *[make_item(brands) for _ in range(30)],
        *[make_trend(f"terme {number}") for number in range(5)],
        *[
            make_alert(status="confirmed", analyst_note=note, reviewed_at=now_utc())
            for _ in range(3)
        ],
        make_alert(),
    )
    pdf = render_brief_as_pdf(DiffusePipeline(sessions, sheet).run(hours=24))
    assert pdf.startswith(b"%PDF")
    assert count_pages(pdf) == 1


def test_characters_missing_from_the_font_are_replaced(sheet):
    page = BriefPage(footer_text="")
    page.set_font("DejaVu")
    printable = page._replace_missing_characters("Œuvre « déçue » … 12\u202f345 € 人工 🤖")
    assert printable == "Œuvre « déçue » … 12\u202f345 € □□ □"


def test_a_very_long_brief_continues_on_a_second_page():
    now = now_utc()
    brief = Brief(
        id=1,
        title="Brief",
        period_start=now,
        period_end=now,
        created_at=now,
        sections=[{"heading": "Longue section", "lines": ["Une ligne 日本 🤖"] * 80}],
    )
    assert count_pages(render_brief_as_pdf(brief)) == 2

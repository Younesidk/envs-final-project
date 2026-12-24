"""Tests of step 3: the rules that read a text (brands, types, noise, copies, codes)."""

import pytest

from backend.core.messages import RawItem
from backend.pipelines.step1_define_needs import Brand
from backend.pipelines.step3_group.author_codes import AuthorCoder
from backend.pipelines.step3_group.brand_matching import BrandMatcher
from backend.pipelines.step3_group.fingerprint import compute_fingerprint
from backend.pipelines.step3_group.noise_filter import is_noise
from backend.pipelines.step3_group.text_cleaning import prepare_for_search
from backend.pipelines.step3_group.watch_type import WatchTypeClassifier


def find_brands(sheet, text, title=None):
    return BrandMatcher(sheet).find_brands(title, text)


def classify(sheet, text):
    return WatchTypeClassifier(sheet).classify(prepare_for_search(None, text))


def make_raw_item(text, title=None, source_type="informal"):
    return RawItem(
        external_id="1",
        source_type=source_type,
        source_name="Test",
        url="https://example.com/1",
        title=title,
        text=text,
        published_at="2026-12-24T12:00:00Z",
    )


# ── Brands ───────────────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    "text",
    [
        "ChatGPT m'a aidé",
        "CHATGPT!",
        "(chatgpt)",
        "#ChatGPT",
        "L'outil d'OpenAI",
        "GPT-4 or GPT 4",
        "𝗖𝗵𝗮𝘁𝗚𝗣𝗧 in decorative letters",
    ],
)
def test_a_keyword_is_found_whatever_its_form(sheet, text):
    assert find_brands(sheet, text) == ["ChatGPT"]


def test_a_keyword_inside_a_longer_word_is_not_found(sheet):
    assert find_brands(sheet, "xchatgpts and myopenaix") == []


def test_accents_are_ignored_in_the_text_and_in_the_sheet(sheet):
    sheet.brands = [Brand(name="Modèle", keywords=["modèle ouvert"])]
    assert find_brands(sheet, "Un MODELE OUVERT") == ["Modèle"]
    assert find_brands(sheet, "Un modèle ouvert") == ["Modèle"]


def test_an_expression_is_found_in_a_hashtag(sheet):
    assert find_brands(sheet, "Hello #ClaudeCode") == ["Claude"]


def test_a_keyword_is_found_in_the_title(sheet):
    assert find_brands(sheet, "Un nouveau produit.", title="Anthropic se lance") == ["Claude"]


def test_the_end_of_the_title_and_the_start_of_the_text_do_not_form_a_keyword(sheet):
    assert find_brands(sheet, "Pro tips for gardeners", title="Born under Gemini") == []


def test_several_brands_are_found_in_the_order_of_the_sheet(sheet):
    assert find_brands(sheet, "Anthropic answers OpenAI") == ["ChatGPT", "Claude"]


def test_a_text_without_any_brand_gives_nothing(sheet):
    assert find_brands(sheet, "I love my new chatbot, this AI model is great") == []


def test_an_ambiguous_word_alone_is_not_enough(sheet):
    assert find_brands(sheet, "Le mistral souffle fort à Marseille") == []
    assert find_brands(sheet, "Claude is a very nice painter") == []


@pytest.mark.parametrize(
    "text",
    ["I asked Claude, my favourite chatbot", "Claude, l'IA qui monte", "J'aime l’ia de Claude"],
)
def test_an_ambiguous_word_with_a_context_word_is_enough(sheet, text):
    assert find_brands(sheet, text) == ["Claude"]


@pytest.mark.parametrize(
    "text",
    [
        "J'ai vu Claude hier",
        "J’ai vu Claude hier",  # curly apostrophe
        "J'AI VU CLAUDE HIER",
        "j ai vu Claude hier",
        "Claude, je l'ai vu hier",
        "Claude, je ne l'ai pas vu",
        "Claude, j'en ai assez",
        "Claude, je t'en ai parlé",
        "Claude, je les ai vus",
        "Claude, ai-je dit",
        "Claude ? n'ai pas vu",
    ],
)
def test_the_french_verb_ai_is_not_a_context_word(sheet, text):
    assert find_brands(sheet, text) == []


def test_a_real_ai_next_to_the_french_verb_still_counts(sheet):
    assert find_brands(sheet, "J'ai testé Claude, the best AI") == ["Claude"]
    assert find_brands(sheet, "Je code avec Claude AI") == ["Claude"]


def test_an_ambiguous_word_is_not_its_own_context(sheet):
    sheet.context_words = ["claude", "claude monet"]
    assert find_brands(sheet, "Claude et Claude") == []
    assert find_brands(sheet, "Claude Monet") == []


def test_a_context_word_hidden_by_a_longer_one_still_counts(sheet):
    sheet.context_words = ["grok ai tool", "tool"]
    sheet.brands = [Brand(name="Grok", keywords=[], ambiguous_keywords=["grok"])]
    assert find_brands(sheet, "grok ai tool") == ["Grok"]


@pytest.mark.parametrize(
    "text",
    [
        "Look https://example.com/chatgpt",
        "Look www.example.com/openai",
        "Look example.com/openai/ne...",
        "Hello @chatgpt.bsky.social",
        "Write to openai@example.com",
        "Claude is my neighbour https://example.com/ai/chatbot",
    ],
)
def test_links_and_handles_do_not_count(sheet, text):
    assert find_brands(sheet, text) == []


def test_a_first_name_with_a_hyphen_is_not_a_brand(sheet):
    assert find_brands(sheet, "Jean-Claude travaille chez Google") == []


# ── Types of veille ──────────────────────────────────────────────────────────


def test_the_type_with_the_most_words_is_chosen(sheet):
    assert classify(sheet, "price price, a new model") == "commerciale"
    assert classify(sheet, "La loi sur l'emploi et l'école") == "sociétale"


def test_a_tie_is_won_by_the_first_type_of_the_sheet(sheet):
    assert classify(sheet, "the price of the model") == "technologique"


def test_the_default_type_is_used_when_no_word_is_found(sheet):
    sheet.default_watch_type = "commerciale"
    assert classify(sheet, "nothing special") == "commerciale"


# ── Noise ────────────────────────────────────────────────────────────────────


def test_a_post_that_is_too_short_is_noise(sheet):
    sheet.noise.minimum_characters = 20
    assert is_noise(make_raw_item("x" * 19), sheet.noise)
    assert not is_noise(make_raw_item("x" * 20), sheet.noise)


def test_a_link_does_not_make_a_post_longer(sheet):
    assert is_noise(make_raw_item("ChatGPT https://example.com/a-very-long-link"), sheet.noise)


def test_a_post_with_too_many_hashtags_is_noise(sheet):
    sheet.noise.maximum_hashtags = 3
    assert not is_noise(make_raw_item("ChatGPT is good #one #two #three"), sheet.noise)
    assert is_noise(make_raw_item("ChatGPT is good #one #two #three #four"), sheet.noise)


def test_a_short_article_with_a_title_is_not_noise(sheet):
    assert not is_noise(
        make_raw_item("", title="OpenAI recrute", source_type="formal"), sheet.noise
    )


# ── Fingerprints and author codes ────────────────────────────────────────────


def test_capitals_accents_and_spaces_do_not_change_the_fingerprint():
    assert compute_fingerprint(None, "Un  Modèle\nouvert ") == compute_fingerprint(
        None, "un modele ouvert"
    )


def test_another_text_or_another_title_changes_the_fingerprint():
    fingerprint = compute_fingerprint(None, "un modele")
    assert len(fingerprint) == 64
    assert fingerprint != compute_fingerprint(None, "deux modeles")
    assert fingerprint != compute_fingerprint("Titre", "un modele")


def test_an_author_always_has_the_same_code():
    code = AuthorCoder("secret").code_for("did:plc:alice")
    assert code == AuthorCoder("secret").code_for("did:plc:alice")
    assert len(code) == 16
    assert "alice" not in code


def test_another_author_or_another_secret_gives_another_code():
    code = AuthorCoder("secret").code_for("did:plc:alice")
    assert code != AuthorCoder("secret").code_for("did:plc:bob")
    assert code != AuthorCoder("other secret").code_for("did:plc:alice")


def test_an_unknown_author_has_no_code():
    assert AuthorCoder("secret").code_for(None) is None

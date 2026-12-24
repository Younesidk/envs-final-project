"""Put the facts of a period into words: the French sections of a brief.

Pipeline: step 5, *diffuser l'information* (Chapter 2, §3.1.5).
Course concept: *distillation*, keeping only the essential for the person who
decides (Chapter 3, §3.2).

Three rules of honesty guide the wording:
- without data, the brief says so instead of leaving a blank;
- an alert that nobody has checked is announced as "non vérifiée", never told as
  a fact, and a rejected alert is not mentioned at all;
- tone and credibility are presented as estimates.

The frontend recognises these sentences to show them in English. When you change one,
change it too in `frontend/src/language/backendText/briefSentences.ts`.
"""

from backend.models import Alert, TermTrend
from backend.pipelines.step1_define_needs import WatchSheet
from backend.pipelines.step5_diffuse.brief_facts import BriefFacts
from backend.pipelines.step5_diffuse.french_text import (
    count_with_noun,
    format_decimal,
    format_moment,
    format_number,
    format_percent,
    join_with_and,
)
from backend.pipelines.step5_diffuse.item_views import make_excerpt
from backend.schemas.briefs import BriefSection
from backend.schemas.mentions import BrandToneView, OverviewView, ShareOfVoiceView

# Below this number of items, a percentage can change completely with one more
# item, so the brief warns the reader. It is a convention, not a statistical law.
SMALL_SAMPLE = 10
# More alerts than this would not fit on one page. The others are counted.
MAXIMUM_ALERTS_TOLD = 3

# One brand and the whole period have the same three counters: positive, neutral
# and negative. So the same sentence can describe both.
ToneCounts = BrandToneView | OverviewView


def write_brief_sections(facts: BriefFacts, sheet: WatchSheet) -> list[BriefSection]:
    """Return all the sections of the brief, in reading order."""
    return [
        BriefSection(heading="La question posée", lines=_write_question(facts, sheet)),
        BriefSection(heading="L'essentiel", lines=_write_essential(facts)),
        BriefSection(heading="Part de voix", lines=_write_share_of_voice(facts)),
        BriefSection(heading="Tonalité", lines=_write_tone(facts)),
        BriefSection(heading="Signaux faibles à surveiller", lines=_write_weak_signals(facts)),
        BriefSection(heading="Alertes confirmées", lines=_write_alerts(facts)),
        BriefSection(heading="Sources et limites", lines=_write_limits(facts, sheet)),
    ]


# ── The sections, one function each ──────────────────────────────────────────


def _write_question(facts: BriefFacts, sheet: WatchSheet) -> list[str]:
    start = format_moment(facts.period_start)
    end = format_moment(facts.period_end)
    return [
        sheet.question,
        f"Destinataire : {sheet.decision_maker}.",
        f"Période observée : du {start} au {end} (heure d'Alger).",
    ]


def _write_essential(facts: BriefFacts) -> list[str]:
    overview = facts.overview
    if overview.item_count == 0:
        return [
            "Aucune publication n'a été collectée sur cette période : "
            "cette note ne permet donc aucune conclusion.",
            "Il faut vérifier que la collecte fonctionne avant de conclure "
            "que personne ne parle du sujet.",
        ]

    lines = [f"Publications collectées : {format_number(overview.item_count)}."]
    if _count_mentions(facts) > 0:
        lines.append(_name_most_mentioned_brands(facts.shares_of_voice))
    if _count_items_with_tone(overview) > 0:
        lines.append(f"Tonalité générale : {_describe_tone(overview)}.")
    lines.append(
        f"Alertes confirmées par un analyste : {format_number(len(facts.confirmed_alerts))} ; "
        f"alertes non vérifiées : {format_number(overview.pending_alert_count)}."
    )
    return lines


def _write_share_of_voice(facts: BriefFacts) -> list[str]:
    if _count_mentions(facts) == 0:
        return ["Aucune marque n'a été mentionnée sur cette période."]

    mentioned = [share for share in facts.shares_of_voice if share.mention_count > 0]
    silent_brands = [share.brand for share in facts.shares_of_voice if share.mention_count == 0]

    lines = [
        f"{share.brand} : {format_decimal(share.share_percent)} % "
        f"({count_with_noun(share.mention_count, 'mention', 'mentions')})"
        for share in mentioned
    ]
    if silent_brands:
        lines.append(f"Aucune mention : {join_with_and(silent_brands)}.")
    return lines


def _write_tone(facts: BriefFacts) -> list[str]:
    tones_by_brand = {tone.brand: tone for tone in facts.brand_tones}
    lines = []
    # Same order as in the share of voice, so that the two lists compare easily.
    for share in facts.shares_of_voice:
        tone = tones_by_brand.get(share.brand)
        if tone is not None and _count_items_with_tone(tone) > 0:
            lines.append(f"{tone.brand} : {_describe_tone(tone)}")
    return lines or ["La tonalité n'est connue pour aucune marque sur cette période."]


def _write_weak_signals(facts: BriefFacts) -> list[str]:
    if not facts.rising_terms:
        return ["Aucun terme en hausse n'a été repéré sur cette période."]

    # Step 4 calculates all the terms at the same time, so the first date is enough.
    calculated_at = format_moment(facts.rising_terms[0].calculated_at)
    lines = [f"Hausses détectées automatiquement le {calculated_at}, à interpréter par un humain :"]
    lines.extend(_describe_rising_term(term) for term in facts.rising_terms)
    return lines


def _write_alerts(facts: BriefFacts) -> list[str]:
    told_alerts = facts.confirmed_alerts[:MAXIMUM_ALERTS_TOLD]
    lines = [_describe_confirmed_alert(alert) for alert in told_alerts]
    if not lines:
        lines.append("Aucune alerte n'a été confirmée sur cette période.")

    untold_count = len(facts.confirmed_alerts) - len(told_alerts)
    if untold_count > 0:
        others = count_with_noun(
            untold_count, "autre alerte confirmée", "autres alertes confirmées"
        )
        lines.append(f"Non détaillé ici : {others}.")

    pending_count = facts.overview.pending_alert_count
    if pending_count > 0:
        lines.append(_announce_pending_alerts(pending_count))
    return lines


def _write_limits(facts: BriefFacts, sheet: WatchSheet) -> list[str]:
    overview = facts.overview
    articles = count_with_noun(overview.formal_count, "article de presse", "articles de presse")
    posts = count_with_noun(overview.informal_count, "message public", "messages publics")

    lines = [
        f"Sources formelles : {articles}. "
        f"Sources informelles : {posts} sur {sheet.social_source.name}. "
        "Ce réseau ne représente pas toute la population."
    ]
    if overview.not_analysed_count > 0:
        waiting = count_with_noun(overview.not_analysed_count, "publication", "publications")
        lines.append(f"Tonalité encore inconnue : {waiting}.")
    lines.append(
        "La tonalité est attribuée automatiquement : elle peut se tromper, "
        "par exemple devant l'ironie."
    )
    if overview.average_credibility is not None:
        credibility = format_decimal(overview.average_credibility)
        lines.append(
            f"Crédibilité moyenne : {credibility} sur 100. Cette note est une estimation "
            "calculée par des règles simples, pas un fait établi."
        )
    lines.append("Les outils collectent, les humains décident.")
    return lines


# ── Pieces of sentences used by the sections ─────────────────────────────────


def _name_most_mentioned_brands(shares: list[ShareOfVoiceView]) -> str:
    """Name the leader, or all the leaders when several brands are equal."""
    highest_count = max(share.mention_count for share in shares)
    leaders = [share for share in shares if share.mention_count == highest_count]
    percent = format_decimal(leaders[0].share_percent)

    if len(leaders) == 1:
        return f"Marque la plus citée : {leaders[0].brand}, avec {percent} % des mentions."
    names = join_with_and([share.brand for share in leaders])
    return f"Marques les plus citées, à égalité : {names}, avec {percent} % des mentions chacune."


def _describe_tone(tone: ToneCounts) -> str:
    """Write the three parts of a tone, and warn when there are too few items."""
    total = _count_items_with_tone(tone)
    items = count_with_noun(total, "publication analysée", "publications analysées")
    warning = ", trop peu pour conclure" if total < SMALL_SAMPLE else ""
    return (
        f"{format_percent(tone.positive_count, total)} positive, "
        f"{format_percent(tone.neutral_count, total)} neutre, "
        f"{format_percent(tone.negative_count, total)} négative "
        f"({items}{warning})"
    )


def _describe_rising_term(trend: TermTrend) -> str:
    voices = count_with_noun(trend.recent_count, "auteur ou article", "auteurs ou articles")
    beginning = f"« {trend.term} » : {voices}, contre"
    # "12 fois plus" would be false when the term was almost never used before.
    if trend.usual_count < 1:
        return f"{beginning} moins de 1 d'habitude"
    usual_count = format_decimal(trend.usual_count)
    return f"{beginning} {usual_count} d'habitude (× {format_decimal(trend.rising_ratio)})"


def _describe_confirmed_alert(alert: Alert) -> str:
    if not alert.analyst_note:
        return alert.message
    # A very long note is cut, to keep the brief on one page.
    return f"{alert.message} Note de l'analyste : « {make_excerpt(alert.analyst_note)} »"


def _announce_pending_alerts(pending_count: int) -> str:
    """Say that alerts are waiting, without telling them: nobody checked them yet."""
    if pending_count == 1:
        return "1 alerte non vérifiée attend l'avis d'un analyste : ce n'est pas un fait établi."
    return (
        f"{format_number(pending_count)} alertes non vérifiées attendent l'avis d'un analyste : "
        "ce ne sont pas des faits établis."
    )


def _count_mentions(facts: BriefFacts) -> int:
    return sum(share.mention_count for share in facts.shares_of_voice)


def _count_items_with_tone(tone: ToneCounts) -> int:
    return tone.positive_count + tone.neutral_count + tone.negative_count

# Step 4: Analyser les informations

**Course:** Chapter 2, §3.1.4 (the step) and §1.1 (*signaux faibles*);
Chapter 3, §1.2 (*critères de l'information*), §2 (*e-réputation*), §3.2
(*élévation*) and §4.4 (graphs).

The items are stored and filed, but nobody can read them all. This step adds what
helps a human to choose: a tone, a credibility, the rising terms and the alerts.

| File | Job |
|---|---|
| `analyse_pipeline.py` | **Start here.** One pass: items, then rising terms, then alerts |
| `item_analysis.py` | Gives a tone and a credibility to the new items, in batches |
| `tone_model.py` | What we expect from any tone model |
| `transformer_tone_model.py` | The real model, a neural network from Hugging Face |
| `credibility.py` | The five criteria, one small function each, and their average |
| `corroboration.py` | Counts the press sources that report the same thing |
| `words.py`, `stop_words.py` | Cut a text into meaningful words; the words to skip |
| `rising_terms.py` | Compares the last hour with the usual level |
| `alert_rules.py` | What the two kinds of alerts share, above all "do not repeat" |
| `rising_term_alerts.py`, `negative_tone_alerts.py` | The two kinds of alerts |
| `reply_graph.py` | Who replies to whom |
| `tone_evaluation.py`, `tone_sample.py` | Compare the model with labels written by hand |

**In:** the items stored by step 3. **Out:** the "analysis" columns of `items`,
the table `term_trends`, new rows in `alerts`, and a `ReplyGraphView` on request.

The thresholds are in the `alerts` section of
[`config/watch_sheet.yaml`](../../../config/watch_sheet.yaml).

## Check the tone model by hand

```
uv run python -m backend.pipelines.step4_analyse.tone_evaluation export
uv run python -m backend.pipelines.step4_analyse.tone_evaluation score
```

Between the two, fill the column `human_tone` of `data/tone_sample.csv` with
*positif*, *neutre* or *négatif*. This file contains real posts: do not publish it.

## Limits to know (and to say during the presentation)

- **Everything here is an estimate.** The tone model misreads irony, and the
  credibility comes from simple rules. An alert is a question to a human.
- **A rise needs a past.** Nothing is announced before three observed hours, and
  `usual_minutes` must be at least three times `recent_minutes`.
- **The hour of the day matters.** People post less at night, so a busy evening
  makes many terms rise a little. The ratio of 3 absorbs most of it.
- **The *exactitude* mark is given once.** An article published after the analysis
  does not improve the mark of an older post.
- **Speed.** The rising terms re-read the last 25 hours at each pass: about 9
  seconds for 100 000 items, less than one second for 10 000.
- **The tone model is the slow part.** Expect 10 to 30 items per second. This was
  measured on a laptop with an untrained network of the same size, while other
  programs were running: measure it again with the real model.

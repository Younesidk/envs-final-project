# Step 2: Collecter les sources d'informations

**Course:** Chapter 2, §3.1.2. Formal and informal sources: Chapter 3, §1.4.

We listen to two kinds of source at the same time. Bluesky is *informal*: fast
and spontaneous, but not verified. The press is *formal*: slower, but checked by
journalists. This step does not choose or judge: that is the job of step 3.

| File | Job |
|---|---|
| `collect_pipeline.py` | Runs the two collectors side by side until stopped |
| `bluesky_collector.py` | Sends every post, and every deletion, to the queue |
| `bluesky_stream.py` | Stays connected to Bluesky and resumes where it stopped |
| `bluesky_events.py` | Translates a Bluesky event into a message |
| `press_collector.py` | Visits each press feed every five minutes |
| `press_feed_reader.py` | Downloads one feed and lists its articles |
| `html_cleaning.py` | Turns the HTML of a summary into plain text |
| `language_code.py` | Writes "fr-FR" and "fr" the same way |
| `growing_pause.py` | Waits longer after each failure in a row |
| `record_pipeline.py` | Saves the past hours to a file |
| `brand_prefilter.py` | Broad selection of what goes into that file |
| `author_codes.py` | Replaces the authors by codes in that file |
| `replay_pipeline.py` | Sends that file again, moved to the present |

**In:** the addresses in the `WatchSheet`. **Out:** `RawItem` and `DeletedItem`
messages in the queue.

## Good to know

- **Nothing is lost** after a short disconnection: Bluesky sends again what we
  missed. A few posts may arrive twice, with the same `external_id`.
- **The date of a post is the server's**, because the one written by the author's
  device can be wrong.
- **Recording is not instant.** Bluesky sent about 2 minutes of history per
  second when we measured it (24 December 2026), so 24 hours take about 12
  minutes. It only remembered about 36 hours.
- **A recording still leads to people.** Author identifiers are replaced by codes,
  but the links to the posts are kept to cite our sources. Do not publish the file.

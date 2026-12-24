# Step 3: Regrouper les informations

**Course:** Chapter 2, §3.1.3; *agrégation* (Chapter 3, §3.2); *surcharge
d'informations* (Chapter 3, §1.3).

Step 2 collects everything. Here we keep only what concerns our subject, file it
by brand and by type of veille, and store it.

| File | Job |
|---|---|
| `group_pipeline.py` | Handles the queue batch by batch, without losing a message |
| `message_reader.py` | Reads the messages and skips the malformed ones |
| `item_filing.py` | Applies the rules below, in order, to one item |
| `brand_matching.py` | Finds the brands. "Claude" alone is not enough |
| `noise_filter.py` | Drops posts that are too short or full of hashtags |
| `watch_type.py` | Chooses the *type de veille* by counting words |
| `fingerprint.py` | Summarises a text, to recognise its copies |
| `author_codes.py` | Replaces the authors by codes |
| `copy_removal.py` | Leaves out what we already have |
| `deletions.py` | Deletes the posts that their authors deleted |
| `text_cleaning.py` | Removes accents, links and the French "j'ai" |
| `word_search.py` | Finds whole words quickly |

**In:** `RawItem` and `DeletedItem` messages. **Out:** rows of the `items` and
`item_brands` tables, with the analysis columns still empty.

## Good to know

- Only the exact words of the watch sheet count. To accept "chatbots" as well as
  "chatbot", add it to the sheet.
- Items older than `storage.keep_items_days` are not stored.
- A post that is edited later stays in its first version.
- If the database stops, the same messages are tried again every 5 seconds.

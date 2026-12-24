# Step 6: Stockage de l'information

**Course:** Chapter 2, §3.1.6. The process is *itératif*: what we store improves
the next veille.

The texts expire, the daily totals stay, and the verdicts of the analysts come back
to steps 1 and 4.

| File | Job |
|---|---|
| `store_pipeline.py` | Does one pass: archive, then expire |
| `daily_archive.py` | Computes the totals per day, brand and type of source |
| `expiration.py` | Deletes the items that are too old |
| `utc_days.py` | Says when a day begins, in UTC |
| `learning.py` | Ignores a rejected term, or accepts it again |
| `refinements.py` | Suggests improvements to the watch sheet |

**In:** the items analysed by step 4, and the alerts judged in step 5.
**Out:** the `daily_indicators` and `ignored_terms` tables, and a list of
suggestions.

## Good to know

- Items are deleted by whole days, so that the archive never shrinks. The reason is
  explained at the top of `store_pipeline.py`.
- Before raising `keep_items_days`, save the `daily_indicators` table. A day that
  has already expired could be recomputed if an old article arrives for it.

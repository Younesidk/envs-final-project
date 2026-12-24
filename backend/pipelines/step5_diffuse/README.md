# Step 5: Diffuser l'information

**Course:** Chapter 2, §3.1.5 (*forme électronique et forme papier*) and
Chapter 3, §3.2 (*distillation* and *chronologie*).

Information is useful only when the person who decides receives it in a clear
form. This step prepares it twice: as figures for the screens, and as a one-page
brief to print. It only reads the work of the other steps.

| File | Job |
|---|---|
| `mention_figures.py` | Counts: key figures, *part de voix*, tone, types of veille |
| `timelines.py` | *Chronologie*: mentions per slice of time, history per day |
| `source_credibility.py` | Average marks of each source |
| `item_search.py` | Finds the items that match the filters of the screen |
| `item_views.py` | Turns an item into a short extract with its link |
| `alert_views.py` | Shows the alerts together with their evidence |
| `diffuse_pipeline.py` | `DiffusePipeline`: builds a brief and saves it |
| `brief_facts.py` | Reads the facts that a brief needs |
| `brief_sections.py` | Puts these facts into French sentences (*distillation*) |
| `french_text.py` | Numbers, dates and plurals written the French way |
| `brief_pdf.py` | Lays out a brief on an A4 page |
| `fonts/` | DejaVu Sans, a free font, and its licence |

**In:** the items, trends, alerts and daily totals of the database.
**Out:** answers for the API, `Brief` rows, and PDF files.

## Choices to know

- An item that mentions two brands counts once as an *item*, and once for each
  brand as a *mention*.
- Every brand of the watch sheet is shown, even with 0 mention.
- The brief tells only the alerts confirmed by a human. The others are counted
  as "non vérifiées", and rejected alerts are left out.
- The PDF shows □ for a character missing from the font (Japanese, most emoji).

The font files come unchanged from the `matplotlib` package, which distributes
DejaVu Sans 2.35 (<https://dejavu-fonts.github.io>).

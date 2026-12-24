# Controllers: the C of MVC

A controller receives an HTTP request, checks its parameters, calls **one**
function of `backend/pipelines/`, and returns a schema of `backend/schemas/`. It
never calculates anything. The full list of routes is in
[`docs/ARCHITECTURE.md`](../../docs/ARCHITECTURE.md), and FastAPI shows them on
<http://localhost:8000/docs> when the API is running.

| File | Routes |
|---|---|
| `health.py` | `/health` |
| `watch_sheet.py` | `/watch-sheet` |
| `mentions.py` | `/mentions/...` |
| `items.py` | `/items`, `/sources/credibility` |
| `trends.py` | `/trends` |
| `graph.py` | `/graph` |
| `alerts.py` | `/alerts` |
| `refinements.py` | `/refinements` |
| `briefs.py` | `/briefs` |

Two more files are shared by all of them:

- `dependencies.py` gives a controller the database, the watch sheet and the
  start of the period. The tests replace them there.
- `errors.py` turns every error into `{"detail": "une phrase en français"}`:
  422 for a wrong parameter, 404 for something unknown, 503 when the database is
  unreachable.

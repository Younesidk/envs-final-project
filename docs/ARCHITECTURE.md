# Architecture

## The idea in one picture

```
 config/watch_sheet.yaml   (step 1: définir les besoins)
            │ drives every step
            ▼
 ┌───────────────┐  Kafka  ┌───────────────┐          ┌──────────────┐
 │ 2. Collecter  │────────►│ 3. Regrouper  │─────────►│  PostgreSQL  │
 │ Bluesky + RSS │         │ filter, file  │          └──┬───────▲───┘
 └───────────────┘         └───────────────┘             │ reads │ writes
                              ┌──────────────────────────┴───────┴────────┐
                              │ 4. Analyser   5. Diffuser   6. Stockage   │
                              └────────────────────┬──────────────────────┘
                                                   ▼
                              FastAPI (controllers) ───HTTP───► React (views)
```

Step 6 feeds step 1 and step 4: rejected terms are ignored from then on, and
confirmed terms are suggested as new keywords. So the process is a cycle.

## MVC: who does what

| Letter | Folder | Job |
|---|---|---|
| **M**odel | `backend/models/` and `backend/pipelines/` | The data, and the work done on it |
| **V**iew | `frontend/` | Shows the data, in French or English. Knows only the API |
| **C**ontroller | `backend/controllers/` | Receives an HTTP request, calls the right function, returns a schema |

`backend/schemas/` describes the JSON exchanged between controllers and views.
`frontend/src/api/` describes the same JSON in TypeScript: change both together.

## How the browser reaches the API

```
 browser ───► 127.0.0.1:5173 (frontend server) ───/api───► 127.0.0.1:8000 (FastAPI)
```

The frontend server gives the screens to the browser, and passes every request under
`/api` on to the API. This is called a *proxy* (`frontend/server/apiProxy.ts`).

Without it, the page would come from port 5173 and ask for data on port 8000. For a
browser these are two different sites, and the API would have to allow the first one
(CORS). With the proxy the browser knows one address only, so the API gives no
permission to anybody, and other web sites cannot read it.

## Modules and their entry points

Each step exposes one class with a `run` method, exported by its `__init__.py`.
`sessions` is a `SessionFactory` (`backend/core/database.py`), `sheet` is the
`WatchSheet`, `queue` is a `MessageQueue`, `stop` is a `threading.Event`.

| Folder | Entry point | Runs |
|---|---|---|
| `step2_collect` | `CollectPipeline(queue, sheet).run(stop)` | until stopped |
| | `RecordPipeline(sheet, path).run(hours)` saves recent on-topic items to a file | once |
| | `ReplayPipeline(queue, path).run()` sends that file again, moved to the present | once |
| `step3_group` | `GroupPipeline(queue, sessions, sheet, author_code_secret).run(stop)` | until stopped |
| | `.process_waiting_messages() -> int` handles one batch, returns its size | once |
| `step4_analyse` | `AnalysePipeline(sessions, sheet, tone_model).run()`, `True` while items are still waiting | one pass |
| | `build_reply_graph(session, since, maximum_nodes) -> ReplyGraphView` | on request |
| `step5_diffuse` | `DiffusePipeline(sessions, sheet).run(hours) -> Brief` | on request |
| | `mention_figures.py`: read-only queries behind the dashboard | on request |
| | `render_brief_as_pdf(brief) -> bytes` | on request |
| `step6_store` | `StorePipeline(sessions, sheet).run()` archives, then expires | one pass |
| | `learn_from_verdict(session, alert)` | when an alert is judged |
| | `suggest_refinements(session) -> list[RefinementView]` | on request |

Steps 2, 3, 4 and 6 start with `python -m backend.run_pipeline <name>`. Step 5 runs
inside the API. `start.py` starts everything at once. `docker compose up` starts only what
the screens need: the database, the queue, the API and the frontend.

## HTTP API

All routes start with `/api`. `hours` counts back from now (default 24).

| Route | Answer |
|---|---|
| `GET /health` | `{"status": "ok"}`, or 503 when the database is unreachable |
| `GET /watch-sheet` | `WatchSheetView` |
| `GET /mentions/overview?hours` | `OverviewView` |
| `GET /mentions/timeline?hours&slice_minutes=60` | `list[TimelinePoint]`, empty slices omitted |
| `GET /mentions/share-of-voice?hours` | `list[ShareOfVoiceView]`, largest first |
| `GET /mentions/tone?hours` | `list[BrandToneView]` |
| `GET /mentions/watch-types?hours` | `list[WatchTypeCountView]` |
| `GET /mentions/history?days=30` | `list[DailyIndicatorView]` |
| `GET /items?hours&brand&source_type&tone&watch_type&search&limit=50&offset=0` | `ItemPageView`, newest first |
| `GET /sources/credibility?hours` | `list[SourceCredibilityView]` |
| `GET /trends?limit=30` | `list[TermTrendView]`, strongest rise first |
| `GET /graph?hours&maximum_nodes=60` | `ReplyGraphView` |
| `GET /alerts?status` | `list[AlertView]`, newest first |
| `PATCH /alerts/{id}` with `AlertVerdict` | `AlertView`; 404 if unknown |
| `GET /refinements` | `list[RefinementView]` |
| `POST /briefs` with `BriefRequest` | `BriefView`, status 201 |
| `GET /briefs` | `list[BriefView]`, newest first |
| `GET /briefs/{id}/pdf` | the PDF file; 404 if unknown |

## Privacy choices

- Author identifiers (DID) are replaced by a keyed code in step 3.
- The link to the original post is kept, because a veille must cite its
  sources. A Bluesky link contains the author's public identifier, so this is
  *pseudonymisation*, not anonymity. That is why items expire (step 6).
- When an author deletes a post, our copy is deleted too, if the collection is
  running at that moment. Otherwise it stays until it expires.
- Kafka deletes raw messages after about one day (`KAFKA_LOG_RETENTION_HOURS`). It
  deletes whole files, so we also make it start a new file every hour
  (`KAFKA_LOG_ROLL_HOURS`).

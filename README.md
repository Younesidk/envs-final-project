# Veille numérique en temps réel sur les assistants IA

Final project of the course *Économie Numérique et Veille Stratégique* (ENVS),
Licence 3, 2026–2027.

The application listens to public conversations (Bluesky) and to the press (RSS)
about AI assistants, and turns them into results a decision-maker can use:
mentions, part de voix, tone, rising terms, alerts and a one-page brief. It
follows the six steps of the veille process seen in class.

## The six steps

| Step of the course | Folder | What it does |
|---|---|---|
| 1. Définir les besoins | [`config/watch_sheet.yaml`](config/watch_sheet.yaml) | The question, the brands, the sources, the limits |
| 2. Collecter | [`step2_collect`](backend/pipelines/step2_collect/README.md) | Receives posts and articles |
| 3. Regrouper | [`step3_group`](backend/pipelines/step3_group/README.md) | Removes noise and copies, files the rest |
| 4. Analyser | [`step4_analyse`](backend/pipelines/step4_analyse/README.md) | Tone, credibility, signaux faibles, reply graph |
| 5. Diffuser | [`step5_diffuse`](backend/pipelines/step5_diffuse/README.md) | Figures for the screens, brief in PDF |
| 6. Stocker | [`step6_store`](backend/pipelines/step6_store/README.md) | Archives totals, expires texts, learns from verdicts |

How the parts fit together: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).
Rules for writing code: [AGENTS.md](AGENTS.md).

## Install (once)

You need [uv](https://docs.astral.sh/uv/) (Python), [Bun](https://bun.sh) (the
screens) and Docker Desktop.

```
uv sync --extra tone
bun install --cwd frontend
docker compose build
```

Then copy `.env.example` to `.env` and replace `change-me` by a secret of your own:
it protects the codes that stand for the authors.

The first analysis downloads the tone model (about 1.1 GB). Do it before the day
of the presentation.

## Run

There are two ways to start. Both show the screens on <http://127.0.0.1:5173>, and the API
describes itself at <http://127.0.0.1:8000/docs>. They use the same ports, so choose one.

**See the screens, with the data already collected.** Docker starts the database, the
queue, the API and the frontend. Nothing new is collected or analysed:

```
docker compose up -d              # add --build after a change in the code
docker compose down               # stops everything, and keeps the data
```

**Run the whole pipeline live.** Docker starts only the database and the queue, and
`start.py` starts the rest, including the collection and the analysis:

```
docker compose stop api frontend  # only if they are running
docker compose up -d database kafka
uv run python start.py            # Ctrl+C to stop
```

To change the screens and see each change at once, read
[frontend/README.md](frontend/README.md).

Rising terms need a few hours of history, so a live start shows none at first.

## Present without internet

Everything in "Install" must be done before, while you have internet: the libraries,
the tone model and the Docker images are then on your computer.

A day or less before the presentation, save the last 24 hours of conversations
(this takes about 15 minutes, and the file stays on your computer):

```
uv run python -m backend.run_pipeline record --hours 24
```

On the day, start with an empty database and replay the file:

```
docker compose down --volumes     # deletes the collected data and the alerts!
docker compose up -d database kafka
uv run python start.py --demo
```

The dates are moved so that the newest post is "now". Nothing else is changed.

**Start about 15 minutes before you speak.** The volumes appear at once and the
first alerts after about two minutes, but the tone model reads only 10 to 20 posts
per second: a full day (6,500 posts in our test) takes about 10 minutes.

## Check the code

```
uv run pytest
uv run ruff check .
bun run --cwd frontend typecheck
bun run --cwd frontend test
```

The first two check the backend, the last two the frontend.

## Measure the quality of the tone model

The tone is an estimate. To know how often it is right, label 100 posts by hand:

```
uv run python -m backend.pipelines.step4_analyse.tone_evaluation export
uv run python -m backend.pipelines.step4_analyse.tone_evaluation score
```

## Known limits

- Bluesky users do not represent the general public.
- The tone model misses irony, and reads some neutral announcements as positive.
- Credibility marks come from simple rules and from the team's own starting marks.
- Author codes are *pseudonymes*: the link to a post still leads to its author.

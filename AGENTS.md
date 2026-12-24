# AGENTS.md: rules for everyone who writes code here

These rules apply to humans and AI agents alike. Read this file, then
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), before changing anything.

## Rule number 1 (strict): the code must be super human-readable

A Licence 3 student who has never seen this project must be able to open any
file and understand it from top to bottom, without asking anyone.
**When clever and clear disagree, choose clear.** Code that works but is hard
to read is not finished.

### Naming
- Use full words: `published_at`, not `pub_dt`. No abbreviations except common
  ones (`url`, `id`, `api`, `rss`, `pdf`).
- Functions are verbs (`remove_duplicates`), classes are nouns
  (`BlueskyCollector`), booleans are questions (`is_duplicate`, `has_link`).
- Give numbers a name: `MAXIMUM_HASHTAGS = 5`, never a bare `5` in the logic.

### Structure
- One file has one job. If the job needs the word "and", split the file.
- Keep functions short (about 30 lines at most) and at one level of detail.
- Return early instead of nesting `if` inside `if` inside `if`.
- Put the main function or class where the reader needs it first, helpers below.
- Prefer plain functions and dataclasses. No metaprogramming, no nested
  comprehensions, no one-line tricks.
- Add type hints to every function parameter and return value.

### TypeScript (`frontend/`)
The rules of this file apply there too, with the habits of the language:
- Functions and variables in `camelCase`, components and types in `PascalCase`.
- A `/** ... */` comment plays the part of the docstring, at the top of every file and
  on every exported function.
- Type every parameter. Never use `any`. The return type may be left out when it is
  obvious, as for a component.
- One component has one job. Follow [frontend/DESIGN.md](frontend/DESIGN.md) for
  everything the user sees.
- Use Bun only (`bun install`, `bun run`): no npm, no yarn, no second lock file.

### Documentation
- **Every file** starts with a docstring that answers: What does this file do?
  Where does it sit in the pipeline? Which course concept does it apply
  (chapter and section), if any?
- **Every public function and class** has a docstring in plain English: what it
  does, and anything surprising about its inputs or result. Add a small example
  when it helps.
- Every folder that holds a pipeline step has a short `README.md`.

### Comments
- Comment the **why**: the reason for a rule, a threshold or a workaround.
- Introduce each logical block of a longer function with a one-line comment, so
  that reading only the comments tells the story.
- Do not repeat the code. `counter += 1  # add one` is noise.
- A comment that is no longer true is a bug. Update it with the code.

### Language
- Code, comments and docs: simple English.
- Course terms stay in French, as Pr Nacer wrote them (*signaux faibles*).
- Every text of the frontend is written in French (the default, with correct
  accents) and in English, side by side: `say('Alertes', 'Alerts')`. See
  `frontend/src/language/`.
- What the backend writes for the user (alerts, briefs, errors): French. When you change
  one of these sentences, change its English in `frontend/src/language/backendText/`.

## Rule number 2: respect the architecture

- **MVC.** Models hold data, controllers answer HTTP requests, views display.
  A controller contains no business logic. The React frontend talks only to
  the API, through `frontend/src/api/client.ts`: it never opens the database.
- **One folder per course step** in `backend/pipelines/`. A step never imports
  code from another step (except the watch sheet of step 1, which drives them
  all). They communicate through the queue or the database.
- Shared code lives in `backend/core/` and `backend/models/`.

## Rule number 3: be honest with the data

- Never invent data or hide a failure. If a source is down, log it and show it.
- Scores computed by simple rules are described as estimates, never as facts.
- Public data only. Author identifiers are replaced by a code before storage.
- Never log the full text of a post or its author's identifier.

## Rule number 4: test what you write

- Backend tests live in `tests/`, frontend tests in `frontend/tests/`. They are named
  as sentences: `test_a_deleted_post_is_removed`, `'an unknown stored period is ignored'`.
- Unit tests need no internet, no Docker and no AI model. Those of the frontend need no
  API and no browser either.
- Run these commands before saying you are done:

```
uv run pytest
uv run ruff check .
bun run --cwd frontend typecheck
bun run --cwd frontend test
```

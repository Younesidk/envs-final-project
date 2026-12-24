# Frontend: the views (V of MVC)

A React app, in French or in English (choice in the menu). It shows the data and sends the
decisions of the analyst. It knows only the HTTP API: it never opens the database.

```
uv run uvicorn backend.main:app     # first terminal, project folder: the API
cd frontend
bun install                         # only the first time
bun run dev                         # second terminal: http://127.0.0.1:5173
```

`docker compose up -d` also starts the API and the built frontend, on the same ports. To
work on the screens, keep its API and replace its frontend: `docker compose stop frontend`,
then `bun run dev`.

| Command | What it does |
|---|---|
| `bun run dev` | Serves the source files. The page follows each change at once |
| `bun run start` | Builds the app, then serves the result at the same address |
| `bun run build` | Checks the types, then builds into `dist/` |
| `bun run typecheck` | Checks the types of `src/`, `server/` and `tests/` |
| `bun run test` | Runs the tests. They need no API and no browser |

The browser only talks to `http://127.0.0.1:5173`. This server passes the requests under
`/api` on to the API, at the address of `VEILLE_API_URL` (from the environment or from the
`.env` file of the project folder; `http://127.0.0.1:8000` by default).

| File or folder | Job |
|---|---|
| `DESIGN.md` | The rules of the screens: read it before you change one |
| `server/apiProxy.ts` | Passes the requests on to the API |
| `src/routes.tsx` | Links each address to its page |
| `src/api/` | `client.ts` is the only file that uses the network. `queries.ts` has the hooks |
| `src/language/` | The two languages, the numbers and dates, the words for the codes of the API |
| `src/settings/` | The choices of the user: theme, period, automatic refresh |
| `src/design/` | The colours, the sizes and the font |
| `src/layout/` | The menu, the header of a page, a section |
| `src/ui/` | Buttons, fields, tables, messages, one publication |
| `src/charts/` | The charts that several pages share, and the colours of the brands |
| `src/pages/` | One folder per page. A page uses the folders above, never another page |

## To add a page

1. Create `src/pages/my-page/MyPage.tsx`. It starts with a `<PageHeader>`.
2. Read the data with a hook of `src/api/queries.ts`, and put the block inside
   `<QueryBoundary queries={[...]}>`: it handles the waiting and the errors. Blocks that
   appear together share one boundary, so that a stopped API is explained once.
3. Say what to do when there is no data (`EmptyMessage`). Never show an example as if it
   were real.
4. Add its address and its name in `src/layout/menu.ts`, and a line in `src/routes.tsx`.
5. Test it with `renderPage`, with data, without data and with a stopped API.

## Two languages

Write both versions of a text side by side: `say('Alertes', 'Alerts')`. Call `say` while
the page is drawn, never in a constant at the top of a file: write a pair there,
`['Alertes', 'Alerts']`, and call `say(...pair)` later. `say` also keeps ":", "?" and "%"
attached to the word before. For a text of the API, call `preventBadLineBreaks`.

Use the words of the "English terms" table in [DESIGN.md](DESIGN.md).

The backend writes alerts, suggestions and briefs in French, with fixed sentences.
`src/language/backendText/` recognises them and says the same thing in English: when a
sentence changes in the backend, change it there too. A sentence that it does not know is
shown in French, and so is the PDF. The watch sheet carries its own English texts (`english:`
in `config/watch_sheet.yaml`). Posts and the notes of the analyst keep their own language.

## Two rules for what is shown

- Posts and rising terms are written by strangers. React shows a text as plain characters:
  never use `dangerouslySetInnerHTML`. Links go through `ExternalLink`, which refuses an
  address that could run code.
- A brand gets its colour from `useBrandColours`, on every page.

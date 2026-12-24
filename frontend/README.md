# Frontend: the views (V of MVC)

A Streamlit app, in French or in English (choice in the sidebar). It shows the data and sends the decisions of the
analyst. It knows only the HTTP API: it never imports `backend`.

```
uv run uvicorn backend.main:app          # first terminal: the API
uv run streamlit run frontend/app.py     # second terminal: this app
```

| File or folder | Job |
|---|---|
| `app.py` | Entry point: menu grouped by course step, period, automatic refresh |
| `api_client.py` | One function per API route. The only file that uses the network |
| `settings.py` | Address of the API (`VEILLE_API_URL`) |
| `views/` | One file per page, each with a `show` function |
| `components/` | What several pages share: charts, colours, language, labels and dates |

## To add a page

1. Create `views/my_page.py` with a `show()` function.
2. Put the calls to the API inside `with friendly_api_errors():`.
3. Say what to do when there is no data. Never show an example as if it were real.
4. Add an `st.Page` line and a menu line in `app.py`.
5. Add the page to `PAGES` in `tests/test_frontend_views.py`.

## Two languages

Write both versions of a text side by side: `st.title(say("Alertes", "Alerts"))`.
Call `say` while the page is drawn, never in a constant at the top of a file. Give a
`key` to each widget, so that its value survives a change of language. When its choices
are translated too, add the key to `KEYS_OF_TRANSLATED_CHOICES` in `language.py`.

Posts keep their own language. Alerts, briefs and the watch sheet come from the
backend in French, and the page says so to an English reader.

## Two rules for what is shown

- Posts and rising terms are written by strangers. Show them with `st.text` or the
  functions of `components/untrusted_text.py`, never with `st.write`.
- A brand gets its colour from `components/colours.py`, on every page.

# Step 1: Définir les besoins

**Course:** Chapter 2, §3.1.1.

Before collecting anything, we write down who needs to know what. The answer is
the *watch sheet*, [`config/watch_sheet.yaml`](../../../config/watch_sheet.yaml).

| File | Job |
|---|---|
| `watch_sheet.py` | Reads the sheet, checks it, and gives it to the other steps |

**In:** a YAML file written by the team. **Out:** a `WatchSheet` object.

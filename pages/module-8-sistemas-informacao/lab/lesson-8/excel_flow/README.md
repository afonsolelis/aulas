# An Excel workbook consumed by a Prefect flow

A short example for Lesson 8: one file, `flow_excel.py`, reads the Olist sample of Module 11 (`pages/module-11-eng-software/assets/olist/olist-amostra.xlsx`) and turns two of its sheets into two marts.

| Task | What it does | Option worth showing |
|---|---|---|
| `read-orders`, `read-order_payments` | one sheet each, read at the same time | `retries=2`, because a workbook open in Excel is locked for a moment |
| `check` | unique `order_id`, every payment with a value | a failure here leaves the marts `NotReady` and nothing is written |
| `delivery_by_month`, `payments_by_type` | cast the text of the cells and aggregate in DuckDB, at the same time | `wait_for=[checked]`, a dependency without data |
| `publish` | `out/*.csv` and a Markdown artifact of the run | the artifact appears in the tab Artifacts of the UI |

## Run

The dependencies are declared at the top of the file, so `uv` installs them on the first run.

```bash
uv run flow_excel.py
```

Without a server the flow starts a temporary one and the run takes about three seconds. To watch it in the UI, start the server in one terminal and point the flow to it in another:

```bash
uvx --from 'prefect>=3.4,<4' prefect server start          # http://127.0.0.1:4200
PREFECT_API_URL=http://127.0.0.1:4200/api uv run flow_excel.py
```

## Break it in class

Each sheet of the sample was drawn on its own, so `order_items` has 1,968 rows whose order is not in `orders`. Adding that rule to `check` makes the flow fail at the check, with both marts `NotReady`, which shows in the graph that a quality rule placed before the writes protects them.

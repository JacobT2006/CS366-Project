# Project AI Decisions and Implementation Notes

- The primary interface is the Tkinter desktop application in `python/guiFrontEnd.py`, modeled on `requiredInfo/mockInterface.png`.
- The original terminal application remains available with `./runScript.sh --terminal`.
- The default launcher uses the Tkinter interface with `./runScript.sh`.
- Local database settings are loaded from `.env`; `.env.example` documents the required variables.
- Custom SQL in the GUI is limited to read-only statements (`SELECT`, `WITH`, `SHOW`, `DESCRIBE`, `DESC`, and `EXPLAIN`).
- Store maintenance supports add and delete operations. A store with referenced sales is protected by the foreign key.
- The mockup's store summary is implemented from live `stores`, `sales`, `sale_items`, and `products` data.
- The application exposes the ten annotated reports in `sql/queries.sql`.
- `sql/InsertTables.sql` creates two views: `vw_store_sales` and `vw_product_catalog`.
- `sql/indexes.sql` contains three or more secondary indexes for the Checkpoint 4 performance comparison.
- The GUI is a desktop application and requires a Python runtime with Tkinter support. The project virtual environment is not self-contained for Tkinter on the current macOS Python, so the run script should be launched with a Python installation that provides `_tkinter`.

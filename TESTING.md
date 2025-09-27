Running tests
----------------

This project uses pytest for tests. Tests create a temporary SQLite database and set the `MHS_DB_PATH` environment variable so they don't touch the development database.

Install test dependencies:

```bash
python3 -m pip install -r requirements.txt
```

Run tests:

```bash
pytest -q
```

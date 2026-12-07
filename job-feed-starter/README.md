# job-feed-starter

A small Python job feed built around the 325 fictional posts in `data/jobs.json`.

## Run tests

```bash
python -m pip install pytest
python -m pytest -q
```

## Run the backend API

No web framework or third-party runtime dependency is required:

```bash
python app.py
```

Then open `http://127.0.0.1:8000/jobs?city=Pune&q=analyst`.

- `city` is optional and accepts known city aliases (for example, `Bangalore`).
- `q` is an optional case-insensitive substring match against the job title.
- Fresher-only results are returned by default; use `fresher_only=false` to include all posts.
- Results are sorted by `posted_on`, newest first.

The API is implemented with Python's standard-library WSGI server.

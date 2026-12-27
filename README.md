# CampusFind

A campus lost and found web app built with Python, Flask and SQLite, using hand-written data structures and algorithms.

**GitHub Repository:** https://github.com/shreeshavasishtacu/Campus_Find  
**Live URL:** Pending Render deployment (see [Deploy on Render](#deploy-on-render))

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export REVIEWER_PASSWORD=choose-a-password
export SECRET_KEY=choose-a-long-random-string
flask --app app run
```

On Windows PowerShell, activate with `.venv\Scripts\activate` and set variables with `$env:REVIEWER_PASSWORD="..."`.

The database is created and seeded with synthetic records on first run.

Run the tests with `python tests.py`.

## Features

- Report lost and found items
- Search by name, category, ID or exact name
- Bubble sort and insertion sort by name or date
- Match suggestions with reasons (a suggestion is not proof of ownership)
- Claims reviewed in first-in, first-out order
- Performance page at `/performance`

Editing, deleting, undo and claim review need reviewer sign-in on the Reviewer page.

## DSA logic

| Structure or algorithm | Use | Time |
|---|---|---|
| Linked list | Active records | append O(1), remove O(n) |
| Hash table with chaining | ID, name and found-category indexes | O(1) average, O(n) worst |
| Stack | Undo delete | O(1) |
| Queue | Pending claims | O(1) |
| Linear search | Name or category search | O(n) |
| Bubble and insertion sort | Ordering records | O(n²) worst, O(n) best |

## Deploy on Render

- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app --workers 1`
- Environment variables: `REVIEWER_PASSWORD`, `SECRET_KEY`

## Limitations

- On Render's free tier the SQLite file is wiped on restart, and the app reseeds.
- There is one shared reviewer password and no limit on attempts.

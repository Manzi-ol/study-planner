# Study Planner

> Project #52 - [Manzi's 100 GitHub Projects Roadmap](https://github.com/Manzi-ol)

Give it your topics, how many hours a day you can study, and the exam date. It
builds a day-by-day plan that spreads every topic across the calendar, rotates
the study focus, and fills leftover time with review.

## Features

- Weighted topic allocation (difficulty 1-5)
- Day-by-day schedule with dates and weekdays
- Rotating focus: learn, practice, active recall, past papers
- Extra time becomes review instead of idle hours
- Validation for empty topics, bad hours and past exam dates
- JSON API plus a web UI

## Install and run

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate      # macOS / Linux
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000.

## API

`POST /api/plan`

```json
{
  "topics": [
    {"name": "Algebra", "weight": 5},
    {"name": "Biology", "weight": 3}
  ],
  "hours_per_day": 2.5,
  "exam_date": "2026-06-20",
  "start_date": "2026-06-01"
}
```

Topics may also be plain strings. The response contains `schedule` (one entry per
day, each with sessions), `topic_hours`, and totals.

## How allocation works

Each topic gets a share of `days * hours_per_day` proportional to its weight,
rounded to 15-minute blocks. Days are filled in a rotating order so no topic
always lands at the end of an evening. Sessions are capped at 2 hours.

## Test

```bash
python -m unittest -v
```

## Layout

| File | Purpose |
|------|---------|
| `planner.py` | Scheduling logic |
| `app.py` | Flask routes |
| `templates/index.html` | Web UI |
| `test_planner.py` | Tests |

---

Built by [Manzi](https://github.com/Manzi-ol) - Phase 3: AI-Powered.

## Deploy

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Manzi-ol/study-planner)

The repo ships a `render.yaml` blueprint, a `Procfile`, and a `Dockerfile`, so it can run on any container host:

```bash
docker build -t study-planner .
docker run -p 8000:8000 -e PORT=8000 study-planner
```

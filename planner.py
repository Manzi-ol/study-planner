"""Day-by-day study scheduling.

Project #52 - Manzi's 100 GitHub Projects Roadmap
"""
from __future__ import annotations

from datetime import date, timedelta

FOCUS_ROTATION = [
    "Learn fundamentals",
    "Practice problems",
    "Active recall",
    "Past paper questions",
]

MAX_BLOCK_HOURS = 2.0


def _quarter(value):
    return round(value * 4) / 4


def normalize_topics(topics):
    """Accept strings or dicts and return [{name, weight}] with unique names."""
    if not isinstance(topics, list) or not topics:
        raise ValueError("Add at least one topic.")
    cleaned = []
    seen = set()
    for item in topics:
        if isinstance(item, dict):
            name = str(item.get("name", "")).strip()
            try:
                weight = int(item.get("weight", 3))
            except (TypeError, ValueError):
                raise ValueError("Topic weight must be a whole number from 1 to 5.")
        else:
            name = str(item).strip()
            weight = 3
        if not name:
            raise ValueError("Topic names cannot be empty.")
        if not 1 <= weight <= 5:
            raise ValueError("Topic weight must be between 1 and 5.")
        key = name.lower()
        if key in seen:
            continue
        seen.add(key)
        cleaned.append({"name": name, "weight": weight})
    return cleaned


def _allocate(topics, total_hours):
    total_weight = sum(t["weight"] for t in topics)
    quotas = {}
    for topic in topics:
        quotas[topic["name"]] = _quarter(total_hours * topic["weight"] / total_weight)

    # Keep quotas inside the available time.
    guard = 0
    while sum(quotas.values()) > total_hours and guard < 1000:
        name = max(quotas, key=lambda key: quotas[key])
        if quotas[name] <= 0.25:
            break
        quotas[name] = _quarter(quotas[name] - 0.25)
        guard += 1
    return quotas


def plan(topics, hours_per_day, exam_date, start_date=None):
    """Build a schedule from topics, daily capacity and an exam date."""
    cleaned = normalize_topics(topics)
    try:
        hours = float(hours_per_day)
    except (TypeError, ValueError):
        raise ValueError("Hours per day must be a number.")
    if not 0.5 <= hours <= 12:
        raise ValueError("Hours per day must be between 0.5 and 12.")

    try:
        exam = date.fromisoformat(str(exam_date))
    except ValueError:
        raise ValueError("Exam date must be YYYY-MM-DD.")
    start = date.fromisoformat(str(start_date)) if start_date else date.today()
    days = (exam - start).days
    if days < 1:
        raise ValueError("Exam date must be at least one day after the start date.")
    if days > 365:
        raise ValueError("Plans longer than 365 days are not supported.")

    total_capacity = _quarter(days * hours)
    remaining = _allocate(cleaned, total_capacity)
    allocated = dict(remaining)
    names = [t["name"] for t in cleaned]

    schedule = []
    for index in range(days):
        current = start + timedelta(days=index)
        capacity = hours
        sessions = []
        rotated = names[index % len(names):] + names[: index % len(names)]
        for name in rotated:
            if capacity < 0.25:
                break
            if remaining.get(name, 0) < 0.25:
                continue
            block = min(remaining[name], capacity, MAX_BLOCK_HOURS)
            block = _quarter(block)
            if block < 0.25:
                continue
            sessions.append(
                {
                    "topic": name,
                    "hours": block,
                    "focus": FOCUS_ROTATION[(index + len(sessions)) % len(FOCUS_ROTATION)],
                }
            )
            remaining[name] = _quarter(remaining[name] - block)
            capacity = _quarter(capacity - block)
        if capacity >= 0.25:
            sessions.append(
                {
                    "topic": "Review and practice",
                    "hours": _quarter(capacity),
                    "focus": "Mixed recall",
                }
            )
        schedule.append(
            {
                "date": current.isoformat(),
                "weekday": current.strftime("%A"),
                "sessions": sessions,
                "total_hours": _quarter(sum(s["hours"] for s in sessions)),
            }
        )

    return {
        "start": start.isoformat(),
        "exam": exam.isoformat(),
        "days": days,
        "hours_per_day": hours,
        "total_hours": _quarter(sum(day["total_hours"] for day in schedule)),
        "topic_hours": allocated,
        "schedule": schedule,
    }
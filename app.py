"""Flask web app for the study planner.

Project #52 - Manzi's 100 GitHub Projects Roadmap
"""
from __future__ import annotations

import os

from flask import Flask, jsonify, render_template, request

from planner import plan

app = Flask(__name__)


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/plan")
def create_plan():
    data = request.get_json(silent=True) or {}
    topics = data.get("topics")
    if isinstance(topics, str):
        topics = [line for line in topics.replace(",", "\n").splitlines() if line.strip()]
    try:
        result = plan(
            topics,
            data.get("hours_per_day", 2),
            data.get("exam_date"),
            data.get("start_date") or None,
        )
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True, port=int(os.environ.get("PORT", "5000")))
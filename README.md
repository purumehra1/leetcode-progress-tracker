# 🟩 LeetCode Progress Tracker

A self-contained **Streamlit** dashboard to track, analyze, and plan your
LeetCode practice - built for coding-interview prep. **No API keys, no login,
no internet required.** It ships with a realistic synthetic practice history so
you can explore it immediately, and lets you log your own solves to a local CSV.

## ✨ Features

The app is organized into four sections:

### 📊 Dashboard
- Headline metrics: problems solved, submissions, acceptance rate, **current
  streak**, and total hours practiced.
- Solved-by-difficulty breakdown (Easy / Medium / Hard) with LeetCode colors.
- Cumulative progress area chart over time.
- GitHub-style **activity heatmap** for the last 26 weeks, plus longest-streak
  and busiest-day callouts.

### 🧩 Topic Analysis
- Problems solved per topic.
- A **strength signal** that surfaces your weakest topics using acceptance rate
  and average attempts.
- A sortable detail table with avg time, attempts, and acceptance per topic.

### 🎯 Study Plan and Goals
- A configurable **weekly goal** with live progress against the last 7 days.
- Your difficulty mix vs. a recommended Easy/Medium/Hard balance.
- **Recommended next problems**, biased toward your under-practiced difficulty
  and unsolved problems.

### ✍️ Log a Solve
- A form to log new solves (saved to `solves.csv`).
- Bulk **CSV import**.
- A table of your most recent solves.

The sidebar adds **date / difficulty filters**, **CSV export**, and a **reset to
demo data** button.

## 🚀 Getting started

```bash
# 1. (optional) create a virtual environment
python -m venv .venv && source .venv/bin/activate

# 2. install dependencies
pip install -r requirements.txt

# 3. run the app
streamlit run app.py
```

Then open the URL Streamlit prints (default http://localhost:8501).

## 🗃️ Data

- On first run the app generates **synthetic demo data** (180 days of practice).
- As soon as you log a solve or import a CSV, your data is written to
  `solves.csv` next to `app.py` and used from then on.
- Use **Reset to demo data** in the sidebar to delete `solves.csv` and return to
  the synthetic dataset.

### CSV format

If you want to import your own history, use these columns:

| column           | type    | example       |
|------------------|---------|---------------|
| `date`           | date    | 2026-05-01    |
| `problem_id`     | int     | 1             |
| `title`          | string  | Two Sum       |
| `difficulty`     | string  | Easy          |
| `topic`          | string  | Array         |
| `status`         | string  | Accepted      |
| `time_spent_min` | int     | 15            |
| `attempts`       | int     | 1             |

`status` is either `Accepted` or `Attempted`. Missing optional columns are
filled with sensible defaults on import.

## 🔒 Privacy

Everything runs locally. No accounts, no network calls, no telemetry - your
practice data never leaves your machine.

## 🛠️ Tech

Built with Streamlit, pandas, and numpy. Charts use Streamlit's native chart
API; the topic heatmap uses pandas' matplotlib-backed gradient styling.

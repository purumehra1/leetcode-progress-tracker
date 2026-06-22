"""
LeetCode Progress Tracker
=========================
A self-contained Streamlit app to track, analyze, and visualize your
LeetCode practice. No API keys required - it ships with a realistic
synthetic dataset and lets you log your own solves locally (CSV).

Run with:
    streamlit run app.py
"""

from __future__ import annotations

import io
import os
from datetime import date, timedelta

import numpy as np
import pandas as pd
import streamlit as st

# --------------------------------------------------------------------------- #
# Constants and configuration
# --------------------------------------------------------------------------- #

DATA_FILE = os.path.join(os.path.dirname(__file__), "solves.csv")

DIFFICULTIES = ["Easy", "Medium", "Hard"]
DIFFICULTY_COLORS = dict([("Easy", "#00b8a3"), ("Medium", "#ffc01e"), ("Hard", "#ff375f")])

TOPICS = [
    "Array", "String", "Hash Table", "Dynamic Programming", "Math",
    "Sorting", "Greedy", "Depth-First Search", "Binary Search",
    "Breadth-First Search", "Tree", "Two Pointers", "Stack",
    "Backtracking", "Linked List", "Heap (Priority Queue)", "Graph",
    "Sliding Window", "Bit Manipulation", "Trie", "Recursion",
    "Matrix", "Binary Tree", "Union Find", "Design",
]

RECOMMENDED_MIX = dict([("Easy", 0.30), ("Medium", 0.55), ("Hard", 0.15)])

st.set_page_config(
    page_title="LeetCode Progress Tracker",
    page_icon="🟩",
    layout="wide",
    initial_sidebar_state="expanded",
)


# --------------------------------------------------------------------------- #
# Data layer
# --------------------------------------------------------------------------- #

def _problem_catalog(rng):
    """Build a small synthetic catalog of problems with stable attributes."""
    titles = [
        "Two Sum", "Add Two Numbers", "Longest Substring", "Median of Arrays",
        "Longest Palindrome", "Zigzag Conversion", "Reverse Integer",
        "String to Integer", "Palindrome Number", "Regex Matching",
        "Container With Most Water", "Integer to Roman", "Roman to Integer",
        "Longest Common Prefix", "3Sum", "3Sum Closest", "Letter Combinations",
        "4Sum", "Remove Nth Node", "Valid Parentheses", "Merge Two Lists",
        "Generate Parentheses", "Merge k Lists", "Swap Nodes in Pairs",
        "Reverse Nodes in k-Group", "Remove Duplicates", "Remove Element",
        "Find the Index", "Divide Two Integers", "Substring Concatenation",
        "Next Permutation", "Longest Valid Parentheses", "Search Rotated Array",
        "Find First and Last", "Search Insert Position", "Valid Sudoku",
        "Sudoku Solver", "Count and Say", "Combination Sum", "Combination Sum II",
        "First Missing Positive", "Trapping Rain Water", "Multiply Strings",
        "Wildcard Matching", "Jump Game II", "Permutations", "Permutations II",
        "Rotate Image", "Group Anagrams", "Pow(x, n)", "N-Queens",
        "Maximum Subarray", "Spiral Matrix", "Jump Game", "Merge Intervals",
        "Insert Interval", "Length of Last Word", "Spiral Matrix II",
        "Permutation Sequence", "Rotate List", "Unique Paths",
        "Minimum Path Sum", "Climbing Stairs", "Edit Distance", "Set Matrix Zeroes",
        "Search a 2D Matrix", "Sort Colors", "Minimum Window Substring",
        "Subsets", "Word Search", "Decode Ways", "Validate BST",
        "Symmetric Tree", "Level Order Traversal", "Max Depth of Tree",
        "Construct Tree", "Path Sum", "Pascal's Triangle", "Best Time to Buy",
        "Word Ladder", "Longest Consecutive", "Surrounded Regions",
        "Palindrome Partitioning", "Gas Station", "Single Number",
        "Copy List with Pointers", "Word Break", "Linked List Cycle",
        "LRU Cache", "Min Stack", "Find Peak Element", "Majority Element",
        "House Robber", "Number of Islands", "Course Schedule",
        "Implement Trie", "Kth Largest Element", "Maximal Square",
        "Invert Binary Tree", "Kth Smallest in BST", "Sliding Window Maximum",
        "Product Except Self", "Meeting Rooms II", "Coin Change",
    ]
    n = len(titles)
    diff = rng.choice(DIFFICULTIES, size=n, p=[0.28, 0.52, 0.20])
    topics = [", ".join(rng.choice(TOPICS, size=rng.integers(1, 4), replace=False))
              for _ in range(n)]
    acceptance = np.round(rng.uniform(25, 75, size=n), 1)
    return pd.DataFrame(dict([
        ("problem_id", np.arange(1, n + 1)),
        ("title", titles),
        ("difficulty", diff),
        ("topics", topics),
        ("acceptance_rate", acceptance),
    ]))


def generate_synthetic_solves(seed=7, days=180):
    """Generate a realistic practice history over the past N days."""
    rng = np.random.default_rng(seed)
    catalog = _problem_catalog(rng)

    rows = []
    start = date.today() - timedelta(days=days)
    for d in range(days + 1):
        day = start + timedelta(days=d)
        weekday = day.weekday()
        base = 2.2 if weekday < 5 else 1.1
        if rng.random() < 0.22:
            count = 0
        else:
            count = rng.poisson(base)
        for _ in range(int(count)):
            prob = catalog.iloc[rng.integers(0, len(catalog))]
            diff = prob["difficulty"]
            status = rng.choice(["Accepted", "Attempted"], p=[0.82, 0.18])
            base_time = dict([("Easy", 12), ("Medium", 28), ("Hard", 52)])[diff]
            time_spent = max(3, int(rng.normal(base_time, base_time * 0.35)))
            won = status == "Accepted" and rng.random() < 0.6
            attempts = 1 if won else int(rng.integers(1, 5))
            rows.append(dict([
                ("date", day.isoformat()),
                ("problem_id", int(prob["problem_id"])),
                ("title", prob["title"]),
                ("difficulty", diff),
                ("topic", prob["topics"].split(", ")[0]),
                ("status", status),
                ("time_spent_min", time_spent),
                ("attempts", attempts),
            ]))

    df = pd.DataFrame(rows)
    if df.empty:
        df = pd.DataFrame(columns=[
            "date", "problem_id", "title", "difficulty", "topic",
            "status", "time_spent_min", "attempts",
        ])
    return df


def load_data():
    """Load solves from CSV if present, else generate synthetic data."""
    if os.path.exists(DATA_FILE):
        try:
            df = pd.read_csv(DATA_FILE)
            if not df.empty:
                return _normalize(df)
        except Exception:
            pass
    return _normalize(generate_synthetic_solves())


def _normalize(df):
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"]).dt.date
    for col, default in [("attempts", 1), ("time_spent_min", 0)]:
        if col not in df.columns:
            df[col] = default
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(default).astype(int)
    if "status" not in df.columns:
        df["status"] = "Accepted"
    return df.sort_values("date").reset_index(drop=True)


def save_data(df):
    out = df.copy()
    out["date"] = pd.to_datetime(out["date"]).dt.strftime("%Y-%m-%d")
    out.to_csv(DATA_FILE, index=False)


# --------------------------------------------------------------------------- #
# Metric helpers
# --------------------------------------------------------------------------- #

def solved_unique(df):
    """One row per uniquely-solved (Accepted) problem."""
    acc = df[df["status"] == "Accepted"]
    return acc.drop_duplicates(subset="problem_id", keep="first")


def compute_streaks(df):
    """Return current and longest streaks in days with at least one solve."""
    if df.empty:
        return 0, 0
    days = sorted(set(df["date"]))
    day_set = set(days)
    longest = cur = 1
    for i in range(1, len(days)):
        if days[i] - days[i - 1] == timedelta(days=1):
            cur += 1
            longest = max(longest, cur)
        else:
            cur = 1
    today = date.today()
    current = 0
    probe = today
    if probe not in day_set:
        probe = today - timedelta(days=1)
    while probe in day_set:
        current += 1
        probe -= timedelta(days=1)
    return current, longest


def activity_heatmap_frame(df, weeks=26):
    """Build a weekday-by-week matrix of solve counts (GitHub-style)."""
    end = date.today()
    start = end - timedelta(weeks=weeks)
    counts = df.groupby("date").size()
    grid = dict()
    cur = start - timedelta(days=start.weekday())
    week_idx = 0
    while cur <= end:
        for wd in range(7):
            day = cur + timedelta(days=wd)
            grid.setdefault(wd, dict())[week_idx] = int(counts.get(day, 0))
        cur += timedelta(days=7)
        week_idx += 1
    weekdays = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    mat = pd.DataFrame(grid).T
    mat.index = weekdays[: len(mat)]
    return mat


# --------------------------------------------------------------------------- #
# Sidebar
# --------------------------------------------------------------------------- #

def sidebar(df):
    st.sidebar.title("🟩 LeetCode Tracker")
    st.sidebar.caption("Track, analyze and plan your practice.")

    using_synth = not os.path.exists(DATA_FILE)
    if using_synth:
        st.sidebar.info("Showing **synthetic demo data**. Log a solve or "
                        "import a CSV to use your own.")

    st.sidebar.subheader("Filters")
    min_d, max_d = df["date"].min(), df["date"].max()
    date_range = st.sidebar.date_input(
        "Date range",
        value=(min_d, max_d),
        min_value=min_d,
        max_value=max_d,
    )
    if isinstance(date_range, tuple) and len(date_range) == 2:
        lo, hi = date_range
    else:
        lo, hi = min_d, max_d

    diffs = st.sidebar.multiselect("Difficulty", DIFFICULTIES, default=DIFFICULTIES)

    mask = (df["date"] >= lo) & (df["date"] <= hi) & (df["difficulty"].isin(diffs))
    filtered = df[mask]

    st.sidebar.divider()
    st.sidebar.subheader("Data")
    csv_buf = io.StringIO()
    export = df.copy()
    export["date"] = pd.to_datetime(export["date"]).dt.strftime("%Y-%m-%d")
    export.to_csv(csv_buf, index=False)
    st.sidebar.download_button(
        "⬇️ Export all solves (CSV)",
        data=csv_buf.getvalue(),
        file_name="leetcode_solves.csv",
        mime="text/csv",
        use_container_width=True,
    )
    if st.sidebar.button("🔄 Reset to demo data", use_container_width=True):
        if os.path.exists(DATA_FILE):
            os.remove(DATA_FILE)
        st.rerun()

    return filtered


# --------------------------------------------------------------------------- #
# Tab 1: Dashboard
# --------------------------------------------------------------------------- #

def tab_dashboard(df, full):
    st.header("📊 Dashboard")

    uniq = solved_unique(df)
    total_solved = len(uniq)
    total_submissions = len(df)
    accepted = len(df[df["status"] == "Accepted"])
    acc_rate = (accepted / total_submissions * 100) if total_submissions else 0
    current_streak, longest_streak = compute_streaks(full)
    total_time = df["time_spent_min"].sum()

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Problems Solved", "%d" % total_solved)
    c2.metric("Submissions", "%d" % total_submissions)
    c3.metric("Acceptance", "%.0f%%" % acc_rate)
    c4.metric("Current Streak", "%d 🔥" % current_streak)
    c5.metric("Hours Practiced", "%.1f" % (total_time / 60.0))

    st.divider()

    left, right = st.columns([1, 1])
    with left:
        st.subheader("Solved by Difficulty")
        by_diff = (uniq.groupby("difficulty").size()
                   .reindex(DIFFICULTIES).fillna(0).astype(int))
        bar = pd.DataFrame(dict([("Solved", by_diff)]))
        st.bar_chart(bar, color="#00b8a3", height=260)
        cols = st.columns(3)
        for col, d in zip(cols, DIFFICULTIES):
            col.markdown(
                "<span style='color:%s;font-weight:600'>● %s</span><br>"
                "<span style='font-size:1.6rem'>%d</span>"
                % (DIFFICULTY_COLORS[d], d, by_diff[d]),
                unsafe_allow_html=True,
            )

    with right:
        st.subheader("Cumulative Progress")
        acc = df[df["status"] == "Accepted"].drop_duplicates("problem_id")
        if not acc.empty:
            daily = acc.groupby("date").size().sort_index().cumsum()
            cum = pd.DataFrame(dict([("Total Solved", daily)]))
            st.area_chart(cum, height=300)
        else:
            st.info("No accepted solves in range.")

    st.divider()
    st.subheader("🗓️ Activity Heatmap (last 26 weeks)")
    mat = activity_heatmap_frame(full)
    st.dataframe(
        mat.style.background_gradient(cmap="Greens", axis=None)
        .format(lambda v: "%.0f" % v),
        use_container_width=True,
    )
    st.caption("Longest streak: **%d days** · Most active day: **%s**"
               % (longest_streak, _busiest_day(full)))


def _busiest_day(df):
    if df.empty:
        return "n/a"
    g = df.groupby("date").size()
    d = g.idxmax()
    return "%s (%d solves)" % (d.isoformat(), int(g.max()))


# --------------------------------------------------------------------------- #
# Tab 2: Topic Analysis
# --------------------------------------------------------------------------- #

def tab_topics(df):
    st.header("🧩 Topic Analysis")
    st.caption("Spot your strengths and the topics that need more reps.")

    if df.empty:
        st.info("No data in selected range.")
        return

    acc = df[df["status"] == "Accepted"]
    by_topic = acc.groupby("topic").agg(
        solved=("problem_id", "nunique"),
        submissions=("problem_id", "size"),
        avg_time=("time_spent_min", "mean"),
        avg_attempts=("attempts", "mean"),
    ).reset_index()

    all_topic = df.groupby("topic").agg(total=("status", "size")).reset_index()
    acc_topic = acc.groupby("topic").agg(acc=("status", "size")).reset_index()
    merged = all_topic.merge(acc_topic, on="topic", how="left").fillna(0)
    merged["acceptance"] = (merged["acc"] / merged["total"] * 100).round(0)
    by_topic = by_topic.merge(merged[["topic", "acceptance"]], on="topic", how="left")
    by_topic = by_topic.sort_values("solved", ascending=False)

    c1, c2 = st.columns([3, 2])
    with c1:
        st.subheader("Problems Solved per Topic")
        chart_df = by_topic.set_index("topic")[["solved"]]
        st.bar_chart(chart_df, color="#ffc01e", height=420)

    with c2:
        st.subheader("Strength Signal")
        st.caption("Lower acceptance and higher attempts means a weaker area.")
        weak = by_topic.copy()
        weak["weakness"] = (
            (100 - weak["acceptance"].fillna(0)) * 0.6
            + weak["avg_attempts"].fillna(1) * 8
        ).round(1)
        weakest = weak.sort_values("weakness", ascending=False).head(5)
        for _, r in weakest.iterrows():
            st.markdown(
                "**%s** - %d solved · %.0f%% acc · %.1f avg attempts"
                % (r["topic"], int(r["solved"]), r["acceptance"], r["avg_attempts"])
            )
            st.progress(min(1.0, r["weakness"] / 80.0))

    st.divider()
    st.subheader("Topic Detail")
    show = by_topic.rename(columns=dict([
        ("topic", "Topic"), ("solved", "Solved"), ("submissions", "Submissions"),
        ("avg_time", "Avg Time (min)"), ("avg_attempts", "Avg Attempts"),
        ("acceptance", "Acceptance %"),
    ]))
    show["Avg Time (min)"] = show["Avg Time (min)"].round(1)
    show["Avg Attempts"] = show["Avg Attempts"].round(2)
    st.dataframe(show, use_container_width=True, hide_index=True)


# --------------------------------------------------------------------------- #
# Tab 3: Study Plan and Goals
# --------------------------------------------------------------------------- #

def tab_plan(df, full):
    st.header("🎯 Study Plan and Goals")

    uniq = solved_unique(full)
    by_diff = (uniq.groupby("difficulty").size()
               .reindex(DIFFICULTIES).fillna(0).astype(int))
    total = int(by_diff.sum())

    st.subheader("Weekly Goal")
    goal = st.slider("Target problems per week", 3, 50, 14, step=1)

    week_ago = date.today() - timedelta(days=7)
    last_week = full[(full["date"] > week_ago) & (full["status"] == "Accepted")]
    done = int(last_week["problem_id"].nunique())
    pct = min(1.0, done / goal) if goal else 0.0
    st.progress(pct, text="%d / %d solved in the last 7 days" % (done, goal))
    if done >= goal:
        st.success("🎉 Weekly goal reached - keep the streak alive!")
    else:
        remaining = goal - done
        per_day = max(1.0, round(remaining / 7.0, 1))
        st.info("**%d** more to hit your weekly goal (about %s per day)."
                % (remaining, per_day))

    st.divider()
    st.subheader("Difficulty Mix vs. Recommended")
    cols = st.columns(3)
    for col, d in zip(cols, DIFFICULTIES):
        share = (by_diff[d] / total) if total else 0
        target = RECOMMENDED_MIX[d]
        delta = (share - target) * 100
        col.metric(
            d,
            "%.0f%%" % (share * 100),
            "%+.0f%% vs %d%% target" % (delta, int(target * 100)),
            delta_color="off",
        )
    mix_df = pd.DataFrame(dict([
        ("Your Mix", dict([(d, (by_diff[d] / total * 100 if total else 0)) for d in DIFFICULTIES])),
        ("Recommended", dict([(d, RECOMMENDED_MIX[d] * 100) for d in DIFFICULTIES])),
    ]))
    st.bar_chart(mix_df, height=260)

    st.divider()
    st.subheader("📌 Recommended Next Problems")
    st.caption("Suggestions skew toward your weaker difficulty balance and "
               "unsolved problems.")
    recs = _recommend(full)
    if recs.empty:
        st.info("You have solved everything in the demo catalog! 🏆")
    else:
        for _, r in recs.iterrows():
            color = DIFFICULTY_COLORS[r["difficulty"]]
            st.markdown(
                "<div style='padding:8px 12px;border-left:4px solid %s;"
                "margin-bottom:6px;background:rgba(128,128,128,0.06)'>"
                "<b>%s</b> &nbsp;<span style='color:%s'>%s</span><br>"
                "<span style='font-size:0.85rem;opacity:0.8'>%s · "
                "%s%% acceptance</span></div>"
                % (color, r["title"], color, r["difficulty"],
                   r["topics"], r["acceptance_rate"]),
                unsafe_allow_html=True,
            )


def _recommend(full, n=6):
    rng = np.random.default_rng(1)
    catalog = _problem_catalog(rng)
    solved_ids = set(solved_unique(full)["problem_id"])
    unsolved = catalog[~catalog["problem_id"].isin(solved_ids)]
    if unsolved.empty:
        return unsolved

    uniq = solved_unique(full)
    by_diff = (uniq.groupby("difficulty").size()
               .reindex(DIFFICULTIES).fillna(0).astype(int))
    total = max(1, int(by_diff.sum()))
    gaps = dict([(d, RECOMMENDED_MIX[d] - by_diff[d] / total) for d in DIFFICULTIES])
    order = sorted(DIFFICULTIES, key=lambda d: gaps[d], reverse=True)

    picks = []
    for d in order:
        pool = unsolved[unsolved["difficulty"] == d].sort_values(
            "acceptance_rate", ascending=False)
        picks.append(pool.head(max(1, n // 2)))
    out = pd.concat(picks).drop_duplicates("problem_id").head(n)
    return out


# --------------------------------------------------------------------------- #
# Tab 4: Log a Solve
# --------------------------------------------------------------------------- #

def tab_log(full):
    st.header("✍️ Log a Solve")
    st.caption("Add your own solves. Saved locally to solves.csv.")

    with st.form("log_form", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        title = c1.text_input("Problem title", placeholder="e.g. Two Sum")
        difficulty = c2.selectbox("Difficulty", DIFFICULTIES, index=1)
        topic = c3.selectbox("Primary topic", TOPICS)

        c4, c5, c6, c7 = st.columns(4)
        solve_date = c4.date_input("Date", value=date.today())
        status = c5.selectbox("Status", ["Accepted", "Attempted"])
        time_spent = c6.number_input("Time (min)", min_value=1, max_value=600, value=20)
        attempts = c7.number_input("Attempts", min_value=1, max_value=50, value=1)

        submitted = st.form_submit_button("➕ Add solve", use_container_width=True)
        if submitted:
            if not title.strip():
                st.error("Please enter a problem title.")
            else:
                new_id = _id_for_title(full, title.strip())
                row = dict([
                    ("date", pd.to_datetime(solve_date).date()),
                    ("problem_id", new_id),
                    ("title", title.strip()),
                    ("difficulty", difficulty),
                    ("topic", topic),
                    ("status", status),
                    ("time_spent_min", int(time_spent)),
                    ("attempts", int(attempts)),
                ])
                updated = pd.concat([full, pd.DataFrame([row])], ignore_index=True)
                save_data(updated)
                st.success("Logged **%s** (%s)." % (title.strip(), difficulty))
                st.rerun()

    st.divider()
    st.subheader("Import / Bulk")
    up = st.file_uploader("Import a CSV of solves", type="csv")
    if up is not None:
        try:
            imported = _normalize(pd.read_csv(up))
            merged = pd.concat([full, imported], ignore_index=True)
            save_data(merged)
            st.success("Imported %d rows." % len(imported))
            st.rerun()
        except Exception as e:
            st.error("Could not import: %s" % e)

    st.divider()
    st.subheader("Recent Solves")
    recent = full.sort_values("date", ascending=False).head(25)
    st.dataframe(
        recent[["date", "title", "difficulty", "topic", "status",
                "time_spent_min", "attempts"]],
        use_container_width=True, hide_index=True,
    )


def _id_for_title(full, title):
    match = full[full["title"].str.lower() == title.lower()]
    if not match.empty:
        return int(match.iloc[0]["problem_id"])
    return int(full["problem_id"].max()) + 1 if not full.empty else 1


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #

def main():
    full = load_data()
    filtered = sidebar(full)

    st.title("LeetCode Progress Tracker")
    st.caption("A local, no-login dashboard for your coding-interview prep.")

    t1, t2, t3, t4 = st.tabs(
        ["📊 Dashboard", "🧩 Topics", "🎯 Study Plan", "✍️ Log Solve"]
    )
    with t1:
        tab_dashboard(filtered, full)
    with t2:
        tab_topics(filtered)
    with t3:
        tab_plan(filtered, full)
    with t4:
        tab_log(full)


if __name__ == "__main__":
    main()

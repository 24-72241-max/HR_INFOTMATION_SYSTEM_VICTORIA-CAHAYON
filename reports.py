# reports.py
import matplotlib
matplotlib.use("Agg")  # off-screen backend
from matplotlib.figure import Figure
from collections import Counter
from db_utils import get_connection
import calendar

# ---------- Helper: create a consistent Figure + Axes ----------
def create_fig(width=12, height=5, dpi=100):
    fig = Figure(figsize=(width, height), dpi=dpi)
    ax = fig.add_subplot(111)
    ax.set_facecolor("#FFFFFF")
    ax.grid(True, linestyle="--", alpha=0.25)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.title.set_fontsize(16)
    ax.xaxis.label.set_fontsize(12)
    ax.yaxis.label.set_fontsize(12)
    return fig, ax

# ---------- Empty placeholder ----------
def empty_figure(message="No data available"):
    fig, ax = create_fig()
    ax.clear()
    ax.text(0.5, 0.5, message, ha="center", va="center", fontsize=14, color="#666666")
    ax.set_axis_off()
    return fig

# ---------- Stage Chart ----------
def stage_chart():
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT status, COUNT(*) FROM applicants GROUP BY status")
        rows = cur.fetchall()
        conn.close()
    except Exception:
        rows = []

    if not rows:
        return empty_figure("No applicant records found.")

    statuses = [r[0] for r in rows]
    counts = [r[1] for r in rows]

    fig, ax = create_fig()
    bars = ax.bar(statuses, counts, color="#4A90E2", edgecolor="#2E6FB3")
    ax.set_title("Total Applicants Per Stage")
    ax.set_ylabel("Applicants")
    ax.set_ylim(0, max(counts) * 1.2 if counts else 1)
    for b in bars:
        h = b.get_height()
        ax.annotate(f"{int(h)}", xy=(b.get_x() + b.get_width()/2, h), xytext=(0,6), textcoords="offset points", ha="center", va="bottom", fontsize=11)
    fig.tight_layout()
    return fig

# ---------- Monthly Applicant Trend ----------
def monthly_trend():
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT MONTH(application_date), COUNT(*) FROM applicants GROUP BY MONTH(application_date)")
        rows = cur.fetchall()
        conn.close()
    except Exception:
        rows = []

    if not rows:
        return empty_figure("No application date records found.")

    month_nums = [r[0] for r in rows]
    counts_map = {r[0]: r[1] for r in rows}
    months_order = [m for m in range(1,13) if m in month_nums]
    months = [calendar.month_abbr[m] for m in months_order]
    counts = [counts_map[m] for m in months_order]

    fig, ax = create_fig()
    ax.plot(months, counts, marker='o', linewidth=2.2, color="#FFA726")
    ax.set_title("Monthly Applicant Trend")
    ax.set_xlabel("Month")
    ax.set_ylabel("Applicants")
    ax.set_ylim(0, max(counts)*1.2 if counts else 1)
    fig.tight_layout()
    return fig

# ---------- Hiring Rate Pie ----------
def hiring_rate_chart():
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM applicants")
        total = cur.fetchone()[0] or 0
        cur.execute("SELECT COUNT(*) FROM applicants WHERE status='Hired'")
        hired = cur.fetchone()[0] or 0
        conn.close()
    except Exception:
        total = 0
        hired = 0

    if total == 0:
        return empty_figure("No applicant records available.")

    others = total - hired
    fig = Figure(figsize=(12,5), dpi=100)
    ax = fig.add_subplot(111)
    wedges, texts, autotexts = ax.pie(
        [hired, others],
        labels=["Hired", "Others"],
        autopct="%1.1f%%",
        startangle=90,
        wedgeprops=dict(edgecolor="w")
    )
    ax.set_title("Hiring Rate (%)")
    ax.axis('equal')
    fig.tight_layout()
    return fig

# ---------- Department Distribution Pie ----------
def dept_distribution_chart():
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT department FROM employees")
        rows = cur.fetchall()
        conn.close()
    except Exception:
        rows = []

    data = [r[0] for r in rows]
    if not data:
        return empty_figure("No employee records found.")

    counts = Counter(data)
    labels = list(counts.keys())
    sizes = list(counts.values())

    fig = Figure(figsize=(12,5), dpi=100)
    ax = fig.add_subplot(111)
    ax.pie(sizes, labels=labels, autopct="%1.1f%%", startangle=90, wedgeprops=dict(edgecolor="w"))
    ax.set_title("Employees per Department")
    ax.axis('equal')
    fig.tight_layout()
    return fig

# ---------- Top Positions Horizontal Bar ----------
def top_positions_chart():
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT position FROM applicants")
        rows = cur.fetchall()
        conn.close()
    except Exception:
        rows = []

    positions = [r[0] for r in rows]
    if not positions:
        return empty_figure("No applicant records found.")

    counts = Counter(positions).most_common(8)
    labels = [c[0] for c in counts][::-1]
    values = [c[1] for c in counts][::-1]

    fig, ax = create_fig(width=12, height=5)
    bars = ax.barh(labels, values, color="#FFA726", edgecolor="#CC7A00")
    ax.set_title("Top Positions Applied (Top 8)")
    ax.set_xlabel("Number of Applicants")

    for b in bars:
        w = b.get_width()
        ax.annotate(f"{int(w)}", xy=(w, b.get_y() + b.get_height()/2), xytext=(6,0), textcoords="offset points", ha="left", va="center", fontsize=11)

    fig.tight_layout()
    return fig

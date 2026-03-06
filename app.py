from flask import Flask, render_template, request
import os
import csv
import re

app = Flask(__name__)
REPORTS_DIR = "reports"

# ─── HELPERS ──────────────────────────────────────────────────────────────────

def get_reports():
    """Get all report pairs (md + csv) from the reports folder."""
    if not os.path.exists(REPORTS_DIR):
        return []
    files = os.listdir(REPORTS_DIR)
    bases = sorted(set(f.replace(".md", "").replace(".csv", "") for f in files), reverse=True)
    return bases

def parse_csv_report(filepath):
    """Parse the CSV report into assignee and group counts."""
    assignees, groups = {}, {}
    current = None

    with open(filepath, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        for row in reader:
            if not row:
                current = None
            elif row[0] == "INCIDENTS BY ASSIGNEE":
                current = "assignee"
            elif row[0] == "INCIDENTS BY ASSIGNED GROUP":
                current = "group"
            elif current == "assignee" and row[0] != "Assignee":
                assignees[row[0]] = int(row[1])
            elif current == "group" and row[0] != "Group":
                groups[row[0]] = int(row[1])

    return assignees, groups

def parse_markdown_report(filepath):
    """Extract the AI analysis section from the markdown report."""
    with open(filepath, encoding="utf-8") as f:
        content = f.read()
    match = re.search(r"## AI Analysis.*?\n(.*)", content, re.DOTALL)
    if match:
        text = re.sub(r"_.*?_\n", "", match.group(1)).strip()
        return text
    return "No AI analysis found."

# ─── ROUTES ───────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    reports = get_reports()
    selected = request.args.get("report", reports[0] if reports else None)

    assignees, groups, ai_analysis = {}, {}, ""

    if selected:
        csv_path = os.path.join(REPORTS_DIR, f"{selected}.csv")
        md_path  = os.path.join(REPORTS_DIR, f"{selected}.md")
        if os.path.exists(csv_path):
            assignees, groups = parse_csv_report(csv_path)
        if os.path.exists(md_path):
            ai_analysis = parse_markdown_report(md_path)

    return render_template("index.html",
        reports=reports,
        selected=selected,
        assignees=assignees,
        groups=groups,
        ai_analysis=ai_analysis,
    )

if __name__ == "__main__":
    app.run(debug=True)
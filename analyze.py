import anthropic
import pandas as pd
import sys
import os
from dotenv import load_dotenv

load_dotenv()  # loads variables from .env into os.environ

# ─── CONFIG ───────────────────────────────────────────────────────────────────

FUELIX_KEY  = os.getenv("ANTHROPIC_AUTH_TOKEN")
BASE_URL    = os.getenv("ANTHROPIC_BASE_URL")
MODEL       = os.getenv("ANTHROPIC_MODEL")
BATCH_SIZE  = 50  # number of incidents to send to Claude at once
MAX_ROWS    = 50  # set to None to process all rows

COLUMNS = {
    "incident_id":   "Incident ID",
    "submitter":     "Assignee",
    "group":         "Assigned Group",
    "description":   "Incident Description",
    "resolution":    "Resolution Note",
    "timestamp":     "Submit Date",
    "customer":      "Customer Name",
    "email":         "Customer E-mail",
    "department":    "Customer Department",
}

# ─── STEP 1: LOAD CSV ─────────────────────────────────────────────────────────

def load_csv(filepath):
    df = pd.read_csv(filepath)
    df.columns = df.columns.str.strip()  # remove accidental whitespace from headers
    if MAX_ROWS:
        df = df.head(MAX_ROWS)
    print(f"✅ Loaded {len(df)} incidents from {filepath}\n")
    return df

# ─── STEP 2: COMPUTE BASIC STATS ──────────────────────────────────────────────

def compute_stats(df):
    submitter_counts = df[COLUMNS["submitter"]].fillna("Unassigned").value_counts()
    group_counts     = df[COLUMNS["group"]].fillna("Unknown Group").value_counts()
    return submitter_counts, group_counts

# ─── STEP 3: ANALYZE WITH CLAUDE ──────────────────────────────────────────────

def analyze_batch(client, batch, batch_num):
    # Format each row as a readable line
    lines = []
    for i, row in batch.iterrows():
        lines.append(
            f"[{row.get(COLUMNS['incident_id'], i+1)}] Assignee: {row.get(COLUMNS['submitter'], '')} | "
            f"Group: {row.get(COLUMNS['group'], '')} | "
            f"Customer: {row.get(COLUMNS['customer'], '')} | "
            f"Department: {row.get(COLUMNS['department'], '')} | "
            f"Description: {row.get(COLUMNS['description'], '')} | "
            f"Resolution: {row.get(COLUMNS['resolution'], '')} | "
            f"Date: {row.get(COLUMNS['timestamp'], '')}"
        )
    incident_text = "\n".join(lines)

    prompt = f"""You are an expert SRE analyst. Analyze this batch of incidents (Batch {batch_num}) and provide:

1. **Resolution Categories**: Group by type of resolution used (e.g. Config Change, Code Rollback, Manual Fix).
   For each: category name, count, and incident numbers.

2. **Recurring Patterns**: Any repeated root causes, customers, assignees, or timeframes.

3. **Top 3 Action Items**: Most important things to address to reduce future incidents.

Incident Log:
{incident_text}

Be concise and specific."""

    response = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.content[0].text

def analyze_with_claude(df):
    client = anthropic.Anthropic(base_url=BASE_URL, auth_token=FUELIX_KEY)

    # Split into batches
    batches = [df[i:i+BATCH_SIZE] for i in range(0, len(df), BATCH_SIZE)]
    print(f"🤖 Analyzing {len(df)} incidents in {len(batches)} batch(es)...\n")

    results = []
    for idx, batch in enumerate(batches, start=1):
        print(f"   Processing batch {idx}/{len(batches)}...")
        result = analyze_batch(client, batch, idx)
        results.append(f"--- Batch {idx} ---\n{result}")

    return "\n\n".join(results)

# ─── STEP 4: PRINT REPORT ─────────────────────────────────────────────────────

def print_report(submitter_counts, group_counts, ai_analysis):
    divider = "─" * 60

    print(f"\n{'═' * 60}")
    print(f"  📊 INCIDENT ANALYSIS REPORT")
    print(f"{'═' * 60}\n")

    # Submitter counts
    print(divider)
    print("  INCIDENTS BY ASSIGNEE")
    print(divider)
    for name, count in submitter_counts.items():
        bar = "█" * count
        print(f"  {name:<25} {bar} ({count})")

    # Group counts
    print(f"\n{divider}")
    print("  INCIDENTS BY ASSIGNED GROUP")
    print(divider)
    for group, count in group_counts.items():
        bar = "█" * count
        print(f"  {group:<25} {bar} ({count})")

    # AI analysis
    print(f"\n{divider}")
    print("  AI ANALYSIS (powered by Claude via Fuel iX)")
    print(divider)
    print(ai_analysis)

    print(f"\n{'═' * 60}\n")

# ─── STEP 5: EXPORT MARKDOWN ──────────────────────────────────────────────────

def export_markdown(submitter_counts, group_counts, ai_analysis, filepath):
    from datetime import datetime
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")

    lines = [
        f"# 📊 Incident Analysis Report",
        f"_Generated on {timestamp}_\n",

        "## Incidents by Assignee",
        "| Assignee | Count |",
        "|---|---|",
    ]
    for name, count in submitter_counts.items():
        lines.append(f"| {name} | {count} |")

    lines += [
        "\n## Incidents by Assigned Group",
        "| Group | Count |",
        "|---|---|",
    ]
    for group, count in group_counts.items():
        lines.append(f"| {group} | {count} |")

    lines += [
        "\n## AI Analysis",
        "_Powered by Claude via Fuel iX_\n",
        ai_analysis,
    ]

    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"✅ Markdown report saved to {filepath}")

# ─── STEP 6: EXPORT CSV ───────────────────────────────────────────────────────

def export_csv(submitter_counts, group_counts, filepath):
    import csv
    from datetime import datetime
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        writer.writerow(["Report Generated", timestamp])
        writer.writerow([])

        writer.writerow(["INCIDENTS BY ASSIGNEE"])
        writer.writerow(["Assignee", "Count"])
        for name, count in submitter_counts.items():
            writer.writerow([name, count])

        writer.writerow([])
        writer.writerow(["INCIDENTS BY ASSIGNED GROUP"])
        writer.writerow(["Group", "Count"])
        for group, count in group_counts.items():
            writer.writerow([group, count])

    print(f"✅ CSV report saved to {filepath}")

# ─── MAIN ─────────────────────────────────────────────────────────────────────

def main():
    if len(sys.argv) < 2:
        print("❌ Please provide a CSV file: python analyze.py incidents.csv")
        sys.exit(1)

    filepath = sys.argv[1]
    base_name = os.path.splitext(os.path.basename(filepath))[0]

    # Create reports folder if it doesn't exist
    reports_dir = "reports"
    os.makedirs(reports_dir, exist_ok=True)

    # Timestamp for this run
    from datetime import datetime
    run_time = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_base = os.path.join(reports_dir, f"{base_name}_{run_time}")

    df = load_csv(filepath)
    submitter_counts, group_counts = compute_stats(df)
    ai_analysis = analyze_with_claude(df)

    print_report(submitter_counts, group_counts, ai_analysis)
    export_markdown(submitter_counts, group_counts, ai_analysis, f"{output_base}.md")
    export_csv(submitter_counts, group_counts, f"{output_base}.csv")

    print(f"\n📁 Reports saved to: {reports_dir}/")

if __name__ == "__main__":
    main()
# 📊 Incident Reporting POC

A proof-of-concept tool that analyzes monthly incident reports using AI to categorize issues, identify patterns, and surface actionable insights for operations teams

```
input/                   reports/
monthly CSV     →    Python + Claude AI    →    Markdown + CSV + Web UI
```

---

## ✨ Features

- 📥 Accepts monthly incident CSV exports
- 🤖 AI-powered categorization of resolution types via Claude (Fuel iX)
- 📊 Visual dashboard with charts by assignee and assigned group
- 📁 Timestamped reports saved per run for historical tracking
- 🌐 Simple web UI built with Flask

---

## 🗂️ Project Structure

```
incident-analyzer-py/
├── input/               ← Drop monthly CSV files here
├── reports/             ← Generated reports (auto-created)
├── templates/
│   └── index.html       ← Web UI template
├── analyze.py           ← Main analysis script
├── app.py               ← Flask web server
├── test.py              ← Connection test for Fuel iX
├── .env                 ← API credentials (not committed)
├── .gitignore
└── README.md
```

---

## 🚀 Getting Started

### 1. Run the Analysis
Drop your CSV into the `input/` folder, then run:
```bash
python analyze.py input/your-file.csv
```

This generates a timestamped `.md` and `.csv` report in the `reports/` folder.

### 2. View the Dashboard
```bash
python app.py
```
Open your browser at `http://localhost:5000`

---

## 📋 Expected CSV Format

| Column | Description |
|---|---|
| Incident ID | Unique identifier |
| Incident Description | Summary of the issue |
| Submit Date | Date the incident was raised |
| Customer Name | Affected customer |
| Customer E-mail | Customer contact |
| Customer Department | Customer's department |
| Assigned Group | Team responsible |
| Assignee | Individual handler |
| Resolution Note | How the incident was resolved |

---

## 🔮 Roadmap

- [ ] Upload CSV directly from the web UI
- [ ] MCP server integration for interactive resolution suggestions
- [ ] Docker containerization for easy deployment
- [ ] Google Sheets integration
- [ ] Multi-month trend analysis

---

## ⚠️ Notes

- Requires VPN to access Fuel iX API
- Do not commit `.env` or files in `input/` and `reports/` folders
- This is a POC — not intended for production use yet

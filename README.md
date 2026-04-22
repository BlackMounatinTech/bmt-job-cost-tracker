# BMT Job Cost Tracker

Construction job costing for general contractors. Track budget vs actual,
change orders, forecasts, and generate WIP schedules and cost reports for
bonding companies.

Built by Black Mountain Technologies Inc.

## Quick start

```bash
# 1. Install dependencies
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# 2. Configure secrets
cp .env.example .env
# open .env and set ANTHROPIC_API_KEY (and BMT_API_TOKEN if using the API)

# 3. Run the Streamlit UI
.venv/bin/streamlit run app.py
```

Open http://localhost:8501 and click **Load Demo Data** to seed the three
sample projects.

## Optional: FastAPI backend

```bash
.venv/bin/uvicorn api:app --reload
```

The API requires `BMT_API_TOKEN` in `.env`. Authenticate with
`Authorization: Bearer <token>`.

## What's in the box

| Page | What it does |
|---|---|
| Home | Portfolio overview, RAG cards, pending CO alerts |
| Dashboard | Budget vs actual chart, biggest overruns, pending COs |
| Projects | Per-project detail, phase breakdown, line items, COs |
| Import Data | CSV/Excel import with fuzzy cost-code matching |
| Change Orders | Approve / reject, submit new COs |
| Reports | PDF and Excel exports (portfolio, project, WIP, CO log) |
| WIP Schedule | Work-in-progress schedule for surety/bonding |
| AI Assistant | Plain-English Q&A; Claude queries live data via tools |

## Project structure

```
app.py              # Streamlit home
api.py              # FastAPI backend
pages/              # Streamlit multipage app
tools/              # Python execution: import, calculations, reports, AI
data/               # Persistence layer + seed data + CSI MasterFormat
  projects/         # CSV data store (csv per table)
workflows/          # Markdown SOPs for the agent
styles/theme.css    # Visual theme
.tmp/               # Scratch directory (gitignored)
```

## Brand guides

Shared across all BMT products. Do not copy — reference directly:

- `/Users/michaelmackrell/BMT_Shared/DESIGN_SYSTEM.md` — colors, typography, component specs.
- `/Users/michaelmackrell/BMT_Shared/VOICE_GUIDE.md` — every rule for user-facing language.

See [CLAUDE.md](CLAUDE.md) for the WAT (Workflows / Agents / Tools) framework
instructions that guide the agent.

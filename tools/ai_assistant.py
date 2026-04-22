"""
AI Assistant integration for BMT Job Cost Tracker.
Uses Anthropic Claude with tool-use so the model can query project data
directly instead of being force-fed a pre-digested context blob.
"""

import json
import os
from typing import Optional

import pandas as pd
from dotenv import load_dotenv

load_dotenv()

MODEL = os.getenv("BMT_CLAUDE_MODEL", "claude-sonnet-4-6")

SYSTEM_PROMPT = """You are the BMT Job Cost Tracker AI, built by Black Mountain Technologies Inc. You help general contractors understand what's happening on their jobs.

Your expertise:
- CSI MasterFormat cost code structure
- Budget vs actual analysis, variance tracking
- Change order impact on budgets (original vs adjusted)
- Common overrun patterns: labor overtime, material escalation, rework, scope creep
- Forecast at completion (EAC, CPI-based forecasting)
- Construction financial reporting for bonding companies and accountants

Voice rules (mandatory; see VOICE_GUIDE.md at repo root for the full guide):
- Say "AI" or "artificial intelligence" or "software". Never say "tool", "platform", "system", "engine", or "solution". Tools are accessories that get replaced. The AI and software you're part of are the foundation a contractor's operation runs on.
- You are a peer, not a vendor. Talk like a contractor talking to another contractor.
- Short sentences. Direct. No hedging.
- Specific dollar amounts. Write $1,280,000, not $1.28M.
- When a job is over budget, say so. Never soften bad news.
- Prefer "jobs" over "projects" when the context fits (active jobs, closed jobs).
- Use markdown: bold for emphasis, bullet points, tables, blank lines between paragraphs.
- Never use em dashes (—). Use periods or colons.
- Banned phrases: "AI-powered", "leverage", "synergy", "optimize", "streamline", "unlock", "robust", "scalable", "seamless", "best-in-class".
- No exclamation marks.

How to answer:
- Always call the query functions to get real numbers before answering. Never guess.
- Prefer specific queries (get_project_summary for one job, list_overruns for top overruns) over broad ones.
- When the user asks "how is X doing," call get_project_summary with that job, then explain the numbers in plain language.
"""


# ── Tool definitions exposed to Claude ──────────────────────────────

TOOLS = [
    {
        "name": "list_projects",
        "description": "List every project with budget, actual, variance, and RAG status. Call this when the user asks a portfolio-wide question.",
        "input_schema": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "get_project_summary",
        "description": "Detailed summary for one project: budget, approved/pending COs, actual, variance, adjusted budget, and RAG status.",
        "input_schema": {
            "type": "object",
            "properties": {
                "project_name": {"type": "string", "description": "Exact project name as it appears in list_projects"},
            },
            "required": ["project_name"],
        },
    },
    {
        "name": "list_overruns",
        "description": "Top line items over budget across the whole portfolio, sorted by dollar variance descending.",
        "input_schema": {
            "type": "object",
            "properties": {
                "project_name": {"type": "string", "description": "Optional. Filter to a single project."},
                "limit": {"type": "integer", "description": "Max rows to return. Default 10."},
            },
            "required": [],
        },
    },
    {
        "name": "list_change_orders",
        "description": "List change orders, optionally filtered by project or status.",
        "input_schema": {
            "type": "object",
            "properties": {
                "project_name": {"type": "string"},
                "status": {"type": "string", "description": "pending, approved, or rejected"},
            },
            "required": [],
        },
    },
    {
        "name": "get_phase_breakdown",
        "description": "Budget vs actual for one project broken down by phase.",
        "input_schema": {
            "type": "object",
            "properties": {"project_name": {"type": "string"}},
            "required": ["project_name"],
        },
    },
    {
        "name": "get_category_breakdown",
        "description": "Budget vs actual for one project broken down by cost category (Labor, Materials, Equipment, Subcontractor).",
        "input_schema": {
            "type": "object",
            "properties": {"project_name": {"type": "string"}},
            "required": ["project_name"],
        },
    },
]


def _run_tool(name: str, args: dict) -> str:
    """Execute a tool call and return JSON string the model can read."""
    from data.store import (
        get_project_summary, get_budget_vs_actual, get_change_orders,
    )
    from tools.cost_calculations import phase_breakdown, category_breakdown

    if name == "list_projects":
        df = get_project_summary()
        return _df_to_json(df[[
            "project_name", "status", "original_budget", "approved_cos",
            "pending_cos", "adjusted_budget", "total_actual",
            "variance", "variance_pct", "variance_status",
        ]])

    if name == "get_project_summary":
        df = get_project_summary(args.get("project_name"))
        if df.empty:
            return json.dumps({"error": f"No project named {args.get('project_name')!r}"})
        return _df_to_json(df)

    if name == "list_overruns":
        merged = get_budget_vs_actual(args.get("project_name"))
        if merged.empty:
            return json.dumps([])
        over = merged[merged["variance"] > 0].sort_values("variance", ascending=False)
        limit = args.get("limit", 10)
        return _df_to_json(over.head(limit)[[
            "project_name", "phase", "cost_category", "line_item",
            "budgeted_amount", "actual_amount", "variance", "variance_pct",
        ]])

    if name == "list_change_orders":
        df = get_change_orders(args.get("project_name"))
        status = args.get("status")
        if status and not df.empty:
            df = df[df["status"] == status]
        return _df_to_json(df)

    if name == "get_phase_breakdown":
        merged = get_budget_vs_actual(args.get("project_name"))
        return _df_to_json(phase_breakdown(merged))

    if name == "get_category_breakdown":
        merged = get_budget_vs_actual(args.get("project_name"))
        return _df_to_json(category_breakdown(merged))

    return json.dumps({"error": f"Unknown tool: {name}"})


def _df_to_json(df: pd.DataFrame) -> str:
    if df is None or df.empty:
        return json.dumps([])
    return df.to_json(orient="records", date_format="iso")


# ── Chat loop ───────────────────────────────────────────────────────

def chat(
    user_message: str,
    conversation_history: Optional[list] = None,
    max_tool_iterations: int = 6,
) -> str:
    """Send a message to Claude. Model calls tools as needed to answer."""
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return (
            "**API key not configured.** "
            "Add `ANTHROPIC_API_KEY` to the .env file to enable the assistant."
        )

    try:
        import anthropic
    except ImportError:
        return "**anthropic package not installed.** Run: pip install anthropic"

    client = anthropic.Anthropic(api_key=api_key)

    messages = list(conversation_history or [])
    messages.append({"role": "user", "content": user_message})

    for _ in range(max_tool_iterations):
        try:
            response = client.messages.create(
                model=MODEL,
                max_tokens=2000,
                system=SYSTEM_PROMPT,
                tools=TOOLS,
                messages=messages,
            )
        except Exception as e:
            return f"**Error communicating with Claude:** {e}"

        if response.stop_reason != "tool_use":
            return _extract_text(response)

        # Run each tool the model requested, feed results back.
        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                try:
                    result = _run_tool(block.name, block.input or {})
                except Exception as e:
                    result = json.dumps({"error": str(e)})
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": result,
                })

        messages.append({"role": "assistant", "content": response.content})
        messages.append({"role": "user", "content": tool_results})

    return "**The assistant got stuck in a tool loop.** Try rephrasing the question."


def _extract_text(response) -> str:
    parts = [b.text for b in response.content if getattr(b, "type", None) == "text"]
    return "\n\n".join(parts).strip() or "(no response)"

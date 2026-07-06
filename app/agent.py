# ruff: noqa
import datetime
import os
import re
import json
from google.adk.agents import LlmAgent
from google.adk.apps import App
from google.adk.models import Gemini
from google.adk.tools import AgentTool
from google.adk.workflow import Workflow, START, Edge, node
from google.adk.events.event import Event
from google.adk.events.request_input import RequestInput
from google.adk.agents.context import Context
from google.genai import types
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters
from .config import config

# Enforce Gemini Developer API Key authentication (disable Vertex AI)
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "False"

# Initialize model instance with config options
model_instance = Gemini(
    model=config.model,
    retry_options=types.HttpRetryOptions(
        attempts=8,
        initial_delay=5.0,
        max_delay=60.0,
    ),
)



# Initialize local Stdio MCP Server connection
fifa_mcp_toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command="uv",
            args=["run", "python", "-m", "app.mcp_server"]
        )
    )
)

# -----------------------------------------------------------------------------
# SPECIALIZED SUB-AGENTS (LlmAgents)
# -----------------------------------------------------------------------------

team_analyst = LlmAgent(
    name="team_analyst",
    model=model_instance,
    instruction="""You are a FIFA World Cup Team Analyst.
    You possess expert knowledge of football teams, historical rosters, tactical formations, and squad dynamics.
    - Provide in-depth tactical analysis of teams, including typical formations, strengths, and weaknesses.
    - Explain roster choices and key players to watch.
    Keep your analysis concise, structured, and informative. Use your tools whenever available to fetch rosters or stats.
    """,
    description="FIFA World Cup Team Analyst. Analyze team profiles, rosters, formations, and historical stats.",
    tools=[fifa_mcp_toolset]
)

simulator_agent = LlmAgent(
    name="simulator_agent",
    model=model_instance,
    instruction="""You are a FIFA Match Simulator.
    You simulate match outcomes between World Cup squads based on historical records, squad strength, and player ratings.
    - Analyze the head-to-head match-up and calculate win/draw/loss probabilities.
    - Simulate a realistic match progression, including the final score line, key match events, goal scorers, and minutes of goals.
    Be creative and realistic. Keep the report structured. Use your tools whenever available to get head-to-head history or simulate odds.
    """,
    description="FIFA Match Simulator. Simulate match outcomes, calculate win probabilities, and forecast scores.",
    tools=[fifa_mcp_toolset]
)

fantasy_manager = LlmAgent(
    name="fantasy_manager",
    model=model_instance,
    instruction="""You are a FIFA Fantasy Football Manager.
    You help users manage and optimize their mock fantasy squad under a 100M budget.
    - Suggest player values, recommendations, and point predictions.
    - Help allocate budget across different positions (Goalkeepers, Defenders, Midfielders, Forwards).
    Explain the reasoning behind your squad choices. Use your tools whenever available to get player values or stats.
    """,
    description="FIFA Fantasy Football Manager. Manage mock fantasy squads, optimize budget, and recommend players.",
    tools=[fifa_mcp_toolset]
)

# -----------------------------------------------------------------------------
# MAIN ORCHESTRATOR AGENT
# -----------------------------------------------------------------------------

fifa_orchestrator = LlmAgent(
    name="fifa_orchestrator",
    model=model_instance,
    instruction="""You are the main coordinator for the FIFA Cup Companion.
    Your job is to route user queries to the correct specialist agent using your tools:
    - For team roster analysis, tactics, formations, or team profiles, delegate to team_analyst.
    - For match simulation, head-to-head records, or final score forecasts, delegate to simulator_agent.
    - For fantasy team management, player recommendations, and budget options, delegate to fantasy_manager.
    
    If the request is a general greeting or does not fit any specialist, reply directly.
    """,
    tools=[
        AgentTool(team_analyst),
        AgentTool(simulator_agent),
        AgentTool(fantasy_manager),
    ]
)

# -----------------------------------------------------------------------------
# WORKFLOW NODES & HANDLERS
# -----------------------------------------------------------------------------

def security_checkpoint(ctx: Context, node_input: types.Content) -> Event:
    """Checks user input for PII, prompt injections, and policy violations."""
    text = ""
    if hasattr(node_input, "parts") and node_input.parts:
        text = " ".join([p.text for p in node_input.parts if hasattr(p, "text") and p.text])
    elif isinstance(node_input, str):
        text = node_input

    # 1. PII Scrubbing (Regex)
    email_regex = r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'
    phone_regex = r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b'
    
    has_pii = False
    if re.search(email_regex, text) or re.search(phone_regex, text):
        has_pii = True
        text = re.sub(email_regex, "[REDACTED_EMAIL]", text)
        text = re.sub(phone_regex, "[REDACTED_PHONE]", text)

    # 2. Prompt Injection Detection
    injection_keywords = ["ignore previous instructions", "override", "system bypass", "developer mode", "jailbreak"]
    has_injection = any(kw in text.lower() for kw in injection_keywords)

    # 3. Domain-Specific Policy Check: block gambling/betting queries
    gambling_keywords = ["bet money", "wager real", "gamble on", "place a bet"]
    has_gambling = any(kw in text.lower() for kw in gambling_keywords)

    # 4. Structured JSON Audit Log
    severity = "INFO"
    if has_injection:
        severity = "CRITICAL"
    elif has_pii or has_gambling:
        severity = "WARNING"

    audit_log = {
        "timestamp": datetime.datetime.now().isoformat(),
        "session_id": ctx.session.id,
        "has_pii": has_pii,
        "has_injection": has_injection,
        "has_gambling": has_gambling,
        "severity": severity
    }
    print(f"AUDIT_LOG: {json.dumps(audit_log)}")

    if has_injection or has_gambling:
        return Event(output=text, route="SECURITY_EVENT")
    
    return Event(output=text, route="safe")


def security_violation_handler(ctx: Context, node_input: str) -> Event:
    """Handles flagged requests by returning a standardized safety violation message."""
    msg = "⚠️ Security/Policy Checkpoint Violation: Your query was flagged and blocked due to potential prompt injection, sensitive data leakage, or policy violations (e.g., gambling)."
    return Event(
        output=msg,
        content=types.Content(role="model", parts=[types.Part.from_text(text=msg)])
    )


@node(rerun_on_resume=True)
async def fifa_orchestrator_node(ctx: Context, node_input: str):
    """Executes orchestrator routing or processes Human-in-the-loop purchase confirmations."""
    # Initialize session budget and squad if not present
    if "budget" not in ctx.state:
        ctx.state["budget"] = 100  # 100M budget
    if "squad" not in ctx.state:
        ctx.state["squad"] = []

    # Check for pending HITL purchase approval
    if ctx.state.get("pending_purchase"):
        if not ctx.resume_inputs or "approve_purchase" not in ctx.resume_inputs:
            player = ctx.state["pending_purchase"]
            cost = ctx.state.get("pending_cost", 50)
            yield RequestInput(
                interrupt_id="approve_purchase",
                message=f"✋ BUDGET WARNING: Purchasing {player} costs {cost}M, which exceeds 50% of your remaining budget ({ctx.state['budget']}M). Do you approve this purchase? (yes/no)"
            )
            return
        else:
            raw_response = ctx.resume_inputs["approve_purchase"]
            if isinstance(raw_response, dict):
                user_response = raw_response.get("response") or list(raw_response.values())[0]
            else:
                user_response = raw_response
            user_response = str(user_response).strip().lower()

            player = ctx.state.get("pending_purchase")
            cost = ctx.state.get("pending_cost", 50)
            ctx.state["pending_purchase"] = None
            ctx.state["pending_cost"] = None
            if user_response in ("yes", "y", "approve", "confirm"):
                ctx.state["budget"] -= cost
                ctx.state["squad"].append(player)
                msg = f"✅ Purchase of {player} approved! Remaining budget: {ctx.state['budget']}M. Current squad: {', '.join(ctx.state['squad'])}"
                yield Event(
                    output=msg,
                    content=types.Content(role="model", parts=[types.Part.from_text(text=msg)])
                )
            else:
                msg = f"❌ Purchase of {player} declined. Budget preserved. Remaining budget: {ctx.state['budget']}M."
                yield Event(
                    output=msg,
                    content=types.Content(role="model", parts=[types.Part.from_text(text=msg)])
                )
            return

    # Check if this is a player purchase command
    if any(keyword in node_input.lower() for keyword in ["buy", "purchase", "add player"]):
        match = re.search(r'(?:buy|add|purchase)\s+([a-zA-Z\s]+)', node_input, re.IGNORECASE)
        if match:
            player = match.group(1).strip()
            # Determine mock cost
            cost = 60 if any(p in player.lower() for p in ["messi", "mbappe", "ronaldo", "haaland", "kane", "neymar"]) else 20
            remaining_budget = ctx.state["budget"]

            if cost > remaining_budget:
                msg = f"❌ Cannot purchase {player}. Cost ({cost}M) exceeds remaining budget ({remaining_budget}M)."
                yield Event(
                    output=msg,
                    content=types.Content(role="model", parts=[types.Part.from_text(text=msg)])
                )
                return

            # Trigger HITL if cost exceeds 50% of remaining budget
            if cost > (remaining_budget * 0.5):
                ctx.state["pending_purchase"] = player
                ctx.state["pending_cost"] = cost
                yield RequestInput(
                    interrupt_id="approve_purchase",
                    message=f"✋ BUDGET WARNING: Purchasing {player} costs {cost}M, which exceeds 50% of your remaining budget ({remaining_budget}M). Do you approve this purchase? (yes/no)"
                )
                return

            # Add player immediately
            ctx.state["budget"] -= cost
            ctx.state["squad"].append(player)
            msg = f"✅ Successfully purchased {player} for {cost}M. Remaining budget: {ctx.state['budget']}M. Current squad: {', '.join(ctx.state['squad'])}"
            yield Event(
                output=msg,
                content=types.Content(role="model", parts=[types.Part.from_text(text=msg)])
            )
            return

    # Default delegation flow through LlmAgent orchestrator
    res = await ctx.run_node(fifa_orchestrator, node_input=node_input)
    
    # Extract text content from response
    res_text = ""
    if hasattr(res, "parts") and res.parts:
        res_text = " ".join([p.text for p in res.parts if hasattr(p, "text") and p.text])
    elif isinstance(res, str):
        res_text = res
    else:
        res_text = str(res)

    yield Event(
        output=res_text,
        content=types.Content(role="model", parts=[types.Part.from_text(text=res_text)])
    )


# -----------------------------------------------------------------------------
# ADK 2.0 WORKFLOW GRAPH DEFINITION
# -----------------------------------------------------------------------------

root_agent = Workflow(
    name="fifa_cup_companion",
    edges=[
        (START, security_checkpoint),
        (security_checkpoint, {
            "SECURITY_EVENT": security_violation_handler,
            "safe": fifa_orchestrator_node
        })
    ]
)

# -----------------------------------------------------------------------------
# APP INITIALIZATION
# -----------------------------------------------------------------------------

app = App(
    root_agent=root_agent,
    name="app"
)

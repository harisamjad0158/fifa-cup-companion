# Submission Write-Up: FIFA Cup Companion

## Problem Statement
Football (soccer) fans, gamers, and fantasy players often face a fragmented experience when trying to look up team tactics, run match simulations, or manage a fantasy draft. They have to bounce between stats websites, simulator tools, and fantasy management platforms. Furthermore, when building fantasy drafts, budget management can be error-prone, and querying general LLMs can return outdated or fabricated information. The **FIFA Cup Companion** solves this by providing a unified, secure, intelligent sports hub that simulates matches, analyzes rosters using real-time mock data, and implements safety controls to prevent policy violations like gambling.

## Solution Architecture
The system uses a pipeline built on ADK 2.0 Workflows:

```mermaid
graph TD
    START[User Input] --> SecCheck[Security Checkpoint]
    SecCheck -- safe --> Orch[FIFA Orchestrator]
    SecCheck -- SECURITY_EVENT --> SecViol[Security Violation Handler]
    
    Orch -- AgentTool --> Analyst[Team Analyst Agent]
    Orch -- AgentTool --> Sim[Match Simulator Agent]
    Orch -- AgentTool --> Fantasy[Fantasy Manager Agent]
    
    Analyst <--> MCP[MCP Server: Team Data]
    Sim <--> MCP
    Fantasy <--> MCP
    
    Orch -- RequestInput --> HITL[Human ✋ Budget Approval Gate]
```

## Concepts Used

1. **ADK Workflow Graph API**: Implemented in [app/agent.py](file:///c:/Users/Admin/Documents/AdkWorkSpace/fifa-cup-companion/app/agent.py#L263-L272) using the `Workflow` class with custom function nodes and conditional dictionary routing.
2. **LlmAgent Sub-Agents**: 3 specialized sub-agents (`team_analyst`, `simulator_agent`, `fantasy_manager`) defined in [app/agent.py](file:///c:/Users/Admin/Documents/AdkWorkSpace/fifa-cup-companion/app/agent.py#L43-L77) with dedicated instructions and tool access.
3. **AgentTool Delegation**: Used in the main `fifa_orchestrator` [app/agent.py](file:///c:/Users/Admin/Documents/AdkWorkSpace/fifa-cup-companion/app/agent.py#L80-L97) to enable smart query delegation to specialists.
4. **MCP Server**: Defined in [app/mcp_server.py](file:///c:/Users/Admin/Documents/AdkWorkSpace/fifa-cup-companion/app/mcp_server.py) using the Python `FastMCP` framework to expose simulated sports statistics.
5. **Security Checkpoint Node**: Built as `security_checkpoint` in [app/agent.py](file:///c:/Users/Admin/Documents/AdkWorkSpace/fifa-cup-companion/app/agent.py#L112-L155), performing PII scrubbing, injection checks, gambling blocks, and JSON auditing.
6. **Agents CLI & Scaffold**: Set up using the `agents-cli scaffold create` toolchain with deployment configurations.

## Security Design
* **PII Scrubbing**: Strips out sensitive personal info (emails, phone numbers) before passing it to LLMs.
* **Prompt Injection Defense**: Scans input for common jailbreak keywords (e.g. "ignore previous instructions") to prevent system hijacking.
* **Content Filtering (Gambling Block)**: Rejects sports wagering queries to enforce clean, family-friendly, educational use of the sports statistics.
* **Audit Logging**: Emits JSON structured logs to stdout with severities (INFO, WARNING, CRITICAL) for every incoming request.

## MCP Server Design
The server runs on the stdio transport protocol via `uv run` and provides:
1. `get_team_roster`: Returns markdown-formatted player names, positions, and fantasy values.
2. `get_player_stats`: Returns detailed season goals, assists, and form ratings.
3. `get_match_history`: Returns head-to-head history and highlights.
4. `simulate_match_odds`: Calculates mock match outcomes and tactics.

## HITL Flow (Human-in-the-Loop)
When a user attempts to buy or draft a player in their mock squad, the orchestrator inspects the remaining budget. If a player's fantasy cost exceeds 50% of the remaining budget (e.g. Lionel Messi costing 55M out of 100M), the workflow yields a `RequestInput` card. The draft halts, prompting the user for approval. The squad only updates if the user explicitly responds with confirmation.

## Demo Walkthrough
1. **Roster Search**: User inputs *"Show me France's roster"*. The request passes security, gets routed to `team_analyst`, calls the MCP server, and displays a clean table of players including Mbappe.
2. **Match Simulation**: User inputs *"Simulate Germany vs Brazil"*. The simulator retrieves historical results (mentioning the famous 7-1) and models win odds.
3. **HITL Triggers**: User inputs *"buy Messi"*. The system halts, warns the user that 55M exceeds 50% of the budget, and prompts them for approval. Once confirmed, the budget updates.

## Impact / Value Statement
The FIFA Cup Companion demonstrates the power of multi-agent collaboration and tight security guardrails. It transforms a scattered, manual process of sports lookup and simulation into a centralized, safe, interactive, and intelligent draft assistant.

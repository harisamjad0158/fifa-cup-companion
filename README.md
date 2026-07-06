# FIFA Cup Companion (`fifa-cup-companion`)

An intelligent FIFA World Cup and Club World Cup analyst, simulator, and fantasy football assistant built on the Google Agent Development Kit (ADK) 2.0. The agent utilizes a secure, multi-agent workflow graph and interfaces with a local Model Context Protocol (MCP) server for sports data retrieval, protected by a security checkpoint and containing a human-in-the-loop (HITL) budget gate.

## Prerequisites

Before getting started, make sure you have:
* **Python 3.11+** installed on your system.
* **uv** Python package manager: [Astral uv docs](https://docs.astral.sh/uv/getting-started/installation/)
* **Google Gemini API Key**: Get a developer API key from [Google AI Studio](https://aistudio.google.com/apikey).

## Quick Start

1. Clone this repository:
   ```bash
   git clone <repo-url>
   cd fifa-cup-companion
   ```
2. Copy the environment template and set your Gemini API key:
   ```bash
   cp .env.example .env
   # Or create .env with GOOGLE_API_KEY=your_key_here
   ```
3. Install dependencies:
   * **Windows**:
     ```powershell
     uv sync
     ```
   * **macOS / Linux**:
     ```bash
     make install
     ```
4. Run the interactive playground UI:
   * **Windows**: Double-click `playground.bat` or run:
     ```powershell
     .\playground.bat
     ```
   * **macOS / Linux**:
     ```bash
     make playground
     ```
   * Open your browser at `http://localhost:18081`


## Architecture

The system uses a secure pipeline routing inputs from the user through a security checkpoint before invoking the orchestrator. The orchestrator delegates queries to specialized agents via `AgentTool`s.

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

## How to Run

* **Local Playground UI Mode**:
  * **Windows**: Double-click `playground.bat` or run `.\playground.bat`
  * **macOS / Linux**: `make playground`
  * Launches the interactive development interface at `http://localhost:18081`.

* **Local Web Server Mode**:
  * **Windows**: Double-click `run.bat` or run `.\run.bat`
  * **macOS / Linux**: `make run`
  * Runs the local serving engine at `http://localhost:18081`.


## Sample Test Cases

Here are three concrete test cases you can run in the playground UI to evaluate the agent's behavior:

### Test Case 1: Roster Analysis & Tactics (Specialist Routing)
* **Input**: `"Tell me about France's formation and key players"`
* **Expected**: The query goes through the Security Checkpoint safely and is routed to the `team_analyst` agent, which calls the MCP tool `get_team_roster` to pull France's tactics (4-2-3-1, counter-attacks) and roster including Mbappe.
* **Check**: You should see a detailed markdown response containing France's team structure and players.

### Test Case 2: Match Simulation (Head-to-Head & Odds)
* **Input**: `"Simulate a match between Argentina and Germany"`
* **Expected**: Routed to `simulator_agent` which calls the MCP tools `get_match_history` and `simulate_match_odds` to predict final scores and events.
* **Check**: The output shows the simulated scoreline, goal scorers, and head-to-head records.

### Test Case 3: HITL Budget Warning (Human-in-the-Loop)
* **Input**: `"buy Messi"`
* **Expected**: The workflow detects a player purchase. Since Messi's price (55M) exceeds 50% of the remaining 100M budget, the orchestrator triggers a `RequestInput` asking for user approval.
* **Check**: The playground displays a confirmation input asking if you want to approve. Replying `yes` updates the squad roster and remaining budget.

## Troubleshooting

1. **Error: `ModuleNotFoundError: No module named 'google.adk'`**
   * *Cause*: Your active virtual environment doesn't have the package installed, or it's not active.
   * *Fix*: Make sure to run all commands prefixed with `uv run`, or run `make install` to synchronize dependencies in `.venv`.
2. **Error: `404 Live model not found` on query**
   * *Cause*: The model specified in `.env` is retired or invalid.
   * *Fix*: Edit `.env` and verify `GEMINI_MODEL=gemini-2.5-flash` is set correctly.
3. **Error: Changes in `agent.py` do not reflect in playground**
   * *Cause*: On Windows, hot-reload is disabled because the event loop conflicts with sub-processes.
   * *Fix*: Fully terminate the server using the task manager or run this PowerShell command, then restart:
     ```powershell
     Get-Process -Id (Get-NetTCPConnection -LocalPort 18081 -ErrorAction SilentlyContinue).OwningProcess | Stop-Process -Force
     ```

## Push to GitHub

1. Create a new repo at https://github.com/new
   - Name: fifa-cup-companion
   - Visibility: Public or Private
   - Do NOT initialize with README (you already have one)

2. In your terminal, navigate into your project folder:
   ```bash
   cd fifa-cup-companion
   git init
   git add .
   git commit -m "Initial commit: fifa-cup-companion ADK agent"
   git branch -M main
   git remote add origin https://github.com/harisamjad0158/fifa-cup-companion.git
   git push -u origin main
   ```

3. Verify `.gitignore` includes:
   ```
   .env          ← your API key — must NEVER be pushed
   .venv/
   __pycache__/
   *.pyc
   .adk/
   ```

⚠️ NEVER push `.env` to GitHub. Your API key will be exposed publicly.

## Assets

Here are the system architecture and cover banner assets:

![Workflow Diagram](assets/architecture_diagram.png)

![Cover Banner](assets/cover_page_banner.png)

## Demo Script

The spoken narration script for presenting this project can be found in [DEMO_SCRIPT.txt](file:///c:/Users/Admin/Documents/AdkWorkSpace/fifa-cup-companion/DEMO_SCRIPT.txt).

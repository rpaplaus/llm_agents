# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is **"Master AI Agentic Engineering"** - a 6-week educational course for building autonomous AI agents. It's a learning platform with progressive labs, production-quality examples, and community contributions showcasing real-world agent implementations.

**Repository Type**: Educational course materials + functional agent applications
**License**: MIT (Copyright Ed Donner, 2025)
**Python Version**: 3.12+
**Package Manager**: `uv` (ultra-fast Python package manager)

## Essential Commands

### Package Management (uv)
```bash
# Install/sync all dependencies
uv sync

# Run Python scripts (auto-syncs environment)
uv run script_name.py

# Add new package
uv add package_name

# Install CrewAI tool (required for Week 3)
uv tool install crewai
uv tool upgrade crewai

# Check Python versions available
uv python list

# Check installed tools
uv tool list

# Upgrade all packages
uv lock --upgrade
```

**Important**: Use `uv run` instead of `python` - it handles environment activation automatically. Never manually edit `uv.lock`.

### CrewAI Projects (Week 3)
```bash
# From within a CrewAI project directory (e.g., 3_crew/debate/)
crewai run              # Run the crew
crewai install          # Lock and install dependencies
crewai create crew      # Create new crew project
```

### Running Applications
```bash
# Gradio apps (launches web UI)
uv run app.py           # Week 1, 2, 6 apps
uv run deep_research.py # Week 2 multi-agent research

# Python scripts
uv run learn1.py        # Week 1 LangGraph intro
```

### Jupyter Notebooks
Open `.ipynb` files in Cursor/VS Code, select `.venv (Python 3.12.x)` kernel, run cells with `Shift+Enter`.

## Repository Structure

```
agents/
├── 1_foundations/       # Week 1: AI fundamentals, APIs, Python basics
├── 2_openai/           # Week 2: OpenAI Agents SDK, async patterns
├── 3_crew/             # Week 3: CrewAI framework projects
├── 4_langgraph/        # Week 4: LangGraph state machines
├── 5_autogen/          # Week 5: Microsoft AutoGen
├── 6_mcp/              # Week 6: Model Context Protocol
├── guides/             # 12 reference notebooks (CLI, Git, APIs, etc.)
├── setup/              # Platform-specific setup (Windows/Mac/Linux)
└── .env                # API keys (NEVER commit this)
```

### Weekly Structure Pattern
Each week directory contains:
- **Lab notebooks** (`X_lab1.ipynb` to `X_lab5.ipynb`): Progressive exercises
- **Example apps** (`app.py`, etc.): Functional demonstrations
- **community_contributions/**: Student projects and variations
- **Sandbox folders**: Experimentation environments

### CrewAI Project Structure (Week 3)
```
project_name/
├── src/project_name/
│   ├── crew.py              # Agent and task orchestration
│   ├── main.py              # Entry point
│   ├── config/
│   │   ├── agents.yaml      # Agent definitions (role, goal, tools)
│   │   └── tasks.yaml       # Task definitions
│   └── tools/
│       └── custom_tool.py   # Custom tool implementations
├── pyproject.toml           # Project dependencies
└── .env                     # Project-specific keys
```

## High-Level Architecture

### Multi-Agent Orchestration Pattern
Used across Weeks 2-6 with framework-specific implementations:

```
Manager/Coordinator Agent
├── Planner Agent → Creates execution plan
├── Worker Agents → Execute tasks (often parallelized)
├── Synthesis Agent → Aggregates results
└── Output Agent → Delivers final result
```

**Example** (Week 2 - OpenAI Agents SDK):
```
ResearchManager
├── PlannerAgent → WebSearchPlan
├── SearchAgent → WebSearchResults (parallel execution)
├── WriterAgent → ReportData
└── EmailAgent → Send Report
```

### LangGraph State Machine Pattern (Week 4)
- Uses `StateGraph` and `MessagesState` for workflow definition
- Node-based execution with explicit state transitions
- SQLite checkpoint persistence for resumable workflows
- Example: `learn1.py` demonstrates basic graph construction

### Agent Configuration Approaches

**Declarative (CrewAI)**: YAML-based agent/task configuration
```yaml
# agents.yaml
researcher:
  role: Research Specialist
  goal: Find accurate information
  tools: [web_search, wikipedia]
```

**Programmatic (OpenAI, LangGraph, AutoGen)**: Python classes/functions
```python
# Define agents, tools, and execution flow in code
agent = Agent(role="researcher", tools=[search_tool])
```

### UI Pattern
- **Backend**: Separate agent logic (coordinator, agents, tools)
- **Frontend**: Gradio for web interfaces with streaming outputs
- **Async-first**: Heavy use of `async`/`await` for concurrent operations
- **Tracing**: LangSmith integration for debugging agent flows

## Technology Stack

### AI Frameworks (by week)
- **OpenAI Agents SDK** (`openai>=1.68.2`) - Week 2
- **CrewAI** (via `uv tool`) - Week 3
- **LangGraph** (`langgraph>=0.3.18`) - Week 4
- **Microsoft AutoGen** (`autogen-agentchat>=0.4.9.2`) - Week 5
- **Model Context Protocol** (`mcp[cli]>=1.5.0`) - Week 6

### LLM Providers
- **Anthropic Claude** (`langchain-anthropic>=0.3.10`)
- **OpenAI** (primary API)
- **Google Gemini** (alternative)
- **DeepSeek, Groq, OpenRouter** (cost-effective alternatives)
- **Ollama** (free local models)

### Key Libraries
- **Gradio** (`gradio>=5.22.0`) - Web UI framework
- **LangChain ecosystem** - Tool integrations, loaders
- **LangSmith** (`langsmith>=0.3.18`) - Tracing/observability
- **Plotly** (`plotly>=6.0.1`) - Visualizations (Week 6)
- **Playwright** (`playwright>=1.51.0`) - Web automation
- **BeautifulSoup4** - Web scraping
- **httpx** (`httpx>=0.28.1`) - Async HTTP
- **python-dotenv** - Environment configuration

## Environment Configuration

### .env File Location
**Must be in project root** (`agents/.env`) with exact name `.env`

### Required API Keys
```bash
OPENAI_API_KEY=sk-proj-...        # Primary (OpenAI)
ANTHROPIC_API_KEY=sk-ant-api03-... # Claude models
GOOGLE_API_KEY=...                 # Gemini
GEMINI_API_KEY=...                 # CrewAI Week 3 requirement
LANGSMITH_API_KEY=...              # Tracing (optional)

# Optional alternatives
DEEPSEEK_API_KEY=...               # Cost-effective
GROQ_API_KEY=...                   # Fast inference
OPENROUTER_API_KEY=...             # Multi-provider
```

**Note**: CrewAI requires **both** `GOOGLE_API_KEY` and `GEMINI_API_KEY` (same value).

## Platform-Specific Considerations

### Windows (Critical for Development)
**Setup gotchas that WILL break the environment**:

1. **260-character filename limit**: Must enable long paths in Windows Registry before cloning
   - See: `setup/SETUP-PC.md` section "Before we begin" #3
   - Requires restart after registry change

2. **Microsoft Build Tools**: Required for CrewAI and data science packages
   - See: `setup/SETUP-PC.md` section "Before we begin" #4
   - Without this, CrewAI fails with Chroma errors

3. **Windows PowerShell encoding**: Recent issue with `crewai create crew`
   - Fix: Run `$env:PYTHONUTF8 = "1"` before creating crews

4. **Permissions and anti-virus**: May interfere with installations
   - Temporarily disable if installation fails

### Kernel Selection (Jupyter)
When opening notebooks in Cursor/VS Code:
1. Click "Select Kernel" (top right)
2. Choose `.venv (Python 3.12.x)` - should be first/prominent option
3. If not visible: File → Preferences → VSCode Settings → search "venv" → set path to project root

## Development Patterns

### Async Execution (Week 2+)
Multi-agent systems use async patterns for concurrent execution:
```python
async def run_agents():
    results = await asyncio.gather(
        agent1.process(),
        agent2.process()
    )
```

### State Management
- **LangGraph**: `StateGraph` with typed state classes
- **AutoGen**: Message-based with `tickets.db` persistence
- **CrewAI**: Crew-managed state via task context

### Tool Integration
- Tools defined as Python classes or YAML configurations
- Agents use tools to interact with external systems (web search, APIs, databases)
- MCP (Week 6) standardizes tool interfaces

### Tracing and Debugging
- **LangSmith**: Set `LANGSMITH_API_KEY` for automatic tracing
- Traces agent decisions, tool calls, and execution flow
- Essential for debugging multi-agent interactions

## Common Workflows

### Starting New CrewAI Project
```bash
cd 3_crew/
crewai create crew my_project
cd my_project/
# Edit src/my_project/config/agents.yaml and tasks.yaml
# Edit src/my_project/crew.py and main.py
uv sync
crewai run
```

### Running Week Examples
```bash
# Week 1: Foundations
cd 1_foundations/
uv run app.py                    # Gradio demo

# Week 2: OpenAI Agents
cd 2_openai/
uv run deep_research.py          # Multi-agent research system

# Week 3: CrewAI
cd 3_crew/debate/
crewai run                       # Run debate crew

# Week 6: MCP Trading Floor
cd 6_mcp/
uv run app.py                    # Trading simulation with Plotly
```

### Adding Dependencies
```bash
# Add to project
uv add package_name

# For CrewAI projects
cd 3_crew/project_name/
uv add package_name
crewai install                   # Update lock file
```

## Testing and Validation

No centralized test suite - this is an educational repository focused on learning through notebooks and example applications.

### Manual Validation
```bash
# Verify environment
uv python list                   # Check Python 3.12+ available
uv tool list                     # Verify crewai installed
ls .venv/                        # Confirm virtual environment exists

# Run diagnostics
uv run setup/diagnostics.py      # Environment validation script
```

## Key Files

- `pyproject.toml` - Root dependencies for all weeks
- `uv.lock` - Locked dependency versions (708KB, auto-generated)
- `.env` - API keys (git-ignored, MUST be in project root)
- `.python-version` - Specifies Python 3.12
- `guides/01_intro.ipynb` - Course introduction and overview

## Current Development Status

**Active Branch**: `main`
**Recent Work**: Week 3 (CrewAI) completion and community contributions
**Modified**: `1_foundations/learn1.py` (LangGraph introduction)

## Resources

- Course videos: https://edwarddonner.com/2025/04/21/the-complete-agentic-ai-engineering-course/
- Troubleshooting: `setup/troubleshooting.ipynb`
- FAQ: https://edwarddonner.com/faq
- Guides: 12 essential notebooks in `guides/` directory

## Support

- Email: ed@edwarddonner.com
- LinkedIn: https://www.linkedin.com/in/eddonner/
- CrewAI docs: https://docs.crewai.com
- uv docs: https://docs.astral.sh/uv/

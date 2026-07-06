# AgriAdvisor

A production-grade, multi-agent agricultural advisory system that democratizes expert farming knowledge for smallholder farmers. Built as a capstone project demonstrating the full spectrum of agentic engineering.

## Track
**Agents for Good** — Solving agricultural challenges for 500M+ smallholder farmers who lack access to expert agronomic advice.

## Key Concepts Demonstrated

| Concept | Implementation |
|---------|---------------|
| Multi-Agent Systems (ADK) | 6 agents: 1 orchestrator + 5 specialist sub-agents |
| MCP Servers | 4 servers: weather, market prices, soil database, supply catalog |
| Agent Skills | 4 skills with progressive disclosure (SKILL.md) |
| UCP/AP2 Patterns | Supply agent with vendor discovery + payment guardrails |
| Security (7-Pillar) | Policy server, guardrails, context sanitization |
| Evaluation | Golden dataset + LLM-as-Judge + trajectory inspection |
| Spec-Driven Development | BDD/Gherkin specs drive implementation |
| Context Engineering | Static (AGENTS.md) vs Dynamic (Skills on demand) |

## Quick Start

```bash
# Install dependencies
pip install -e .

# Set your Gemini API key
export GOOGLE_API_KEY="your-key-here"

# Run the advisory system
python -m agents.orchestrator.main

# Run evaluation suite
python -m evaluation.eval_runner

# Test MCP servers independently
python -m mcp_servers.weather.server
python -m mcp_servers.market.server
python -m mcp_servers.soil.server
python -m mcp_servers.supply.server
```

## Architecture

```
Farmer Query → Orchestrator → [Sub-Agent] → [Skill + MCP Tools] → Response
                                    ↕
                            Policy Server (validates all tool calls)
```

### Multi-Agent Topology

```
                    ┌──────────────────────┐
                    │   Orchestrator Agent  │
                    └──────────┬───────────┘
          ┌───────────┬───────┼───────┬───────────┐
          ▼           ▼       ▼       ▼           ▼
    ┌──────────┐ ┌────────┐ ┌─────┐ ┌──────┐ ┌───────┐
    │   Crop   │ │  Pest  │ │ Wx  │ │Market│ │Supply │
    │ Planning │ │  Mgmt  │ │ Adv │ │Timing│ │(UCP)  │
    └────┬─────┘ └───┬────┘ └──┬──┘ └──┬───┘ └───┬───┘
         │           │         │       │         │
         ▼           ▼         ▼       ▼         ▼
    ┌─────────────────────────────────────────────────┐
    │              MCP Server Layer                     │
    │  [Weather]  [Market]  [Soil]  [Supply/UCP]      │
    └─────────────────────────────────────────────────┘
```

## Project Structure

```
agriadvisor/
├── agents/              # ADK multi-agent system (5 sub-agents + orchestrator)
├── mcp_servers/         # 4 MCP servers (weather, market, soil, supply)
├── skills/              # Agent Skills library (4 skills with progressive disclosure)
├── security/            # Policy server + guardrails + context sanitization
├── evaluation/          # Golden dataset (30 cases) + LLM-as-Judge + eval runner
├── specs/               # BDD specifications (Gherkin)
├── AGENTS.md            # Project conventions for coding agents
├── pyproject.toml       # Dependencies
└── README.md            # This file
```

## Course Concepts Mapping

| Course Day | Concept | Where Demonstrated |
|-----------|---------|-------------------|
| Day 1 | Factory Model / Harness | AGENTS.md + multi-agent architecture |
| Day 1 | Context Engineering | Skills (dynamic) vs AGENTS.md (static) |
| Day 1 | Conductor → Orchestrator | Orchestrator delegates to specialists |
| Day 2 | MCP Protocol | 4 MCP servers with stdio transport |
| Day 2 | A2A Communication | Sub-agent delegation via ADK |
| Day 2 | UCP/AP2 Patterns | Supply agent with catalog + payment guardrails |
| Day 3 | Agent Skills (SKILL.md) | 4 skills with progressive disclosure |
| Day 3 | Skill Evaluation | Trigger accuracy + golden dataset |
| Day 4 | 7-Pillar Security | Policy server, banned substances, PII protection |
| Day 4 | Evaluation Framework | LLM-as-Judge, trajectory, safety scoring |
| Day 5 | Spec-Driven Development | BDD/Gherkin specs in specs/ |
| Day 5 | Zero-Trust Development | Policy server + context sanitization |

## Why AgriAdvisor vs Raw LLMs (ChatGPT/Gemini)?

A farmer could open ChatGPT and ask "what should I plant?" — so why does AgriAdvisor exist?

### The Problem with Raw LLMs for Farmers

| Problem | Raw LLM (ChatGPT/Gemini) | AgriAdvisor |
|---------|--------------------------|-------------|
| **Real-time data** | No access to live weather, market prices, soil data | MCP servers fetch real-time local data |
| **Dangerous advice** | May recommend banned pesticides (paraquat, endosulfan) | Policy server BLOCKS all banned substances |
| **Hallucination** | Confidently invents crop prices, weather forecasts | Grounded in real API data (Open-Meteo, market DB) |
| **Budget safety** | No spending guardrails | AP2-style mandate blocks overspending |
| **Localized knowledge** | Generic global knowledge | Region-specific soil profiles, local mandis, seasonal calendars |
| **Actionable output** | "Consider consulting an agronomist" | "Plant rice in June week 2, soil pH 7.5, nearest mandi Ludhiana at ₹2200/quintal" |
| **Supply chain** | Can't help buy anything | Searches suppliers, places orders with budget guardrails |
| **Audit trail** | No logging | Full observability — trace every recommendation |
| **Multilingual** | Responds in English by default | Auto-detects farmer's language (Hindi, Punjabi, Tamil, etc.) |

### The Core Insight

A raw LLM is like asking a random stranger for farming advice — they might know things, but they:
- Can't check today's weather for YOUR field
- Can't look up today's mandi price for YOUR crop
- Can't verify if a pesticide is banned in YOUR country
- Can't help you BUY the seeds they recommend
- Have no accountability if their advice destroys your crop

AgriAdvisor is a **team of domain specialists** (agronomist + entomologist + economist + procurement officer) who:
- Check real-time data before advising
- Are physically prevented from recommending anything dangerous
- Can act on your behalf (find suppliers, place orders)
- Leave an audit trail for every recommendation
- Speak your language

### Accessibility Features

- **Multilingual:** Auto-detects and responds in Hindi, Punjabi, Tamil, Telugu, Marathi, Bengali, Kannada, Gujarati, English
- **Simple Language:** All responses use short sentences, bullet points, no jargon
- **Voice-Ready:** Architecture supports speech-to-text input and text-to-speech output (Gemini natively supports audio)
- **Low-Bandwidth:** Text-based responses work on 2G connections
- **Visual Outputs:** Crop calendars and market comparisons formatted for easy scanning

## License

MIT

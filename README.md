# AgriAdvisor

A production-grade, multi-agent agricultural advisory system that democratizes expert farming knowledge for smallholder farmers. Built as a capstone project demonstrating the full spectrum of agentic engineering.

## Track
**Agents for Good** — Solving agricultural challenges for 500M+ smallholder farmers who lack access to expert agronomic advice.

## Live Demo
🌐 **[agriadvisor-production-dcdd.up.railway.app](https://agriadvisor-production-dcdd.up.railway.app)**

## Key Concepts Demonstrated

| Concept | Implementation | Code Location |
|---------|---------------|---------------|
| Multi-Agent Systems (ADK) | 6 agents: 1 orchestrator + 5 specialists | `agents/orchestrator/agent.py` |
| MCP Servers | 4 servers: weather, market, soil, supply | `mcp_servers/*/server.py` |
| Agent Skills + Progressive Disclosure | 4 skills loaded on demand via tools | `skills/*/SKILL.md` + `agents/*/agent.py` (load_*_knowledge tools) |
| UCP/AP2 Patterns | Supply agent with vendor discovery + budget mandates | `mcp_servers/supply/tools.py` |
| A2UI (Generative UI) | Visual rendering of responses (cards, badges, formatted lists) | `agents/orchestrator/web.py` (renderA2UI) |
| Security (7-Pillar) | Policy server validates every response | `security/policy_server.py` wired in `web.py` |
| Evaluation | 30-case golden dataset + LLM-as-Judge + trajectory | `evaluation/` |
| Spec-Driven Development | BDD/Gherkin specs | `specs/scenarios.feature` |
| Context Engineering | Static (AGENTS.md) vs Dynamic (Skills on demand) | `AGENTS.md` + `skills/` |
| Multilingual + Voice | Per-message language detection + speech I/O | `agents/orchestrator/web.py` |

## Quick Start

```bash
# Install dependencies
pip3 install -e .

# Set your Gemini API key (get from https://aistudio.google.com/apikey)
export GOOGLE_API_KEY="your-key-here"

# Run web UI
python3 -m agents.orchestrator.web
# Open http://localhost:8000

# Run CLI mode
python3 -m agents.orchestrator.main

# Run evaluation suite
python3 -m evaluation.eval_runner
```

## Architecture

```
Farmer (Voice/Text) → [Web UI + A2UI Rendering]
         ↓
[Orchestrator Agent] → Intent Classification
         ↓ (A2A delegation)
┌────────┼────────┬────────┬────────┐
↓        ↓        ↓        ↓        ↓
[Crop]  [Pest]  [Weather] [Market] [Supply]
Agent    Agent    Agent    Agent    Agent
  │        │        │        │        │
  │ load_crop_knowledge()    │        │
  │        │ load_pest_knowledge()   │
  │        │        │ load_weather_knowledge()
  │        │        │        │ load_market_knowledge()
  ↓        ↓        ↓        ↓        ↓
[Soil   [Pest    [Weather [Market [Supply
 MCP]    DB]      MCP]    MCP]    MCP/UCP]
         ↕
   [Policy Server] ← Validates EVERY response
   - Banned substance blocking (structural gating)
   - Budget mandate enforcement (AP2)
   - Dangerous advice pattern detection (semantic gating)
```

### Progressive Disclosure (3 Levels)

```
Level 1 (always loaded): Skill metadata — name + description (~50 tokens each)
Level 2 (on agent activation): Agent instruction — role + workflow (~200 tokens)
Level 3 (on demand via tool): Skill references — crop_database.md, pest_database.md, etc.
                              Loaded ONLY when agent calls load_*_knowledge()
```

## Project Structure

```
agriadvisor/
├── agents/
│   ├── orchestrator/
│   │   ├── agent.py          # Orchestrator with 5 sub-agents
│   │   ├── main.py           # CLI entry point
│   │   └── web.py            # Web UI with A2UI + voice + policy server
│   ├── crop_planning/
│   │   └── agent.py          # Tools: get_soil_profile, get_weather_forecast, load_crop_knowledge
│   ├── pest_management/
│   │   └── agent.py          # Tools: identify_pest, get_treatment, load_pest_knowledge
│   ├── weather_advisory/
│   │   └── agent.py          # Tools: get_current_weather, get_forecast, load_weather_knowledge
│   ├── market_timing/
│   │   └── agent.py          # Tools: get_crop_price, get_price_forecast, load_market_knowledge
│   └── supply/
│       └── agent.py          # Tools: search_suppliers, get_catalog, create_purchase_order
├── mcp_servers/
│   ├── weather/server.py     # Open-Meteo API (REAL live data)
│   ├── market/server.py      # Realistic price simulation
│   ├── soil/server.py        # Curated Indian soil profiles
│   └── supply/server.py      # UCP catalog + AP2 budget enforcement
├── skills/
│   ├── crop_calendar/        # SKILL.md + references/crop_database.md, growing_seasons.md
│   ├── pest_identification/  # SKILL.md + references/pest_database.md, treatment_protocols.md
│   ├── weather_interpretation/ # SKILL.md + references/farming_weather_rules.md
│   └── market_timing/        # SKILL.md + references/storage_cost_guide.md
├── security/
│   ├── policy_server.py      # Structural + semantic gating
│   ├── policies.yaml         # Banned substances, budget limits, blocked patterns
│   ├── guardrails.py         # ADK hooks (before/after tool calls)
│   └── context_sanitizer.py  # PII masking, location anonymization
├── evaluation/
│   ├── golden_dataset.json   # 30 test cases
│   ├── eval_runner.py        # Multi-method scoring (trajectory, routing, content, safety)
│   └── judges/
│       ├── intent_judge.py   # LLM-as-Judge with position-swap bias mitigation
│       └── safety_judge.py   # Banned substance + dangerous advice detection
├── specs/
│   ├── spec.md               # DDD technical specification
│   └── scenarios.feature     # BDD/Gherkin acceptance criteria
├── AGENTS.md                 # Project conventions (harness config)
├── Dockerfile                # Railway deployment
└── pyproject.toml
```

## Course Concepts Mapping

| Course Day | Concept | Where Demonstrated |
|-----------|---------|-------------------|
| Day 1 | Factory Model / Harness | `AGENTS.md` + multi-agent architecture |
| Day 1 | Context Engineering | Skills (dynamic, on-demand) vs `AGENTS.md` (static, always loaded) |
| Day 1 | Conductor → Orchestrator | Orchestrator delegates to specialists via ADK sub_agents |
| Day 2 | MCP Protocol | 4 MCP servers with stdio transport (`mcp_servers/*/server.py`) |
| Day 2 | A2A Communication | Sub-agent delegation via ADK (`agents/orchestrator/agent.py`) |
| Day 2 | UCP/AP2 Patterns | Supply agent: `search_suppliers` (UCP) + `create_purchase_order` with budget mandate (AP2) |
| Day 2 | A2UI | `renderA2UI()` in web.py — visual cards, price badges, formatted lists |
| Day 3 | Agent Skills (SKILL.md) | 4 skills with progressive disclosure (`skills/*/SKILL.md`) |
| Day 3 | Progressive Disclosure | `load_*_knowledge()` tools load references on demand (Level 3) |
| Day 3 | Skill Evaluation | Trigger accuracy + golden dataset + trajectory scoring |
| Day 4 | 7-Pillar Security | Policy server with structural + semantic gating (`security/`) |
| Day 4 | Evaluation Framework | LLM-as-Judge, IN_ORDER trajectory, pass^k safety (`evaluation/`) |
| Day 4 | Adversarial Testing | Safety judge with banned substance + dangerous advice detection |
| Day 5 | Spec-Driven Development | BDD/Gherkin in `specs/scenarios.feature` |
| Day 5 | Zero-Trust Development | Policy server validates every response before delivery |
| Day 5 | Code Review Skills | `AGENTS.md` defines review workflow |

## Why AgriAdvisor vs Raw LLMs (ChatGPT/Gemini)?

| Capability | Raw LLM | AgriAdvisor |
|-----------|---------|-------------|
| Live weather for specific farm | No | Yes (Weather MCP → Open-Meteo API) |
| Today's mandi prices | Hallucinated | Yes (Market MCP) |
| Block banned pesticides | No | Yes (Policy Server structural gating) |
| Budget enforcement | No | Yes (AP2 mandate in Supply MCP) |
| Purchase supplies | No | Yes (UCP patterns in Supply agent) |
| Audit trail | No | Yes (full response validation logging) |
| Speak farmer's language | Sometimes | Always (per-message Unicode detection) |
| Voice for illiterate users | No | Yes (speech-to-text + auto-read) |
| Visual output | No | Yes (A2UI: cards, badges, formatted lists) |
| Progressive knowledge | All or nothing | On-demand (3-level disclosure) |

## Accessibility

- **Multilingual:** Auto-detects per-message (Hindi, Punjabi, Tamil, Telugu, Marathi, Bengali, Kannada, Gujarati, English)
- **Voice Input:** Mic button → speech-to-text (works in any language)
- **Voice Output:** Auto-reads responses + "Read Aloud" button
- **Visual (A2UI):** Prices shown as green badges, steps as numbered cards, lists with visual indicators
- **Low-Bandwidth:** Works on 2G connections

## Evaluation

- **30-case golden dataset** — realistic Indian farming scenarios
- **IN_ORDER trajectory scoring** for action-allowed skills (pest must diagnose BEFORE recommending treatment)
- **ANY_ORDER trajectory scoring** for read-only skills
- **pass^k (k=3)** — skills must pass 3 consecutive adversarial tests to graduate
- **LLM-as-Judge** with position-swap bias mitigation (5 dimensions: relevance, actionability, safety, completeness, clarity)

## License

MIT

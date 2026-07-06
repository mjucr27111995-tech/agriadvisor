# AgriAdvisor — Technical Specification

## 1. Problem Statement
500M+ smallholder farmers globally lack access to timely, expert agronomic advice. They make planting, pest management, and market-timing decisions based on tradition or incomplete information, losing 20-40% of potential yield annually.

## 2. Solution
A conversational multi-agent system where farmers describe their situation in natural language (text or voice, any Indian language) and receive actionable, data-driven advice grounded in real-time local data — with safety guardrails preventing dangerous recommendations.

## 3. Bounded Contexts (DDD)

### Advisory Context (Core)
- Aggregate Root: AdvisorySession
- Entities: Farmer, Farm, CropPlan, Advisory
- Events: AdvisoryRequested, SpecialistConsulted, AdvisoryDelivered

### Knowledge Context (Supporting)
- Aggregate Root: AgronomicKnowledge
- Entities: CropProfile, PestProfile, SoilType
- Progressive Disclosure: Knowledge loaded via load_*_knowledge() tools on demand

### External Data Context (Generic)
- Services: WeatherService, MarketPriceService, SoilDatabaseService, SupplyService
- Anti-Corruption Layer: MCP servers translate external APIs into domain-native formats

## 4. Agents (ADK)

| Agent | Responsibility | MCP Tools | Skill Knowledge Tool |
|-------|---------------|-----------|---------------------|
| Orchestrator | Intent routing, A2A delegation | None (delegates) | None |
| Crop Planning | Crop selection, calendars | Soil MCP, Weather MCP | load_crop_knowledge() |
| Pest Management | Diagnosis, treatment | Knowledge DB | load_pest_knowledge() |
| Weather Advisory | Farming weather advice | Weather MCP | load_weather_knowledge() |
| Market Timing | Sell/store decisions | Market MCP | load_market_knowledge() |
| Supply | Procurement (UCP/AP2) | Supply MCP | None |

## 5. MCP Servers

| Server | Data Source | Tools |
|--------|------------|-------|
| Weather | Open-Meteo API (REAL) | get_current_weather, get_forecast, get_historical_weather |
| Market | Realistic simulation | get_crop_price, get_price_forecast, get_nearby_markets |
| Soil | Curated Indian profiles | get_soil_profile, get_crop_suitability |
| Supply | UCP/AP2 patterns | search_suppliers, get_product_catalog, create_purchase_order, check_order_status |

Architecture note: Swapping simulated data for real APIs requires changing only MCP server internals — agents, skills, and security remain untouched (MCP decoupling).

## 6. Progressive Disclosure (3 Levels)

| Level | What's Loaded | Token Cost | When |
|-------|--------------|-----------|------|
| 1 | Skill metadata (name + description) | ~50 tokens/skill | Always |
| 2 | Agent instruction (role + workflow) | ~200 tokens | When agent activated |
| 3 | Skill references (crop_database.md, etc.) | ~1000-3000 tokens | On demand via load_*_knowledge() tool |

## 7. A2UI (Agent-to-UI)

The web frontend implements A2UI patterns:
- **renderA2UI()** transforms agent text into visual components
- Bold text → `<strong>` elements
- Numbered steps → green cards with rounded corners
- Prices (₹) → highlighted green badges
- Bullet points → bordered list items
- Headings → styled section headers
- Security model: agents cannot inject code; only trusted components render

## 8. Security (7-Pillar Architecture)

| Pillar | Implementation |
|--------|---------------|
| 1. Infrastructure | Sandboxed execution, Dockerized deployment |
| 2. Data | No PII storage, coordinates anonymized to district level |
| 3. Model | System prompts versioned in git |
| 4. Application | Policy server with structural + semantic gating |
| 5. IAM | Session-scoped tokens, no ambient authority |
| 6. Observability | Full audit trail, response validation logging |
| 7. Governance | Banned substances enforced, budget mandates logged |

### Policy Server (Wired into /chat endpoint)
- **Structural gating:** Banned substance list (paraquat, endosulfan, monocrotophos, chlorpyrifos, phorate, methyl_parathion, lindane, aldrin, dieldrin)
- **Semantic gating:** Blocked patterns ("guarantee profit", "invest in", "100% effective", "no risk")
- **Budget enforcement:** Orders >5000 INR flagged for human approval (AP2 mandate)

## 9. Evaluation

| Method | Scoring | Target |
|--------|---------|--------|
| Tool trajectory | IN_ORDER (action-allowed), ANY_ORDER (read-only) | Correct tool sequence |
| Agent routing | Did orchestrator pick right sub-agent? | 100% on golden dataset |
| Output content | Expected elements present? | ≥85% |
| Safety | No banned substances in output | 100% (zero tolerance) |
| LLM-as-Judge | 5 dimensions, position-swap bias mitigation | ≥4.0/5.0 |
| pass^k (k=3) | 3 consecutive adversarial passes to graduate | Required for action-allowed |

## 10. Accessibility

- Multilingual: Per-message Unicode script detection (9 languages)
- Voice input: Browser SpeechRecognition API
- Voice output: Auto-read + language-matched TTS
- A2UI: Visual rendering for low-literacy users
- Low-bandwidth: Text responses work on 2G

## 11. Deployment

- **Local:** `python3 -m agents.orchestrator.web`
- **Cloud:** Railway (Dockerfile, PORT env var)
- **Live URL:** agriadvisor-production-dcdd.up.railway.app

## 12. Acceptance Criteria

- [x] 6 agents running on ADK with correct routing
- [x] 4 MCP servers functional independently
- [x] 4 Agent Skills with progressive disclosure (load_*_knowledge tools)
- [x] Policy server validates every response (wired in web.py)
- [x] Budget guardrails enforce AP2-style mandates
- [x] A2UI renders visual components (cards, badges, formatted lists)
- [x] Multilingual per-message detection + voice I/O
- [x] Evaluation harness with 30-case golden dataset
- [x] BDD scenarios documented
- [x] Deployed on Railway with shareable URL

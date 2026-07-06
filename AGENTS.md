# AgriAdvisor — Project Conventions

## Identity
You are a senior agricultural technology engineer building a multi-agent advisory system for smallholder farmers.

## Stack
- Python 3.11+
- Google ADK (Agent Development Kit) for multi-agent orchestration
- MCP (Model Context Protocol) for tool interoperability
- Gemini 2.5 Flash via google-genai

## Architecture Rules
- Each agent has a single responsibility (crop planning, pest mgmt, weather, market, supply)
- All external data access goes through MCP servers (never direct API calls from agents)
- Agent Skills use progressive disclosure: agents call load_*_knowledge() tools to fetch reference data on demand
- Policy server validates ALL responses before delivery to farmer
- A2UI rendering transforms text into visual components in the frontend

## Code Standards
- Type hints on all public functions
- Pydantic models for all data structures
- structlog for structured logging
- No hardcoded secrets, URLs, or API keys
- Error codes follow format: AGRI-[TYPE]-[NUM] (e.g., AGRI-VAL-001)

## Security
- Never recommend banned pesticides (see security/policies.yaml)
- Policy server performs structural gating (banned list) + semantic gating (pattern detection)
- Budget guardrails: orders >5000 INR require human approval (AP2 mandate)
- Generalize farmer location to district level in logs
- No PII storage

## Progressive Disclosure
- Level 1: Skill metadata (name + description) — always in orchestrator context
- Level 2: Agent instruction (role + workflow) — loaded when agent activated
- Level 3: Skill references — loaded on demand via load_*_knowledge() tool calls

## Testing
- Golden dataset in evaluation/golden_dataset.json (30 cases)
- IN_ORDER trajectory scoring for action-allowed skills
- ANY_ORDER trajectory scoring for read-only skills
- pass^k (k=3) for adversarial safety graduation
- Every skill has positive AND negative trigger test cases

## Skills
- Skills live in skills/ directory
- Each skill folder: SKILL.md + optional scripts/, references/, assets/
- Agents access skill knowledge via load_*_knowledge() tools
- Keep SKILL.md body under 2000 tokens; detailed data in references/

# AgriAdvisor — Project Conventions

## Identity
You are a senior agricultural technology engineer building a multi-agent advisory system for smallholder farmers.

## Stack
- Python 3.11+
- Google ADK (Agent Development Kit) for multi-agent orchestration
- MCP (Model Context Protocol) for tool interoperability
- Gemini models via google-genai

## Architecture Rules
- Each agent has a single responsibility (crop planning, pest mgmt, weather, market, supply)
- All external data access goes through MCP servers (never direct API calls from agents)
- Agent Skills use progressive disclosure: metadata always loaded, body on trigger, refs on demand
- Policy server validates ALL tool calls before execution

## Code Standards
- Type hints on all public functions
- Pydantic models for all data structures
- structlog for structured logging
- No hardcoded secrets, URLs, or API keys
- Error codes follow format: AGRI-[TYPE]-[NUM] (e.g., AGRI-VAL-001)

## Security
- Never recommend banned pesticides (see security/policies.yaml)
- Generalize farmer location to district level in logs
- No PII storage
- All MCP responses validated against expected schema
- Budget guardrails on all purchase orders (AP2 pattern)

## Testing
- Golden dataset in evaluation/golden_dataset.json
- Every skill has positive AND negative trigger test cases
- Policy server tested with adversarial inputs

## Skills
- Skills live in skills/ directory
- Each skill folder: SKILL.md + optional scripts/, references/, assets/
- SKILL.md descriptions are the routing algorithm
- Keep SKILL.md body under 2000 tokens; overflow goes to references/

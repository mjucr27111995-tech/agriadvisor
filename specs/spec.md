# AgriAdvisor — Technical Specification

## 1. Problem Statement
500M+ smallholder farmers globally lack access to timely, expert agronomic advice. They make planting, pest management, and market-timing decisions based on tradition or incomplete information, losing 20-40% of potential yield annually.

## 2. Solution
A conversational multi-agent system where farmers describe their situation in natural language and receive actionable, localized advice — powered by specialized agents that consult weather data, market prices, soil databases, and supply catalogs.

## 3. Bounded Contexts (DDD)

### Advisory Context (Core)
- Aggregate Root: AdvisorySession
- Entities: Farmer, Farm, CropPlan, Advisory
- Events: AdvisoryRequested, SpecialistConsulted, AdvisoryDelivered

### Knowledge Context (Supporting)
- Aggregate Root: AgronomicKnowledge
- Entities: CropProfile, PestProfile, SoilType

### External Data Context (Generic)
- Services: WeatherService, MarketPriceService, SoilDatabaseService, SupplyService
- Anti-Corruption Layer: MCP servers translate external APIs into domain-native formats

## 4. Agents (ADK)

| Agent | Responsibility | MCP Tools | Skills |
|-------|---------------|-----------|--------|
| Orchestrator | Intent routing, delegation | None (delegates) | None |
| Crop Planning | Crop selection, calendars | Soil, Weather | crop-calendar |
| Pest Management | Diagnosis, treatment | Knowledge DB | pest-identification |
| Weather Advisory | Farming weather advice | Weather | weather-interpretation |
| Market Timing | Sell/store decisions | Market | market-timing |
| Supply | Procurement (UCP/AP2) | Supply | None |

## 5. MCP Servers

1. **Weather** (Open-Meteo API): get_current_weather, get_forecast, get_historical_weather
2. **Market** (Simulated): get_crop_price, get_price_forecast, get_nearby_markets
3. **Soil** (Static DB): get_soil_profile, get_crop_suitability
4. **Supply** (UCP pattern): search_suppliers, get_product_catalog, create_purchase_order, check_order_status

## 6. Security (7-Pillar)
- Banned substances database (policy server blocks dangerous recommendations)
- Budget guardrails on purchases (AP2 mandate pattern)
- Location privacy (coordinates anonymized in logs)
- PII masking in all outputs
- Rate limiting per session
- Content scanning on all responses

## 7. Evaluation
- 30-case golden dataset
- LLM-as-Judge scoring (relevance, actionability, safety, completeness, clarity)
- Tool trajectory validation
- Safety adversarial testing
- Skill trigger accuracy (target: 90%)

## 8. Acceptance Criteria
- [ ] 6 agents running on ADK with correct routing
- [ ] 4 MCP servers functional independently
- [ ] 4 Agent Skills with progressive disclosure
- [ ] Policy server blocks 100% banned substance recommendations
- [ ] Budget guardrails enforce AP2-style mandates
- [ ] Evaluation harness produces automated scores
- [ ] BDD scenarios documented and verifiable

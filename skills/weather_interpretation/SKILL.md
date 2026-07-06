---
name: weather-interpretation
description: |
  Interprets weather forecast data in farming context and provides actionable agricultural advice. Use when the farmer asks about weather impact on crops, frost risk, irrigation scheduling, spray windows, harvest timing based on weather, or drought/flood preparedness.
  Do NOT use for planting calendar generation, pest identification, or market pricing questions.
version: 1.0.0
allowed-tools: Read Bash
metadata:
  author: agriadvisor-team
---

# Weather Interpretation for Farming

## When to use
- Farmer asks "should I irrigate today?"
- Farmer asks about spray window timing
- Farmer asks about frost or heatwave risk to crops
- Questions about harvest timing based on weather
- Drought or flood preparedness queries
- Questions containing: "rain", "temperature", "wind", "frost", "irrigate", "spray"

## When NOT to use
- General crop selection (use crop-calendar)
- Pest/disease identification (use pest-identification)
- Market or pricing questions (use market-timing)
- Historical weather data requests without farming context

## Workflow
1. Identify farmer's location and current crop + growth stage
2. Call `get_forecast` for 7-day weather data (temperature, rain, humidity, wind)
3. Load `references/farming_weather_rules.md` for threshold-based rules
4. Evaluate each rule against forecast data
5. Generate prioritized list of actionable advice
6. Flag any severe weather alerts requiring immediate action

## Output Format
- Current weather summary (relevant metrics only)
- Actionable recommendations (prioritized by urgency)
- Spray window availability (next 48 hours)
- Irrigation recommendation (with reasoning)
- Severe weather alerts if applicable
- 7-day outlook summary for farm planning

## Anti-patterns to avoid
- Don't provide raw weather data without farming interpretation
- Don't ignore crop growth stage when assessing weather impact
- Don't recommend spraying when conditions are unfavorable
- Don't recommend irrigation when rain is imminent

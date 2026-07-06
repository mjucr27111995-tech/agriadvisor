---
name: crop-calendar
description: |
  Generates region-specific planting calendars based on soil type, climate data, and market conditions. Use when the farmer asks about when to plant, what to plant, crop rotation schedules, seasonal planning, or kharif/rabi season recommendations.
  Do NOT use for pest/disease identification, weather alerts, or market pricing questions.
version: 1.0.0
allowed-tools: Read Bash
metadata:
  author: agriadvisor-team
---

# Crop Calendar Generation

## When to use
- Farmer asks "what should I plant?"
- Farmer asks about planting season timing
- Farmer needs crop rotation advice
- Questions about kharif/rabi/zaid season crops

## When NOT to use
- Pest or disease symptoms described
- Pure weather questions without planting context
- Market price or selling questions

## Workflow
1. Identify farmer's location (latitude/longitude or region name)
2. Call `get_soil_profile` to understand soil characteristics
3. Call `get_forecast` to check upcoming weather patterns
4. Cross-reference with crop database in `references/crop_database.md`
5. Generate calendar using `references/growing_seasons.md`
6. Format output using `assets/calendar_template.md`

## Output Format
- List recommended crops with planting month
- Include soil suitability rating for each crop
- Note any weather risks from forecast
- Suggest crop rotation sequence if multi-season

## Anti-patterns to avoid
- Don't recommend crops unsuitable for the soil type
- Don't ignore current season when making recommendations
- Don't recommend water-intensive crops in water-scarce areas

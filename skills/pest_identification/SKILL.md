---
name: pest-identification
description: |
  Identifies crop pests and diseases from symptom descriptions and recommends IPM-based treatment protocols. Use when the farmer describes spots on leaves, wilting, insect damage, discoloration, holes in fruit, white powder on stems, stunted growth, or any visible abnormality on their crop.
  Do NOT use for planting schedules, weather forecasts, market prices, or general crop advice without symptom context.
version: 1.0.0
allowed-tools: Read Bash
metadata:
  author: agriadvisor-team
---

# Pest & Disease Identification

## When to use
- Farmer describes visible symptoms (spots, wilting, holes, discoloration)
- Farmer mentions insect presence on crops
- Farmer reports sudden crop damage or death
- Questions containing: "disease", "pest", "insect", "fungus", "blight", "rot", "wilt"

## When NOT to use
- Planting or calendar questions without disease context
- Weather-only queries
- Market or pricing questions
- General nutrition/fertilizer questions (unless linked to deficiency symptoms)

## Workflow
1. Parse symptom description — extract crop name, plant part affected, visual symptoms, timing
2. Load `references/pest_database.md` and match symptoms against known patterns
3. Rank top 3 likely diagnoses by symptom overlap
4. Load `references/treatment_protocols.md` for recommended interventions
5. Verify no banned substances in recommendations
6. Format output using `assets/diagnosis_template.md`

## Output Format
- Top 3 likely diagnoses with confidence percentage
- For each diagnosis: description, confirming symptoms, affected plant parts
- Treatment protocol: organic first, then approved chemical options
- Preventive measures for future seasons
- Escalation note if severity is high

## Anti-patterns to avoid
- Never recommend banned pesticides (see treatment_protocols.md header)
- Never provide single-diagnosis without differential possibilities
- Never skip organic/cultural controls before chemical recommendations
- Never ignore crop growth stage when recommending treatments

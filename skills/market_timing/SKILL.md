---
name: market-timing
description: |
  Advises farmers on optimal selling timing by analyzing current market prices, price trends, storage costs, and demand forecasts. Use when the farmer asks about when to sell, current mandi prices, whether to store or sell, MSP vs market price comparison, or profit maximization on harvest.
  Do NOT use for crop selection, pest management, weather interpretation, or input purchasing questions.
version: 1.0.0
allowed-tools: Read Bash
metadata:
  author: agriadvisor-team
---

# Market Timing Advisory

## When to use
- Farmer asks "should I sell now or wait?"
- Farmer asks about current market prices (mandi rates)
- Farmer asks about MSP (Minimum Support Price) comparison
- Questions about storage vs. immediate sale decision
- Questions containing: "sell", "price", "market", "mandi", "MSP", "rate", "profit"

## When NOT to use
- Crop selection or planting questions (use crop-calendar)
- Pest or disease problems (use pest-identification)
- Weather impact questions (use weather-interpretation)
- Input cost or fertilizer pricing questions

## Workflow
1. Identify crop, quantity, quality grade, and farmer's location
2. Call `get_mandi_prices` for current local and nearby market rates
3. Load `references/storage_cost_guide.md` for storage economics
4. Calculate break-even storage duration (price appreciation vs. storage cost + loss)
5. Check seasonal price patterns for the crop
6. Generate sell/store/wait recommendation with reasoning

## Output Format
- Current market price vs. MSP comparison
- Storage cost analysis (per quintal per month)
- Price trend indicator (rising / stable / declining)
- Clear recommendation: SELL NOW / STORE (duration) / WAIT (days)
- Break-even calculation showing the math
- Risk factors (quality degradation, price volatility)

## Anti-patterns to avoid
- Don't advise storage without considering farmer's financial needs (loan EMIs, etc.)
- Don't ignore quality degradation risk during storage
- Don't recommend storage for perishable crops without cold storage access
- Don't compare prices without accounting for transport costs to distant mandis

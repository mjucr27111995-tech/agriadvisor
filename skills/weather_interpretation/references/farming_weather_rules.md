# Farming Weather Rules & Thresholds

## Spray Application Rules

| Rule ID | Condition | Action | Reasoning |
|---------|-----------|--------|-----------|
| SPR-001 | Rain expected within 6 hours | DO NOT spray | Chemical washes off; wasted input cost |
| SPR-002 | Wind speed > 10 km/h | DO NOT spray | Drift causes uneven coverage and environmental harm |
| SPR-003 | Temperature > 35°C | DO NOT spray | Rapid evaporation reduces efficacy; phytotoxicity risk |
| SPR-004 | Relative humidity < 40% | Avoid spraying | Droplets evaporate before reaching target |
| SPR-005 | Dew present on leaves | Wait until dew dries | Dilutes concentration; uneven coverage |
| SPR-006 | No rain for next 24h + wind < 8 km/h + temp 20–30°C | IDEAL spray window | Optimal absorption and coverage |

## Irrigation Rules

| Rule ID | Condition | Action | Reasoning |
|---------|-----------|--------|-----------|
| IRR-001 | Max temp > 40°C for 3+ consecutive days | Irrigate immediately | Crop water stress; potential wilting |
| IRR-002 | Rain > 20mm expected within 24 hours | Skip irrigation | Natural water supply incoming; avoid waterlogging |
| IRR-003 | Rain > 50mm expected | Ensure drainage | Waterlogging risk for sensitive crops |
| IRR-004 | No rain for 7+ days in kharif season | Schedule irrigation | Monsoon break; crops under stress |
| IRR-005 | Soil moisture < 50% field capacity | Irrigate | Critical threshold for most crops |
| IRR-006 | Flowering/grain filling stage + no rain 5 days | Priority irrigation | Most water-sensitive growth stage |

## Frost & Cold Rules

| Rule ID | Condition | Action | Reasoning |
|---------|-----------|--------|-----------|
| FRT-001 | Min temp < 4°C forecast | Frost alert — protect crops | Ice crystal damage to plant cells |
| FRT-002 | Clear sky + low humidity + calm wind at night | Increased frost risk | Radiative cooling maximized |
| FRT-003 | Min temp < 2°C for wheat at flowering | Critical damage risk | Sterility in wheat flowers |
| FRT-004 | Min temp < 10°C for rice seedlings | Delay transplanting | Seedling mortality/slow establishment |
| FRT-005 | Frost expected + vegetable crop | Apply light irrigation evening before | Water releases heat; reduces frost damage |

## Heat Stress Rules

| Rule ID | Condition | Action | Reasoning |
|---------|-----------|--------|-----------|
| HET-001 | Max temp > 35°C at wheat grain filling | Heat stress alert | Forced maturity; shriveled grain |
| HET-002 | Max temp > 40°C for any crop | Immediate protective action | Leaf scorching; pollen sterility |
| HET-003 | Max temp > 42°C + hot wind (loo) | Critical alert | Rapid desiccation; high mortality risk |
| HET-004 | Night temp > 28°C during rice flowering | Spikelet sterility risk | Night respiration depletes reserves |

## Harvest Timing Rules

| Rule ID | Condition | Action | Reasoning |
|---------|-----------|--------|-----------|
| HRV-001 | No rain for 3+ days + low humidity (<60%) | Good harvest window | Grain dry enough for cutting; less post-harvest loss |
| HRV-002 | Rain expected within 48 hours + mature crop | Harvest immediately | Prevent grain damage, sprouting, discoloration |
| HRV-003 | Continuous rain 5+ days forecast | Delay if possible; prepare covered threshing | Wet grain = mold, mycotoxins |
| HRV-004 | Early morning dew + mature wheat | Harvest after 10 AM | Avoid shattering; let moisture dry |
| HRV-005 | Grain moisture > 14% | Dry before storage | Prevents fungal growth in storage |

## Sowing Timing Rules

| Rule ID | Condition | Action | Reasoning |
|---------|-----------|--------|-----------|
| SOW-001 | Soil temp > 10°C for 3 consecutive days (wheat) | Safe to sow | Adequate germination temperature |
| SOW-002 | First significant rain (>20mm) in monsoon | Begin kharif sowing | Soil moisture sufficient for germination |
| SOW-003 | Soil too wet (waterlogged) | Delay sowing 3–5 days | Seeds rot in saturated soil |
| SOW-004 | Dry spell > 10 days after sowing | Plan supplemental irrigation | Seedling mortality risk |
| SOW-005 | Cold wave (<5°C for 3+ days) after rabi sowing | Protect seedlings with mulch | Frost kill of emerging seedlings |

## Wind Rules

| Rule ID | Condition | Action | Reasoning |
|---------|-----------|--------|-----------|
| WND-001 | Wind > 40 km/h | Secure structures; avoid field work | Crop lodging risk; physical danger |
| WND-002 | Sustained wind > 20 km/h + standing crop | Monitor for lodging | Stem breakage, especially in tall crops |
| WND-003 | Hot dry wind (loo) > 30 km/h | Emergency irrigation if possible | Rapid moisture loss from soil and plant |

## Flood/Waterlogging Rules

| Rule ID | Condition | Action | Reasoning |
|---------|-----------|--------|-----------|
| FLD-001 | Rainfall > 100mm in 24 hours | Flash flood risk; move equipment | Safety first; protect assets |
| FLD-002 | Standing water > 48 hours on field | Drain immediately for non-rice crops | Root suffocation beyond 48h is lethal |
| FLD-003 | Post-flood: assess damage after 7 days | Decide replant vs. continue | Many crops recover if submergence < 5 days |

## Severity Classification

| Level | Description | Response Time |
|-------|-------------|--------------|
| INFO | Favorable condition; opportunity window | Plan within 2–3 days |
| ADVISORY | Mild risk; take precautionary measures | Act within 24 hours |
| WARNING | Significant risk; take protective action | Act within 12 hours |
| CRITICAL | Severe risk; immediate threat to crop/life | Act immediately |

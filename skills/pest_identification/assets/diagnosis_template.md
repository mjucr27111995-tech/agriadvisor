# Pest/Disease Diagnosis Report

**Crop:** {{crop_name}}
**Growth Stage:** {{growth_stage}}
**Location:** {{location}}
**Date Reported:** {{report_date}}

---

## Symptoms Described
{{symptom_summary}}

---

## Diagnosis (Ranked by Likelihood)

### 1. {{diagnosis_1}} — Confidence: {{confidence_1}}%

**Type:** {{type_1}} (Fungal / Bacterial / Viral / Insect / Nutrient Deficiency)
**Description:** {{description_1}}

**Confirming Symptoms:**
- {{confirm_symptom_1a}}
- {{confirm_symptom_1b}}
- {{confirm_symptom_1c}}

**Affected Plant Parts:** {{parts_1}}

**Severity Assessment:** {{severity_1}} (Low / Medium / High / Critical)

---

### 2. {{diagnosis_2}} — Confidence: {{confidence_2}}%

**Type:** {{type_2}}
**Description:** {{description_2}}

**Confirming Symptoms:**
- {{confirm_symptom_2a}}
- {{confirm_symptom_2b}}

**Affected Plant Parts:** {{parts_2}}

---

### 3. {{diagnosis_3}} — Confidence: {{confidence_3}}%

**Type:** {{type_3}}
**Description:** {{description_3}}

**Confirming Symptoms:**
- {{confirm_symptom_3a}}
- {{confirm_symptom_3b}}

**Affected Plant Parts:** {{parts_3}}

---

## Recommended Treatment (for {{diagnosis_1}})

### Immediate Actions (This Week)
1. {{immediate_action_1}}
2. {{immediate_action_2}}

### Cultural Control
- {{cultural_1}}
- {{cultural_2}}
- {{cultural_3}}

### Biological Control
- {{biological_1}}
- {{biological_2}}

### Chemical Control (if ETL exceeded)
| Product | Dosage | Method | PHI (days) |
|---------|--------|--------|------------|
| {{chem_1}} | {{dose_1}} | {{method_1}} | {{phi_1}} |
| {{chem_2}} | {{dose_2}} | {{method_2}} | {{phi_2}} |

---

## Prevention for Next Season
- {{prevention_1}}
- {{prevention_2}}
- {{prevention_3}}

---

## When to Escalate
Seek local agricultural officer or KVK assistance if:
- {{escalation_trigger_1}}
- {{escalation_trigger_2}}
- Damage exceeds 25% of the field

---

*Diagnosis generated on {{generation_date}} | Confidence based on symptom match against pest DB v{{db_version}}*
*Always verify with local KVK/agricultural officer for high-value decisions.*

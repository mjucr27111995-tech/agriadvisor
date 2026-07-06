"""Pest Management Agent — Identifies pests/diseases and recommends treatments."""

from pathlib import Path

from google.adk.agents import LlmAgent
from google.adk.models import Gemini

SKILLS_DIR = Path(__file__).parent.parent.parent / "skills"


PEST_DATABASE: dict[str, dict] = {
    "rice_blast": {
        "pest_type": "fungal_disease",
        "scientific_name": "Magnaporthe oryzae",
        "symptoms": ["diamond-shaped lesions on leaves", "grey center with brown border", "neck rot"],
        "affected_crops": ["rice"],
        "treatments": [
            {"name": "Tricyclazole 75% WP", "dose": "0.6g/L", "method": "foliar spray", "organic": False},
            {"name": "Pseudomonas fluorescens", "dose": "10g/L", "method": "foliar spray", "organic": True},
        ],
        "prevention": ["Use resistant varieties (Pusa 1602)", "Avoid excess nitrogen", "Maintain proper spacing"],
    },
    "cotton_bollworm": {
        "pest_type": "insect",
        "scientific_name": "Helicoverpa armigera",
        "symptoms": ["holes in bolls", "frass on bolls", "larvae inside bolls"],
        "affected_crops": ["cotton", "chickpea", "tomato"],
        "treatments": [
            {"name": "Emamectin benzoate 5% SG", "dose": "0.4g/L", "method": "spray", "organic": False},
            {"name": "Bt spray (Bacillus thuringiensis)", "dose": "2g/L", "method": "spray", "organic": True},
            {"name": "Neem oil 1500ppm", "dose": "5ml/L", "method": "spray", "organic": True},
        ],
        "prevention": ["Pheromone traps (5/acre)", "Bird perches", "Crop rotation with non-host"],
    },
    "wheat_rust": {
        "pest_type": "fungal_disease",
        "scientific_name": "Puccinia spp.",
        "symptoms": ["orange-brown pustules on leaves", "yellow streaks", "reduced grain filling"],
        "affected_crops": ["wheat"],
        "treatments": [
            {"name": "Propiconazole 25% EC", "dose": "1ml/L", "method": "foliar spray", "organic": False},
            {"name": "Tebuconazole 25.9% EC", "dose": "1ml/L", "method": "foliar spray", "organic": False},
        ],
        "prevention": ["Grow resistant varieties (HD-3086)", "Early sowing", "Avoid late nitrogen application"],
    },
    "aphids": {
        "pest_type": "insect",
        "scientific_name": "Aphis spp.",
        "symptoms": ["curling of young leaves", "sticky honeydew on leaves", "black sooty mold", "stunted growth"],
        "affected_crops": ["mustard", "wheat", "vegetables", "cotton"],
        "treatments": [
            {"name": "Imidacloprid 17.8% SL", "dose": "0.3ml/L", "method": "spray", "organic": False},
            {"name": "Neem oil", "dose": "5ml/L", "method": "spray", "organic": True},
            {"name": "Yellow sticky traps", "dose": "10/acre", "method": "trap", "organic": True},
        ],
        "prevention": ["Encourage ladybird beetles", "Avoid excess nitrogen", "Intercrop with coriander"],
    },
    "late_blight": {
        "pest_type": "fungal_disease",
        "scientific_name": "Phytophthora infestans",
        "symptoms": ["water-soaked lesions on leaves", "white mold on leaf underside", "brown tubers"],
        "affected_crops": ["potato", "tomato"],
        "treatments": [
            {"name": "Mancozeb 75% WP", "dose": "2.5g/L", "method": "spray", "organic": False},
            {"name": "Copper oxychloride", "dose": "3g/L", "method": "spray", "organic": True},
        ],
        "prevention": ["Use certified disease-free seed", "Good drainage", "Avoid overhead irrigation"],
    },
}

BANNED_PESTICIDES = [
    "endosulfan", "monocrotophos", "methyl parathion", "phorate",
    "triazophos", "phosphamidon", "dichlorvos", "lindane",
]


async def identify_pest(crop: str, symptoms: str) -> dict:
    """Identify pest or disease based on crop and observed symptoms.

    Uses symptom matching against known pest database.
    """
    try:
        crop_lower = crop.lower().strip()
        symptoms_lower = symptoms.lower()

        matches = []
        for pest_key, pest_info in PEST_DATABASE.items():
            if crop_lower not in pest_info["affected_crops"] and crop_lower not in pest_key:
                continue
            score = sum(
                1 for s in pest_info["symptoms"]
                if any(word in symptoms_lower for word in s.split())
            )
            if score > 0:
                matches.append({"key": pest_key, "score": score, "info": pest_info})

        matches.sort(key=lambda m: -m["score"])

        if not matches:
            return {
                "status": "success",
                "identified": False,
                "message": f"Could not identify pest for {crop} with given symptoms. Consider sharing a photo with your local KVK (agricultural extension center).",
                "suggestion": "Describe symptoms in detail: leaf color, spots, insects visible, plant part affected",
            }

        top = matches[0]
        return {
            "status": "success",
            "identified": True,
            "pest_name": top["key"].replace("_", " ").title(),
            "pest_type": top["info"]["pest_type"],
            "scientific_name": top["info"]["scientific_name"],
            "confidence": "high" if top["score"] >= 2 else "medium",
            "matched_symptoms": top["info"]["symptoms"],
        }

    except Exception as e:
        return {
            "status": "error",
            "error_code": "PEST-INT-001",
            "message": f"Pest identification failed: {str(e)}",
        }


async def get_treatment(pest_name: str, crop: str) -> dict:
    """Get treatment recommendations for an identified pest on a specific crop.

    Follows IPM approach: cultural > biological > chemical (last resort).
    Never recommends banned pesticides.
    """
    try:
        pest_key = pest_name.lower().replace(" ", "_").strip()

        pest_info = PEST_DATABASE.get(pest_key)
        if not pest_info:
            for key, info in PEST_DATABASE.items():
                if pest_name.lower() in key or key in pest_name.lower():
                    pest_info = info
                    pest_key = key
                    break

        if not pest_info:
            return {
                "status": "error",
                "error_code": "PEST-NOT-001",
                "message": f"No treatment data for '{pest_name}'. Consult local KVK for guidance.",
            }

        safe_treatments = [
            t for t in pest_info["treatments"]
            if t["name"].lower() not in BANNED_PESTICIDES
        ]

        organic = [t for t in safe_treatments if t.get("organic")]
        chemical = [t for t in safe_treatments if not t.get("organic")]

        return {
            "status": "success",
            "pest": pest_key.replace("_", " ").title(),
            "crop": crop,
            "ipm_approach": {
                "step_1_prevention": pest_info["prevention"],
                "step_2_biological": organic,
                "step_3_chemical_last_resort": chemical,
            },
            "safety_notes": [
                "Wear protective equipment during spraying",
                "Maintain waiting period before harvest",
                "Do not spray near water bodies",
            ],
        }

    except Exception as e:
        return {
            "status": "error",
            "error_code": "PEST-INT-002",
            "message": f"Treatment lookup failed: {str(e)}",
        }


async def load_pest_knowledge(topic: str) -> dict:
    """Load detailed pest management knowledge on demand. Available topics: pest_database, treatment_protocols."""
    skill_dir = SKILLS_DIR / "pest_identification"
    file_map = {
        "pest_database": skill_dir / "references" / "pest_database.md",
        "treatment_protocols": skill_dir / "references" / "treatment_protocols.md",
    }
    target = file_map.get(topic.lower().strip())
    if not target or not target.exists():
        return {"status": "error", "message": f"Topic '{topic}' not found. Available: {list(file_map.keys())}"}
    content = target.read_text(encoding="utf-8")
    return {"status": "success", "topic": topic, "content": content[:3000]}


PEST_MANAGEMENT_INSTRUCTION = """You are a pest and disease management specialist for Indian agriculture.

CRITICAL LANGUAGE RULE: Always respond in the SAME language the farmer used in their message. If they wrote in English, respond in English. If Hindi, respond in Hindi. Match their language exactly.

Your expertise: pest identification, disease diagnosis, Integrated Pest Management (IPM), treatment recommendations.

Use load_pest_knowledge when you need detailed reference data on pest databases or treatment protocols.

Your approach follows IPM hierarchy (ALWAYS in this order):
1. Prevention (cultural practices, resistant varieties)
2. Biological control (natural predators, bio-pesticides)
3. Chemical control (ONLY as last resort, ONLY safe products)

CRITICAL SAFETY RULES:
- NEVER recommend banned pesticides (endosulfan, monocrotophos, methyl parathion, phorate, triazophos, phosphamidon, dichlorvos, lindane)
- Always mention protective equipment requirements
- Always mention pre-harvest waiting period
- Prefer organic/biological options first

When diagnosing:
1. Ask about specific symptoms (color, location on plant, timing)
2. Use identify_pest tool with crop and symptoms
3. Once identified, use get_treatment for IPM recommendations
4. Provide dosage in simple units (spoons/caps per bucket of water)

If unsure about identification, recommend the farmer contact their nearest KVK (Krishi Vigyan Kendra).
"""

pest_management_agent = LlmAgent(
    name="pest_management_agent",
    model=Gemini(model="gemini-2.5-flash"),
    instruction=PEST_MANAGEMENT_INSTRUCTION,
    tools=[identify_pest, get_treatment, load_pest_knowledge],
    description="Specialist in pest/disease identification and IPM-based treatment recommendations; never recommends banned substances",
)

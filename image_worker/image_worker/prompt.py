from typing import Dict

def build_complete_prompt(
    character_blueprint: Dict,
    scene_content: Dict,
    camera: str,
    lighting: str,
    style_prompt: str,
    palette: str,
    focal_point: str = "",
    interaction_detail: str = "",
) -> str:
    species = character_blueprint.get("species", "character")
    appearance = (character_blueprint.get("appearance", "") or "").split(",")[0]
    outfit = (character_blueprint.get("outfit", "") or "").split(",")[0]
    character_desc = f"{species}, {appearance}, {outfit}"
    action = (scene_content.get("character_action", "") or "")[:100]
    expression = scene_content.get("character_expression", "")
    scene_desc = f"{action}, {expression}"
    location = scene_content.get("location", "")
    environment = (scene_content.get("environment", "") or "").split(",")[0]
    env_desc = f"{location}, {environment}" if location and environment else location or environment
    quality = "correct anatomy, two eyes, clear character"
    camera_short = camera.split(",")[0]
    parts = [character_desc, scene_desc, env_desc, quality, camera_short, style_prompt, "consistent character"]
    if focal_point and len(focal_point) < 50:
        parts.insert(4, focal_point.split(",")[0])
    prompt = ", ".join([p.strip() for p in parts if p.strip()])
    return prompt[:400] if len(prompt) > 400 else prompt


def build_negative_prompt(character_blueprint: Dict, lora_negative: str = "") -> str:
    species = character_blueprint.get("species", "character")
    critical = [
        "multiple eyes", "extra eyes", "deformed face",
        "extra limbs", "deformed body",
        f"different {species}", "inconsistent character",
        "blurry", "low quality",
    ]
    if lora_negative:
        critical.append(lora_negative)
    return ", ".join(critical)

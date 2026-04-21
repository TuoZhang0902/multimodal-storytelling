import random
from typing import List, Dict, Tuple
from .styles import (
    CAMERA_ANGLES_UNIQUE,
    FOCAL_POINTS_UNIQUE,
    ACTION_MODIFIERS_UNIQUE,
    VARIATION_CONFIGS,
)

def generate_unique_action_variations(base_action: str, num_variations: int = 3) -> List[str]:
    if not base_action:
        return ["character in scene"] * num_variations
    variations = [base_action]
    used = set()
    for _ in range(num_variations * 3):
        if len(variations) >= num_variations:
            break
        motion = random.choice(ACTION_MODIFIERS_UNIQUE["motion_quality"])
        body = random.choice(ACTION_MODIFIERS_UNIQUE["body_language"])
        emotion = random.choice(ACTION_MODIFIERS_UNIQUE["emotional_indicators"])
        key = f"{motion}_{body}_{emotion}"
        if key not in used:
            variations.append(f"{motion} {base_action}, {body}, {emotion}")
            used.add(key)
    return variations


def select_unique_camera(scene_content: Dict, variation_mode: str = "diverse") -> str:
    if variation_mode == "safe":
        return random.choice(CAMERA_ANGLES_UNIQUE[:5])
    return random.choice(CAMERA_ANGLES_UNIQUE)


def select_unique_focal_point(scene_content: Dict) -> str:
    return random.choice(FOCAL_POINTS_UNIQUE)


def apply_visual_variations(
    scene_content: Dict,
    variation_level: str = "moderate",
    used_cameras: set = None,
    used_focals: set = None,
) -> Tuple[str, str, str]:
    config = VARIATION_CONFIGS.get(variation_level, VARIATION_CONFIGS["moderate"])
    used_cameras = used_cameras or set()
    used_focals = used_focals or set()
    available = [c for c in (CAMERA_ANGLES_UNIQUE[:5] if variation_level == "conservative" else CAMERA_ANGLES_UNIQUE) if c not in used_cameras]
    if not available:
        available = CAMERA_ANGLES_UNIQUE[:5] if variation_level == "conservative" else CAMERA_ANGLES_UNIQUE
        used_cameras.clear()
    camera = random.choice(available)
    used_cameras.add(camera)
    focal_point = ""
    if config["use_focal_points"]:
        focal_point = select_unique_focal_point(scene_content)
        used_focals.add(focal_point)
    base_action = scene_content.get("character_action", "")
    if config["use_action_variations"] and base_action:
        variations = generate_unique_action_variations(base_action, 3)
        enhanced_action = random.choice(variations)
    else:
        enhanced_action = base_action
    return camera, focal_point, enhanced_action

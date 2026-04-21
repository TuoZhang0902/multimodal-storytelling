"""
Generate images from story_output (Story Worker JSON) via ComfyUI.
Returns image paths per scene.
"""
import os
import time
import uuid
import random
from typing import List, Dict, Any

from .styles import LORA_STYLES, VARIATION_CONFIGS
from .variations import apply_visual_variations
from .prompt import build_complete_prompt, build_negative_prompt
from .comfy_workflow import (
    _find_workflow_template,
    _detect_positive_clip_node,
    _detect_negative_clip_node,
    _detect_lora_loader_node,
    _patch_workflow,
    _queue_prompt,
    _wait_for_completion,
)


def generate_images_with_styles(
    story_output: Dict,
    style_names: List[str] = None,
    seed: int = 123456789,
    filename_prefix: str = "story",
    force_diversity: bool = True,
    variation_level: str = "moderate",
) -> Dict[str, List[Dict]]:
    if style_names is None:
        style_names = ["disney"]
    img_gen = story_output.get("image_generation")
    if not img_gen:
        raise ValueError("Missing image_generation in story_output")
    character_blueprint = img_gen.get("character_blueprint", {})
    scenes = img_gen.get("scenes", [])
    if not scenes:
        raise ValueError("No scenes in image_generation")
    workflow_template = _find_workflow_template()
    positive_node = _detect_positive_clip_node(workflow_template)
    negative_node = _detect_negative_clip_node(workflow_template)
    lora_node = _detect_lora_loader_node(workflow_template)
    if not positive_node:
        raise RuntimeError("Positive CLIP node not found in workflow")
    client_id = str(uuid.uuid4())
    all_results = {}
    for style_idx, style_name in enumerate(style_names):
        style_config = LORA_STYLES.get(style_name)
        if not style_config:
            continue
        style_results = []
        used_cameras = set()
        used_focals = set()
        for i, scene in enumerate(scenes, 1):
            frame = scene.get("frame", i)
            story_text = scene.get("story_text", "")
            scene_content = scene.get("scene_content", {})
            camera, focal_point, enhanced_action = apply_visual_variations(
                scene_content, variation_level=variation_level, used_cameras=used_cameras, used_focals=used_focals
            )
            lighting = random.choice(
                ["soft morning sunlight", "golden hour", "overcast diffuse light"]
            )
            palette = random.choice(["soft pastel", "warm earthy", "cool blues"])
            enhanced_scene = dict(scene_content)
            enhanced_scene["character_action"] = enhanced_action
            positive_prompt = build_complete_prompt(
                character_blueprint,
                enhanced_scene,
                camera=camera,
                lighting=lighting,
                style_prompt=style_config["style_prompt"],
                palette=palette,
                focal_point=focal_point,
            )
            negative_prompt = build_negative_prompt(
                character_blueprint, lora_negative=style_config.get("negative_add", "")
            )
            frame_seed = seed + frame * 9973 + style_idx * 1000000
            frame_prefix = f"{filename_prefix}_{style_name}_scene_{frame:02d}"
            workflow = _patch_workflow(
                workflow_template,
                positive_node,
                positive_prompt,
                negative_node,
                negative_prompt,
                lora_node,
                style_config if lora_node else None,
                frame_seed,
                frame_prefix,
            )
            try:
                prompt_id = _queue_prompt(workflow, client_id)
                image_paths = _wait_for_completion(prompt_id, timeout=300)
                style_results.append({
                    "frame": frame,
                    "story_text": story_text,
                    "image_paths": image_paths,
                    "seed": frame_seed,
                    "style": style_name,
                })
            except Exception as e:
                style_results.append({
                    "frame": frame,
                    "story_text": story_text,
                    "error": str(e),
                    "style": style_name,
                })
        all_results[style_name] = style_results
    return all_results

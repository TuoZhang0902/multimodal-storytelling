LORA_STYLES = {
    "disney": {
        "name": "Disney Style (Jisney)",
        "description": "Disney-inspired animation style",
        "lora_name": "Jisney_style_flux.safetensors",
        "lora_strength": 0.8,
        "style_prompt": "Disney animation style, expressive characters, vibrant, magical",
        "negative_add": "realistic, dark",
    },
    "illustration": {
        "name": "Illustration Style",
        "description": "General illustration style",
        "lora_name": "illustration003.safetensors",
        "lora_strength": 0.8,
        "style_prompt": "illustration, artistic, colorful, storybook",
        "negative_add": "photo, realistic",
    },
    "minimalist": {
        "name": "Minimalist Flat",
        "description": "Clean minimalist flat illustration",
        "lora_name": "minimalist_flat_illustration_nbm.safetensors",
        "lora_strength": 0.85,
        "style_prompt": "minimalist flat illustration, clean, simple, elegant",
        "negative_add": "detailed, complex",
    },
    "watercolor": {
        "name": "Watercolor Illustration",
        "description": "Watercolor storybook style",
        "lora_name": "IPBD商业手绘插画丨极简水彩真实笔触绘本插画_v1.0.safetensors",
        "lora_strength": 0.8,
        "style_prompt": "watercolor illustration, gentle brush strokes, soft colors, hand-painted storybook",
        "negative_add": "digital, harsh, photo",
    },
}

CAMERA_ANGLES_UNIQUE = [
    "eye-level medium shot, centered composition",
    "eye-level close-up, intimate emotional framing",
    "eye-level full shot, complete body visible",
    "eye-level wide shot, expansive context",
    "eye-level medium close-up, rule of thirds",
    "high angle overhead view, looking down",
    "high angle close-up, top-down perspective",
    "low angle looking up, heroic view",
    "Dutch angle 15-degree tilt, playful energy",
    "three-quarter angled view, dimensional depth",
]

FOCAL_POINTS_UNIQUE = [
    "sharp focus on character's expressive eyes",
    "focal point on character's hands performing action",
    "center focus on character's body language",
    "character sharp in foreground, environment soft bokeh",
    "deep focus field, all elements sharp",
]

ACTION_MODIFIERS_UNIQUE = {
    "motion_quality": ["energetically", "playfully", "gently", "curiously", "gracefully"],
    "body_language": ["tail swishing", "ears perked", "head tilted", "paws outstretched", "eyes wide"],
    "emotional_indicators": ["radiating joy", "displaying curiosity", "showing determination", "exuding contentment", "conveying thoughtfulness"],
}

INTERACTION_DETAILS_UNIQUE = [
    "paws actively gripping object",
    "feet planted firmly",
    "body surrounded by environment",
]

LIGHTING_SETUPS_UNIQUE = [
    "soft morning sunlight from left",
    "golden hour warm glow",
    "overcast diffuse light",
    "dappled forest sunlight",
]

COLOR_PALETTES_UNIQUE = [
    "cool desaturated blues and greens",
    "warm earthy browns and greens",
    "soft pastel multi-color",
    "autumn golden orange and red",
]

VARIATION_CONFIGS = {
    "conservative": {
        "description": "Minimal variations (5 angles)",
        "camera_mode": "safe",
        "use_action_variations": False,
        "use_focal_points": False,
        "use_interactions": False,
    },
    "moderate": {
        "description": "Balanced variety",
        "camera_mode": "smart",
        "use_action_variations": True,
        "use_focal_points": True,
        "use_interactions": False,
    },
    "aggressive": {
        "description": "Maximum diversity",
        "camera_mode": "diverse",
        "use_action_variations": True,
        "use_focal_points": True,
        "use_interactions": True,
    },
}

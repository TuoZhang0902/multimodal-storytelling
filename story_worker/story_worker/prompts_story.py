import random
from typing import Dict
from .models import StoryRequest
from .config import (
    STORY_CATEGORIES,
    STORY_TYPE_MAPPING,
    GENDER_VISUAL_MARKERS,
    AGE_MATRIX,
    get_age_group,
)

def _get_sequel_question(language: str) -> str:
    questions = {"zh": "你想听续集吗?", "en": "Would you like a sequel?", "es": "¿Te gustaría una secuela?"}
    return questions.get(language, questions["en"])

def _build_gender_guidance(request: StoryRequest) -> str:
    gender = request.gender_preference
    is_human = "human" in (request.animal_type or "").lower() or "kid" in (request.animal_type or "").lower()
    char_type = "human" if is_human else "animal"
    markers = GENDER_VISUAL_MARKERS[gender][char_type]
    num = AGE_MATRIX[get_age_group(request.age)]["num_scenes"]
    return f"\nGENDER: {gender.upper()} {char_type.upper()}\nREQUIRED: {markers['appearance']}\n{markers['outfit']}\nPronouns: {markers['pronouns']}\nCONSISTENCY: Same in all {num} scenes.\n"

def _build_category_guidance(category: Dict, age_group: str, request: StoryRequest) -> str:
    guidance = f"\nCATEGORY: {category['name']}\nFocus: {category['focus']}\nTone: {category['tone'].get(age_group, 'age-appropriate')}\n"
    category_key = next((k for k, c in STORY_CATEGORIES.items() if c == category), None)
    if category_key == "art_history":
        topic = request.specific_topic or random.choice(
            category["default_topics"]["art"] + category["default_topics"]["history"]
        )
        guidance += f"TOPIC: {topic}\nAccuracy: All facts correct.\n"
    elif category_key == "math_science":
        concepts = category.get("math_concepts_by_age", {}).get(age_group, [])
        guidance += f"Math/Science concepts: {', '.join(concepts)}\n"
    return guidance

def build_enhanced_prompt(request: StoryRequest) -> str:
    age_group = get_age_group(request.age)
    age_config = AGE_MATRIX[age_group]
    num_scenes = age_config["num_scenes"]
    word_range = age_config["word_count_range"]

    # Parse min/max words for stronger enforcement
    parts = word_range.split("-")
    min_words = int(parts[0])
    max_words = int(parts[1]) if len(parts) > 1 else min_words + 50

    story_key = STORY_TYPE_MAPPING.get(request.story_type, request.story_type)
    category = STORY_CATEGORIES.get(story_key, STORY_CATEGORIES["realistic_everyday"])
    lang_names = {"zh": "Chinese", "en": "English", "es": "Spanish"}
    lang = lang_names.get(request.language, "English")
    tags = list(request.theme_tags or [])
    if request.animal_type:
        tags.append(request.animal_type)
    theme_str = ", ".join(tags) if tags else category["themes"][0]
    sequel = _get_sequel_question(request.language)
    cat_guide = _build_category_guidance(category, age_group, request)
    gender_guide = _build_gender_guidance(request)
    is_human = "human" in (request.animal_type or "").lower() or "kid" in (request.animal_type or "").lower()
    char_type = "human" if is_human else "animal"
    markers = GENDER_VISUAL_MARKERS[request.gender_preference][char_type]
    theme_reminder = f"\nTHEMES TO DEMONSTRATE: {theme_str}\n" if request.theme_tags else ""

    prompt = f"""
Children's story with visual consistency.

AUDIENCE: Age {request.age} ({age_group}), {lang}, {category['name']}
USER'S THEMES: {theme_str}
{theme_reminder}
{cat_guide}
{gender_guide}

CRITICAL WORD COUNT REQUIREMENT:
- The story MUST be between {min_words} and {max_words} words.
- Stories shorter than {min_words} words are NOT acceptable.
- Aim for approximately {(min_words + max_words) // 2} words.
- Count carefully. A 150-word story is TOO SHORT.

OUTPUT (JSON only, no markdown):
{{
  "title": "<max 10 words in {lang}>",
  "story": "<MUST be {min_words}-{max_words} words in {lang}. Include dialogue, descriptions, and emotions. End with: '{sequel}'>",
  "summary": "<35-45 words in {lang}>",
  "image_generation": {{
    "character_blueprint": {{
      "species": "<type>",
      "appearance": "<hair color, eye color, skin>",
      "outfit": "<outfit with colors>",
      "age_appearance": "young",
      "personality_visual": "<visual personality>",
      "gender_markers": {{ "primary": "<main>", "secondary": "<outfit>", "pronouns": "<{markers['pronouns'].split(',')[0].strip()}>" }},
      "color_palette": {{ "hair": "<shade>", "eyes": "<shade>", "primary_outfit": "<shade>", "secondary_outfit": "", "accent_color": "" }}
    }},
    "scenes": [
      {{"frame": 1, "story_text": "<1-2 sentences>", "scene_content": {{
        "character_action": "<action>",
        "character_expression": "<expression>",
        "character_facing": "forward",
        "location": "<where>",
        "environment": "<surroundings>",
        "props": [],
        "atmosphere": "<mood>"
      }}}}
    ]
  }}
}}
Output EXACTLY {num_scenes} scenes. Story MUST be {min_words}-{max_words} words. Pure JSON.
""".strip()
    return prompt
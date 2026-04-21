# Story categories, gender markers, age matrix - subset for brevity; extend as in VM.
from typing import Dict, List

STORY_CATEGORIES = {
    "realistic_everyday": {
        "name": "Realistic Everyday & Bedtime Stories",
        "focus": "Family life, daily routines, friendships, emotions",
        "themes": ["social-emotional growth", "empathy", "comfort"],
        "tone": {"0-2": "Soft, nurturing", "3-4": "Gentle", "5-6": "Supportive", "7-8": "Richer vocabulary", "9-10": "Complex emotions"},
        "creation_criteria": "Adjust by age, universally relatable",
    },
    "adventure_fantasy": {
        "name": "Adventure, Fantasy & Moral Tales",
        "focus": "Magical worlds, quests, moral lessons",
        "themes": ["bravery", "exploration", "kindness", "honesty"],
        "tone": {"0-2": "Simple", "3-4": "Clear good vs challenge", "5-6": "Simple adventures", "7-8": "Richer conflicts", "9-10": "Complex narratives"},
        "creation_criteria": "Scale complexity with age",
    },
    "humor_interactive": {
        "name": "Humor & Interactive Stories",
        "focus": "Playful, silly situations",
        "themes": ["joy", "creativity", "wordplay"],
        "tone": {"0-2": "Simple sounds", "3-4": "Slapstick", "5-6": "Silly situations", "7-8": "Situational humor", "9-10": "Clever wordplay"},
        "creation_criteria": "Rhythmic language",
    },
    "art_history": {
        "name": "Art & History (Educational)",
        "focus": "Simplified art, culture, historical events",
        "themes": ["curiosity", "learning", "human achievement"],
        "default_topics": {
            "art": ["Mona Lisa", "Starry Night", "Great Wave", "Sunflowers", "Girl with Pearl Earring"],
            "history": ["Wright Brothers", "Ruby Bridges", "Malala", "Moon Landing", "Rosa Parks"],
        },
        "tone": {"3-4": "Very simple", "5-6": "Short vivid", "7-8": "Deeper context", "9-10": "Historical connections"},
        "creation_criteria": "Facts accurate, age-appropriate",
    },
    "math_science": {
        "name": "Math & Science (STEM)",
        "focus": "Concepts into fun narratives",
        "themes": ["inquiry", "discovery", "counting", "patterns"],
        "math_concepts_by_age": {
            "0-2": ["counting 1-5", "big vs small"],
            "3-4": ["counting 1-10", "patterns"],
            "5-6": ["counting to 20", "simple addition"],
            "7-8": ["addition to 100", "basic multiplication"],
            "9-10": ["multiplication tables", "fractions"],
        },
        "science_concepts_by_age": {
            "0-2": ["sensory exploration", "animals"],
            "3-4": ["plants grow", "day/night"],
            "5-6": ["life cycles", "habitats"],
            "7-8": ["food chains", "states of matter"],
            "9-10": ["ecosystems", "forces and motion"],
        },
        "tone": {"0-2": "Playful sensory", "3-4": "Simple analogies", "5-6": "Curious", "7-8": "Cause and effect", "9-10": "Scientific method"},
        "creation_criteria": "Concrete objects, verify math",
    },
    "mindfulness_wellness": {
        "name": "Mindfulness & Emotional Wellness",
        "focus": "Emotions, calmness",
        "themes": ["gratitude", "self-awareness", "breathing", "empathy"],
        "tone": {"0-2": "Soft", "3-4": "Gentle", "5-6": "Calm", "7-8": "Reflective", "9-10": "Deeper understanding"},
        "creation_criteria": "Match language to age",
        "optional": True,
    },
}

STORY_TYPE_MAPPING = {
    "adventure": "adventure_fantasy", "moral": "adventure_fantasy",
    "daily_life": "realistic_everyday", "bedtime": "realistic_everyday",
    "realistic_everyday": "realistic_everyday", "adventure_fantasy": "adventure_fantasy",
    "humor_interactive": "humor_interactive", "art_history": "art_history",
    "math_science": "math_science", "mindfulness_wellness": "mindfulness_wellness",
    "art": "art_history", "history": "art_history", "math": "math_science", "science": "math_science",
    "humor": "humor_interactive", "interactive": "humor_interactive",
}

GENDER_VISUAL_MARKERS = {
    "girl": {
        "human": {"appearance": "feminine features, long eyelashes", "outfit": "dress, skirt, hair bow", "hair": "longer hair", "pronouns": "she, her, girl"},
        "animal": {"appearance": "feminine features, graceful", "outfit": "bow, ribbon", "pronouns": "she, her"},
    },
    "boy": {
        "human": {"appearance": "masculine features", "outfit": "shorts, pants, baseball cap", "hair": "shorter hair", "pronouns": "he, him, boy"},
        "animal": {"appearance": "masculine features", "outfit": "cap, vest, shorts", "pronouns": "he, him"},
    },
    "neutral": {
        "human": {"appearance": "androgynous", "outfit": "simple shirt, pants", "hair": "medium-length", "pronouns": "they, them"},
        "animal": {"appearance": "no strong gender markers", "outfit": "simple vest", "pronouns": "they, them"},
    },
}

AGE_MATRIX = {
    "0-2": {"tone": "Gentle", "num_scenes": 5, "word_count_range": "300"},
    "3-4": {"tone": "Playful", "num_scenes": 5, "word_count_range": "300"},
    "5-6": {"tone": "Adventurous", "num_scenes": 5, "word_count_range": "300"},
    "7-8": {"tone": "Dynamic", "num_scenes": 5, "word_count_range": "300"},
    "9-10": {"tone": "Dramatic", "num_scenes": 5, "word_count_range": "300"},
    # TODO: Scale num_scenes and word_count by age group when ready
    # num_scenes: "0-2": 10, "3-4": 10, "5-6": 10, "7-8": 15, "9-10": 20
    # word_count_range: "0-2": "200-300", "3-4": "250-400", "5-6": "250-400", "7-8": "400-600", "9-10": "600-800"
}

def get_age_group(age: int) -> str:
    if age <= 2: return "0-2"
    elif age <= 4: return "3-4"
    elif age <= 6: return "5-6"
    elif age <= 8: return "7-8"
    else: return "9-10"

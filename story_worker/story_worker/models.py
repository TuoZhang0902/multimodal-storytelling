from dataclasses import dataclass
from typing import Optional, List, Dict, Any

@dataclass
class StoryRequest:
    age: int
    language: str = "en"
    theme_tags: Optional[List[str]] = None
    animal_type: Optional[str] = None
    story_type: str = "realistic_everyday"
    character_type: Optional[str] = None
    gender_preference: str = "neutral"
    specific_topic: Optional[str] = None

@dataclass
class ImageScene:
    frame: int
    story_text: str
    scene_content: Dict[str, Any]

@dataclass
class CharacterBlueprint:
    species: str
    appearance: str
    outfit: str
    age_appearance: str
    personality_visual: str
    gender_markers: Optional[Dict[str, str]] = None
    color_palette: Optional[Dict[str, str]] = None

@dataclass
class ImageGeneration:
    character_blueprint: CharacterBlueprint
    scenes: List[ImageScene]

@dataclass
class StoryResponse:
    title: str
    story: str
    summary: str
    word_count: int
    image_generation: Optional[ImageGeneration] = None
